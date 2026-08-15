from flask import Blueprint, jsonify
from flask_login import login_required

from database.models import LoginActivity, User
from routes.admin import admin_required

api_bp = Blueprint("api", __name__)


@api_bp.route("/live-activity")
@login_required
@admin_required
def live_activity():
    rows = LoginActivity.query.order_by(LoginActivity.created_at.desc()).limit(20).all()
    return jsonify([{
        "id": r.id,
        "user_id": r.user_id,
        "ip_address": r.ip_address,
        "location": r.location,
        "risk_score": r.risk_score,
        "risk_level": r.risk_level,
        "action_taken": r.action_taken,
        "risk_reasons": r.risk_reasons,
        "created_at": r.created_at.isoformat(),
    } for r in rows])


@api_bp.route("/stats/summary")
@login_required
@admin_required
def stats_summary():
    return jsonify({
        "total_users": User.query.count(),
        "blocked_users": User.query.filter_by(is_blocked=True).count(),
        "total_logins": LoginActivity.query.count(),
        "high_risk_events": LoginActivity.query.filter_by(risk_level="high").count(),
    })
