from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog

def log_action(db: Session, user_id: int, action: str, resource: str = None, resource_id: int = None):
    """
    Записывает действие пользователя в таблицу аудита.
    """
    log_entry = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        resource_id=resource_id
    )
    db.add(log_entry)
    db.commit()