"""
Shared demo data + restaurant-creation helper used by both seed.py (full reset)
and add_restaurants.py (incremental, non-destructive addition).
"""
from app.auth import hash_password
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.menu import MenuCategory, MenuItem
from app.constants import Role, RestaurantStatus

IMG = {
    "mandi1": "https://images.unsplash.com/photo-1599043513900-ed6fe01d3833?w=800&q=80",
    "mandi2": "https://images.unsplash.com/photo-1633945274309-2a414724c1b3?w=800&q=80",
    "mandi3": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=800&q=80",
    "biryani": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=800&q=80",
    "kebab": "https://images.unsplash.com/photo-1603360946369-dc9bb6258143?w=800&q=80",
    "grilled_chicken": "https://images.unsplash.com/photo-1532550907401-a500c9a57435?w=800&q=80",
    "roasted_chicken": "https://images.unsplash.com/photo-1626082927389-6a07ce45cd2c?w=800&q=80",
    "mutton_curry": "https://images.unsplash.com/photo-1545247181-516773cae754?w=800&q=80",
    "rice_platter": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=800&q=80",
    "salad": "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=800&q=80",
    "soup": "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=800&q=80",
    "soda": "https://images.unsplash.com/photo-1554866585-cd94860890b7?w=800&q=80",
    "lassi": "https://images.unsplash.com/photo-1626200926749-2dd863f8b5ae?w=800&q=80",
    "tea": "https://images.unsplash.com/photo-1597318181409-cf64d0b5d8a2?w=800&q=80",
    "combo": "https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=800&q=80",
    "family_platter": "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=800&q=80",
    "cover1": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1200&q=80",
    "cover2": "https://images.unsplash.com/photo-1555126634-323283e090fa?w=1200&q=80",
    "cover3": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=1200&q=80",
    "cover4": "https://images.unsplash.com/photo-1600891964092-4316c288032e?w=1200&q=80",
    "cover5": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=1200&q=80",
    "cover6": "https://images.unsplash.com/photo-1517036753-7cb2c1a3395f?w=1200&q=80",
    "cover7": "https://images.unsplash.com/photo-1476224203421-9ac39bcb3327?w=1200&q=80",
    "cover8": "https://images.unsplash.com/photo-1552566626-52f8b828add9?w=1200&q=80",
    "cover9": "https://images.unsplash.com/photo-1544025162-d76694265947?w=1200&q=80",
    "cover10": "https://images.unsplash.com/photo-1559339352-11d035aa65de?w=1200&q=80",
    "cover11": "https://images.unsplash.com/photo-1551504734-5ee1c4a1479b?w=1200&q=80",
}

RESTAURANTS = [
    {
        "owner": ("Imran Sheikh", "owner.royalmandi@homemandi.demo", "9000000001"),
        "name": "Royal Mandi House",
        "cuisine": "Yemeni & Arabic Mandi",
        "description": "Slow-smoked mandi cooked the traditional way in an underground oven, served with tangy daqoos sauce.",
        "address": "14 Banjara Hills Road, Near Clock Tower",
        "city": "Hyderabad",
        "cover": IMG["cover1"],
        "rating": 4.6,
        "prep": 35,
        "min_order": 199,
    },
    {
        "owner": ("Fatima Noor", "owner.arabiannights@homemandi.demo", "9000000002"),
        "name": "Arabian Nights Mandi",
        "cuisine": "Arabic Mandi & Grills",
        "description": "Authentic Arabian dining with charcoal-grilled meats and fragrant saffron rice.",
        "address": "22 Jubilee Hills Main Road",
        "city": "Hyderabad",
        "cover": IMG["cover2"],
        "rating": 4.4,
        "prep": 30,
        "min_order": 199,
    },
    {
        "owner": ("Abdul Kareem", "owner.mandimahal@homemandi.demo", "9000000003"),
        "name": "Mandi Mahal",
        "cuisine": "Mandi & Biryani",
        "description": "A royal spread of mandi, biryani and kebabs, plated the way it is served in Yemen.",
        "address": "8 MG Road, Secunderabad",
        "city": "Secunderabad",
        "cover": IMG["cover3"],
        "rating": 4.3,
        "prep": 40,
        "min_order": 249,
    },
    {
        "owner": ("Salma Begum", "owner.desertspice@homemandi.demo", "9000000004"),
        "name": "Desert Spice Mandi",
        "cuisine": "Mandi & Middle Eastern",
        "description": "Bold spices, tender meats and a warm desert-inspired dining experience.",
        "address": "45 Himayath Nagar",
        "city": "Hyderabad",
        "cover": IMG["cover4"],
        "rating": 4.5,
        "prep": 32,
        "min_order": 199,
    },
    {
        "owner": ("Yusuf Ali", "owner.sultansmandi@homemandi.demo", "9000000005"),
        "name": "Sultan's Mandi Court",
        "cuisine": "Royal Mandi",
        "description": "A regal mandi experience fit for a sultan - rich, aromatic and generously portioned.",
        "address": "101 Tolichowki Main Road",
        "city": "Hyderabad",
        "cover": IMG["cover5"],
        "rating": 4.7,
        "prep": 38,
        "min_order": 249,
    },
    {
        "owner": ("Ruqayya Khatoon", "owner.oldcitymandi@homemandi.demo", "9000000006"),
        "name": "Old City Mandi Junction",
        "cuisine": "Hyderabadi-Mandi Fusion",
        "description": "Old city flavours meet traditional mandi - a local favourite for over a decade.",
        "address": "7 Charminar Lane",
        "city": "Hyderabad",
        "cover": IMG["cover6"],
        "rating": 4.2,
        "prep": 28,
        "min_order": 149,
    },
    {
        "owner": ("Hamid Raza", "owner.alnoormandi@homemandi.demo", "9000000007"),
        "name": "Al Noor Mandi",
        "cuisine": "Mandi & Shawarma",
        "description": "Light on oil, heavy on flavour - Al Noor's mandi is a weekday favourite across the city.",
        "address": "33 Mehdipatnam Circle",
        "city": "Hyderabad",
        "cover": IMG["cover7"],
        "rating": 4.1,
        "prep": 25,
        "min_order": 149,
    },
]

