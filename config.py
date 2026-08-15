import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration loaded from environment variables (.env)."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    # ---- Database ----
    # DB_ENGINE=sqlite (default, zero-config) or mysql
    DB_ENGINE = os.getenv("DB_ENGINE", "sqlite")

    if DB_ENGINE == "mysql":
        DB_HOST = os.getenv("DB_HOST", "localhost")
        DB_PORT = os.getenv("DB_PORT", "3306")
        DB_USER = os.getenv("DB_USER", "root")
        DB_PASSWORD = os.getenv("DB_PASSWORD", "")
        DB_NAME = os.getenv("DB_NAME", "insider_threat_db")
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'insider_threat.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---- Mail ----
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "True") == "True"
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    ADMIN_ALERT_EMAIL = os.getenv("ADMIN_ALERT_EMAIL", "")

    # ---- Risk Engine Thresholds ----
    RISK_LOW_THRESHOLD = int(os.getenv("RISK_LOW_THRESHOLD", 40))
    RISK_HIGH_THRESHOLD = int(os.getenv("RISK_HIGH_THRESHOLD", 75))

    # ---- OTP ----
    OTP_VALID_SECONDS = int(os.getenv("OTP_VALID_SECONDS", 300))

    # ---- AI Chatbot ----
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # ---- Paths ----
    AI_MODEL_PATH = os.path.join(BASE_DIR, "ai", "model.keras")
    AI_SCALER_PATH = os.path.join(BASE_DIR, "ai", "scaler.pkl")
    AI_ENCODERS_PATH = os.path.join(BASE_DIR, "ai", "encoders.pkl")
    DATASET_PATH = os.path.join(BASE_DIR, "ai", "dataset.csv")
    REPORTS_DIR = os.path.join(BASE_DIR, "reports", "generated_reports")
    LOG_DIR = os.path.join(BASE_DIR, "logs")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
