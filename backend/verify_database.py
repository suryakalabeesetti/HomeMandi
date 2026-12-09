"""
Database connection & readiness check for Home Mandi.

Confirms:
- The configured DATABASE_URL is reachable.
- Whether it's actually PostgreSQL (vs. still-default SQLite).
- The expected application tables exist.
- Demo data is present (non-zero row counts in key tables).
- A SQLAlchemy session can both read and write (the write is done inside a transaction
  that is always rolled back, so this never leaves any trace in the database).

Never prints the DATABASE_URL, password, or any other credential - only a masked host/db name.

Run with:  python verify_database.py
"""
import sys
import os
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text, inspect

from app.config import settings
from app.database import engine, SessionLocal
from app import models  # noqa: F401

EXPECTED_TABLES = [
    "users", "addresses", "restaurants", "menu_categories", "menu_items", "menu_price_history",
    "coupons", "coupon_usages", "restaurant_offers", "restaurant_reviews",
    "container_types", "issued_containers", "return_requests",
    "orders", "order_items", "payments", "refunds",
    "loyalty_accounts", "loyalty_transactions",
    "notifications", "support_requests", "platform_settings", "admin_audit_logs",
]


def masked_target() -> str:
    if settings.DATABASE_URL.startswith("sqlite"):
        return f"sqlite ({settings.DATABASE_URL.split('///')[-1]})"
    parts = urlsplit(settings.DATABASE_URL)
    host = parts.hostname or "?"
    db = (parts.path or "").lstrip("/")
    return f"postgresql host={host} db={db} (credentials hidden)"


def main() -> int:
    print(f"Target database: {masked_target()}")
    print(f"ENVIRONMENT:     {settings.ENVIRONMENT}")
    print(f"Using Postgres:  {settings.is_postgres}\n")

    ok = True

    # 1. Basic connectivity
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("[PASS] Connection successful")
    except Exception as e:
        print(f"[FAIL] Could not connect: {type(e).__name__}: {e}")
        return 1

    # 2. Expected tables exist
    inspector = inspect(engine)
    existing = set(inspector.get_table_names())
    missing = [t for t in EXPECTED_TABLES if t not in existing]
    if missing:
        print(f"[FAIL] Missing tables: {missing}")
        print("        Run the backend once (it calls Base.metadata.create_all on startup) "
              "or `python seed.py` to create them.")
        ok = False
    else:
        print(f"[PASS] All {len(EXPECTED_TABLES)} expected tables exist")

    # 3. Demo data present + read works
    db = SessionLocal()
    try:
        from app.models.user import User
        from app.models.restaurant import Restaurant

        user_count = db.query(User).count()
        restaurant_count = db.query(Restaurant).count()
        print(f"[INFO] users={user_count}  restaurants={restaurant_count}")
        if user_count == 0 or restaurant_count == 0:
            print("[WARN] No demo data found yet - run `python seed.py` to populate it.")
        else:
            print("[PASS] Demo data present, read query succeeded")

        # 4. Write works (inside a transaction that is always rolled back - no side effects)
        from app.models.settings import PlatformSetting
        probe_key = "__verify_database_probe__"
        db.add(PlatformSetting(key=probe_key, value="1", description="temporary write-test row"))
        db.flush()
        found = db.query(PlatformSetting).filter(PlatformSetting.key == probe_key).first()
        db.rollback()
        still_there = db.query(PlatformSetting).filter(PlatformSetting.key == probe_key).first()
        if found and not still_there:
            print("[PASS] Write + rollback succeeded (session read-your-own-write, then cleanly discarded)")
        else:
            print("[FAIL] Write test did not behave as expected")
            ok = False
    except Exception as e:
        print(f"[FAIL] Read/write check failed: {type(e).__name__}: {e}")
        ok = False
    finally:
        db.close()

    print("\nOverall:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
