from decimal import Decimal
from pydantic import BaseModel, EmailStr


class RestaurantOwnerRegister(BaseModel):
    owner_full_name: str
    owner_email: EmailStr
    owner_phone: str
    owner_password: str
    name: str
    cuisine: str
    description: str | None = None
    address: str
    city: str
    postal_code: str | None = None
    cover_image: str | None = None
    min_order_amount: Decimal = Decimal("150")


class AdminRestaurantUpdate(BaseModel):
    name: str | None = None
    cuisine: str | None = None
    description: str | None = None
    address: str | None = None
    city: str | None = None
    postal_code: str | None = None
    is_active: bool | None = None
    status: str | None = None


class RestaurantDecisionRequest(BaseModel):
    reason: str | None = None


class CustomerOut(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str | None
    is_active: bool
    total_orders: int = 0

    class Config:
        from_attributes = True
