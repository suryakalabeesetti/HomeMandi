from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.restaurant import Restaurant
from app.models.menu import MenuItem
from app.models.coupon import Coupon
from app.models.offer import RestaurantOffer
from app.schemas.order import CartItemIn
from app.services.settings_service import get_setting_decimal
from app.constants import DiscountType


def money(value) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def load_restaurant_or_404(db: Session, restaurant_id: int) -> Restaurant:
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant or not restaurant.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    return restaurant


def price_cart(
    db: Session,
    restaurant_id: int,
    items: list[CartItemIn],
    coupon_code: str | None,
    wants_steel_thali: bool,
    offer_id: int | None = None,
) -> dict:
    restaurant = load_restaurant_or_404(db, restaurant_id)

    if not items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty")

    priced_items = []
    subtotal = Decimal("0")
    container_count = 0

    for line in items:
        menu_item = db.query(MenuItem).filter(MenuItem.id == line.menu_item_id, MenuItem.restaurant_id == restaurant_id).first()
        if not menu_item:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Menu item {line.menu_item_id} does not belong to this restaurant")
        if not menu_item.is_available:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"'{menu_item.name}' is currently unavailable")
        if line.quantity < 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be at least 1")

        unit_price = menu_item.price
        item_subtotal = money(unit_price * line.quantity)
        subtotal += item_subtotal
        container_count += line.quantity
        priced_items.append({
            "menu_item_id": menu_item.id,
            "name": menu_item.name,
            "price": unit_price,
            "quantity": line.quantity,
            "serving_size": line.serving_size or menu_item.serving_size,
            "customization": line.customization,
            "item_subtotal": item_subtotal,
        })

    if subtotal < restaurant.min_order_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum order amount for this restaurant is Rs. {restaurant.min_order_amount}",
        )

    discount_amount = Decimal("0")
    coupon_applied = None
    coupon_error = None
    offer_applied = None
    offer_error = None
    offer_obj = None

    if offer_id:
        # A restaurant-specific offer takes precedence over a platform coupon; the two never stack.
        offer = db.query(RestaurantOffer).filter(RestaurantOffer.id == offer_id, RestaurantOffer.restaurant_id == restaurant_id).first()
        now = datetime.now(timezone.utc)
        if not offer or not offer.is_active:
            offer_error = "This offer is no longer available"
        elif offer.expiry_date and offer.expiry_date.replace(tzinfo=timezone.utc) < now:
            offer_error = "This offer has expired"
        elif subtotal < offer.min_order_amount:
            offer_error = f"Minimum order of Rs. {offer.min_order_amount} required for this offer"
        else:
            if offer.discount_type == DiscountType.PERCENT:
                discount_amount = money(subtotal * offer.discount_value / Decimal("100"))
            else:
                discount_amount = money(offer.discount_value)
            if offer.max_discount_amount is not None:
                discount_amount = min(discount_amount, money(offer.max_discount_amount))
            discount_amount = min(discount_amount, subtotal)
            offer_applied = offer.title
            offer_obj = offer
    elif coupon_code:
        coupon = db.query(Coupon).filter(Coupon.code == coupon_code.strip().upper()).first()
        now = datetime.now(timezone.utc)
        if not coupon or not coupon.is_active:
            coupon_error = "Invalid coupon code"
        elif coupon.expiry_date and coupon.expiry_date.replace(tzinfo=timezone.utc) < now:
            coupon_error = "This coupon has expired"
        elif coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
            coupon_error = "This coupon has reached its usage limit"
        elif subtotal < coupon.min_order_amount:
            coupon_error = f"Minimum order of Rs. {coupon.min_order_amount} required for this coupon"
        else:
            if coupon.discount_type == DiscountType.PERCENT:
                discount_amount = money(subtotal * coupon.discount_value / Decimal("100"))
            else:
                discount_amount = money(coupon.discount_value)
            if coupon.max_discount_amount is not None:
                discount_amount = min(discount_amount, money(coupon.max_discount_amount))
            discount_amount = min(discount_amount, subtotal)
            coupon_applied = coupon.code

    delivery_fee = get_setting_decimal(db, "delivery_fee") if restaurant.delivery_available else Decimal("0")

    deposit_per_container = get_setting_decimal(db, "thali_deposit_per_container")
    thali_deposit_total = money(deposit_per_container * container_count) if wants_steel_thali else Decimal("0")

    total_amount = money(subtotal - discount_amount + delivery_fee + thali_deposit_total)

    return {
        "restaurant": restaurant,
        "subtotal": subtotal,
        "discount_amount": discount_amount,
        "delivery_fee": delivery_fee,
        "thali_deposit_total": thali_deposit_total,
        "thali_container_count": container_count if wants_steel_thali else 0,
        "thali_deposit_per_container": deposit_per_container,
        "total_amount": total_amount,
        "coupon_applied": coupon_applied,
        "coupon_error": coupon_error,
        "offer_applied": offer_applied,
        "offer_error": offer_error,
        "coupon_obj": db.query(Coupon).filter(Coupon.code == coupon_applied).first() if coupon_applied else None,
        "offer_obj": offer_obj,
        "items": priced_items,
    }


def compute_commission(db: Session, subtotal: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    commission_percent = get_setting_decimal(db, "commission_percent")
    commission_amount = money(subtotal * commission_percent / Decimal("100"))
    restaurant_payable = money(subtotal - commission_amount)
    return commission_percent, commission_amount, restaurant_payable
