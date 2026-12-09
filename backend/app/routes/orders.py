from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.order import Order, OrderItem
from app.models.restaurant import Restaurant
from app.models.payment import Payment, Refund
from app.models.coupon import CouponUsage
from app.models.container import IssuedContainer, ContainerType
from app.models.review import RestaurantReview
from app.dependencies.auth import require_customer, require_restaurant_owner, get_current_user
from app.schemas.order import CheckoutRequest, OrderOut, OrderStatusUpdate, OrderCancelRequest
from app.schemas.review import RestaurantReviewCreate, RestaurantReviewOut
from app.services.pricing import price_cart, compute_commission, money
from app.services.payment_provider import charge, refund as provider_refund
from app.services.notifications import notify
from app.services.loyalty import award_points_for_order
from app.services.reviews import recompute_rating
from app.constants import OrderStatus, VALID_TRANSITIONS, PaymentMethod, PaymentStatus, ContainerStatus, Role

router = APIRouter(prefix="/api/orders", tags=["orders"])


def _order_out(order: Order) -> OrderOut:
    out = OrderOut.model_validate(order)
    out.restaurant_name = order.restaurant.name if order.restaurant else None
    if order.payment:
        out.payment_method = order.payment.method
        out.payment_status = order.payment.status
    return out


@router.post("/checkout", response_model=OrderOut)
def checkout(payload: CheckoutRequest, db: Session = Depends(get_db), user: User = Depends(require_customer)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == payload.restaurant_id).first()
    if not restaurant or not restaurant.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    if not restaurant.is_open:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This restaurant is currently closed")
    if not restaurant.accepting_orders:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This restaurant is not accepting orders right now")
    if restaurant.holiday_closed_until and date.today() <= restaurant.holiday_closed_until:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"This restaurant is closed for a holiday until {restaurant.holiday_closed_until.isoformat()}")
    if payload.payment_method not in (
        PaymentMethod.UPI, PaymentMethod.DEBIT_CARD, PaymentMethod.CREDIT_CARD, PaymentMethod.COD, PaymentMethod.DEMO_ONLINE,
    ):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment method")

    # Backend is the single source of truth for pricing - never trust client-submitted totals.
    priced = price_cart(db, payload.restaurant_id, payload.items, payload.coupon_code, payload.wants_steel_thali, payload.offer_id)
    commission_percent, commission_amount, restaurant_payable = compute_commission(db, priced["subtotal"])

    order = Order(
        customer_id=user.id,
        restaurant_id=restaurant.id,
        address_id=payload.address_id,
        delivery_name=payload.delivery_name,
        delivery_phone=payload.delivery_phone,
        delivery_line1=payload.delivery_line1,
        delivery_city=payload.delivery_city,
        delivery_postal_code=payload.delivery_postal_code,
        delivery_instructions=payload.delivery_instructions,
        status=OrderStatus.PENDING,
        subtotal=priced["subtotal"],
        discount_amount=priced["discount_amount"],
        delivery_fee=priced["delivery_fee"],
        thali_deposit_total=priced["thali_deposit_total"],
        total_amount=priced["total_amount"],
        commission_percent=commission_percent,
        commission_amount=commission_amount,
        restaurant_payable=restaurant_payable,
        coupon_id=priced["coupon_obj"].id if priced["coupon_obj"] else None,
        offer_id=priced["offer_obj"].id if priced["offer_obj"] else None,
        wants_steel_thali=1 if payload.wants_steel_thali else 0,
    )
    db.add(order)
    db.flush()  # obtain order.id before creating dependent rows

    for line in priced["items"]:
        db.add(OrderItem(
            order_id=order.id,
            menu_item_id=line["menu_item_id"],
            name_snapshot=line["name"],
            price_snapshot=line["price"],
            quantity=line["quantity"],
            serving_size=line["serving_size"],
            customization=line["customization"],
            item_subtotal=line["item_subtotal"],
        ))

    if priced["coupon_obj"]:
        priced["coupon_obj"].used_count += 1
        db.add(CouponUsage(coupon_id=priced["coupon_obj"].id, user_id=user.id, order_id=order.id))

    if payload.wants_steel_thali and priced["thali_container_count"] > 0:
        container_type = db.query(ContainerType).first()
        if not container_type:
            container_type = ContainerType(name="Royal Steel Thali", deposit_amount=priced["thali_deposit_per_container"])
            db.add(container_type)
            db.flush()
        db.add(IssuedContainer(
            order_id=order.id,
            container_type_id=container_type.id,
            customer_id=user.id,
            restaurant_id=restaurant.id,
            quantity=priced["thali_container_count"],
            deposit_amount=priced["thali_deposit_total"],
            status=ContainerStatus.ISSUED,
        ))

    charge_result = charge(payload.payment_method, priced["total_amount"])
    payment = Payment(
        order_id=order.id,
        method=payload.payment_method,
        status=charge_result["status"],
        amount=priced["total_amount"],
        transaction_id=charge_result["transaction_id"],
        failure_reason=charge_result["failure_reason"],
    )
    db.add(payment)

    db.commit()
    db.refresh(order)

    notify(db, user.id, "Order placed", f"Your order #{order.id} from {restaurant.name} has been placed.", "order")
    notify(db, restaurant.owner_user_id, "New order received", f"Order #{order.id} just came in - Rs. {order.total_amount}.", "order")

    return _order_out(order)


