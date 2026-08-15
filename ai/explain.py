"""
Explainable AI (XAI) layer for the risk engine.

The TensorFlow model (or its heuristic fallback) outputs a single
probability — a black box from the evaluator's point of view. This
module re-examines the same raw signals that fed the model and
produces a ranked, human-readable list of *reasons* behind a risk
score, e.g. "Login at 2 AM (off-hours)" or "Known VPN/proxy IP".

This is a transparent, rule-based surrogate explanation rather than a
gradient/SHAP-based one: it doesn't need access to model internals,
works identically whether the TensorFlow model or the heuristic
fallback produced the score, and is cheap enough to compute on every
login. Each reason carries a severity tag so the UI can color-code it.
"""

FAMILIAR_LOCATIONS = ("Chennai", "Bangalore", "Mumbai", "Delhi")


def explain_risk(features: dict, risk_score: float) -> list:
    """Returns a list of {"reason": str, "severity": "low"|"medium"|"high"}
    dicts, ordered by severity (high first), describing which signals
    pushed this login's risk score up or reassured it downward."""

    reasons = []

    failed = features.get("failed_attempts_before", 0)
    if failed >= 5:
        reasons.append({"reason": f"{failed} prior failed login attempts", "severity": "high"})
    elif failed >= 2:
        reasons.append({"reason": f"{failed} prior failed login attempts", "severity": "medium"})

    hour = features.get("login_hour", 12)
    if hour >= 21 or hour < 6:
        reasons.append({"reason": f"Login at {hour:02d}:00 — outside normal working hours", "severity": "medium"})

    freq = features.get("request_frequency", 0)
    if freq > 80:
        reasons.append({"reason": f"Unusually high request rate ({freq}/min)", "severity": "high"})
    elif freq > 50:
        reasons.append({"reason": f"Elevated request rate ({freq}/min)", "severity": "medium"})

    location = features.get("location", "")
    if location in ("Unknown", "Local/Unknown", ""):
        reasons.append({"reason": "Location could not be determined", "severity": "medium"})
    else:
        reasons.append({"reason": f"Login detected from {location}", "severity": "low"})

    if features.get("is_geo_mismatch"):
        dist = features.get("geo_distance_km", 0)
        reasons.append({"reason": f"GPS vs IP Location Mismatch detected ({dist:.0f} km difference — Possible Location Spoofing / VPN)", "severity": "high"})

    if features.get("is_proxy"):
        reasons.append({"reason": "IP address is a known VPN/proxy/Tor exit node", "severity": "high"})
    if features.get("is_hosting"):
        reasons.append({"reason": "IP address belongs to a datacenter/hosting provider, not an ISP", "severity": "high"})

    if not reasons:
        reasons.append({"reason": "No anomalous signals detected", "severity": "low"})

    order = {"high": 0, "medium": 1, "low": 2}
    reasons.sort(key=lambda r: order.get(r["severity"], 3))
    return reasons
