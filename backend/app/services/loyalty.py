from decimal import Decimal, ROUND_DOWN
from sqlalchemy.orm import Session

from app.models.loyalty import LoyaltyAccount, LoyaltyTransaction
from app.services.settings_service import get_setting_decimal


def get_or_create_account(db: Session, user_id: int) -> LoyaltyAccount:
    account = db.query(LoyaltyAccount).filter(LoyaltyAccount.user_id == user_id).first()
    if not account:
        account = LoyaltyAccount(user_id=user_id, points_balance=0)
        db.add(account)
        db.commit()
        db.refresh(account)
    return account


def award_points_for_order(db: Session, user_id: int, order_id: int, amount_spent: Decimal) -> int:
    """Awards loyalty points once per order. Prevents duplicate credit via the unique order_id constraint."""
    existing = db.query(LoyaltyTransaction).filter(LoyaltyTransaction.order_id == order_id).first()
    if existing:
        return 0

    account = get_or_create_account(db, user_id)
    rate = get_setting_decimal(db, "loyalty_points_per_rupee")
    points = int((amount_spent * rate).to_integral_value(rounding=ROUND_DOWN))
    if points <= 0:
        return 0

    account.points_balance += points
    db.add(LoyaltyTransaction(
        loyalty_account_id=account.id,
        order_id=order_id,
        points=points,
        type="earned",
        description=f"Order #{order_id} delivered",
    ))
    db.commit()
    return points
