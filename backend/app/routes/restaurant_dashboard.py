import csv
import io
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.menu import MenuCategory, MenuItem, MenuPriceHistory
from app.models.order import Order
from app.models.payment import Payment
from app.models.container import IssuedContainer, ReturnRequest
from app.models.review import RestaurantReview
from app.models.offer import RestaurantOffer
from app.dependencies.auth import require_restaurant_owner
from app.schemas.restaurant import (
    RestaurantOwnerOut, RestaurantProfileUpdate,
    MenuItemCreate, MenuItemUpdate, MenuItemOut,
    MenuCategoryCreate, MenuCategoryUpdate, MenuCategoryOut,
    MenuPriceHistoryOut,
)
from app.schemas.payment import PaymentOut
from app.schemas.review import RestaurantReviewRespond, RestaurantReviewOut
from app.schemas.offer import RestaurantOfferCreate, RestaurantOfferUpdate, RestaurantOfferOut
from app.constants import OrderStatus, ContainerStatus, RestaurantStatus

router = APIRouter(prefix="/api/restaurant-dashboard", tags=["restaurant-dashboard"])


def _get_own_restaurant(db: Session, user: User) -> Restaurant:
    restaurant = db.query(Restaurant).filter(Restaurant.owner_user_id == user.id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant profile not found for this account")
    return restaurant


def _require_approved(restaurant: Restaurant) -> None:
    if restaurant.status != RestaurantStatus.APPROVED:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This action is unavailable until your application is approved")


@router.get("/profile", response_model=RestaurantOwnerOut)
def get_profile(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    return _get_own_restaurant(db, user)


@router.put("/profile", response_model=RestaurantOwnerOut)
def update_profile(payload: RestaurantProfileUpdate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(restaurant, key, value)
    db.commit()
    db.refresh(restaurant)
    return restaurant


# ---------- Onboarding ----------

@router.post("/onboarding/acknowledge-commission", response_model=RestaurantOwnerOut)
def acknowledge_commission(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    restaurant.commission_acknowledged = True
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.post("/onboarding/acknowledge-thali-policy", response_model=RestaurantOwnerOut)
def acknowledge_thali_policy(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    restaurant.thali_policy_acknowledged = True
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.post("/onboarding/complete", response_model=RestaurantOwnerOut)
def complete_onboarding(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    _require_approved(restaurant)
    if not (restaurant.commission_acknowledged and restaurant.thali_policy_acknowledged):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Acknowledge the commission structure and steel thali policy first")
    restaurant.onboarding_completed = True
    db.commit()
    db.refresh(restaurant)
    return restaurant


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    orders = db.query(Order).filter(Order.restaurant_id == restaurant.id).all()

    today = datetime.now(timezone.utc).date()
    month_start = today.replace(day=1)

    def placed_date(o: Order):
        return o.placed_at.date() if o.placed_at else today

    completed = [o for o in orders if o.status == OrderStatus.DELIVERED]
    today_sales = sum((o.total_amount for o in completed if placed_date(o) == today), Decimal("0"))
    monthly_sales = sum((o.total_amount for o in completed if placed_date(o) >= month_start), Decimal("0"))
    avg_order_value = (sum((o.total_amount for o in orders), Decimal("0")) / len(orders)) if orders else Decimal("0")

    return {
        "total_orders": len(orders),
        "pending_orders": len([o for o in orders if o.status == OrderStatus.PENDING]),
        "accepted_orders": len([o for o in orders if o.status in (OrderStatus.ACCEPTED, OrderStatus.PREPARING, OrderStatus.READY, OrderStatus.OUT_FOR_DELIVERY)]),
        "completed_orders": len(completed),
        "cancelled_orders": len([o for o in orders if o.status in (OrderStatus.CANCELLED, OrderStatus.REJECTED)]),
        "today_sales": today_sales,
        "monthly_sales": monthly_sales,
        "average_order_value": avg_order_value,
    }


@router.get("/earnings")
def earnings(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    orders = db.query(Order).filter(Order.restaurant_id == restaurant.id, Order.status == OrderStatus.DELIVERED).all()

    # Food revenue only - delivery fees and refundable thali deposits are never counted as restaurant income.
    gross_order_value = sum((o.subtotal for o in orders), Decimal("0"))
    total_commission = sum((o.commission_amount for o in orders), Decimal("0"))
    total_discounts = sum((o.discount_amount for o in orders), Decimal("0"))
    payable = sum((o.restaurant_payable for o in orders), Decimal("0"))

    return {
        "orders_counted": len(orders),
        "gross_order_value": gross_order_value,
        "platform_commission": total_commission,
        "discounts_absorbed": total_discounts,
        "restaurant_payable": payable,
        "settlement_status": "Demo mode - no real settlement transfer is executed",
    }


@router.get("/earnings/export")
def export_earnings(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    orders = (
        db.query(Order)
        .filter(Order.restaurant_id == restaurant.id, Order.status == OrderStatus.DELIVERED)
        .order_by(Order.placed_at.asc())
        .all()
    )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["order_id", "placed_at", "subtotal", "commission_percent", "commission_amount", "restaurant_payable"])
    for o in orders:
        writer.writerow([o.id, o.placed_at.isoformat() if o.placed_at else "", o.subtotal, o.commission_percent, o.commission_amount, o.restaurant_payable])

    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=earnings-{restaurant.slug}.csv"},
    )


@router.get("/payments", response_model=list[PaymentOut])
def restaurant_payments(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    return (
        db.query(Payment)
        .join(Order, Payment.order_id == Order.id)
        .filter(Order.restaurant_id == restaurant.id)
        .order_by(Payment.id.desc())
        .all()
    )


@router.get("/thali-summary")
def thali_summary(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    issued = db.query(IssuedContainer).filter(IssuedContainer.restaurant_id == restaurant.id).all()
    returns = db.query(ReturnRequest).filter(ReturnRequest.restaurant_id == restaurant.id).all()

    return {
        "containers_issued": sum(c.quantity for c in issued),
        "outstanding": len([c for c in issued if c.status == ContainerStatus.ISSUED]),
        "returns_requested": len([r for r in returns if r.status == ContainerStatus.RETURN_REQUESTED]),
        "returns_verified": len([r for r in returns if r.status in (ContainerStatus.VERIFIED, ContainerStatus.REFUNDED)]),
        "deposits_awaiting_refund": sum((r.refund_amount for r in returns if r.status == ContainerStatus.VERIFIED), Decimal("0")),
    }


# ---------- Menu management ----------

@router.get("/menu/categories", response_model=list[MenuCategoryOut])
def list_categories(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    return db.query(MenuCategory).filter(MenuCategory.restaurant_id == restaurant.id).order_by(MenuCategory.sort_order).all()


@router.post("/menu/categories", response_model=MenuCategoryOut)
def create_category(payload: MenuCategoryCreate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    _require_approved(restaurant)
    category = MenuCategory(restaurant_id=restaurant.id, **payload.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/menu/categories/{category_id}", response_model=MenuCategoryOut)
def update_category(category_id: int, payload: MenuCategoryUpdate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    category = db.query(MenuCategory).filter(MenuCategory.id == category_id, MenuCategory.restaurant_id == restaurant.id).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(category, key, value)
    db.commit()
    db.refresh(category)
    return category


@router.delete("/menu/categories/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    category = db.query(MenuCategory).filter(MenuCategory.id == category_id, MenuCategory.restaurant_id == restaurant.id).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    db.query(MenuItem).filter(MenuItem.category_id == category_id).update({"category_id": None})
    db.delete(category)
    db.commit()
    return {"ok": True}


@router.get("/menu/items", response_model=list[MenuItemOut])
def list_items(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    return db.query(MenuItem).filter(MenuItem.restaurant_id == restaurant.id).all()


@router.post("/menu/items", response_model=MenuItemOut)
def create_item(payload: MenuItemCreate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    _require_approved(restaurant)
    item = MenuItem(restaurant_id=restaurant.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/menu/items/{item_id}", response_model=MenuItemOut)
def update_item(item_id: int, payload: MenuItemUpdate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    item = db.query(MenuItem).filter(MenuItem.id == item_id, MenuItem.restaurant_id == restaurant.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found")
    data = payload.model_dump(exclude_unset=True)
    new_price = data.get("price")
    # A price change never touches orders already placed - OrderItem.price_snapshot preserves what the customer agreed to pay.
    if new_price is not None and Decimal(new_price) != item.price:
        db.add(MenuPriceHistory(menu_item_id=item.id, restaurant_id=restaurant.id, old_price=item.price, new_price=new_price))
    for key, value in data.items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.get("/menu/items/{item_id}/price-history", response_model=list[MenuPriceHistoryOut])
def item_price_history(item_id: int, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    item = db.query(MenuItem).filter(MenuItem.id == item_id, MenuItem.restaurant_id == restaurant.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found")
    return db.query(MenuPriceHistory).filter(MenuPriceHistory.menu_item_id == item_id).order_by(MenuPriceHistory.id.desc()).all()


@router.delete("/menu/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    item = db.query(MenuItem).filter(MenuItem.id == item_id, MenuItem.restaurant_id == restaurant.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found")
    db.delete(item)
    db.commit()
    return {"ok": True}


# ---------- Reviews ----------

@router.get("/reviews", response_model=list[RestaurantReviewOut])
def list_reviews(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    reviews = db.query(RestaurantReview).filter(RestaurantReview.restaurant_id == restaurant.id).order_by(RestaurantReview.id.desc()).all()
    out = []
    for r in reviews:
        item = RestaurantReviewOut.model_validate(r)
        item.customer_name = r.customer.full_name if r.customer else None
        out.append(item)
    return out


@router.post("/reviews/{review_id}/respond", response_model=RestaurantReviewOut)
def respond_to_review(review_id: int, payload: RestaurantReviewRespond, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    review = db.query(RestaurantReview).filter(RestaurantReview.id == review_id, RestaurantReview.restaurant_id == restaurant.id).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    # Owners may add their own response but can never edit or delete a customer's rating/comment.
    review.owner_response = payload.owner_response
    review.responded_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(review)
    out = RestaurantReviewOut.model_validate(review)
    out.customer_name = review.customer.full_name if review.customer else None
    return out


# ---------- Offers ----------

@router.get("/offers", response_model=list[RestaurantOfferOut])
def list_offers(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    return db.query(RestaurantOffer).filter(RestaurantOffer.restaurant_id == restaurant.id).order_by(RestaurantOffer.id.desc()).all()


@router.post("/offers", response_model=RestaurantOfferOut)
def create_offer(payload: RestaurantOfferCreate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    _require_approved(restaurant)
    offer = RestaurantOffer(restaurant_id=restaurant.id, **payload.model_dump())
    db.add(offer)
    db.commit()
    db.refresh(offer)
    return offer


@router.put("/offers/{offer_id}", response_model=RestaurantOfferOut)
def update_offer(offer_id: int, payload: RestaurantOfferUpdate, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    offer = db.query(RestaurantOffer).filter(RestaurantOffer.id == offer_id, RestaurantOffer.restaurant_id == restaurant.id).first()
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(offer, key, value)
    db.commit()
    db.refresh(offer)
    return offer


@router.delete("/offers/{offer_id}")
def delete_offer(offer_id: int, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = _get_own_restaurant(db, user)
    offer = db.query(RestaurantOffer).filter(RestaurantOffer.id == offer_id, RestaurantOffer.restaurant_id == restaurant.id).first()
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found")
    db.delete(offer)
    db.commit()
    return {"ok": True}
