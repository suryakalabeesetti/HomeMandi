from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.settings import PlatformSetting

DEFAULTS = {
    "commission_percent": "10",
    "delivery_fee": "40",
    "thali_deposit_per_container": "49",
    "min_order_amount_default": "150",
    "loyalty_points_per_rupee": "0.05",  # 1 point per 20 rupees spent, roughly
}

DESCRIPTIONS = {
    "commission_percent": "Platform commission percentage charged to restaurants per order",
    "delivery_fee": "Flat delivery fee applied per order (INR)",
    "thali_deposit_per_container": "Refundable deposit per reusable steel thali container (INR)",
    "min_order_amount_default": "Default minimum order amount for new restaurants (INR)",
    "loyalty_points_per_rupee": "Loyalty points earned per rupee spent on a delivered order",
}


def ensure_defaults(db: Session) -> None:
    existing = {s.key for s in db.query(PlatformSetting).all()}
    for key, value in DEFAULTS.items():
        if key not in existing:
            db.add(PlatformSetting(key=key, value=value, description=DESCRIPTIONS.get(key)))
    db.commit()


def get_setting(db: Session, key: str) -> str:
    setting = db.query(PlatformSetting).filter(PlatformSetting.key == key).first()
    if setting:
        return setting.value
    return DEFAULTS[key]


def get_setting_decimal(db: Session, key: str) -> Decimal:
    return Decimal(get_setting(db, key))


def set_setting(db: Session, key: str, value: str) -> PlatformSetting:
    setting = db.query(PlatformSetting).filter(PlatformSetting.key == key).first()
    if not setting:
        setting = PlatformSetting(key=key, value=value, description=DESCRIPTIONS.get(key))
        db.add(setting)
    else:
        setting.value = value
    db.commit()
    db.refresh(setting)
    return setting
