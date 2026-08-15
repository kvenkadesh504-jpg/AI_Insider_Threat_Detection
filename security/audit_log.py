from database.db import db
from database.models import AuditLog


def log_action(actor: str, action: str, target_user_id: int = None, details: str = "") -> None:
    entry = AuditLog(actor=actor, action=action, target_user_id=target_user_id, details=details)
    db.session.add(entry)
    db.session.commit()
