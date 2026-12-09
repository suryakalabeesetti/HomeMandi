from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel


class RestaurantOfferCreate(BaseModel):
    title: str
    discount_type: str = "percent"
    discount_value: Decimal
    min_order_amount: Decimal = Decimal("0")
    max_discount_amount: Decimal | None = None
    expiry_date: datetime | None = None
    is_active: bool = True


class RestaurantOfferUpdate(BaseModel):
    title: str | None = None
    discount_value: Decimal | None = None
    min_order_amount: Decimal | None = None
    max_discount_amount: Decimal | None = None
    expiry_date: datetime | None = None
    is_active: bool | None = None


class RestaurantOfferOut(BaseModel):
    id: int
    restaurant_id: int
    title: str
    discount_type: str
    discount_value: Decimal
    min_order_amount: Decimal
    max_discount_amount: Decimal | None
    expiry_date: datetime | None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
