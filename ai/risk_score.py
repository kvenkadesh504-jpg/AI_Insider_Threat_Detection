from ai.predict import predict_threat_probability
from ai.explain import explain_risk


def get_risk_score(feature_dict: dict, config) -> dict:
    """`config` may be attribute-style (Config class) or dict-like (Flask current_app.config)."""
    def cfg(key):
        try:
            return config[key]
        except (TypeError, KeyError):
            return getattr(config, key)

    try:
        probability = predict_threat_probability(
            feature_dict,
            model_path=cfg("AI_MODEL_PATH"),
            scaler_path=cfg("AI_SCALER_PATH"),
            encoders_path=cfg("AI_ENCODERS_PATH"),
        )
    except FileNotFoundError:
        probability = _heuristic_probability(feature_dict)

    # VPN/proxy/hosting is a strong masking signal that the trained
    # model's feature vector doesn't include (adding it would require
    # retraining + re-scaling). Apply it as a post-model risk boost
    # instead, so it works identically for the TF model and the
    # heuristic fallback.
    if feature_dict.get("is_proxy") or feature_dict.get("is_hosting"):
        probability = min(probability + 0.25, 0.99)
    if feature_dict.get("is_geo_mismatch"):
        probability = min(probability + 0.35, 0.99)

    risk_score = round(probability * 100, 2)
    low_threshold = cfg("RISK_LOW_THRESHOLD")
    high_threshold = cfg("RISK_HIGH_THRESHOLD")

    if risk_score < low_threshold:
        risk_level, action = "low", "allow"
    elif risk_score < high_threshold:
        risk_level, action = "medium", "otp"
    else:
        risk_level, action = "high", "block"

    return {
        "probability": probability,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "recommended_action": action,
        "reasons": explain_risk(feature_dict, risk_score),
    }


def _heuristic_probability(f: dict) -> float:
    score = 0.0
    if f.get("failed_attempts_before", 0) >= 2:
        score += 0.35
    hour = f.get("login_hour", 12)
    if hour >= 21 or hour < 6:
        score += 0.25
    if f.get("request_frequency", 0) > 50:
        score += 0.2
    if f.get("location", "").lower() in ("unknown", "local/unknown") or not f.get("location"):
        score += 0.15
    if f.get("is_proxy") or f.get("is_hosting"):
        score += 0.25
    return min(score, 0.95)
