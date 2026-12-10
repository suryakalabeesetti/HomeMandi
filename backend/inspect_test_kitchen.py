"""One-off read-only inspection: find Supabase Test Kitchen and every record that
references it, so a safe removal/deactivation decision can be made. Not part of the
running application - run once, then discard."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem, MenuCategory, MenuPriceHistory
from app.models.order import Order, OrderItem
from app.models.review import RestaurantReview
from app.models.offer import RestaurantOffer
from app.models.container import IssuedContainer, ReturnRequest
from app.models.support import SupportRequest
from app.models.user import User

db = SessionLocal()

candidates = db.query(Restaurant).filter(Restaurant.name.ilike("%Supabase Test Kitchen%")).all()
print("=== Matching restaurants ===")
for r in candidates:
    print(f"id={r.id} name={r.name!r} slug={r.slug} status={r.status} is_active={r.is_active} owner_user_id={r.owner_user_id} city={r.city}")

if not candidates:
    print("No restaurant named 'Supabase Test Kitchen' found.")
    sys.exit(0)

rid = candidates[0].id
owner_id = candidates[0].owner_user_id

print(f"\n=== Menu items for restaurant {rid} ===")
items = db.query(MenuItem).filter(MenuItem.restaurant_id == rid).all()
for i in items:
    print(f"  item_id={i.id} name={i.name!r} price={i.price} category_id={i.category_id} is_available={i.is_available}")
item_ids = [i.id for i in items]

print(f"\n=== Menu categories for restaurant {rid} ===")
cats = db.query(MenuCategory).filter(MenuCategory.restaurant_id == rid).all()
for c in cats:
    print(f"  cat_id={c.id} name={c.name!r}")

print(f"\n=== Orders referencing restaurant {rid} ===")
orders = db.query(Order).filter(Order.restaurant_id == rid).all()
for o in orders:
    print(f"  order_id={o.id} status={o.status} customer_id={o.customer_id} total={o.total_amount if hasattr(o, 'total_amount') else '?'}")
order_ids = [o.id for o in orders]

print(f"\n=== OrderItems referencing these menu items ===")
if item_ids:
    oitems = db.query(OrderItem).filter(OrderItem.menu_item_id.in_(item_ids)).all()
    for oi in oitems:
        print(f"  order_item_id={oi.id} order_id={oi.order_id} menu_item_id={oi.menu_item_id}")
else:
    oitems = []

print(f"\n=== MenuPriceHistory for restaurant {rid} ===")
hist = db.query(MenuPriceHistory).filter(MenuPriceHistory.restaurant_id == rid).all()
for h in hist:
    print(f"  hist_id={h.id} menu_item_id={h.menu_item_id}")

print(f"\n=== Reviews for restaurant {rid} ===")
reviews = db.query(RestaurantReview).filter(RestaurantReview.restaurant_id == rid).all()
for rv in reviews:
    print(f"  review_id={rv.id} customer_id={rv.customer_id}")

print(f"\n=== Offers for restaurant {rid} ===")
offers = db.query(RestaurantOffer).filter(RestaurantOffer.restaurant_id == rid).all()
for of in offers:
    print(f"  offer_id={of.id}")

print(f"\n=== IssuedContainers for restaurant {rid} ===")
conts = db.query(IssuedContainer).filter(IssuedContainer.restaurant_id == rid).all()
for c in conts:
    print(f"  container_id={c.id} order_id={c.order_id if hasattr(c, 'order_id') else '?'}")
cont_ids = [c.id for c in conts]

print(f"\n=== ReturnRequests for restaurant {rid} ===")
rets = db.query(ReturnRequest).filter(ReturnRequest.restaurant_id == rid).all()
for rr in rets:
    print(f"  return_id={rr.id}")

print(f"\n=== SupportRequests referencing restaurant {rid} ===")
tix = db.query(SupportRequest).filter(SupportRequest.restaurant_id == rid).all()
for t in tix:
    print(f"  ticket_id={t.id}")

print(f"\n=== Owner user (id={owner_id}) ===")
owner = db.query(User).filter(User.id == owner_id).first()
if owner:
    print(f"  user_id={owner.id} email={owner.email} role={owner.role}")
    # does this user own any other restaurant, or have other activity, that would make deleting the user unsafe?
    other_restaurants = db.query(Restaurant).filter(Restaurant.owner_user_id == owner_id, Restaurant.id != rid).all()
    print(f"  owns {len(other_restaurants)} other restaurant(s)")

db.close()
