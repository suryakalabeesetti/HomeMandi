from datetime import datetime
from pydantic import BaseModel


class AdminAuditLogOut(BaseModel):
    id: int
    admin_user_id: int
    admin_name: str | None = None
    action: str
    target_type: str | None
    target_id: int | None
    details: str | None
    created_at: datetime

    class Config:
        from_attributes = True
