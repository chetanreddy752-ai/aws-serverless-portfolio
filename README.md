# Serverless Portfolio on AWS

My portfolio website with a working contact form, built without managing any servers.

**Live site:** https://d1irivbp9si4uv.cloudfront.net

## Architecture

```mermaid
flowchart LR
  B[Browser] -->|loads site| CF[CloudFront]
  CF -->|OAC| S3[(Private S3 bucket)]
  B -->|POST form| L[Lambda function URL]
  L --> D[(DynamoDB)]
  L --> E[SES email]
```

## Services used

| Service | Purpose |
| --- | --- |
| S3 | Stores the site files in a private bucket |
| CloudFront | Serves the site over HTTPS using Origin Access Control |
| Lambda (Python) | Validates and processes form submissions |
| DynamoDB | Saves each message |
| SES (sandbox) | Emails me the message |
| IAM | Least-privilege role for the function |

## Security choices
- The S3 bucket is not public; it is read through CloudFront.
- The Lambda role is limited to writing one table, sending from one identity and logging.
- The function checks input length and email format.
- A hidden honeypot field filters simple bots.

## Folder layout
- `site/` front end (HTML, CSS, JavaScript, Bootstrap)
- `lambda/` contact form function
- `iam/` permissions policy with placeholders
- `screenshots/` the deployed resources

## Deploy it yourself
1. Create a DynamoDB table `portfolio-messages` with partition key `id` (String).
2. Verify an email address in SES, in the same Region.
3. Create an IAM role for Lambda using `iam/portfolio-contact-policy.json` (replace the placeholders).
4. Create a Python Lambda function named `portfolio-contact` with the code in `lambda/`. Set `TABLE_NAME`, `SENDER_EMAIL` and `RECIPIENT_EMAIL`.
5. Create a function URL (auth type NONE).
6. Put that URL in `site/script.js`, then upload the files in `site/` to a private S3 bucket. Add your resume PDF if you keep the Resume button.
7. Create a CloudFront distribution for the bucket with OAC and default root object `index.html`.
8. In the function URL's CORS settings, allow your CloudFront origin, the `content-type` header and the `POST` method.

## Possible improvements
- Infrastructure as code with Terraform
- Automatic deployment with GitHub Actions
- CAPTCHA for stronger spam protection

## Screenshots
![Portfolio website](screenshots/website.png)
![CloudFront distribution](screenshots/cloudfront.png)
![S3 bucket](screenshots/s3.png)
![DynamoDB items, personal data hidden](screenshots/dynamodb.png)
