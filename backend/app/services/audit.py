from sqlalchemy.orm import Session

from app.models.audit import AdminAuditLog


def log_action(db: Session, admin_user_id: int, action: str, target_type: str | None = None, target_id: int | None = None, details: str | None = None) -> None:
    db.add(AdminAuditLog(admin_user_id=admin_user_id, action=action, target_type=target_type, target_id=target_id, details=details))
    db.commit()
