import smtplib
from email.mime.text import MIMEText
from flask import current_app


def send_email(to: str, subject: str, body: str) -> bool:
    cfg = current_app.config
    username = cfg.get("MAIL_USERNAME")
    password = cfg.get("MAIL_PASSWORD")

    # Always log to app.log for local debugging and visibility
    current_app.logger.info(f"[EMAIL NOTIFICATION]\nTo: {to}\nSubject: {subject}\n{body}")

    if not username or not password:
        return False

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = username
    msg["To"] = to

    try:
        with smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"]) as server:
            if cfg.get("MAIL_USE_TLS"):
                server.starttls()
            server.login(username, password)
            server.sendmail(username, [to], msg.as_string())
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send email to {to}: {e}")
        return False
