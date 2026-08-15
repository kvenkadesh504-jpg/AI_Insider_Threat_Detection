from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from sqlalchemy import inspect, text


db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"


def ensure_schema(engine=None):
    """Apply lightweight migrations for existing SQLite databases."""
    engine = engine or db.engine
    if engine is None:
        return

    if str(engine.url).startswith("sqlite"):
        inspector = inspect(engine)
        
        # Migrations for 'users'
        if inspector.has_table("users"):
            existing_columns = {col["name"] for col in inspector.get_columns("users")}
            for column_name, column_type in [
                ("unblocked_by", "TEXT"),
                ("unblocked_at", "DATETIME"),
                ("unblock_note", "TEXT"),
            ]:
                if column_name not in existing_columns:
                    with engine.begin() as conn:
                        conn.execute(text(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"))

        # Migrations for 'login_activity'
        if inspector.has_table("login_activity"):
            existing_columns = {col["name"] for col in inspector.get_columns("login_activity")}
            for column_name, column_type in [
                ("latitude", "REAL"),
                ("longitude", "REAL"),
                ("is_proxy", "BOOLEAN DEFAULT 0"),
                ("risk_reasons", "TEXT"),
            ]:
                if column_name not in existing_columns:
                    with engine.begin() as conn:
                        conn.execute(text(f"ALTER TABLE login_activity ADD COLUMN {column_name} {column_type}"))

        # Migrations for 'attack_evidence'
        if inspector.has_table("attack_evidence"):
            existing_columns = {col["name"] for col in inspector.get_columns("attack_evidence")}
            for column_name, column_type in [
                ("risk_reasons", "TEXT"),
            ]:
                if column_name not in existing_columns:
                    with engine.begin() as conn:
                        conn.execute(text(f"ALTER TABLE attack_evidence ADD COLUMN {column_name} {column_type}"))

    return engine

