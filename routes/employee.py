from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user

from database.db import db, bcrypt
from database.models import LoginActivity
from utils.validators import is_strong_password, password_strength_message
from utils.helpers import format_datetime, risk_level_badge_class, format_reasons

employee_bp = Blueprint("employee", __name__)


@employee_bp.route("/dashboard")
@login_required
def dashboard():
    recent_logins = (
        LoginActivity.query
        .filter_by(user_id=current_user.id)
        .order_by(LoginActivity.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template(
        "employee_dashboard.html",
        recent_logins=recent_logins,
        format_datetime=format_datetime,
        risk_badge=risk_level_badge_class,
        format_reasons=format_reasons,
    )


@employee_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")

        if not bcrypt.check_password_hash(current_user.password_hash, current_password):
            flash("Current password is incorrect.", "danger")
        elif new_password and not is_strong_password(new_password):
            flash(password_strength_message(), "danger")
        else:
            current_user.full_name = request.form.get("full_name", current_user.full_name)
            current_user.department = request.form.get("department", current_user.department)
            if new_password:
                current_user.password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
            db.session.commit()
            flash("Profile updated successfully.", "success")
        return redirect(url_for("employee.profile"))

    return render_template("profile.html")
