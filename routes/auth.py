from datetime import datetime
import json
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user

from database.db import db, bcrypt
from database.models import User, LoginActivity
from utils.validators import is_valid_email, is_valid_username, is_strong_password, password_strength_message
from security.behavior_analysis import analyze_login
from security.otp import generate_and_send_otp, verify_otp
from security.block_user import block_user
from security.alert import notify_admin
from security.audit_log import log_action
from security.recovery import run_smart_recovery
from security.session_manager import start_session_timer

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        username = request.form.get("username", "").strip()
        department = request.form.get("department", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not (full_name and email and username and password):
            flash("All fields are required.", "danger")
        elif not is_valid_email(email):
            flash("Please enter a valid email address.", "danger")
        elif not is_valid_username(username):
            flash("Username must be 3-30 characters (letters, numbers, . or _).", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif not is_strong_password(password):
            flash(password_strength_message(), "danger")
        elif User.query.filter((User.email == email) | (User.username == username)).first():
            flash("An account with that email or username already exists.", "danger")
        else:
            user = User(
                full_name=full_name, email=email, username=username, department=department,
                password_hash=bcrypt.generate_password_hash(password).decode("utf-8"),
                role="employee",
            )
            db.session.add(user)
            db.session.commit()
            log_action(actor=username, action="REGISTER", target_user_id=user.id)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("employee.dashboard"))

    if request.method == "POST":
        identifier = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter(
            (User.username == identifier) | (User.email == identifier)
        ).first()

        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            if user:
                user.failed_login_count = (user.failed_login_count or 0) + 1
                db.session.commit()
                if user.failed_login_count >= 5 and not user.is_blocked:
                    block_user(user, reason="5+ consecutive failed login attempts", actor="system")
            flash("Invalid username or password.", "danger")
            return render_template("login.html")

        if user.is_blocked:
            flash("This account is blocked. Contact your administrator.", "danger")
            return redirect(url_for("auth.blocked"))

        assessment = analyze_login(user)

        activity = LoginActivity(
            user_id=user.id,
            ip_address=assessment["features"]["ip_address"],
            browser=assessment["features"]["browser"],
            os=assessment["features"]["os"],
            device=assessment["features"]["device"],
            location=assessment["features"]["location"],
            latitude=assessment["features"].get("latitude"),
            longitude=assessment["features"].get("longitude"),
            is_proxy=bool(assessment["features"].get("is_proxy") or assessment["features"].get("is_hosting")),
            login_hour=assessment["features"]["login_hour"],
            day_of_week=assessment["features"]["day_of_week"],
            request_frequency=assessment["features"]["request_frequency"],
            failed_attempts_before=assessment["features"]["failed_attempts_before"],
            risk_score=assessment["risk_score"],
            risk_level=assessment["risk_level"],
            risk_reasons=json.dumps(assessment.get("reasons", [])),
            action_taken=assessment["recommended_action"],
        )
        db.session.add(activity)
        db.session.commit()

        if assessment["recommended_action"] == "block":
            run_smart_recovery(user, assessment, login_activity=activity)
            flash("Suspicious activity detected. This account has been locked and the "
                  "incident has been reported to the administrator.", "danger")
            return redirect(url_for("auth.blocked"))

        if assessment["recommended_action"] == "otp":
            notify_admin(user, assessment)
            generate_and_send_otp(user)
            session["pending_otp_user_id"] = user.id
            flash("Additional verification required. A code has been sent to your email.", "warning")
            return redirect(url_for("auth.otp_verify"))

        user.failed_login_count = 0
        user.last_login_at = datetime.utcnow()
        user.last_login_ip = assessment["features"]["ip_address"]
        db.session.commit()

        login_user(user)
        start_session_timer()
        log_action(actor=user.username, action="LOGIN_SUCCESS", target_user_id=user.id,
                   details=f"risk_score={assessment['risk_score']}")

        return redirect(url_for("admin.dashboard") if user.role == "admin" else url_for("employee.dashboard"))

    return render_template("login.html")


@auth_bp.route("/otp-verify", methods=["GET", "POST"])
def otp_verify():
    user_id = session.get("pending_otp_user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = User.query.get(user_id)

    if request.method == "POST":
        code = request.form.get("otp_code", "").strip()
        if verify_otp(user, code):
            session.pop("pending_otp_user_id", None)
            user.failed_login_count = 0
            user.last_login_at = datetime.utcnow()
            db.session.commit()

            login_user(user)
            start_session_timer()
            log_action(actor=user.username, action="OTP_VERIFIED", target_user_id=user.id)
            flash("Verification successful.", "success")
            return redirect(url_for("admin.dashboard") if user.role == "admin" else url_for("employee.dashboard"))
        else:
            flash("Invalid or expired code. Please try again.", "danger")

    return render_template("otp.html")


@auth_bp.route("/blocked")
def blocked():
    return render_template("blocked.html")


@auth_bp.route("/logout")
@login_required
def logout():
    log_action(actor=current_user.username, action="LOGOUT", target_user_id=current_user.id)
    logout_user()
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
