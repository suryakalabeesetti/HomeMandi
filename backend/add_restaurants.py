"""
Adds the Andhra Pradesh coastal-city restaurants (Visakhapatnam, Srikakulam, Rajahmundry,
Kakinada) to an EXISTING Home Mandi database, without touching any other data - unlike
seed.py, this does not drop or reset anything. Safe to re-run: restaurants that already
exist (matched by slug) are skipped.

Run with:  python add_restaurants.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app import models  # noqa: F401
from app.seed_data import ANDHRA_RESTAURANTS, create_restaurant


def run():
    db = SessionLocal()
    try:
        for cfg in ANDHRA_RESTAURANTS:
            restaurant, created = create_restaurant(db, cfg)
            if created:
                db.commit()
                print(f"  Added: {cfg['name']} ({cfg['city']}) - owner login: {cfg['owner'][1]} / Owner@123")
            else:
                db.rollback()
                print(f"  Already exists, skipped: {cfg['name']} ({cfg['city']})")
        print("\nDone. Existing data (users, orders, etc.) was left untouched.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
