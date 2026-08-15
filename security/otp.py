import pyotp
from datetime import datetime, timedelta
from flask import current_app

from database.db import db, bcrypt
from database.models import OTPCode
from utils.email_service import send_email


def generate_and_send_otp(user) -> None:
    secret = pyotp.random_base32()
    code = pyotp.TOTP(secret, interval=current_app.config["OTP_VALID_SECONDS"]).now()

    expires_at = datetime.utcnow() + timedelta(seconds=current_app.config["OTP_VALID_SECONDS"])
    otp_entry = OTPCode(
        user_id=user.id,
        code_hash=bcrypt.generate_password_hash(code).decode("utf-8"),
        expires_at=expires_at,
    )
    db.session.add(otp_entry)
    db.session.commit()

    send_email(
        to=user.email,
        subject="Your Login Verification Code",
        body=(
            f"Hello {user.full_name},\n\n"
            f"Your one-time verification code is: {code}\n"
            f"This code expires in {current_app.config['OTP_VALID_SECONDS'] // 60} minutes.\n\n"
            f"If you did not attempt to log in, please contact your administrator immediately."
        ),
    )


def verify_otp(user, submitted_code: str) -> bool:
    otp_entry = (
        OTPCode.query
        .filter_by(user_id=user.id, is_used=False)
        .order_by(OTPCode.created_at.desc())
        .first()
    )
    if not otp_entry:
        return False
    if datetime.utcnow() > otp_entry.expires_at:
        return False
    if not bcrypt.check_password_hash(otp_entry.code_hash, submitted_code):
        return False

    otp_entry.is_used = True
    db.session.commit()
    return True
