import os
import pickle
import pandas as pd

from ai.feature_engineering import build_feature_pipeline

_model = None
_scaler = None
_encoders = None


def _lazy_load(model_path, scaler_path, encoders_path):
    global _model, _scaler, _encoders

    if _model is None:
        if os.path.exists(model_path):
            import tensorflow as tf
            _model = tf.keras.models.load_model(model_path)
        elif os.path.exists("ai/model.pkl"):
            with open("ai/model.pkl", "rb") as f:
                _model = pickle.load(f)
        else:
            raise FileNotFoundError(
                f"No trained model found at {model_path} or ai/model.pkl."
            )

    if _scaler is None:
        with open(scaler_path, "rb") as f:
            _scaler = pickle.load(f)

    if _encoders is None:
        with open(encoders_path, "rb") as f:
            _encoders = pickle.load(f)

    return _model, _scaler, _encoders


def predict_threat_probability(feature_dict: dict, model_path: str, scaler_path: str, encoders_path: str) -> float:
    model, scaler, encoders = _lazy_load(model_path, scaler_path, encoders_path)
    df = pd.DataFrame([feature_dict])
    X, _, _, _ = build_feature_pipeline(df, encoders=encoders, scaler=scaler, fit=False)

    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X)
        return float(probs[0][1])

    return float(model.predict(X, verbose=0).ravel()[0])
