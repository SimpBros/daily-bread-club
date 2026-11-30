#!/usr/bin/env python3
"""Send today's Daily Bread Club email to active Stripe subscribers.

Does nothing unless the needed secrets are present. Never prints full email
addresses (this repo is public; Actions logs would be public too).

Expected environment:
  STRIPE_KEY          Restricted Stripe key (read subscriptions + customers)
  STRIPE_PRICE_ID     Price id for the $1/month subscription (price_...)
  BREVO_API_KEY       Preferred sender (Brevo free tier)
  or RESEND_API_KEY   Alternative sender
  FROM_EMAIL          e.g. hello@example.com
  FROM_NAME           Default: Daily Bread Club
  SITE_URL            Default: https://simpbros.github.io/daily-bread-club/
  PORTAL_URL          Stripe Customer Portal login or link (optional)
  MAILING_ADDRESS     Physical address for the email footer (CAN-SPAM)
  TIMEZONE            Default: America/Chicago
  DRY_RUN             If "1", list counts only and do not send
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "content" / "december-2026.json"


def chicago_today(tz_name: str) -> str:
    now = datetime.now(ZoneInfo(tz_name))
    return now.date().isoformat()


def load_today(tz_name: str) -> dict | None:
    payload = json.loads(BANK.read_text(encoding="utf-8"))
    today = chicago_today(tz_name)
    for day in payload["days"]:
        if day["date"] == today:
            return day
    return None


def redact(email: str) -> str:
    if "@" not in email:
        return "(invalid)"
    name, domain = email.split("@", 1)
    return (name[:1] + "…" if name else "…") + "@" + domain


def stripe_get(path: str, key: str, params: dict | None = None) -> dict:
    url = "https://api.stripe.com/v1" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.loads(res.read().decode("utf-8"))


def active_emails(key: str, price_id: str) -> list[str]:
    emails: list[str] = []
    starting_after = None
    while True:
        params = {
            "limit": 100,
            "price": price_id,
            "status": "active",
            "expand[]": "data.customer",
        }
        if starting_after:
            params["starting_after"] = starting_after
        page = stripe_get("/subscriptions", key, params)
        for sub in page.get("data", []):
            customer = sub.get("customer")
            email = ""
            if isinstance(customer, dict):
                email = (customer.get("email") or "").strip()
            if email:
                emails.append(email)
        if not page.get("has_more"):
            break
        if not page.get("data"):
            break
        starting_after = page["data"][-1]["id"]
    # Unique, stable order
    seen = set()
    out = []
    for e in emails:
        low = e.lower()
        if low not in seen:
            seen.add(low)
            out.append(e)
    return out


def render(day: dict, site_url: str, portal_url: str, mailing: str) -> tuple[str, str, str]:
    subject = f"Today’s bread · {day['ref']}"
    verse = day["text"]
    ref = f"{day['ref']} (BSB)"
    note = day["encouragement"]
    preview = urllib.parse.urljoin(site_url.rstrip("/") + "/", "preview.html")
    portal_line_txt = f"\nManage or cancel anytime: {portal_url}\n" if portal_url else "\nCancel anytime from the billing link in your Stripe receipt.\n"
    portal_line_html = (
        f'<p style="font-size:14px;color:#6b5e4f"><a href="{portal_url}">Manage or cancel anytime</a></p>'
        if portal_url
        else '<p style="font-size:14px;color:#6b5e4f">Cancel anytime from the billing link in your Stripe receipt.</p>'
    )
    address = mailing or "[mailing address to be added]"
    text = (
        f"{verse}\n\n— {ref}\n\n"
        f"{note}\n\n"
        f"Read it on the site: {preview}\n"
        f"{portal_line_txt}\n"
        f"Daily Bread Club is a $1/month subscription, not a donation or a ministry.\n"
        f"Scripture from the Berean Standard Bible (BSB), public domain.\n"
        f"The encouragement line is original and is not Scripture.\n"
        f"{address}\n"
    )
    html = f"""<!doctype html>
