from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.coupon import Coupon
from app.schemas.misc import CouponOut

router = APIRouter(prefix="/api/coupons", tags=["coupons"])


@router.get("/active", response_model=list[CouponOut])
def active_coupons(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    coupons = db.query(Coupon).filter(Coupon.is_active == True).all()  # noqa: E712
    return [c for c in coupons if not c.expiry_date or c.expiry_date.replace(tzinfo=timezone.utc) >= now]
