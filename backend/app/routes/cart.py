from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import CartValidateRequest, PriceBreakdown
from app.services.pricing import price_cart

router = APIRouter(prefix="/api/cart", tags=["cart"])


@router.post("/validate", response_model=PriceBreakdown)
def validate_cart(payload: CartValidateRequest, db: Session = Depends(get_db)):
    """Recalculates the authoritative price breakdown for a cart. The frontend must never trust its own totals."""
    result = price_cart(db, payload.restaurant_id, payload.items, payload.coupon_code, payload.wants_steel_thali, payload.offer_id)
    return PriceBreakdown(
        subtotal=result["subtotal"],
        discount_amount=result["discount_amount"],
        delivery_fee=result["delivery_fee"],
        thali_deposit_total=result["thali_deposit_total"],
        thali_container_count=result["thali_container_count"],
        thali_deposit_per_container=result["thali_deposit_per_container"],
        total_amount=result["total_amount"],
        coupon_applied=result["coupon_applied"],
        coupon_error=result["coupon_error"],
        offer_applied=result["offer_applied"],
        offer_error=result["offer_error"],
        items=result["items"],
    )
