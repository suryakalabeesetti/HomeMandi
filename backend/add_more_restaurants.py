"""
Adds 4 more demo restaurants to each of the 11 existing cuisine categories, so selecting
any single cuisine filter on the Restaurants page shows a full page instead of just the one
original restaurant. Non-destructive, like add_restaurants.py - matches by slug, so it's
always safe to re-run and never touches existing restaurants, users, orders or other data.

Run with:  python add_more_restaurants.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app import models  # noqa: F401
from app.seed_data import NEW_CUISINE_RESTAURANTS, create_restaurant


def run():
    db = SessionLocal()
    added = 0
    skipped = 0
    try:
        for cfg in NEW_CUISINE_RESTAURANTS:
            restaurant, created = create_restaurant(db, cfg)
            if created:
                db.commit()
                added += 1
                print(f"  Added: {cfg['name']} ({cfg['cuisine']}, {cfg['city']}) - owner login: {cfg['owner'][1]} / Owner@123")
            else:
                db.rollback()
                skipped += 1
                print(f"  Already exists, skipped: {cfg['name']} ({cfg['city']})")
        print(f"\nDone. Added {added}, skipped {skipped} (already existed). Existing data was left untouched.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
