#!/usr/bin/env python3
"""
RCB Ticket Checker (GitHub Actions version)
=============================================
Checks the RCB ticket page for ticket availability keywords.
Sends an email alert if tickets appear to be on sale.
"""

import sys
import requests
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("[!] beautifulsoup4 not installed. Run: pip install beautifulsoup4")
    sys.exit(1)

# ══════════════════════════════════════════════════════════
#  CONFIGURATION
# ══════════════════════════════════════════════════════════

URL = "https://shop.royalchallengers.com/ticket"

EMAIL_FROM = "2026rcb@gmail.com"
EMAIL_TO = "2026rcb@gmail.com"
EMAIL_APP_PASSWORD = os.environ.get("EMAIL_APP_PASSWORD", "")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}

# Keywords that indicate tickets are available for purchase
TICKET_KEYWORDS = [
    "buy now",
    "book now",
    "add to cart",
    "buy ticket",
    "on sale",
    "get tickets",
    "purchase",
    "book tickets",
    "select seats",
    "choose seats",
    "match ticket",
    "book your seat",
]

# Keywords that indicate tickets are NOT available
NO_TICKET_KEYWORDS = [
    "sold out",
    "coming soon",
    "no tickets",
    "unavailable",
    "notify me",
    "stay tuned",
    "check back",
]


def get_page_content():
    """Fetch and parse the ticket page."""
    resp = requests.get(URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    for tag in soup(["script", "style", "noscript", "meta", "link"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True).lower()
    return text, resp.status_code, len(resp.text)


def send_email(subject, body):
    """Send an HTML email alert via Gmail."""
    if not EMAIL_APP_PASSWORD:
        print("[!] No EMAIL_APP_PASSWORD set. Skipping email.")
        return False

    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_FROM
        msg["To"] = EMAIL_TO
        msg["Subject"] = subject

        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #dc2626, #991b1b); padding: 20px; border-radius: 12px 12px 0 0;">
                <h1 style="color: white; margin: 0; font-size: 24px;">🏏 RCB Ticket Alert!</h1>
            </div>
            <div style="background: #1a1a1a; color: #e0e0e0; padding: 24px; border-radius: 0 0 12px 12px;">
                <p style="font-size: 18px; color: #ff6b6b; font-weight: bold;">{subject}</p>
                <pre style="background: #0d0d0d; padding: 16px; border-radius: 8px; color: #aaa; font-size: 13px; white-space: pre-wrap;">{body}</pre>
                <a href="{URL}" style="display: inline-block; margin-top: 16px; padding: 14px 32px; background: #dc2626; color: white; text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px;">
                    🎟️ GO BUY TICKETS NOW
                </a>
                <p style="color: #666; font-size: 12px; margin-top: 20px;">
                    Sent by RCB Ticket Monitor (GitHub Actions) at {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")}
                </p>
            </div>
        </div>
        """
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_FROM, EMAIL_APP_PASSWORD)
            server.send_message(msg)

        print(f"[✓] Email sent to {EMAIL_TO}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("[!] Gmail login failed. Check your App Password in GitHub Secrets.")
        return False
    except Exception as e:
        print(f"[!] Email failed: {e}")
        return False


def main():
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"🏏 RCB Ticket Check @ {now}")
    print(f"   Target: {URL}")
    print()

    # ── Fetch page ──
    try:
        text, status, raw_length = get_page_content()
    except requests.exceptions.RequestException as e:
        print(f"   [!] Failed to fetch page: {e}")
        print("   Exiting.")
        sys.exit(0)  # Exit 0 so GitHub doesn't mark it as failed

    print(f"   HTTP Status: {status}")
    print(f"   Page size: {raw_length} bytes")
    print(f"   Text length: {len(text)} chars")
    print()

    # ── Check for keywords ──
    found_ticket_kw = [kw for kw in TICKET_KEYWORDS if kw in text]
    found_no_ticket_kw = [kw for kw in NO_TICKET_KEYWORDS if kw in text]

    print(f"   Ticket keywords found:    {found_ticket_kw if found_ticket_kw else 'None'}")
    print(f"   No-ticket keywords found: {found_no_ticket_kw if found_no_ticket_kw else 'None'}")
    print()

    # ── Decide what to do ──
    if found_ticket_kw:
        print("   🚨🚨🚨 TICKET KEYWORDS DETECTED! 🚨🚨🚨")
        print()

        alert_body = (
            f"Time: {now}\n"
            f"Ticket keywords found: {', '.join(found_ticket_kw)}\n"
            f"URL: {URL}\n\n"
            f"Page preview:\n{text[:500]}..."
        )

        send_email("🚨 RCB TICKETS MAY BE AVAILABLE — CHECK NOW!", alert_body)

    elif found_no_ticket_kw:
        print("   [i] Page says tickets not available yet.")
        print(f"       Reasons: {', '.join(found_no_ticket_kw)}")

    else:
        print("   [i] No relevant keywords found. Page may be empty or loading dynamically.")
        print(f"       Preview: {text[:200]}...")

    print()
    print("   ✓ Check complete.")


if __name__ == "__main__":
    main()
