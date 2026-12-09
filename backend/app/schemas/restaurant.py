from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field


class MenuItemOut(BaseModel):
    id: int
    category_id: int | None
    name: str
    description: str | None
    image: str | None
    price: Decimal
    is_veg: bool
    is_available: bool
    serving_size: str | None
    customization_options: str | None
    prep_time_minutes: int | None

    class Config:
        from_attributes = True


class MenuCategoryOut(BaseModel):
    id: int
    name: str
    sort_order: int
    is_active: bool = True
    items: list[MenuItemOut] = []

    class Config:
        from_attributes = True


class RestaurantOut(BaseModel):
    """Public-safe restaurant shape - never include verification documents or bank details here."""
    id: int
    name: str
    slug: str
    description: str | None
    cuisine: str
    cover_image: str | None
    logo_image: str | None = None
    address: str
    city: str
    rating: Decimal
    prep_time_minutes: int
    opening_time: str
    closing_time: str
    is_open: bool
    delivery_available: bool
    min_order_amount: Decimal
    status: str
    is_active: bool
    accepting_orders: bool = True

    class Config:
        from_attributes = True


class RestaurantDetailOut(RestaurantOut):
    categories: list[MenuCategoryOut] = []


class RestaurantOwnerOut(RestaurantOut):
    """Full shape for the owning restaurant owner and for admin review - includes verification data."""
    postal_code: str | None = None
    business_contact_phone: str | None = None
    fssai_number: str | None = None
    business_registration_number: str | None = None
    id_proof_document: str | None = None
    bank_account_holder: str | None = None
    bank_account_number: str | None = None
    bank_ifsc: str | None = None
    rejection_reason: str | None = None
    prep_capacity_per_hour: int | None = None
    weekly_working_days: str | None = None
    holiday_closed_until: date | None = None
    onboarding_completed: bool = False
    commission_acknowledged: bool = False
    thali_policy_acknowledged: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class RestaurantProfileUpdate(BaseModel):
    description: str | None = None
    address: str | None = None
    city: str | None = None
    postal_code: str | None = None
    business_contact_phone: str | None = None
    opening_time: str | None = None
    closing_time: str | None = None
    is_open: bool | None = None
    accepting_orders: bool | None = None
    delivery_available: bool | None = None
    min_order_amount: Decimal | None = None
    cover_image: str | None = None
    logo_image: str | None = None
    prep_capacity_per_hour: int | None = None
    weekly_working_days: str | None = None
    holiday_closed_until: date | None = None
    bank_account_holder: str | None = None
    bank_account_number: str | None = None
    bank_ifsc: str | None = None


class RestaurantApplicationCreate(BaseModel):
    # Owner
    owner_full_name: str
    owner_phone: str
    owner_email: EmailStr
    owner_password: str
    business_contact_phone: str | None = None
    # Restaurant
    name: str
    description: str | None = None
    address: str
    city: str
    postal_code: str | None = None
    cuisine: str
    cover_image: str | None = None
    logo_image: str | None = None
    prep_capacity_per_hour: int | None = None
    opening_time: str = "10:00"
    closing_time: str = "23:00"
    weekly_working_days: str = "mon,tue,wed,thu,fri,sat,sun"
    # Verification
    fssai_number: str | None = None
    business_registration_number: str | None = None
    id_proof_document: str | None = None
    bank_account_holder: str | None = None
    bank_account_number: str | None = None
    bank_ifsc: str | None = None


class RestaurantResubmit(BaseModel):
    name: str | None = None
    description: str | None = None
    address: str | None = None
    city: str | None = None
    postal_code: str | None = None
    cuisine: str | None = None
    cover_image: str | None = None
    logo_image: str | None = None
    prep_capacity_per_hour: int | None = None
    opening_time: str | None = None
    closing_time: str | None = None
    weekly_working_days: str | None = None
    fssai_number: str | None = None
    business_registration_number: str | None = None
    id_proof_document: str | None = None
    bank_account_holder: str | None = None
    bank_account_number: str | None = None
    bank_ifsc: str | None = None


class MenuItemCreate(BaseModel):
    category_id: int | None = None
    name: str
    description: str | None = None
    image: str | None = None
    price: Decimal = Field(gt=0)
    is_veg: bool = True
    is_available: bool = True
    serving_size: str = "Regular (serves 1)"
    customization_options: str | None = None
    prep_time_minutes: int | None = None


class MenuItemUpdate(BaseModel):
    category_id: int | None = None
    name: str | None = None
    description: str | None = None
    image: str | None = None
    price: Decimal | None = Field(default=None, gt=0)
    is_veg: bool | None = None
    is_available: bool | None = None
    serving_size: str | None = None
    customization_options: str | None = None
    prep_time_minutes: int | None = None


class MenuCategoryCreate(BaseModel):
    name: str
    sort_order: int = 0


class MenuCategoryUpdate(BaseModel):
    name: str | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class MenuPriceHistoryOut(BaseModel):
    id: int
    old_price: Decimal
    new_price: Decimal
    changed_at: datetime

    class Config:
        from_attributes = True
