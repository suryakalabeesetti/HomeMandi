from datetime import datetime
from pydantic import BaseModel, Field


class RestaurantReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = None


class RestaurantReviewRespond(BaseModel):
    owner_response: str


class RestaurantReviewOut(BaseModel):
    id: int
    order_id: int
    restaurant_id: int
    customer_id: int
    customer_name: str | None = None
    rating: int
    comment: str | None
    owner_response: str | None
    responded_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True