@router.get("/mine", response_model=list[OrderOut])
def my_orders(db: Session = Depends(get_db), user: User = Depends(require_customer)):
    orders = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.restaurant))
        .filter(Order.customer_id == user.id)
        .order_by(Order.id.desc())
        .all()
    )
    return [_order_out(o) for o in orders]


@router.get("/restaurant/mine", response_model=list[OrderOut])
def restaurant_orders(include_archived: bool = False, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = db.query(Restaurant).filter(Restaurant.owner_user_id == user.id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant profile not found")
    query = db.query(Order).options(joinedload(Order.items), joinedload(Order.restaurant)).filter(Order.restaurant_id == restaurant.id)
    if not include_archived:
        query = query.filter(Order.restaurant_archived == False)  # noqa: E712
    orders = query.order_by(Order.id.desc()).all()
    return [_order_out(o) for o in orders]


@router.post("/{order_id}/archive", response_model=OrderOut)
def archive_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    """Lets a restaurant clear a finished order off its own dashboard list. The order record itself
    is never deleted - it still counts toward earnings and stays visible to the customer and admin."""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order or order.restaurant.owner_user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if order.status not in (OrderStatus.DELIVERED, OrderStatus.REJECTED, OrderStatus.CANCELLED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only a completed, rejected or cancelled order can be removed from this list")
    order.restaurant_archived = True
    db.commit()
    db.refresh(order)
    return _order_out(order)


def _get_order_with_access(db: Session, order_id: int, user: User) -> Order:
    order = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.restaurant))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if user.role == Role.ADMIN:
        return order
    if user.role == Role.CUSTOMER and order.customer_id == user.id:
        return order
    if user.role == Role.RESTAURANT_OWNER and order.restaurant.owner_user_id == user.id:
        return order
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot view this order")


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = _get_order_with_access(db, order_id, user)
    return _order_out(order)


def _refund_order(db: Session, order: Order, reason: str) -> None:
    payment = db.query(Payment).filter(Payment.order_id == order.id).first()
    if payment and payment.status == PaymentStatus.SUCCESSFUL:
        result = provider_refund(payment.amount)
        payment.status = PaymentStatus.REFUNDED
        db.add(Refund(payment_id=payment.id, amount=payment.amount, reason=reason, transaction_id=result["transaction_id"]))

    containers = db.query(IssuedContainer).filter(IssuedContainer.order_id == order.id, IssuedContainer.status == ContainerStatus.ISSUED).all()
    for c in containers:
        c.status = ContainerStatus.REFUNDED


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, payload: OrderCancelRequest, db: Session = Depends(get_db), user: User = Depends(require_customer)):
    order = db.query(Order).filter(Order.id == order_id, Order.customer_id == user.id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if order.status not in (OrderStatus.PENDING, OrderStatus.ACCEPTED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This order can no longer be cancelled")

    order.status = OrderStatus.CANCELLED
    order.cancel_reason = payload.reason
    _refund_order(db, order, f"Order #{order.id} cancelled by customer")
    db.commit()
    db.refresh(order)
    notify(db, order.restaurant.owner_user_id, "Order cancelled", f"Order #{order.id} was cancelled by the customer.", "order")
    return _order_out(order)


@router.post("/{order_id}/status", response_model=OrderOut)
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    order = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.restaurant))
        .filter(Order.id == order_id)
        .first()
    )
    if not order or order.restaurant.owner_user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    new_status = payload.status
    allowed = VALID_TRANSITIONS.get(order.status, set())
    if new_status not in allowed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Cannot move order from '{order.status}' to '{new_status}'")

    order.status = new_status
    if new_status == OrderStatus.REJECTED:
        order.rejection_reason = payload.reason or "Rejected by restaurant"
        _refund_order(db, order, f"Order #{order.id} rejected by restaurant")
    elif new_status == OrderStatus.DELIVERED:
        payment = db.query(Payment).filter(Payment.order_id == order.id).first()
        if payment and payment.method == PaymentMethod.COD and payment.status == PaymentStatus.PENDING:
            payment.status = PaymentStatus.SUCCESSFUL
        points = award_points_for_order(db, order.customer_id, order.id, order.subtotal)
        order.loyalty_points_earned = points

    db.commit()
    db.refresh(order)

    status_messages = {
        OrderStatus.ACCEPTED: "Your order has been accepted and will be prepared shortly.",
        OrderStatus.REJECTED: f"Your order was rejected: {order.rejection_reason}",
        OrderStatus.PREPARING: "Your order is being prepared.",
        OrderStatus.READY: "Your order is ready and will be out for delivery shortly.",
        OrderStatus.OUT_FOR_DELIVERY: "Your order is out for delivery.",
        OrderStatus.DELIVERED: "Your order has been delivered. Enjoy your meal!",
    }
    if new_status in status_messages:
        notify(db, order.customer_id, f"Order #{order.id} update", status_messages[new_status], "order")

    return _order_out(order)


