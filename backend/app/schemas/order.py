from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel


class CartItemIn(BaseModel):
    menu_item_id: int
    quantity: int
    serving_size: str | None = None
    customization: str | None = None


class CartValidateRequest(BaseModel):
    restaurant_id: int
    items: list[CartItemIn]
    coupon_code: str | None = None
    offer_id: int | None = None
    wants_steel_thali: bool = True


class PriceBreakdown(BaseModel):
    subtotal: Decimal
    discount_amount: Decimal
    delivery_fee: Decimal
    thali_deposit_total: Decimal
    thali_container_count: int
    thali_deposit_per_container: Decimal
    total_amount: Decimal
    coupon_applied: str | None = None
    coupon_error: str | None = None
    offer_applied: str | None = None
    offer_error: str | None = None
    items: list[dict]


class CheckoutRequest(BaseModel):
    restaurant_id: int
    items: list[CartItemIn]
    coupon_code: str | None = None
    offer_id: int | None = None
    wants_steel_thali: bool = True
    address_id: int | None = None
    delivery_name: str
    delivery_phone: str
    delivery_line1: str
    delivery_city: str
    delivery_postal_code: str
    delivery_instructions: str | None = None
    payment_method: str


class OrderItemOut(BaseModel):
    id: int
    menu_item_id: int | None
    name_snapshot: str
    price_snapshot: Decimal
    quantity: int
    serving_size: str | None
    customization: str | None
    item_subtotal: Decimal

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    customer_id: int
    restaurant_id: int
    status: str
    rejection_reason: str | None
    cancel_reason: str | None
    subtotal: Decimal
    discount_amount: Decimal
    delivery_fee: Decimal
    thali_deposit_total: Decimal
    total_amount: Decimal
    commission_percent: Decimal
    commission_amount: Decimal
    restaurant_payable: Decimal
    wants_steel_thali: int
    loyalty_points_earned: int
    delivery_name: str
    delivery_phone: str
    delivery_line1: str
    delivery_city: str
    delivery_postal_code: str
    delivery_instructions: str | None
    placed_at: datetime
    items: list[OrderItemOut] = []
    restaurant_name: str | None = None
    payment_method: str | None = None
    payment_status: str | None = None
    restaurant_archived: bool = False

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str
    reason: str | None = None


class OrderCancelRequest(BaseModel):
    reason: str
