from sqlalchemy.orm import Session

from app.models.notification import Notification


def notify(db: Session, user_id: int, title: str, message: str, type_: str = "order") -> None:
    db.add(Notification(user_id=user_id, title=title, message=message, type=type_))
    db.commit()
