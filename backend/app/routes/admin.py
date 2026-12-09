from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.order import Order
from app.models.payment import Payment, Refund
from app.models.container import IssuedContainer, ReturnRequest
from app.models.coupon import Coupon
from app.models.support import SupportRequest
from app.models.audit import AdminAuditLog
from app.auth import hash_password
from app.dependencies.auth import require_admin
from app.schemas.restaurant import RestaurantOut, RestaurantOwnerOut
from app.schemas.order import OrderOut
from app.schemas.payment import PaymentOut, RefundOut
from app.schemas.container import ReturnRequestOut
from app.schemas.misc import (
    CouponCreate,
    CouponUpdate,
    CouponOut,
    PlatformSettingOut,
    PlatformSettingUpdate,
    SupportRequestOut,
    SupportRespondRequest,
    AnnouncementCreate,
)
from app.schemas.admin import RestaurantOwnerRegister, AdminRestaurantUpdate, RestaurantDecisionRequest, CustomerOut
from app.schemas.audit import AdminAuditLogOut
from app.services.settings_service import DEFAULTS, get_setting, set_setting, ensure_defaults
from app.services.notifications import notify
from app.services.audit import log_action
from app.constants import Role, RestaurantStatus, OrderStatus, SupportStatus

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ---------- Platform overview ----------

@router.get("/overview")
def overview(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    total_customers = db.query(User).filter(User.role == Role.CUSTOMER).count()
    total_restaurants = db.query(Restaurant).count()
    active_restaurants = db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.APPROVED, Restaurant.is_active == True).count()  # noqa: E712
    pending_approvals = db.query(Restaurant).filter(Restaurant.status == RestaurantStatus.PENDING).count()

    orders = db.query(Order).all()
    completed = [o for o in orders if o.status == OrderStatus.DELIVERED]
    gross_order_value = sum((o.subtotal for o in completed), Decimal("0"))
    platform_commission = sum((o.commission_amount for o in completed), Decimal("0"))

    pending_refunds = db.query(ReturnRequest).filter(ReturnRequest.status == "verified").count()
    outstanding_thalis = db.query(IssuedContainer).filter(IssuedContainer.status == "issued").count()

    return {
        "total_customers": total_customers,
        "total_restaurants": total_restaurants,
        "active_restaurants": active_restaurants,
        "pending_restaurant_approvals": pending_approvals,
        "total_orders": len(orders),
        "completed_orders": len(completed),
        "gross_order_value": gross_order_value,
        "platform_commission": platform_commission,
        "pending_refunds": pending_refunds,
        "outstanding_steel_thalis": outstanding_thalis,
    }


# ---------- Restaurant management ----------

