import os
from datetime import datetime
from email.mime.text import MIMEText
import smtplib
from playwright.sync_api import sync_playwright

# =============================
# CONFIG (taken from GitHub secrets)
# =============================

MOVIE_URL = os.environ.get(
    "MOVIE_URL",
    "https://in.bookmyshow.com/bengaluru/movies/mastiii-4/ET00464040"
).strip()

BOOK_TICKETS_MARKER = os.environ.get("BOOK_TICKETS_MARKER", "book tickets").lower()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

FROM_EMAIL = os.environ.get("FROM_EMAIL", "").strip()
FROM_PASSWORD = os.environ.get("FROM_PASSWORD", "").strip()
TO_EMAIL = os.environ.get("TO_EMAIL", "").strip()


# =============================
# CHECK TICKETS FUNCTION
# =============================

def check_tickets_available() -> bool:
    now = datetime.now()
    print(f"[{now}] [BOT] Checking tickets on {MOVIE_URL}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/126 Safari/537.36"
            )
        )
        page = context.new_page()
        page.goto(MOVIE_URL, wait_until="networkidle")

        # Get HTML
        html = page.content().lower()

        # 🔍 DEBUG: save what GitHub Actions actually sees
        with open("debug_bms.html", "w", encoding="utf-8") as f:
            f.write(html)

        browser.close()

    available = BOOK_TICKETS_MARKER in html
    print(f"[BOT] HTML length = {len(html)}, CTA present? {available}")
    return available


# =============================
# SEND EMAIL FUNCTION
# =============================

def send_email_notification():
    subject = "🎟 Mastiii Ticket Bot Alert – BOOK NOW"
    body = (
        "Yo Kanna,\n\n"
        "Your GitHub Actions ticket bot detected 'Book tickets' on BookMyShow.\n\n"
        f"Movie URL:\n{MOVIE_URL}\n\n"
        "Time to book! (This is an automated alert.)\n\n"
        "– Ticket Bot 🤖"
    )

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = FROM_EMAIL
    msg["To"] = TO_EMAIL

    print("[BOT] Connecting to Gmail SMTP…")

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(FROM_EMAIL, FROM_PASSWORD)
        server.send_message(msg)

    print(f"[BOT] Email notification sent to {TO_EMAIL}")


# =============================
# MAIN ENTRYPOINT
# =============================

def main():
    # Basic secret validation
    if not FROM_EMAIL or not FROM_PASSWORD or not TO_EMAIL:
        print(
            "[ERROR] Missing env vars: FROM_EMAIL, FROM_PASSWORD, or TO_EMAIL.\n"
            "Make sure GitHub Secrets are set correctly."
        )
        return

    print("[BOT] Starting Mastiii ticket check run...")

    available = check_tickets_available()

    if available:
        print("[BOT] Tickets AVAILABLE – sending email.")
        send_email_notification()
    else:
        print("[BOT] Tickets NOT available yet – no email this run.")


# =============================
# EXECUTION
# =============================

if __name__ == "__main__":
    main()
