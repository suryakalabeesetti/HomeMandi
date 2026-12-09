from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel


class IssuedContainerOut(BaseModel):
    id: int
    order_id: int
    customer_id: int
    restaurant_id: int
    quantity: int
    deposit_amount: Decimal
    status: str
    issue_date: datetime
    restaurant_name: str | None = None

    class Config:
        from_attributes = True


class ReturnRequestCreate(BaseModel):
    issued_container_id: int
    quantity: int


class ReturnRequestOut(BaseModel):
    id: int
    issued_container_id: int
    order_id: int
    customer_id: int
    restaurant_id: int
    status: str
    requested_qty: int
    verified_qty: int
    damaged_qty: int
    missing_qty: int
    refund_amount: Decimal
    notes: str | None
    requested_at: datetime
    collected_at: datetime | None
    verified_at: datetime | None
    refunded_at: datetime | None

    class Config:
        from_attributes = True


class ReturnVerifyRequest(BaseModel):
    verified_qty: int
    damaged_qty: int = 0
    missing_qty: int = 0
    notes: str | None = None


class ReturnStatusUpdate(BaseModel):
    status: str
