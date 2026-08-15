from datetime import datetime
import json


def format_datetime(dt: datetime, fmt: str = "%d %b %Y, %I:%M %p") -> str:
    if not dt:
        return "-"
    return dt.strftime(fmt)


def risk_level_badge_class(risk_level: str) -> str:
    return {
        "low": "bg-success",
        "medium": "bg-warning text-dark",
        "high": "bg-danger",
    }.get(risk_level, "bg-secondary")


def format_reasons(risk_reasons_json) -> str:
    """Turns the JSON list produced by ai/explain.py into a single
    newline-joined string suitable for a title="" tooltip."""
    if not risk_reasons_json:
        return "No explanation available."
    try:
        reasons = json.loads(risk_reasons_json)
        return "\n".join(f"- {r['reason']}" for r in reasons)
    except (ValueError, TypeError, KeyError):
        return "No explanation available."
