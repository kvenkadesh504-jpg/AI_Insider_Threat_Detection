"""
Feature Engineering module. Converts raw UBA fields into model-ready
numeric features: encodes categoricals, cyclical-encodes login hour,
scales numeric fields, and adds derived flags.
"""
import numpy as np
import pandas as pd

CATEGORICAL_COLS = ["browser", "os", "device", "location"]
NUMERIC_COLS = [
    "session_duration",
    "request_frequency",
    "failed_attempts_before",
    "day_of_week",
]


def add_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["hour_sin"] = np.sin(2 * np.pi * df["login_hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["login_hour"] / 24)
    df["off_hours_flag"] = df["login_hour"].apply(lambda h: 1 if (h >= 21 or h < 6) else 0)
    df["high_failure_flag"] = df["failed_attempts_before"].apply(lambda x: 1 if x >= 2 else 0)
    return df


def build_feature_pipeline(df: pd.DataFrame, encoders=None, scaler=None, fit=False):
    from sklearn.preprocessing import LabelEncoder, StandardScaler

    df = add_derived_features(df)

    if fit or encoders is None:
        encoders = {}
        for col in CATEGORICAL_COLS:
            le = LabelEncoder()
            df[col + "_enc"] = le.fit_transform(df[col].astype(str))
            encoders[col] = le
    else:
        for col in CATEGORICAL_COLS:
            le = encoders[col]
            df[col + "_enc"] = df[col].astype(str).apply(
                lambda v: le.transform([v])[0] if v in le.classes_ else -1
            )

    engineered_numeric = NUMERIC_COLS + ["hour_sin", "hour_cos", "off_hours_flag", "high_failure_flag"]
    encoded_categorical = [c + "_enc" for c in CATEGORICAL_COLS]
    feature_cols = engineered_numeric + encoded_categorical

    if fit or scaler is None:
        scaler = StandardScaler()
        X = scaler.fit_transform(df[feature_cols])
    else:
        X = scaler.transform(df[feature_cols])

    return X, encoders, scaler, feature_cols
