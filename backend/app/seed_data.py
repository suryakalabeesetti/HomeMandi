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
    # Local, optimized WebP assets served from frontend/public/images/ - preferred over
    # external URLs since they can't 404 or get rate-limited once deployed. Regenerate with
    # backend/fix_images.py if the source photos ever need to change.
    "mandi1": "/images/menu/chicken-mandi.webp",
    "mandi2": "/images/menu/mutton-mandi.webp",
    "mandi3": "/images/menu/special-mandi.webp",
    "kebab": "/images/menu/chicken-kebab-starter.webp",
    "roasted_chicken": "/images/menu/roasted-chicken-mandi.webp",
    "mutton_curry": "/images/menu/mutton-curry-mandi.webp",
    "rice_platter": "/images/menu/rice-platter.webp",
    "salad": "/images/menu/arabic-salad.webp",
    "soup": "/images/menu/mandi-soup.webp",
    "soda": "/images/menu/soft-drink.webp",
    "lassi": "/images/menu/mint-lassi.webp",
    "tea": "/images/menu/arabic-tea.webp",
    "combo": "/images/menu/grilled-chicken-combo.webp",
    "family_platter": "/images/menu/family-mandi-platter.webp",
    "cover1": "/images/restaurants/royal-mandi-house.webp",
    "cover2": "/images/restaurants/arabian-nights-mandi.webp",
    "cover3": "/images/restaurants/mandi-mahal.webp",
    "cover4": "/images/restaurants/desert-spice-mandi.webp",
    "cover5": "/images/restaurants/sultans-mandi-court.webp",
    "cover6": "/images/restaurants/old-city-mandi-junction.webp",
    "cover7": "/images/restaurants/al-noor-mandi.webp",
    "cover8": "/images/restaurants/vizag-mandi-bay.webp",
    "cover9": "/images/restaurants/uddanam-mandi-house.webp",
    "cover10": "/images/restaurants/godavari-mandi-mahal.webp",
    "cover11": "/images/restaurants/kakinada-coastal-mandi.webp",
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
