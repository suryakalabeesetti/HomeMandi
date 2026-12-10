from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from datetime import datetime, timezone

from app.database import get_db
from app.models.restaurant import Restaurant
from app.models.menu import MenuCategory
from app.models.offer import RestaurantOffer
from app.models.review import RestaurantReview
from app.schemas.restaurant import RestaurantOut, RestaurantDetailOut
from app.schemas.offer import RestaurantOfferOut
from app.schemas.review import RestaurantReviewOut
from app.constants import RestaurantStatus

router = APIRouter(prefix="/api/restaurants", tags=["restaurants"])


@router.get("", response_model=list[RestaurantOut])
def list_restaurants(
    db: Session = Depends(get_db),
    search: str | None = Query(None),
    cuisine: str | None = Query(None),
    city: str | None = Query(None),
    min_rating: float | None = Query(None),
    open_only: bool = Query(False),
    sort: str | None = Query(None, description="rating | prep_time"),
):
    query = db.query(Restaurant).filter(
        Restaurant.status == RestaurantStatus.APPROVED,
        Restaurant.is_active == True,  # noqa: E712
    )
    if city:
        query = query.filter(Restaurant.city.ilike(city))
    if search:
        like = f"%{search.lower()}%"
        query = query.filter(
            (Restaurant.name.ilike(like)) | (Restaurant.cuisine.ilike(like)) | (Restaurant.description.ilike(like))
        )
    if cuisine:
        query = query.filter(Restaurant.cuisine.ilike(f"%{cuisine}%"))
    if min_rating is not None:
        query = query.filter(Restaurant.rating >= min_rating)
    if open_only:
        query = query.filter(Restaurant.is_open == True)  # noqa: E712

    if sort == "rating":
        query = query.order_by(Restaurant.rating.desc())
    elif sort == "prep_time":
        query = query.order_by(Restaurant.prep_time_minutes.asc())
    else:
        query = query.order_by(Restaurant.id.asc())

    return query.all()


@router.get("/meta/cities")
def list_cities(db: Session = Depends(get_db)):
    """Distinct cities that currently have at least one live restaurant - used to tell the
    location picker which of its options are actually servable right now."""
    rows = (
        db.query(Restaurant.city)
        .filter(Restaurant.status == RestaurantStatus.APPROVED, Restaurant.is_active == True)  # noqa: E712
        .distinct()
        .all()
    )
    return sorted({r[0] for r in rows})


@router.get("/{restaurant_id}", response_model=RestaurantDetailOut)
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    # A single query eager-loads categories, each category's items, and the restaurant's
    # full item list together - avoids the N+1 round trip per category (and a further one
    # for menu_items) that previously made this endpoint slow against the remote DB.
    restaurant = (
        db.query(Restaurant)
        .options(
            joinedload(Restaurant.categories).joinedload(MenuCategory.items),
            joinedload(Restaurant.menu_items),
        )
        .filter(
            Restaurant.id == restaurant_id,
            Restaurant.status == RestaurantStatus.APPROVED,
            Restaurant.is_active == True,  # noqa: E712
        )
        .first()
    )
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")

    # Attach uncategorised items under a virtual "Menu" bucket so nothing is hidden.
    categorised_ids = {item.id for cat in restaurant.categories for item in cat.items}
    all_items = restaurant.menu_items
    uncategorised = [i for i in all_items if i.id not in categorised_ids]
    result = RestaurantDetailOut.model_validate(restaurant)
    if uncategorised:
        from app.schemas.restaurant import MenuCategoryOut, MenuItemOut
        result.categories = list(result.categories) + [
            MenuCategoryOut(id=0, name="Menu", sort_order=999, items=[MenuItemOut.model_validate(i) for i in uncategorised])
        ]
    return result


@router.get("/{restaurant_id}/offers", response_model=list[RestaurantOfferOut])
def list_restaurant_offers(restaurant_id: int, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    offers = (
        db.query(RestaurantOffer)
        .filter(RestaurantOffer.restaurant_id == restaurant_id, RestaurantOffer.is_active == True)  # noqa: E712
        .all()
    )
    return [o for o in offers if not o.expiry_date or o.expiry_date.replace(tzinfo=timezone.utc) >= now]


@router.get("/{restaurant_id}/reviews", response_model=list[RestaurantReviewOut])
def list_restaurant_reviews(restaurant_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.query(RestaurantReview)
        .filter(RestaurantReview.restaurant_id == restaurant_id)
        .order_by(RestaurantReview.id.desc())
        .all()
    )
    out = []
    for r in reviews:
        item = RestaurantReviewOut.model_validate(r)
        item.customer_name = r.customer.full_name if r.customer else None
        out.append(item)
    return out
