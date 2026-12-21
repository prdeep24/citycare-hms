"""Sends email through SMTP when configured, otherwise just logs it."""
import logging
import os
import smtplib
from email.message import EmailMessage

log = logging.getLogger("hms.mail")


def send_mail(to: str | None, subject: str, body: str) -> bool:
    host = os.getenv("SMTP_HOST")
    if not host or not to:
        log.warning("Email not sent (SMTP not configured). To=%s Subject=%s", to, subject)
        return False
    msg = EmailMessage()
    msg["From"] = os.getenv("SMTP_FROM", "no-reply@carewell.local")
    msg["To"], msg["Subject"] = to, subject
    msg.set_content(body)
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587"))) as s:
        s.starttls()
        if os.getenv("SMTP_USER"):
            s.login(os.environ["SMTP_USER"], os.getenv("SMTP_PASSWORD", ""))
        s.send_message(msg)
    return True