# Popular Andhra Pradesh coastal cities, added so customers in these locations can be served too.
ANDHRA_RESTAURANTS = [
    {
        "owner": ("Lakshmi Prasanna", "owner.vizagmandibay@homemandi.demo", "9000000008"),
        "name": "Vizag Mandi Bay",
        "cuisine": "Mandi & Seafood Grills",
        "description": "Beachside-style mandi with a coastal Andhra twist - grilled seafood sides and fiery chutneys.",
        "address": "RK Beach Road, Near Kali Temple",
        "city": "Visakhapatnam",
        "cover": IMG["cover8"],
        "rating": 4.5,
        "prep": 33,
        "min_order": 199,
    },
    {
        "owner": ("Venkata Ramana", "owner.uddanammandi@homemandi.demo", "9000000009"),
        "name": "Uddanam Mandi House",
        "cuisine": "Mandi & Andhra Coastal",
        "description": "Srikakulam's favourite mandi spot, known for its fiery Andhra-style pickles served on the side.",
        "address": "Jagannadhapuram Main Road",
        "city": "Srikakulam",
        "cover": IMG["cover9"],
        "rating": 4.2,
        "prep": 30,
        "min_order": 149,
    },
    {
        "owner": ("Satyanarayana Raju", "owner.godavarimandi@homemandi.demo", "9000000010"),
        "name": "Godavari Mandi Mahal",
        "cuisine": "Mandi & Andhra Specials",
        "description": "A Rajahmundry institution - river-side dining vibes with generously spiced mandi platters.",
        "address": "Danavaipeta Main Road",
        "city": "Rajahmundry",
        "cover": IMG["cover10"],
        "rating": 4.4,
        "prep": 34,
        "min_order": 199,
    },
    {
        "owner": ("Kavitha Devi", "owner.kakinadamandi@homemandi.demo", "9000000011"),
        "name": "Kakinada Coastal Mandi",
        "cuisine": "Mandi & Konaseema Flavours",
        "description": "Konaseema-inspired sides paired with slow-cooked mandi, a Kakinada favourite for family dinners.",
        "address": "Main Road, Near Kakinada Port",
        "city": "Kakinada",
        "cover": IMG["cover11"],
        "rating": 4.3,
        "prep": 31,
        "min_order": 149,
    },
]

