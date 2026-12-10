"""One-off script: retire the "Supabase Test Kitchen" restaurant (id 12) created during
E2E testing, without touching the real order/payment/loyalty/container/refund history
that references it.

Investigation (see inspect_test_kitchen.py output) showed:
  - order_id=1, payment, loyalty transaction, issued_container id=1 and return_request id=1
    all reference this restaurant / its "Cloud Chicken Mandi" menu item (id 155) - genuine
    history that must be preserved, so the restaurant itself CANNOT be safely hard-deleted
    (its FKs are NOT NULL / RESTRICT at the DB level). It is deactivated instead.
  - menu_item 155 "Cloud Chicken Mandi" is referenced by that order's order_item and by a
    price-history row - also preserved, but marked unavailable so it can never be ordered
    again.
  - menu_item 156 "Bad Item" (price -50.00, the negative-price validation test leftover) has
    NO order/price-history references at all, so it is safely hard-deleted.

Not part of the running application - run once, then discard."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem
from app.models.order import OrderItem
from app.models.menu import MenuPriceHistory

db = SessionLocal()

restaurant = db.query(Restaurant).filter(Restaurant.id == 12, Restaurant.name == "Supabase Test Kitchen").first()
if not restaurant:
    print("Restaurant 12 'Supabase Test Kitchen' not found - nothing to do.")
    sys.exit(0)

cloud_chicken = db.query(MenuItem).filter(MenuItem.id == 155, MenuItem.restaurant_id == 12).first()
bad_item = db.query(MenuItem).filter(MenuItem.id == 156, MenuItem.restaurant_id == 12).first()

# Safety re-check immediately before acting, in case anything changed since inspection.
assert not db.query(OrderItem).filter(OrderItem.menu_item_id == 156).count(), "Bad Item has order history - aborting"
assert not db.query(MenuPriceHistory).filter(MenuPriceHistory.menu_item_id == 156).count(), "Bad Item has price history - aborting"

print(f"Deactivating restaurant id={restaurant.id} name={restaurant.name!r} (was is_active={restaurant.is_active})")
restaurant.is_active = False
restaurant.is_open = False
restaurant.accepting_orders = False

if cloud_chicken:
    print(f"Marking menu_item id={cloud_chicken.id} name={cloud_chicken.name!r} unavailable (has real order history - not deleted)")
    cloud_chicken.is_available = False

if bad_item:
    print(f"Deleting menu_item id={bad_item.id} name={bad_item.name!r} (no order/price history references)")
    db.delete(bad_item)

db.commit()
print("Done.")

# Verify
db.refresh(restaurant)
print(f"\nVerify: restaurant.is_active={restaurant.is_active} is_open={restaurant.is_open} accepting_orders={restaurant.accepting_orders}")
remaining_items = db.query(MenuItem).filter(MenuItem.restaurant_id == 12).all()
for i in remaining_items:
    print(f"  remaining item: id={i.id} name={i.name!r} is_available={i.is_available}")

db.close()
