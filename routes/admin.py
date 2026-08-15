from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import login_required, current_user

from database.models import User, LoginActivity, AuditLog
from security.block_user import block_user, unblock_user
from utils.helpers import format_datetime, risk_level_badge_class, format_reasons

admin_bp = Blueprint("admin", __name__)


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    blocked_users = User.query.filter_by(is_blocked=True).count()
    high_risk_count = LoginActivity.query.filter_by(risk_level="high").count()
    medium_risk_count = LoginActivity.query.filter_by(risk_level="medium").count()
    recent_activity = LoginActivity.query.order_by(LoginActivity.created_at.desc()).limit(15).all()

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        blocked_users=blocked_users,
        high_risk_count=high_risk_count,
        medium_risk_count=medium_risk_count,
        recent_activity=recent_activity,
        format_datetime=format_datetime,
        risk_badge=risk_level_badge_class,
        format_reasons=format_reasons,
    )


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/block", methods=["POST"])
@login_required
@admin_required
def block(user_id):
    user = User.query.get_or_404(user_id)
    reason = request.form.get("reason", "Blocked by administrator")
    block_user(user, reason=reason, actor=current_user.username)
    flash(f"{user.username} has been blocked.", "warning")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/unblock", methods=["POST"])
@login_required
@admin_required
def unblock(user_id):
    user = User.query.get_or_404(user_id)
    note = request.form.get("note", "").strip()
    unblock_user(user, actor=current_user.username, note=note)
    flash(f"{user.username} has been unblocked.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/logs")
@login_required
@admin_required
def logs():
    audit_entries = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(200).all()
    return render_template("logs.html", audit_entries=audit_entries, format_datetime=format_datetime)


@admin_bp.route("/settings")
@login_required
@admin_required
def settings():
    return render_template("settings.html")
