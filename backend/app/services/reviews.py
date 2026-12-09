from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.models.review import RestaurantReview
from app.models.restaurant import Restaurant


def recompute_rating(db: Session, restaurant_id: int) -> None:
    reviews = db.query(RestaurantReview).filter(RestaurantReview.restaurant_id == restaurant_id).all()
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        return
    if not reviews:
        restaurant.rating = Decimal("4.0")
    else:
        avg = sum(r.rating for r in reviews) / len(reviews)
        restaurant.rating = Decimal(str(avg)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    db.commit()
