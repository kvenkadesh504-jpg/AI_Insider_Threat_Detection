from datetime import datetime
from flask_login import UserMixin
from database.db import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="employee")  # employee | admin
    department = db.Column(db.String(80), nullable=True)

    is_blocked = db.Column(db.Boolean, default=False)
    blocked_reason = db.Column(db.String(255), nullable=True)
    blocked_at = db.Column(db.DateTime, nullable=True)
    unblocked_by = db.Column(db.String(120), nullable=True)
    unblocked_at = db.Column(db.DateTime, nullable=True)
    unblock_note = db.Column(db.String(255), nullable=True)

    failed_login_count = db.Column(db.Integer, default=0)
    last_login_at = db.Column(db.DateTime, nullable=True)
    last_login_ip = db.Column(db.String(45), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    logins = db.relationship("LoginActivity", backref="user", lazy=True)

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


class LoginActivity(db.Model):
    """Every login attempt captured for User Behavior Analytics (UBA)."""
    __tablename__ = "login_activity"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    ip_address = db.Column(db.String(45))
    browser = db.Column(db.String(80))
    os = db.Column(db.String(80))
    device = db.Column(db.String(80))
    location = db.Column(db.String(120), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    is_proxy = db.Column(db.Boolean, default=False)

    login_hour = db.Column(db.Integer)
    day_of_week = db.Column(db.Integer)
    session_duration = db.Column(db.Integer, default=0)
    request_frequency = db.Column(db.Integer, default=0)
    failed_attempts_before = db.Column(db.Integer, default=0)

    risk_score = db.Column(db.Float, default=0.0)
    risk_level = db.Column(db.String(10), default="low")
    risk_reasons = db.Column(db.Text, nullable=True)  # JSON list from ai/explain.py
    action_taken = db.Column(db.String(30), nullable=True)

    success = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AttackEvidence(db.Model):
    __tablename__ = "attack_evidence"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    login_activity_id = db.Column(db.Integer, db.ForeignKey("login_activity.id"), nullable=True)

    ip_address = db.Column(db.String(45))
    risk_score = db.Column(db.Float)
    risk_level = db.Column(db.String(10))
    raw_features = db.Column(db.Text)
    risk_reasons = db.Column(db.Text, nullable=True)  # JSON list from ai/explain.py
    notes = db.Column(db.Text, nullable=True)

    report_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AuditLog(db.Model):
    __tablename__ = "audit_log"

    id = db.Column(db.Integer, primary_key=True)
    actor = db.Column(db.String(120))
    action = db.Column(db.String(120))
    target_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    details = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class OTPCode(db.Model):
    __tablename__ = "otp_codes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    code_hash = db.Column(db.String(255), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
