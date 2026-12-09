from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.support import SupportRequest
from app.dependencies.auth import get_current_user, get_current_user_optional
from app.schemas.misc import SupportRequestCreate, SupportRequestOut
from app.constants import Role

router = APIRouter(prefix="/api/support", tags=["support"])


@router.post("", response_model=SupportRequestOut)
def create_support_request(payload: SupportRequestCreate, db: Session = Depends(get_db), user: User | None = Depends(get_current_user_optional)):
    restaurant_id = None
    if user and user.role == Role.RESTAURANT_OWNER:
        restaurant = db.query(Restaurant).filter(Restaurant.owner_user_id == user.id).first()
        restaurant_id = restaurant.id if restaurant else None
    request = SupportRequest(**payload.model_dump(), user_id=user.id if user else None, restaurant_id=restaurant_id)
    db.add(request)
    db.commit()
    db.refresh(request)
    return request


@router.get("/mine", response_model=list[SupportRequestOut])
def my_support_requests(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(SupportRequest).filter(SupportRequest.user_id == user.id).order_by(SupportRequest.id.desc()).all()
