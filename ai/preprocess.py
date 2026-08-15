import pandas as pd

REQUIRED_COLS = [
    "browser", "os", "device", "location", "login_hour", "day_of_week",
    "session_duration", "request_frequency", "failed_attempts_before",
]


def load_dataset(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    return clean_dataset(df)


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=REQUIRED_COLS, how="any").copy()
    df["login_hour"] = df["login_hour"].clip(0, 23)
    df["day_of_week"] = df["day_of_week"].clip(0, 6)
    df["session_duration"] = df["session_duration"].clip(lower=0)
    df["request_frequency"] = df["request_frequency"].clip(lower=0)
    df["failed_attempts_before"] = df["failed_attempts_before"].clip(lower=0)
    for col in ["browser", "os", "device", "location"]:
        df[col] = df[col].fillna("Unknown").astype(str)
    return df.reset_index(drop=True)
