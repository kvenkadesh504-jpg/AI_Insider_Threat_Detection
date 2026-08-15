from flask import current_app
from utils.email_service import send_email


def notify_admin(user, assessment: dict) -> None:
    admin_email = current_app.config.get("ADMIN_ALERT_EMAIL")
    if not admin_email:
        current_app.logger.warning("ADMIN_ALERT_EMAIL not configured; skipping admin alert.")
        return

    features = assessment.get("features", {})
    subject = f"[Security Alert] {assessment['risk_level'].upper()} risk login - {user.username}"
    body = (
        f"A {assessment['risk_level']} risk login was detected.\n\n"
        f"User: {user.full_name} ({user.username})\n"
        f"Risk Score: {assessment['risk_score']} / 100\n"
        f"Action Taken: {assessment['recommended_action']}\n\n"
        f"IP Address: {features.get('ip_address')}\n"
        f"Location: {features.get('location')}\n"
        f"Browser: {features.get('browser')}\n"
        f"OS: {features.get('os')}\n"
        f"Device: {features.get('device')}\n"
        f"Login Hour: {features.get('login_hour')}\n"
        f"Failed Attempts Before: {features.get('failed_attempts_before')}\n\n"
        f"Please review this event in the Admin Dashboard."
    )
    send_email(to=admin_email, subject=subject, body=body)
