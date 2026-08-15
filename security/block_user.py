from datetime import datetime
from database.db import db
from database.models import User
from security.audit_log import log_action


def block_user(user: User, reason: str, actor: str = "system") -> None:
    user.is_blocked = True
    user.blocked_reason = reason
    user.blocked_at = datetime.utcnow()
    db.session.commit()
    log_action(actor=actor, action="BLOCK_USER", target_user_id=user.id, details=reason)


def unblock_user(user: User, actor: str, note: str = "") -> None:
    user.is_blocked = False
    user.blocked_reason = None
    user.blocked_at = None
    user.failed_login_count = 0
    user.unblocked_by = actor
    user.unblocked_at = datetime.utcnow()
    user.unblock_note = note or "Manually unblocked by admin"
    db.session.commit()
    log_action(actor=actor, action="UNBLOCK_USER", target_user_id=user.id,
               details=user.unblock_note)
