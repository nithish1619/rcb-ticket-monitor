#!/usr/bin/env python3
"""
RCB Ticket Availability Monitor
================================
Monitors https://shop.royalchallengers.com/ticket for changes and alerts you
via desktop notifications + Gmail email alerts.

Install dependencies:
  pip install requests beautifulsoup4 plyer

Usage:
  python rcb_monitor.py
"""

import requests
import hashlib
import time
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from bs4 import BeautifulSoup

try:
    from plyer import notification
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False

# ══════════════════════════════════════════════════════════
#  CONFIGURATION — Only 1 thing to change: APP PASSWORD
# ══════════════════════════════════════════════════════════

URL = "https://shop.royalchallengers.com/ticket"
CHECK_INTERVAL = 30  # seconds between checks
HASH_FILE = "rcb_last_hash.json"

# ── Gmail Email Settings ──────────────────────────────
EMAIL_ENABLED = True
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_FROM = "2026rcb@gmail.com"
EMAIL_TO = "2026rcb@gmail.com"

# ⚠️  PASTE YOUR 16-CHARACTER GMAIL APP PASSWORD BELOW
# ⚠️  Example: "abcd efgh ijkl mnop" (with or without spaces)
# ⚠️  Get it from: https://myaccount.google.com/apppasswords
EMAIL_APP_PASSWORD = "rcb@2026"

# ══════════════════════════════════════════════════════════

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}

# Keywords that suggest tickets are available
TICKET_KEYWORDS = [
    "buy now", "book now", "add to cart", "buy ticket",
    "available", "on sale", "get tickets", "purchase",
    "book tickets", "select seats", "choose seats",
    "price", "₹", "rs.", "inr",
]


# ── Page Fetching ─────────────────────────────────────
def load_last_hash():
    if os.path.exists(HASH_FILE):
        with open(HASH_FILE, "r") as f:
            return json.load(f)
    return {"hash": None, "content_preview": ""}


def save_hash(h, preview):
    with open(HASH_FILE, "w") as f:
        json.dump({"hash": h, "content_preview": preview[:500]}, f)


def get_page_content():
    resp = requests.get(URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    for tag in soup(["script", "style", "noscript", "meta", "link"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True).lower()
    return text, resp.status_code


def check_for_keywords(text):
    found = [kw for kw in TICKET_KEYWORDS if kw in text]
    return found


# ── Desktop Notification ──────────────────────────────
def send_desktop_notification(title, message):
    if HAS_PLYER:
        try:
            notification.notify(
                title=title,
                message=message,
                app_name="RCB Ticket Monitor",
                timeout=30,
            )
        except Exception as e:
            print(f"  [!] Desktop notification failed: {e}")
    else:
        print("  [!] Install plyer for desktop notifications: pip install plyer")


# ── Email Alert ───────────────────────────────────────
def send_email_alert(subject, body):
    if not EMAIL_ENABLED:
        return

    if EMAIL_APP_PASSWORD == "PASTE_YOUR_APP_PASSWORD_HERE":
        print("  [!] Email skipped — you haven't set your App Password yet!")
        print("      Open rcb_monitor.py and replace PASTE_YOUR_APP_PASSWORD_HERE")
        return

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
                    Sent by RCB Ticket Monitor at {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                </p>
            </div>
        </div>
        """
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_FROM, EMAIL_APP_PASSWORD)
            server.send_message(msg)

        print("  [✓] Email alert sent to 2026rcb@gmail.com!")

    except smtplib.SMTPAuthenticationError:
        print("  [!] Email login failed! Check your App Password.")
        print("      Make sure 2-Step Verification is ON and you're using an App Password.")
        print("      Get one at: https://myaccount.google.com/apppasswords")
    except Exception as e:
        print(f"  [!] Email failed: {e}")


# ── Alert System ──────────────────────────────────────
def alert(message, keywords_found):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    alert_text = (
        f"Time: {timestamp}\n"
        f"Status: {message}\n"
        f"Keywords found: {', '.join(keywords_found)}\n"
        f"URL: {URL}"
    )

    print("\n" + "🚨" * 30)
    print(f"  🏏 RCB TICKET ALERT @ {timestamp}")
    print(f"  {message}")
    print(f"  Keywords: {', '.join(keywords_found)}")
    print(f"  URL: {URL}")
    print("🚨" * 30 + "\n")

    send_desktop_notification("🏏 RCB Tickets Available!", message)
    send_email_alert(f"🏏 {message}", alert_text)


# ── Startup Email Test ────────────────────────────────
def test_email():
    print("[*] Testing email connection...", end=" ")
    if EMAIL_APP_PASSWORD == "PASTE_YOUR_APP_PASSWORD_HERE":
        print("SKIPPED (no app password set)")
        print("    Set your App Password in the script to enable email alerts.")
        return False

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_FROM, EMAIL_APP_PASSWORD)
        print("SUCCESS ✓")
        print(f"    Alerts will be sent to: {EMAIL_TO}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("FAILED ✗")
        print("    Wrong App Password! Get a new one at:")
        print("    https://myaccount.google.com/apppasswords")
        return False
    except Exception as e:
        print(f"FAILED ✗ ({e})")
        return False


# ── Main Loop ─────────────────────────────────────────
def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║          🏏  RCB Ticket Availability Monitor  🏏        ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  Target : shop.royalchallengers.com/ticket               ║
║  Email  : 2026rcb@gmail.com                              ║
║  Check  : Every 30 seconds                               ║
║                                                          ║
║  Press Ctrl+C to stop                                    ║
╚══════════════════════════════════════════════════════════╝
    """)

    # Test email on startup
    test_email()

    # Test desktop notifications
    print("[*] Desktop notifications:", "AVAILABLE ✓" if HAS_PLYER else "UNAVAILABLE (pip install plyer)")
    print()
    print("=" * 58)
    print("  Monitoring started... Waiting for ticket changes...")
    print("=" * 58)
    print()

    last = load_last_hash()
    checks = 0

    try:
        while True:
            checks += 1
            now = datetime.now().strftime("%H:%M:%S")
            print(f"[{now}] Check #{checks}...", end=" ")

            try:
                text, status = get_page_content()
                current_hash = hashlib.sha256(text.encode()).hexdigest()
                keywords = check_for_keywords(text)

                if last["hash"] is None:
                    print(f"Baseline saved (HTTP {status})")
                    save_hash(current_hash, text)
                    last = {"hash": current_hash}
                    if keywords:
                        print(f"  [i] Keywords already present: {keywords}")

                elif current_hash != last["hash"]:
                    print("⚡ CHANGE DETECTED!")
                    if keywords:
                        alert("Page changed AND ticket keywords found! GO GO GO!", keywords)
                    else:
                        print("  [i] Page content changed but no ticket keywords yet.")
                        send_desktop_notification(
                            "RCB Page Updated",
                            "Ticket page changed — no ticket keywords yet."
                        )
                        send_email_alert(
                            "🏏 RCB Ticket Page Changed",
                            f"The page content changed at {now}, but no ticket keywords detected yet.\n"
                            f"You might want to check manually: {URL}"
                        )
                    save_hash(current_hash, text)
                    last = {"hash": current_hash}

                else:
                    print(f"No change (HTTP {status})")

            except requests.exceptions.RequestException as e:
                print(f"Network error: {e}")

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print(f"\n\n  Stopped after {checks} checks. Goodbye! 🏏\n")


if __name__ == "__main__":
    main()
