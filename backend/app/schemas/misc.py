from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, EmailStr


class CouponCreate(BaseModel):
    code: str
    discount_type: str = "percent"
    discount_value: Decimal
    min_order_amount: Decimal = Decimal("0")
    max_discount_amount: Decimal | None = None
    expiry_date: datetime | None = None
    usage_limit: int | None = None
    is_active: bool = True


class CouponUpdate(BaseModel):
    discount_value: Decimal | None = None
    min_order_amount: Decimal | None = None
    max_discount_amount: Decimal | None = None
    expiry_date: datetime | None = None
    usage_limit: int | None = None
    is_active: bool | None = None


class CouponOut(BaseModel):
    id: int
    code: str
    discount_type: str
    discount_value: Decimal
    min_order_amount: Decimal
    max_discount_amount: Decimal | None
    expiry_date: datetime | None
    usage_limit: int | None
    used_count: int
    is_active: bool

    class Config:
        from_attributes = True


class LoyaltyOut(BaseModel):
    points_balance: int
    transactions: list[dict] = []


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class SupportRequestCreate(BaseModel):
    name: str
    email: EmailStr
    order_id: int | None = None
    category: str | None = None
    subject: str
    message: str


class SupportRequestOut(SupportRequestCreate):
    id: int
    status: str
    admin_response: str | None = None
    responded_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class SupportRespondRequest(BaseModel):
    admin_response: str
    status: str = "resolved"


class AnnouncementCreate(BaseModel):
    title: str
    message: str
    audience: str = "restaurant_owner"  # restaurant_owner | customer | all


class PlatformSettingOut(BaseModel):
    key: str
    value: str
    description: str | None

    class Config:
        from_attributes = True


class PlatformSettingUpdate(BaseModel):
    value: str
