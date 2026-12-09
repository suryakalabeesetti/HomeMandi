from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.container import IssuedContainer, ReturnRequest, ContainerType
from app.models.payment import Refund
from app.dependencies.auth import require_customer, require_restaurant_owner, get_current_user
from app.schemas.container import IssuedContainerOut, ReturnRequestCreate, ReturnRequestOut, ReturnVerifyRequest
from app.services.pricing import money
from app.services.payment_provider import refund as provider_refund
from app.services.notifications import notify
from app.constants import ContainerStatus, Role

router = APIRouter(prefix="/api/containers", tags=["containers"])


def _container_out(c: IssuedContainer) -> IssuedContainerOut:
    out = IssuedContainerOut.model_validate(c)
    out.restaurant_name = c.order.restaurant.name if c.order and c.order.restaurant else None
    return out


@router.get("/mine", response_model=list[IssuedContainerOut])
def my_containers(db: Session = Depends(get_db), user: User = Depends(require_customer)):
    containers = (
        db.query(IssuedContainer)
        .options(joinedload(IssuedContainer.order))
        .filter(IssuedContainer.customer_id == user.id)
        .order_by(IssuedContainer.id.desc())
        .all()
    )
    return [_container_out(c) for c in containers]


@router.post("/returns", response_model=ReturnRequestOut)
def request_return(payload: ReturnRequestCreate, db: Session = Depends(get_db), user: User = Depends(require_customer)):
    container = db.query(IssuedContainer).filter(IssuedContainer.id == payload.issued_container_id, IssuedContainer.customer_id == user.id).first()
    if not container:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Container record not found")
    if container.status != ContainerStatus.ISSUED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A return has already been requested for this container")
    if payload.quantity < 1 or payload.quantity > container.quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid return quantity")

    return_request = ReturnRequest(
        issued_container_id=container.id,
        order_id=container.order_id,
        customer_id=user.id,
        restaurant_id=container.restaurant_id,
        status=ContainerStatus.RETURN_REQUESTED,
        requested_qty=payload.quantity,
    )
    container.status = ContainerStatus.RETURN_REQUESTED
    db.add(return_request)
    db.commit()
    db.refresh(return_request)

    restaurant = db.query(Restaurant).filter(Restaurant.id == container.restaurant_id).first()
    if restaurant:
        notify(db, restaurant.owner_user_id, "Thali return requested", f"A customer requested a return of {payload.quantity} thali(s).", "return")
    return return_request


@router.get("/returns/mine", response_model=list[ReturnRequestOut])
def my_returns(db: Session = Depends(get_db), user: User = Depends(require_customer)):
    return db.query(ReturnRequest).filter(ReturnRequest.customer_id == user.id).order_by(ReturnRequest.id.desc()).all()


@router.get("/returns/restaurant", response_model=list[ReturnRequestOut])
def restaurant_returns(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = db.query(Restaurant).filter(Restaurant.owner_user_id == user.id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant profile not found")
    return db.query(ReturnRequest).filter(ReturnRequest.restaurant_id == restaurant.id).order_by(ReturnRequest.id.desc()).all()


@router.get("/returns/all", response_model=list[ReturnRequestOut])
def all_returns(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != Role.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    return db.query(ReturnRequest).order_by(ReturnRequest.id.desc()).all()


def _authorize_return_management(db: Session, return_request: ReturnRequest, user: User) -> None:
    if user.role == Role.ADMIN:
        return
    if user.role == Role.RESTAURANT_OWNER:
        restaurant = db.query(Restaurant).filter(Restaurant.id == return_request.restaurant_id).first()
        if restaurant and restaurant.owner_user_id == user.id:
            return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to manage this return")


@router.post("/returns/{return_id}/schedule", response_model=ReturnRequestOut)
def schedule_pickup(return_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rr = db.query(ReturnRequest).filter(ReturnRequest.id == return_id).first()
    if not rr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")
    _authorize_return_management(db, rr, user)
    if rr.status != ContainerStatus.RETURN_REQUESTED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Return is not in a requested state")
    rr.status = ContainerStatus.PICKUP_SCHEDULED
    db.commit()
    db.refresh(rr)
    return rr


@router.post("/returns/{return_id}/collect", response_model=ReturnRequestOut)
def collect_return(return_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rr = db.query(ReturnRequest).filter(ReturnRequest.id == return_id).first()
    if not rr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")
    _authorize_return_management(db, rr, user)
    if rr.status not in (ContainerStatus.RETURN_REQUESTED, ContainerStatus.PICKUP_SCHEDULED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Return cannot be collected from its current state")
    rr.status = ContainerStatus.COLLECTED
    rr.collected_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(rr)
    return rr


@router.post("/returns/{return_id}/verify", response_model=ReturnRequestOut)
def verify_return(return_id: int, payload: ReturnVerifyRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rr = db.query(ReturnRequest).filter(ReturnRequest.id == return_id).first()
    if not rr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")
    _authorize_return_management(db, rr, user)
    if rr.status != ContainerStatus.COLLECTED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Containers must be collected before verification")

    total_qty = payload.verified_qty + payload.damaged_qty + payload.missing_qty
    if total_qty != rr.requested_qty:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verified + damaged + missing must equal the requested quantity")

    container = db.query(IssuedContainer).filter(IssuedContainer.id == rr.issued_container_id).first()
    deposit_per_unit = container.deposit_amount / container.quantity if container.quantity else Decimal("0")

    rr.verified_qty = payload.verified_qty
    rr.damaged_qty = payload.damaged_qty
    rr.missing_qty = payload.missing_qty
    rr.notes = payload.notes
    rr.refund_amount = money(deposit_per_unit * payload.verified_qty)
    rr.status = ContainerStatus.VERIFIED
    rr.verified_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(rr)
    notify(db, rr.customer_id, "Thali return verified", f"Your return was verified - Rs. {rr.refund_amount} is eligible for refund.", "return")
    return rr


@router.post("/returns/{return_id}/approve-refund", response_model=ReturnRequestOut)
def approve_refund(return_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rr = db.query(ReturnRequest).filter(ReturnRequest.id == return_id).first()
    if not rr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")
    _authorize_return_management(db, rr, user)
    if rr.status != ContainerStatus.VERIFIED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Return must be verified before refund approval")
    if rr.refund_amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nothing eligible to refund for this return")

    result = provider_refund(rr.refund_amount)
    db.add(Refund(return_request_id=rr.id, amount=rr.refund_amount, reason=f"Steel thali deposit refund for return #{rr.id}", transaction_id=result["transaction_id"]))

    rr.status = ContainerStatus.REFUNDED
    rr.refunded_at = datetime.now(timezone.utc)

    container = db.query(IssuedContainer).filter(IssuedContainer.id == rr.issued_container_id).first()
    if container:
        container.status = ContainerStatus.REFUNDED if rr.missing_qty == 0 and rr.damaged_qty == 0 else ContainerStatus.MISSING if rr.missing_qty else ContainerStatus.DAMAGED

    db.commit()
    db.refresh(rr)
    notify(db, rr.customer_id, "Refund processed", f"Rs. {rr.refund_amount} has been refunded for your returned thali(s).", "refund")

    return rr
