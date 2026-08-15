from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from sqlalchemy import func

from database.db import db
from database.models import LoginActivity
from routes.admin import admin_required

ai_bp = Blueprint("ai", __name__)


@ai_bp.route("/analytics")
@login_required
@admin_required
def analytics():
    return render_template("reports.html")


@ai_bp.route("/api/risk-distribution")
@login_required
@admin_required
def risk_distribution():
    rows = (
        db.session.query(LoginActivity.risk_level, func.count(LoginActivity.id))
        .group_by(LoginActivity.risk_level)
        .all()
    )
    data = {level: count for level, count in rows}
    return jsonify({
        "low": data.get("low", 0),
        "medium": data.get("medium", 0),
        "high": data.get("high", 0),
    })


@ai_bp.route("/api/risk-trend")
@login_required
@admin_required
def risk_trend():
    rows = (
        db.session.query(
            func.date(LoginActivity.created_at).label("day"),
            func.avg(LoginActivity.risk_score).label("avg_score"),
        )
        .group_by("day")
        .order_by("day")
        .limit(30)
        .all()
    )
    return jsonify([{"date": str(r.day), "avg_risk_score": round(r.avg_score or 0, 2)} for r in rows])


@ai_bp.route("/threat-map")
@login_required
@admin_required
def threat_map():
    return render_template("threat_map.html")


@ai_bp.route("/api/threat-locations")
@login_required
@admin_required
def threat_locations():
    """Recent login events with resolved coordinates, for the live Leaflet map."""
    rows = (
        LoginActivity.query
        .filter(
            LoginActivity.latitude.isnot(None),
            LoginActivity.longitude.isnot(None),
            LoginActivity.latitude != 0.0,
            LoginActivity.longitude != 0.0
        )
        .order_by(LoginActivity.created_at.desc())
        .limit(100)
        .all()
    )
    return jsonify([{
        "id": r.id,
        "user_id": r.user_id,
        "ip_address": r.ip_address,
        "location": r.location,
        "lat": r.latitude,
        "lon": r.longitude,
        "risk_score": r.risk_score,
        "risk_level": r.risk_level,
        "action_taken": r.action_taken,
        "created_at": r.created_at.isoformat(),
    } for r in rows])
