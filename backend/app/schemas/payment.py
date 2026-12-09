from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel


class PaymentOut(BaseModel):
    id: int
    order_id: int
    method: str
    status: str
    amount: Decimal
    transaction_id: str
    provider: str
    failure_reason: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class RefundOut(BaseModel):
    id: int
    payment_id: int | None
    return_request_id: int | None
    amount: Decimal
    reason: str
    status: str
    transaction_id: str
    created_at: datetime

    class Config:
        from_attributes = True
