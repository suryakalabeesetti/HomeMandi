from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.loyalty import LoyaltyTransaction
from app.dependencies.auth import require_customer
from app.services.loyalty import get_or_create_account
from app.schemas.misc import LoyaltyOut

router = APIRouter(prefix="/api/loyalty", tags=["loyalty"])


@router.get("/mine", response_model=LoyaltyOut)
def my_loyalty(db: Session = Depends(get_db), user: User = Depends(require_customer)):
    account = get_or_create_account(db, user.id)
    transactions = (
        db.query(LoyaltyTransaction)
        .filter(LoyaltyTransaction.loyalty_account_id == account.id)
        .order_by(LoyaltyTransaction.id.desc())
        .all()
    )
    return LoyaltyOut(
        points_balance=account.points_balance,
        transactions=[
            {"id": t.id, "points": t.points, "type": t.type, "description": t.description, "created_at": t.created_at.isoformat()}
            for t in transactions
        ],
    )
