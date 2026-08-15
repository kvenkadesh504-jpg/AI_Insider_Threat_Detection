from flask import current_app

from security.activity_tracker import capture_uba_signals
from ai.risk_score import get_risk_score


def analyze_login(user) -> dict:
    features = capture_uba_signals(user)
    assessment = get_risk_score(features, current_app.config)
    assessment["features"] = features
    return assessment