<html><body style="margin:0;background:#f8f1e4;color:#2b2318;font-family:Georgia,serif">
  <div style="max-width:560px;margin:0 auto;padding:32px 20px 48px">
    <p style="letter-spacing:.14em;text-transform:uppercase;font-size:12px;color:#9a4a28;font-family:system-ui,sans-serif">Daily Bread Club</p>
    <p style="font-style:italic;font-size:22px;line-height:1.4">{verse}</p>
    <p style="letter-spacing:.1em;text-transform:uppercase;font-size:13px;color:#c4923a;font-family:system-ui,sans-serif">{ref}</p>
    <hr style="border:0;border-top:1px solid #e5d6be;margin:24px 0">
    <p style="font-size:17px;line-height:1.5;font-family:system-ui,sans-serif">{note}</p>
    <p style="font-size:14px;font-family:system-ui,sans-serif"><a href="{preview}" style="color:#9a4a28">Today’s preview</a></p>
    {portal_line_html}
    <p style="font-size:12px;color:#6b5e4f;font-family:system-ui,sans-serif">
      Daily Bread Club is a $1/month subscription, not a donation or a ministry.
      Scripture from the Berean Standard Bible (BSB), public domain.
      The encouragement line is original and is not Scripture.<br>{address}
    </p>
  </div>
</body></html>"""
    return subject, text, html


def send_brevo(api_key: str, from_email: str, from_name: str, to_email: str, subject: str, text: str, html: str) -> None:
    payload = {
        "sender": {"email": from_email, "name": from_name},
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": html,
        "textContent": text,
    }
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        res.read()


def send_resend(api_key: str, from_email: str, from_name: str, to_email: str, subject: str, text: str, html: str) -> None:
    payload = {
        "from": f"{from_name} <{from_email}>",
        "to": [to_email],
        "subject": subject,
        "html": html,
        "text": text,
    }
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        res.read()


def main() -> int:
    tz = os.environ.get("TIMEZONE", "America/Chicago")
    stripe_key = os.environ.get("STRIPE_KEY", "").strip()
    price_id = os.environ.get("STRIPE_PRICE_ID", "").strip()
    brevo = os.environ.get("BREVO_API_KEY", "").strip()
    resend = os.environ.get("RESEND_API_KEY", "").strip()
    from_email = os.environ.get("FROM_EMAIL", "").strip()
    from_name = os.environ.get("FROM_NAME", "Daily Bread Club").strip() or "Daily Bread Club"
    site_url = os.environ.get("SITE_URL", "https://simpbros.github.io/daily-bread-club/")
    portal_url = os.environ.get("PORTAL_URL", "").strip()
    mailing = os.environ.get("MAILING_ADDRESS", "").strip()
    dry = os.environ.get("DRY_RUN", "") == "1"

    if not stripe_key or not price_id or not from_email or not (brevo or resend):
        print("Sending is not configured yet. Missing one or more of: STRIPE_KEY, STRIPE_PRICE_ID, FROM_EMAIL, and BREVO_API_KEY or RESEND_API_KEY.")
        print("Exiting without changes.")
        return 0

    day = load_today(tz)
    if not day:
        print(f"No bank entry for today in {tz}. Nothing sent.")
        return 0

    print(f"Today's reading: {day['date']} · {day['ref']}")
    try:
        emails = active_emails(stripe_key, price_id)
    except urllib.error.HTTPError as e:
        print(f"Stripe list failed: HTTP {e.code}")
        return 1

    print(f"Active subscribers to email: {len(emails)}")
    if dry:
        print("DRY_RUN=1, not sending.")
        return 0

    subject, text, html = render(day, site_url, portal_url, mailing)
    sent = 0
    failed = 0
    for email in emails:
        try:
            if brevo:
                send_brevo(brevo, from_email, from_name, email, subject, text, html)
            else:
                send_resend(resend, from_email, from_name, email, subject, text, html)
            sent += 1
        except urllib.error.HTTPError as e:
            failed += 1
            print(f"Send failed for {redact(email)}: HTTP {e.code}")
    print(f"Sent {sent}; failed {failed}. Addresses are redacted in this log.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
