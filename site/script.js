// Portfolio interactions: Bootstrap handles the responsive navbar and scroll spy.
document.addEventListener("DOMContentLoaded", () => {
  const year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  // Close the mobile navigation after a section link is selected.
  const navContent = document.getElementById("navContent");
  document.querySelectorAll("#navContent .nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      if (window.innerWidth < 992 && navContent.classList.contains("show")) {
        bootstrap.Collapse.getOrCreateInstance(navContent).hide();
      }
    });
  });

  // Highlight the current section in the navigation where supported.
  const spyElement = document.body;
  if (window.bootstrap && bootstrap.ScrollSpy) {
    bootstrap.ScrollSpy.getOrCreateInstance(spyElement, {
      target: "#mainNav",
      rootMargin: "0px 0px -25%"
    });
  }
});

// Contact form: sends the message to the Lambda function URL.
const FUNCTION_URL = "PASTE_YOUR_FUNCTION_URL_HERE";
const contactForm = document.getElementById("contact-form");
const formStatus = document.getElementById("form-status");

contactForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = contactForm.querySelector("button");
  button.disabled = true;
  formStatus.textContent = "Sending...";

  try {
    const response = await fetch(FUNCTION_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(contactForm))),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Request failed");
    formStatus.textContent = "Thanks! Your message was received.";
    contactForm.reset();
  } catch (error) {
    formStatus.textContent = "Could not send: " + error.message;
  } finally {
    button.disabled = false;
  }
});
