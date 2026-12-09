from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.order import Order
from app.models.payment import Payment, Refund
from app.models.container import ReturnRequest
from app.dependencies.auth import get_current_user
from app.schemas.payment import PaymentOut, RefundOut
from app.constants import Role

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("/order/{order_id}", response_model=PaymentOut)
def get_payment_for_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if user.role == Role.CUSTOMER and order.customer_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    if user.role == Role.RESTAURANT_OWNER and order.restaurant.owner_user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    payment = db.query(Payment).filter(Payment.order_id == order_id).first()
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return payment


@router.get("/refunds/mine", response_model=list[RefundOut])
def my_refunds(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != Role.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    from_payments = (
        db.query(Refund)
        .join(Payment, Refund.payment_id == Payment.id)
        .join(Order, Payment.order_id == Order.id)
        .filter(Order.customer_id == user.id)
        .all()
    )
    from_returns = (
        db.query(Refund)
        .join(ReturnRequest, Refund.return_request_id == ReturnRequest.id)
        .filter(ReturnRequest.customer_id == user.id)
        .all()
    )
    merged = {r.id: r for r in [*from_payments, *from_returns]}
    return sorted(merged.values(), key=lambda r: r.id, reverse=True)
