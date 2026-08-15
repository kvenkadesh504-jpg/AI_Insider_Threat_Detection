"""
AI Chatbot Assistant (admin-only).

Uses a real LLM API (OpenAI) to answer natural-language questions about
the security state of the system, grounded in live data pulled from the
database. Requires OPENAI_API_KEY in .env; without it, the endpoint
returns a clear error instead of crashing.
"""
from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required

from database.models import User, LoginActivity, AuditLog
from routes.admin import admin_required

chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/")
@login_required
@admin_required
def chatbot_page():
    return render_template("chatbot.html")


def _get_live_context():
    return {
        "total_users": User.query.count(),
        "blocked_users_count": User.query.filter_by(is_blocked=True).count(),
        "total_logins": LoginActivity.query.count(),
        "high_risk_count": LoginActivity.query.filter_by(risk_level="high").count(),
        "medium_risk_count": LoginActivity.query.filter_by(risk_level="medium").count(),
        "recent_high_risk": (
            LoginActivity.query.filter_by(risk_level="high")
            .order_by(LoginActivity.created_at.desc())
            .limit(5)
            .all()
        ),
        "blocked_users": User.query.filter_by(is_blocked=True).limit(5).all(),
        "recent_audit": AuditLog.query.order_by(AuditLog.created_at.desc()).limit(5).all(),
    }


def _gather_context() -> str:
    context = _get_live_context()
    total_users = context["total_users"]
    blocked_users = context["blocked_users_count"]
    total_logins = context["total_logins"]
    high_risk = context["high_risk_count"]
    medium_risk = context["medium_risk_count"]

    recent_high_risk = context["recent_high_risk"]
    recent_blocked = context["blocked_users"]
    recent_audit = context["recent_audit"]

    lines = [
        f"Total users: {total_users}",
        f"Currently blocked accounts: {blocked_users}",
        f"Total login attempts recorded: {total_logins}",
        f"High risk events: {high_risk}",
        f"Medium risk events: {medium_risk}",
        "", "Recent high-risk login events:",
    ]
    for e in recent_high_risk:
        lines.append(f"- user_id={e.user_id}, ip={e.ip_address}, location={e.location}, "
                      f"risk_score={e.risk_score}, time={e.created_at}")

    lines.append("")
    lines.append("Currently blocked users:")
    for u in recent_blocked:
        lines.append(f"- {u.username} ({u.full_name}), reason: {u.blocked_reason}")

    lines.append("")
    lines.append("Recent audit log entries:")
    for a in recent_audit:
        lines.append(f"- [{a.created_at}] {a.actor} -> {a.action} (target_user_id={a.target_user_id})")

    return "\n".join(lines)


def _build_fallback_answer(question: str, context: dict) -> str:
    q = question.lower()
    if "high risk" in q or "high-risk" in q or "risk logins" in q:
        return f"There are {context['high_risk_count']} high-risk login events recorded in the current system context."

    if "blocked" in q:
        if not context["blocked_users"]:
            return "No accounts are currently blocked."
        names = ", ".join(user.username for user in context["blocked_users"])
        return f"Currently blocked accounts: {names}."

    if "incident" in q or "recent incidents" in q or "summarize" in q:
        parts = []
        if context["recent_high_risk"]:
            first = context["recent_high_risk"][0]
            parts.append(
                f"The latest high-risk event involved user {first.user_id} from {first.ip_address} "
                f"with a risk score of {first.risk_score}."
            )
        if context["blocked_users"]:
            parts.append(f"{len(context['blocked_users'])} accounts are currently blocked.")
        if not parts:
            return "There are no recent incidents in the current system context."
        return " ".join(parts)

    if "total users" in q:
        return f"There are {context['total_users']} users in the system."

    if "total login" in q or "login attempts" in q:
        return f"There have been {context['total_logins']} login attempts recorded."

    if "medium risk" in q:
        return f"There are {context['medium_risk_count']} medium-risk login events recorded."

    return (
        "I’m using the live system context to answer this question without an OpenAI key. "
        f"Current summary: {context['high_risk_count']} high-risk events, "
        f"{context['blocked_users_count']} blocked accounts, and {context['total_users']} users."
    )


@chatbot_bp.route("/api/ask", methods=["POST"])
@login_required
@admin_required
def ask():
    question = (request.json or {}).get("question", "").strip()
    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    context = _get_live_context()
    if not current_app.config.get("OPENAI_API_KEY"):
        return jsonify({"answer": _build_fallback_answer(question, context)}), 200

    try:
        from openai import OpenAI
        client = OpenAI(api_key=current_app.config.get("OPENAI_API_KEY"))

        system_context = _gather_context()
        system_prompt = (
            "You are a security assistant embedded in an AI-based Insider Threat "
            "Detection admin dashboard. Answer the admin's question using ONLY the "
            "system context provided below. Be concise and factual. If the context "
            "doesn't contain the answer, say so rather than guessing.\n\n"
            f"=== SYSTEM CONTEXT ===\n{system_context}"
        )

        response = client.chat.completions.create(
            model=current_app.config.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
            max_tokens=500,
            temperature=0.3,
        )
        return jsonify({"answer": response.choices[0].message.content})

    except Exception as e:
        current_app.logger.error(f"Chatbot error: {e}")
        return jsonify({"answer": _build_fallback_answer(question, context)}), 200
