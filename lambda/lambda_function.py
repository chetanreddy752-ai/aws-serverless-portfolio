import base64
import json
import os
import re
import uuid
from datetime import datetime, timezone

import boto3

TABLE_NAME = os.environ["TABLE_NAME"]
SENDER = os.environ["SENDER_EMAIL"]
RECIPIENT = os.environ["RECIPIENT_EMAIL"]

table = boto3.resource("dynamodb").Table(TABLE_NAME)
ses = boto3.client("sesv2")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def reply(status, body):
    # CORS headers come from the function URL settings, so none are set here.
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def lambda_handler(event, context):
    if event.get("requestContext", {}).get("http", {}).get("method") != "POST":
        return reply(405, {"error": "Use POST"})

    try:
        raw = event.get("body") or ""
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode("utf-8")
        if len(raw) > 10_000:
            return reply(413, {"error": "Message too large"})
        data = json.loads(raw)
        name = " ".join(str(data.get("name", "")).split())
        email = str(data.get("email", "")).strip()
        message = str(data.get("message", "")).strip()
        honeypot = str(data.get("website", ""))
    except (ValueError, AttributeError):
        return reply(400, {"error": "Invalid request"})

    if honeypot:  # a bot filled the hidden field: pretend it worked
        return reply(200, {"ok": True})

    if not (0 < len(name) <= 100 and len(email) <= 254
            and EMAIL_RE.match(email) and 0 < len(message) <= 2000):
        return reply(400, {"error": "Please check your name, email and message"})

    item = {
        "id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "name": name,
        "email": email,
        "message": message,
    }
    table.put_item(Item=item)

    try:
        ses.send_email(
            FromEmailAddress=SENDER,
            Destination={"ToAddresses": [RECIPIENT]},
            ReplyToAddresses=[email],
            Content={"Simple": {
                "Subject": {"Data": f"Portfolio message from {name}"},
                "Body": {"Text": {"Data": f"From: {name} <{email}>\n\n{message}"}},
            }},
        )
    except Exception as error:
        # The message is already saved, so log the problem instead of failing.
        print(f"SES send failed for item {item['id']}: {error}")

    return reply(200, {"ok": True})