@router.post("/{order_id}/review", response_model=RestaurantReviewOut)
def submit_review(order_id: int, payload: RestaurantReviewCreate, db: Session = Depends(get_db), user: User = Depends(require_customer)):
    order = db.query(Order).filter(Order.id == order_id, Order.customer_id == user.id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if order.status != OrderStatus.DELIVERED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only delivered orders can be reviewed")
    existing = db.query(RestaurantReview).filter(RestaurantReview.order_id == order_id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This order has already been reviewed")

    review = RestaurantReview(
        order_id=order.id,
        restaurant_id=order.restaurant_id,
        customer_id=user.id,
        rating=payload.rating,
        comment=payload.comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    recompute_rating(db, order.restaurant_id)
    notify(db, order.restaurant.owner_user_id, "New review", f"Order #{order.id} received a {payload.rating}-star review.", "review")

    out = RestaurantReviewOut.model_validate(review)
    out.customer_name = user.full_name
    return out


@router.get("/{order_id}/review", response_model=RestaurantReviewOut | None)
def get_review(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = _get_order_with_access(db, order_id, user)
    review = db.query(RestaurantReview).filter(RestaurantReview.order_id == order.id).first()
    if not review:
        return None
    out = RestaurantReviewOut.model_validate(review)
    out.customer_name = review.customer.full_name if review.customer else None
    return out
