"""
Seed script for Home Mandi demo data. Works against SQLite (default) or against whatever
PostgreSQL/Supabase database DATABASE_URL points at.

Creates (skipping anything that already exists, matched by email/code/slug):
- 1 admin account
- 1 demo customer account
- 11 fictional restaurants (7 in Hyderabad/Secunderabad + 4 in Andhra Pradesh coastal
  cities: Visakhapatnam, Srikakulam, Rajahmundry, Kakinada), each with its own owner login and menu
- A handful of demo coupons
- Platform settings (commission %, delivery fee, thali deposit, etc.)

Default run is NON-DESTRUCTIVE and safe to re-run any number of times - it only adds what's
missing. To wipe and recreate everything from scratch instead, pass --reset (this is blocked
outright when ENVIRONMENT=production, to avoid ever dropping a live/shared database by accident).

Run with:   python seed.py
Reset with: python seed.py --reset
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta, timezone

from app.config import settings
from app.database import Base, engine, SessionLocal
from app import models  # noqa: F401
from app.auth import hash_password
from app.models.user import User, Address
from app.models.coupon import Coupon
from app.models.container import ContainerType
from app.constants import Role
from app.services.settings_service import ensure_defaults
from app.seed_data import RESTAURANTS, ANDHRA_RESTAURANTS, COUPONS, create_restaurant


def _confirm_reset() -> bool:
    if settings.ENVIRONMENT == "production":
        print("Refusing --reset: ENVIRONMENT=production. This looks like a live database - "
              "a destructive reset is not allowed here under any circumstance.")
        return False
    if os.getenv("CONFIRM_RESET") == "yes":
        return True
    answer = input(
        "This will DROP every table and all data in the database at this DATABASE_URL, "
        "then recreate it from scratch. Type RESET to continue: "
    )
    return answer.strip() == "RESET"


def _get_or_create_user(db, email, full_name, phone, password, role) -> tuple[User, bool]:
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        return existing, False
    user = User(full_name=full_name, email=email, phone=phone, password_hash=hash_password(password), role=role)
    db.add(user)
    db.flush()
    return user, True


def run(reset: bool = False):
    if reset:
        if not _confirm_reset():
            print("Aborted - no changes made.")
            return
        print("Dropping and recreating all tables...")
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        ensure_defaults(db)

        if not db.query(ContainerType).filter(ContainerType.name == "Royal Steel Thali").first():
            db.add(ContainerType(name="Royal Steel Thali", deposit_amount=49))

        admin, admin_created = _get_or_create_user(
            db, "admin@homemandi.demo", "Home Mandi Admin", "9999999999", "Admin@123", Role.ADMIN,
        )
        print(f"  {'Created' if admin_created else 'Already exists'}: admin@homemandi.demo")

        customer, customer_created = _get_or_create_user(
            db, "customer@homemandi.demo", "Asha Kumar", "9888888888", "Customer@123", Role.CUSTOMER,
        )
        print(f"  {'Created' if customer_created else 'Already exists'}: customer@homemandi.demo")

        if customer_created and not db.query(Address).filter(Address.user_id == customer.id).first():
            db.add(Address(
                user_id=customer.id, label="Home", full_name="Asha Kumar", phone="9888888888",
                line1="12-3-45, Street No. 7, Dilsukhnagar", city="Hyderabad", postal_code="500060", is_default=True,
            ))

        for cfg in RESTAURANTS + ANDHRA_RESTAURANTS:
            restaurant, created = create_restaurant(db, cfg)
            print(f"  {'Seeded' if created else 'Already exists'}: {cfg['name']} ({cfg['city']}) - owner login: {cfg['owner'][1]} / Owner@123")

        for c in COUPONS:
            if db.query(Coupon).filter(Coupon.code == c["code"]).first():
                continue
            db.add(Coupon(
                code=c["code"],
                discount_type=c["discount_type"],
                discount_value=c["discount_value"],
                min_order_amount=c["min_order_amount"],
                max_discount_amount=c["max_discount_amount"],
                usage_limit=c["usage_limit"],
                expiry_date=datetime.now(timezone.utc) + timedelta(days=180),
                is_active=True,
            ))

        db.commit()
        print("\nSeed complete.")
        print("Admin login:    admin@homemandi.demo / Admin@123")
        print("Customer login: customer@homemandi.demo / Customer@123")
        print("All restaurant owner passwords: Owner@123")
        print("\nChange these passwords before exposing the admin portal publicly.")
    finally:
        db.close()


if __name__ == "__main__":
    run(reset="--reset" in sys.argv)
