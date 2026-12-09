from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.auth import hash_password, create_access_token
from app.dependencies.auth import require_restaurant_owner
from app.schemas.restaurant import RestaurantApplicationCreate, RestaurantResubmit, RestaurantOwnerOut
from app.schemas.auth import TokenResponse, UserOut
from app.constants import Role, RestaurantStatus

router = APIRouter(prefix="/api/restaurant-applications", tags=["restaurant-applications"])


def _unique_slug(db: Session, name: str) -> str:
    slug_base = name.lower().replace(" ", "-")
    slug = slug_base
    i = 1
    while db.query(Restaurant).filter(Restaurant.slug == slug).first():
        i += 1
        slug = f"{slug_base}-{i}"
    return slug


@router.post("", response_model=TokenResponse)
def submit_application(payload: RestaurantApplicationCreate, db: Session = Depends(get_db)):
    """Public self-service registration for a prospective restaurant partner.
    Real applications always start PENDING - only pre-seeded demo restaurants are pre-approved."""
    if db.query(User).filter(User.email == payload.owner_email.lower()).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    owner = User(
        full_name=payload.owner_full_name,
        email=payload.owner_email.lower(),
        phone=payload.owner_phone,
        password_hash=hash_password(payload.owner_password),
        role=Role.RESTAURANT_OWNER,
    )
    db.add(owner)
    db.flush()

    restaurant = Restaurant(
        owner_user_id=owner.id,
        name=payload.name,
        slug=_unique_slug(db, payload.name),
        description=payload.description,
        cuisine=payload.cuisine,
        cover_image=payload.cover_image,
        logo_image=payload.logo_image,
        address=payload.address,
        city=payload.city,
        postal_code=payload.postal_code,
        business_contact_phone=payload.business_contact_phone,
        prep_capacity_per_hour=payload.prep_capacity_per_hour,
        opening_time=payload.opening_time,
        closing_time=payload.closing_time,
        weekly_working_days=payload.weekly_working_days,
        fssai_number=payload.fssai_number,
        business_registration_number=payload.business_registration_number,
        id_proof_document=payload.id_proof_document,
        bank_account_holder=payload.bank_account_holder,
        bank_account_number=payload.bank_account_number,
        bank_ifsc=payload.bank_ifsc,
        status=RestaurantStatus.PENDING,
        is_active=True,
        accepting_orders=False,
    )
    db.add(restaurant)
    db.commit()
    db.refresh(owner)

    token = create_access_token({"sub": str(owner.id), "role": owner.role})
    return TokenResponse(access_token=token, user=UserOut.model_validate(owner))


@router.get("/status", response_model=RestaurantOwnerOut)
def application_status(db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = db.query(Restaurant).filter(Restaurant.owner_user_id == user.id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No application found for this account")
    return restaurant


@router.put("/resubmit", response_model=RestaurantOwnerOut)
def resubmit_application(payload: RestaurantResubmit, db: Session = Depends(get_db), user: User = Depends(require_restaurant_owner)):
    restaurant = db.query(Restaurant).filter(Restaurant.owner_user_id == user.id).first()
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No application found for this account")
    if restaurant.status not in (RestaurantStatus.REJECTED, RestaurantStatus.NEEDS_INFO):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only a rejected or needs-info application can be resubmitted")

    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(restaurant, key, value)

    restaurant.status = RestaurantStatus.PENDING
    restaurant.rejection_reason = None
    db.commit()
    db.refresh(restaurant)
    return restaurant