@router.get("/restaurants", response_model=list[RestaurantOwnerOut])
def list_restaurants(status_filter: str | None = None, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    query = db.query(Restaurant)
    if status_filter:
        query = query.filter(Restaurant.status == status_filter)
    return query.order_by(Restaurant.id.desc()).all()


@router.get("/restaurants/{restaurant_id}", response_model=RestaurantOwnerOut)
def get_restaurant_detail(restaurant_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    return restaurant


@router.post("/restaurants", response_model=RestaurantOut)
def register_restaurant(payload: RestaurantOwnerRegister, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if db.query(User).filter(User.email == payload.owner_email.lower()).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner email already registered")

    owner = User(
        full_name=payload.owner_full_name,
        email=payload.owner_email.lower(),
        phone=payload.owner_phone,
        password_hash=hash_password(payload.owner_password),
        role=Role.RESTAURANT_OWNER,
    )
    db.add(owner)
    db.flush()

    slug_base = payload.name.lower().replace(" ", "-")
    slug = slug_base
    i = 1
    while db.query(Restaurant).filter(Restaurant.slug == slug).first():
        i += 1
        slug = f"{slug_base}-{i}"

    restaurant = Restaurant(
        owner_user_id=owner.id,
        name=payload.name,
        slug=slug,
        description=payload.description,
        cuisine=payload.cuisine,
        cover_image=payload.cover_image,
        address=payload.address,
        city=payload.city,
        postal_code=payload.postal_code,
        min_order_amount=payload.min_order_amount,
        status=RestaurantStatus.PENDING,
    )
    db.add(restaurant)
    db.commit()
    db.refresh(restaurant)
    log_action(db, admin.id, "register_restaurant", "restaurant", restaurant.id, f"Created restaurant '{restaurant.name}' directly")
    return restaurant


@router.post("/restaurants/{restaurant_id}/approve", response_model=RestaurantOwnerOut)
def approve_restaurant(restaurant_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    restaurant.status = RestaurantStatus.APPROVED
    restaurant.rejection_reason = None
    db.commit()
    db.refresh(restaurant)
    log_action(db, admin.id, "approve_restaurant", "restaurant", restaurant.id, f"Approved '{restaurant.name}'")
    notify(db, restaurant.owner_user_id, "Restaurant approved", f"{restaurant.name} has been approved and is now live on Home Mandi.", "system")
    return restaurant


@router.post("/restaurants/{restaurant_id}/reject", response_model=RestaurantOwnerOut)
def reject_restaurant(restaurant_id: int, payload: RestaurantDecisionRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    restaurant.status = RestaurantStatus.REJECTED
    restaurant.rejection_reason = payload.reason or "Application did not meet onboarding requirements"
    db.commit()
    db.refresh(restaurant)
    log_action(db, admin.id, "reject_restaurant", "restaurant", restaurant.id, restaurant.rejection_reason)
    notify(db, restaurant.owner_user_id, "Application rejected", f"Your application for {restaurant.name} was rejected: {restaurant.rejection_reason}", "system")
    return restaurant


@router.post("/restaurants/{restaurant_id}/request-info", response_model=RestaurantOwnerOut)
def request_more_info(restaurant_id: int, payload: RestaurantDecisionRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    restaurant.status = RestaurantStatus.NEEDS_INFO
    restaurant.rejection_reason = payload.reason or "Additional information required"
    db.commit()
    db.refresh(restaurant)
    log_action(db, admin.id, "request_info_restaurant", "restaurant", restaurant.id, restaurant.rejection_reason)
    notify(db, restaurant.owner_user_id, "More information needed", f"Please update your application for {restaurant.name}: {restaurant.rejection_reason}", "system")
    return restaurant


@router.post("/restaurants/{restaurant_id}/suspend", response_model=RestaurantOwnerOut)
def suspend_restaurant(restaurant_id: int, payload: RestaurantDecisionRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    restaurant.is_active = False
    db.commit()
    db.refresh(restaurant)
    log_action(db, admin.id, "suspend_restaurant", "restaurant", restaurant.id, payload.reason or "Suspended by admin")
    notify(db, restaurant.owner_user_id, "Restaurant suspended", f"{restaurant.name} has been suspended: {payload.reason or 'contact support for details'}.", "system")
    return restaurant


@router.post("/restaurants/{restaurant_id}/reactivate", response_model=RestaurantOwnerOut)
def reactivate_restaurant(restaurant_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    restaurant.is_active = True
    db.commit()
    db.refresh(restaurant)
    log_action(db, admin.id, "reactivate_restaurant", "restaurant", restaurant.id, "Reactivated by admin")
    notify(db, restaurant.owner_user_id, "Restaurant reactivated", f"{restaurant.name} has been reactivated and can accept orders again.", "system")
    return restaurant


@router.put("/restaurants/{restaurant_id}", response_model=RestaurantOwnerOut)
def update_restaurant(restaurant_id: int, payload: AdminRestaurantUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(restaurant, key, value)
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.get("/restaurants/{restaurant_id}/performance")
def restaurant_performance(restaurant_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    orders = db.query(Order).filter(Order.restaurant_id == restaurant_id).all()
    completed = [o for o in orders if o.status == OrderStatus.DELIVERED]
    return {
        "total_orders": len(orders),
        "completed_orders": len(completed),
        "gross_order_value": sum((o.subtotal for o in completed), Decimal("0")),
        "platform_commission": sum((o.commission_amount for o in completed), Decimal("0")),
        "restaurant_payable": sum((o.restaurant_payable for o in completed), Decimal("0")),
    }


# ---------- Customer management ----------

@router.get("/customers", response_model=list[CustomerOut])
def list_customers(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    customers = db.query(User).filter(User.role == Role.CUSTOMER).order_by(User.id.desc()).all()
    result = []
    for c in customers:
        order_count = db.query(Order).filter(Order.customer_id == c.id).count()
        out = CustomerOut.model_validate(c)
        out.total_orders = order_count
        result.append(out)
    return result


@router.post("/customers/{customer_id}/deactivate")
def deactivate_customer(customer_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    customer = db.query(User).filter(User.id == customer_id, User.role == Role.CUSTOMER).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    customer.is_active = False
    db.commit()
    return {"ok": True}


@router.post("/customers/{customer_id}/activate")
def activate_customer(customer_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    customer = db.query(User).filter(User.id == customer_id, User.role == Role.CUSTOMER).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    customer.is_active = True
    db.commit()
    return {"ok": True}


# ---------- Order monitoring ----------

@router.get("/orders", response_model=list[OrderOut])
def all_orders(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    orders = db.query(Order).options(joinedload(Order.items), joinedload(Order.restaurant)).order_by(Order.id.desc()).all()
    out = []
    for o in orders:
        item = OrderOut.model_validate(o)
        item.restaurant_name = o.restaurant.name if o.restaurant else None
        out.append(item)
    return out


# ---------- Payment monitoring ----------

@router.get("/payments", response_model=list[PaymentOut])
def all_payments(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(Payment).order_by(Payment.id.desc()).all()


@router.get("/refunds", response_model=list[RefundOut])
def all_refunds(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(Refund).order_by(Refund.id.desc()).all()


# ---------- Steel thali / returns management ----------

@router.get("/returns", response_model=list[ReturnRequestOut])
def all_returns(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(ReturnRequest).order_by(ReturnRequest.id.desc()).all()


# ---------- Coupons ----------

@router.get("/coupons", response_model=list[CouponOut])
def list_coupons(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(Coupon).order_by(Coupon.id.desc()).all()


@router.post("/coupons", response_model=CouponOut)
def create_coupon(payload: CouponCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    code = payload.code.strip().upper()
    if db.query(Coupon).filter(Coupon.code == code).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon code already exists")
    data = payload.model_dump()
    data["code"] = code
    coupon = Coupon(**data)
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.put("/coupons/{coupon_id}", response_model=CouponOut)
def update_coupon(coupon_id: int, payload: CouponUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(coupon, key, value)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.delete("/coupons/{coupon_id}")
def delete_coupon(coupon_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    db.delete(coupon)
    db.commit()
    return {"ok": True}


# ---------- Platform settings ----------

@router.get("/settings", response_model=list[PlatformSettingOut])
def list_settings(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    ensure_defaults(db)
    from app.models.settings import PlatformSetting
    return db.query(PlatformSetting).order_by(PlatformSetting.key).all()


@router.put("/settings/{key}", response_model=PlatformSettingOut)
def update_setting(key: str, payload: PlatformSettingUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if key not in DEFAULTS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown setting key")
    try:
        Decimal(payload.value)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Setting value must be numeric")
    return set_setting(db, key, payload.value)


# ---------- Support tickets ----------

@router.get("/support", response_model=list[SupportRequestOut])
def list_support_tickets(status_filter: str | None = None, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    query = db.query(SupportRequest)
    if status_filter:
        query = query.filter(SupportRequest.status == status_filter)
    return query.order_by(SupportRequest.id.desc()).all()


@router.post("/support/{ticket_id}/respond", response_model=SupportRequestOut)
def respond_support_ticket(ticket_id: int, payload: SupportRespondRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    from datetime import datetime, timezone

    ticket = db.query(SupportRequest).filter(SupportRequest.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Support ticket not found")
    ticket.admin_response = payload.admin_response
    ticket.status = payload.status
    ticket.responded_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(ticket)
    log_action(db, admin.id, "respond_support_ticket", "support_request", ticket.id, f"status={payload.status}")
    if ticket.user_id:
        notify(db, ticket.user_id, f"Support ticket #{ticket.id} updated", payload.admin_response, "system")
    return ticket


# ---------- Announcements ----------

@router.post("/announcements")
def send_announcement(payload: AnnouncementCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    audiences = [Role.RESTAURANT_OWNER] if payload.audience == "restaurant_owner" else \
        [Role.CUSTOMER] if payload.audience == "customer" else [Role.RESTAURANT_OWNER, Role.CUSTOMER]
    recipients = db.query(User).filter(User.role.in_(audiences), User.is_active == True).all()  # noqa: E712
    for recipient in recipients:
        notify(db, recipient.id, payload.title, payload.message, "system")
    log_action(db, admin.id, "send_announcement", None, None, f"audience={payload.audience} recipients={len(recipients)}")
    return {"ok": True, "recipients": len(recipients)}


# ---------- Audit log ----------

@router.get("/audit-log", response_model=list[AdminAuditLogOut])
def get_audit_log(limit: int = 200, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    logs = db.query(AdminAuditLog).order_by(AdminAuditLog.id.desc()).limit(min(limit, 500)).all()
    out = []
    for log in logs:
        item = AdminAuditLogOut.model_validate(log)
        item.admin_name = log.admin.full_name if log.admin else None
        out.append(item)
    return out