MENU_TEMPLATE = [
    ("Chicken Mandi", "Chicken Mandi", "Smoked chicken over fragrant mandi rice with daqoos sauce.", 249, True, False, IMG["mandi1"], "Regular (serves 1)"),
    ("Mutton Mandi", "Mutton Mandi", "Tender mutton pieces slow-cooked and served over spiced mandi rice.", 349, True, False, IMG["mandi2"], "Regular (serves 1)"),
    ("Special Mandi", "Special Mandi", "Our signature mandi with a mix of chicken and roasted nuts, topped with crispy onions.", 299, True, False, IMG["mandi3"], "Regular (serves 1)"),
    ("Family Mandi Platter", "Family Mandi", "A generous family-size mandi platter - serves 3 to 4 people.", 899, True, False, IMG["family_platter"], "Family (serves 3-4)"),
    ("Chicken Kebab Starter", "Starters", "Char-grilled chicken kebabs served with mint chutney.", 179, True, False, IMG["kebab"], "Starter (6 pcs)"),
    ("Mandi Soup", "Starters", "Light, spiced soup traditionally served before the main mandi course.", 99, True, True, IMG["soup"], "Bowl"),
    ("Grilled Chicken Combo", "Combos", "Grilled chicken, rice and salad - a complete meal in one box.", 229, True, False, IMG["combo"], "Combo (serves 1)"),
    ("Roasted Chicken Mandi", "Chicken Mandi", "Whole roasted chicken over mandi rice with a smoky finish.", 279, True, False, IMG["roasted_chicken"], "Regular (serves 1)"),
    ("Mutton Curry Mandi", "Mutton Mandi", "Mutton curry mandi with extra gravy for those who love it saucy.", 369, True, False, IMG["mutton_curry"], "Regular (serves 1)"),
    ("Arabic Salad", "Starters", "Fresh cucumber, tomato and onion salad with a lemon-olive oil dressing.", 89, True, True, IMG["salad"], "Bowl"),
    ("Mint Lassi", "Beverages", "Chilled yogurt-based mint lassi.", 69, True, True, IMG["lassi"], "Glass"),
    ("Arabic Tea", "Beverages", "Fragrant cardamom-spiced Arabic tea.", 49, True, True, IMG["tea"], "Cup"),
    ("Soft Drink", "Beverages", "Chilled soft drink (assorted flavours).", 49, True, True, IMG["soda"], "330ml"),
    ("Rice Platter", "Combos", "Spiced rice platter with grilled vegetables and raita.", 189, False, True, IMG["rice_platter"], "Regular (serves 1)"),
]

COUPONS = [
    {"code": "WELCOME50", "discount_type": "flat", "discount_value": 50, "min_order_amount": 299, "max_discount_amount": None, "usage_limit": 500},
    {"code": "MANDI10", "discount_type": "percent", "discount_value": 10, "min_order_amount": 399, "max_discount_amount": 100, "usage_limit": None},
    {"code": "ROYAL20", "discount_type": "percent", "discount_value": 20, "min_order_amount": 599, "max_discount_amount": 150, "usage_limit": 200},
]


def create_restaurant(db, cfg) -> tuple[Restaurant, bool]:
    """Creates a restaurant + owner + menu from a config dict. Returns (restaurant, created).
    If a restaurant with the same slug already exists, it is returned unchanged with created=False -
    this makes the function safe to call repeatedly without duplicating data."""
    slug = cfg["name"].lower().replace(" ", "-").replace("'", "")
    existing = db.query(Restaurant).filter(Restaurant.slug == slug).first()
    if existing:
        return existing, False

    owner_name, owner_email, owner_phone = cfg["owner"]
    owner = db.query(User).filter(User.email == owner_email).first()
    if not owner:
        owner = User(
            full_name=owner_name,
            email=owner_email,
            phone=owner_phone,
            password_hash=hash_password("Owner@123"),
            role=Role.RESTAURANT_OWNER,
        )
        db.add(owner)
        db.flush()

    restaurant = Restaurant(
        owner_user_id=owner.id,
        name=cfg["name"],
        slug=slug,
        description=cfg["description"],
        cuisine=cfg["cuisine"],
        cover_image=cfg["cover"],
        address=cfg["address"],
        city=cfg["city"],
        rating=cfg["rating"],
        prep_time_minutes=cfg["prep"],
        opening_time="10:00",
        closing_time="23:30",
        is_open=True,
        delivery_available=True,
        min_order_amount=cfg["min_order"],
        status=RestaurantStatus.APPROVED,
        is_active=True,
        accepting_orders=True,
        onboarding_completed=True,
        commission_acknowledged=True,
        thali_policy_acknowledged=True,
    )
    db.add(restaurant)
    db.flush()

    category_map = {}
    for name, category_name, description, price, is_veg_flag, is_beverage_veg, image, serving_size in MENU_TEMPLATE:
        if category_name not in category_map:
            cat = MenuCategory(restaurant_id=restaurant.id, name=category_name, sort_order=len(category_map))
            db.add(cat)
            db.flush()
            category_map[category_name] = cat.id

        is_veg = is_beverage_veg if category_name in ("Beverages", "Starters", "Combos") else False
        if category_name == "Combos" and name == "Rice Platter":
            is_veg = True

        db.add(MenuItem(
            restaurant_id=restaurant.id,
            category_id=category_map[category_name],
            name=name,
            description=description,
            image=image,
            price=price,
            is_veg=is_veg,
            is_available=True,
            serving_size=serving_size,
            customization_options="Extra spicy,Less spicy,No onion" if "Mandi" in category_name else None,
        ))

    return restaurant, True
