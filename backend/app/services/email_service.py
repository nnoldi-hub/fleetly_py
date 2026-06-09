"""
Serviciu email — SMTP simplu cu template HTML.
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import structlog

from app.core.config import settings

logger = structlog.get_logger("fleetly.email")


def _build_html(title: str, body: str) -> str:
    return f"""
<!DOCTYPE html>
<html lang="ro">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="font-family:Arial,sans-serif;background:#f4f4f4;margin:0;padding:20px">
  <div style="max-width:600px;margin:0 auto;background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">
    <div style="background:#1d4ed8;padding:24px 32px">
      <h1 style="color:#fff;margin:0;font-size:20px">Fleetly</h1>
    </div>
    <div style="padding:32px">
      <h2 style="color:#111;margin-top:0">{title}</h2>
      <div style="color:#444;line-height:1.6">{body}</div>
    </div>
    <div style="padding:16px 32px;background:#f9f9f9;border-top:1px solid #eee;font-size:12px;color:#999">
      Acest email a fost generat automat de Fleetly. Nu răspunde la acest mesaj.
    </div>
  </div>
</body>
</html>
"""


async def send_email(to: str, subject: str, title: str, body: str) -> bool:
    """Trimite email HTML. Returnează True dacă a reușit."""
    if not settings.SMTP_HOST or not settings.SMTP_USER:
        logger.warning("email.skipped", reason="SMTP not configured", to=to, subject=subject)
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to
    msg.attach(MIMEText(_build_html(title, body), "html", "utf-8"))

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAIL_FROM, [to], msg.as_string())
        logger.info("email.sent", to=to, subject=subject)
        return True
    except Exception as exc:
        logger.error("email.failed", to=to, subject=subject, error=str(exc))
        return False
