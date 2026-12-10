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

    # New demo-restaurant covers + specialty-dish photos, added to give every cuisine
    # category more than one restaurant. Sourced from Wikimedia Commons (see CREDITS.md) via
    # backend/fetch_new_images.py - regenerate with that script if the set ever needs to change.
    "cover_zamzam": "/images/restaurants/cover-zamzam-yemeni-mandi.webp",
    "cover_sanaa": "/images/restaurants/cover-sanaa-royal-mandi.webp",
    "cover_taiz": "/images/restaurants/cover-taiz-mandi-express.webp",
    "cover_yemendelight": "/images/restaurants/cover-yemen-delight-mandi.webp",
    "cover_goldengrill": "/images/restaurants/cover-golden-grill-arabia.webp",
    "cover_albait": "/images/restaurants/cover-albait-arabic-grills.webp",
    "cover_oasis": "/images/restaurants/cover-oasis-mandi-grill.webp",
    "cover_habibi": "/images/restaurants/cover-habibi-grill-junction.webp",
    "cover_hydbiryani": "/images/restaurants/cover-hyderabad-biryani-mandi.webp",
    "cover_paradise": "/images/restaurants/cover-paradise-mandi-biryani.webp",
    "cover_nizams": "/images/restaurants/cover-nizams-mandi-biryani.webp",
    "cover_charminar": "/images/restaurants/cover-charminar-biryani-mandi.webp",
    "cover_levant": "/images/restaurants/cover-levant-spice-kitchen.webp",
    "cover_beirutnights": "/images/restaurants/cover-beirut-nights-mandi.webp",
    "cover_casbah": "/images/restaurants/cover-casbah-mandi-house.webp",
    "cover_spicetrail": "/images/restaurants/cover-arabian-spice-trail.webp",
    "cover_nawabs": "/images/restaurants/cover-nawabs-royal-mandi.webp",
    "cover_maharaja": "/images/restaurants/cover-maharaja-mandi-palace.webp",
    "cover_imperial": "/images/restaurants/cover-imperial-mandi-darbar.webp",
    "cover_shahi": "/images/restaurants/cover-shahi-mandi-house.webp",
    "cover_deccan": "/images/restaurants/cover-deccan-mandi-fusion.webp",
    "cover_golconda": "/images/restaurants/cover-golconda-mandi-bites.webp",
    "cover_chowmahalla": "/images/restaurants/cover-chowmahalla-mandi-corner.webp",
    "cover_begumbazaar": "/images/restaurants/cover-begumbazaar-mandi-house.webp",
    "cover_shawarmastreet": "/images/restaurants/cover-shawarma-street-mandi.webp",
    "cover_alfaisal": "/images/restaurants/cover-alfaisal-shawarma-house.webp",
    "cover_beirutshawarma": "/images/restaurants/cover-beirut-shawarma-corner.webp",
    "cover_noorshawarma": "/images/restaurants/cover-noor-shawarma-mandi.webp",
    "cover_bayview": "/images/restaurants/cover-bayview-seafood-mandi.webp",
    "cover_coastalcatch": "/images/restaurants/cover-coastal-catch-mandi.webp",
    "cover_fishermans": "/images/restaurants/cover-fishermans-mandi-grill.webp",
    "cover_bluewave": "/images/restaurants/cover-bluewave-mandi-grill.webp",
    "cover_srikakulamcoastal": "/images/restaurants/cover-srikakulam-coastal-mandi.webp",
    "cover_konaseemacatch": "/images/restaurants/cover-konaseema-catch-mandi.webp",
    "cover_bheemili": "/images/restaurants/cover-bheemili-beach-mandi.webp",
    "cover_icchapuram": "/images/restaurants/cover-icchapuram-mandi-point.webp",
    "cover_godavaridelta": "/images/restaurants/cover-godavari-delta-mandi.webp",
    "cover_rajahmundryexpress": "/images/restaurants/cover-rajahmundry-mandi-express.webp",
    "cover_kovvur": "/images/restaurants/cover-kovvur-mandi-kitchen.webp",
    "cover_eastgodavari": "/images/restaurants/cover-eastgodavari-mandi-house.webp",
    "cover_amalapuram": "/images/restaurants/cover-amalapuram-mandi-house.webp",
    "cover_konaseemadelta": "/images/restaurants/cover-konaseema-delta-mandi.webp",
    "cover_yanam": "/images/restaurants/cover-yanam-mandi-bay.webp",
    "cover_mummidivaram": "/images/restaurants/cover-mummidivaram-mandi-corner.webp",

    "shawarma_wrap": "/images/menu/shawarma-wrap.webp",
    "shawarma_plate": "/images/menu/shawarma-plate.webp",
    "hummus": "/images/menu/hummus.webp",
    "falafel": "/images/menu/falafel.webp",
    "mixed_grill": "/images/menu/mixed-grill.webp",
    "lamb_chops": "/images/menu/lamb-chops.webp",
    "kebab_platter_2": "/images/menu/kebab-platter-2.webp",
    "grilled_fish": "/images/menu/grilled-fish.webp",
    "prawns_curry": "/images/menu/prawns-curry.webp",
    "seafood_platter": "/images/menu/seafood-platter.webp",
    "hyderabadi_biryani": "/images/menu/hyderabadi-biryani.webp",
    "haleem": "/images/menu/haleem.webp",
    "chicken_65": "/images/menu/chicken-65.webp",
    "mirchi_salan": "/images/menu/mirchi-salan.webp",
    "gongura_mutton": "/images/menu/gongura-mutton.webp",
    "andhra_thali": "/images/menu/andhra-thali.webp",
    "royal_platter": "/images/menu/royal-platter.webp",
    "saffron_rice": "/images/menu/saffron-rice.webp",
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

# ---------------------------------------------------------------------------
# Cuisine-specific specialty items, appended to MENU_TEMPLATE for the new demo
# restaurants below so each cuisine category gets a menu that actually matches its
# theme, instead of every restaurant selling an identical menu. New categories (e.g.
# "Grills", "Shawarma", "Seafood Specials") are non-veg by construction - the shared
# create_restaurant() veg-detection logic only reads the veg flag for "Beverages",
# "Starters" and "Combos", so genuinely vegetarian specialty items are placed there.
# ---------------------------------------------------------------------------
SPECIALTY_YEMENI_ARABIC = [
    ("Lamb Mandi", "Lamb Mandi", "Tender lamb slow-cooked and served over fragrant mandi rice.", 399, True, False, IMG["lamb_chops"], "Regular (serves 1)"),
    ("Saffron Rice Side", "Combos", "Fragrant saffron-infused rice, a classic Yemeni side.", 99, False, True, IMG["saffron_rice"], "Bowl"),
]
SPECIALTY_ARABIC_GRILLS = [
    ("Mixed Grill Platter", "Grills", "A hearty mix of grilled chicken, lamb and kofta.", 449, True, False, IMG["mixed_grill"], "Platter (serves 1-2)"),
    ("Grilled Lamb Chops", "Grills", "Charcoal-grilled lamb chops marinated in Arabic spices.", 429, True, False, IMG["lamb_chops"], "4 pcs"),
    ("Seekh Kebab Platter", "Grills", "Spiced minced meat kebabs grilled over charcoal.", 219, True, False, IMG["kebab_platter_2"], "6 pcs"),
]
SPECIALTY_BIRYANI = [
    ("Hyderabadi Chicken Biryani", "Biryani Specials", "Fragrant dum-cooked chicken biryani, Hyderabad-style.", 259, True, False, IMG["hyderabadi_biryani"], "Regular (serves 1)"),
    ("Mutton Biryani Handi", "Biryani Specials", "Slow dum-cooked mutton biryani served in a handi.", 379, True, False, IMG["hyderabadi_biryani"], "Handi (serves 1-2)"),
]
SPECIALTY_MIDDLE_EASTERN = [
    ("Hummus", "Starters", "Creamy chickpea hummus drizzled with olive oil.", 129, False, True, IMG["hummus"], "Bowl"),
    ("Falafel Plate", "Starters", "Crispy golden falafel served with tahini.", 139, False, True, IMG["falafel"], "6 pcs"),
    ("Chicken Shawarma Plate", "Shawarma", "Spit-roasted chicken shawarma over rice with garlic sauce.", 229, True, False, IMG["shawarma_plate"], "Regular (serves 1)"),
]
SPECIALTY_ROYAL = [
    ("Royal Feast Platter", "Royal Specials", "A regal spread of mandi, kebabs and grilled meats for the true sultan experience.", 599, True, False, IMG["royal_platter"], "Feast (serves 2)"),
    ("Saffron Rice", "Combos", "Aromatic saffron rice served as a royal side.", 109, False, True, IMG["saffron_rice"], "Bowl"),
]
SPECIALTY_HYDERABADI_FUSION = [
    ("Hyderabadi Haleem", "Hyderabadi Specials", "Slow-cooked wheat and mutton haleem, a Hyderabadi classic.", 199, True, False, IMG["haleem"], "Bowl"),
    ("Chicken 65", "Starters", "Spicy, deep-fried Hyderabadi-style chicken bites.", 179, True, False, IMG["chicken_65"], "Starter"),
    ("Mirchi Ka Salan", "Combos", "Tangy green chilli curry, a classic Hyderabadi side.", 99, False, True, IMG["mirchi_salan"], "Bowl"),
]
SPECIALTY_SHAWARMA = [
    ("Chicken Shawarma Wrap", "Shawarma", "Juicy chicken shawarma wrapped in soft pita with garlic sauce.", 179, True, False, IMG["shawarma_wrap"], "Wrap"),
    ("Shawarma Plate", "Shawarma", "Shawarma shavings over spiced rice with salad and sauces.", 229, True, False, IMG["shawarma_plate"], "Regular (serves 1)"),
]
SPECIALTY_SEAFOOD_GRILLS = [
    ("Grilled Fish Platter", "Seafood Specials", "Whole fish marinated and grilled to smoky perfection.", 399, True, False, IMG["grilled_fish"], "Regular (serves 1)"),
    ("Prawns Curry", "Seafood Specials", "Juicy prawns simmered in a spiced coastal curry.", 329, True, False, IMG["prawns_curry"], "Bowl"),
    ("Seafood Platter", "Seafood Specials", "An assorted platter of grilled fish, prawns and calamari.", 499, True, False, IMG["seafood_platter"], "Platter (serves 1-2)"),
]
SPECIALTY_ANDHRA_COASTAL = [
    ("Prawns Curry", "Seafood Specials", "Coastal Andhra-style prawns curry with a fiery kick.", 329, True, False, IMG["prawns_curry"], "Bowl"),
    ("Andhra Thali", "Combos", "A complete Andhra-style meal with rice, curries and pickle.", 249, False, True, IMG["andhra_thali"], "Thali"),
]
SPECIALTY_ANDHRA_SPECIALS = [
    ("Gongura Mutton", "Andhra Specials", "Tangy gongura leaves cooked with tender mutton.", 359, True, False, IMG["gongura_mutton"], "Bowl"),
    ("Andhra Meals Thali", "Combos", "A wholesome Andhra meals thali with seasonal curries.", 229, False, True, IMG["andhra_thali"], "Thali"),
]
SPECIALTY_KONASEEMA = [
    ("Prawns Curry", "Seafood Specials", "Konaseema-style prawns curry with coconut and spice.", 329, True, False, IMG["prawns_curry"], "Bowl"),
    ("Andhra Thali", "Combos", "Konaseema-style thali with seasonal coastal curries.", 249, False, True, IMG["andhra_thali"], "Thali"),
]

# ---------------------------------------------------------------------------
# New demo restaurants: 4 more per existing cuisine category, so selecting any single
# cuisine filter shows a full page of restaurants instead of just one. Each has its own
# unique cover photo and a menu blending the shared Mandi core with cuisine-specific
# specialty items. Added via add_more_restaurants.py - non-destructive, slug-matched like
# every other entry in this file, so re-running it is always safe.
# ---------------------------------------------------------------------------
NEW_CUISINE_RESTAURANTS = [
    # --- Yemeni & Arabic Mandi (existing: Royal Mandi House) ---
    {"owner": ("Hassan Al-Amri", "owner.zamzammandi@homemandi.demo", "9000000012"), "name": "Zam Zam Yemeni Mandi", "cuisine": "Yemeni & Arabic Mandi", "description": "A humble Yemeni kitchen specialising in slow-roasted mandi, made the way it's done back home.", "address": "19 Gachibowli Main Road", "city": "Hyderabad", "cover": IMG["cover_zamzam"], "rating": 4.3, "prep": 34, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_YEMENI_ARABIC},
    {"owner": ("Amina Yusuf", "owner.sanaamandi@homemandi.demo", "9000000013"), "name": "Sana'a Royal Mandi", "cuisine": "Yemeni & Arabic Mandi", "description": "Named after Yemen's capital, serving rich lamb and chicken mandi with authentic daqoos.", "address": "56 Kondapur Road", "city": "Secunderabad", "cover": IMG["cover_sanaa"], "rating": 4.5, "prep": 36, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_YEMENI_ARABIC},
    {"owner": ("Nasser Al-Hadi", "owner.taizmandi@homemandi.demo", "9000000014"), "name": "Taiz Mandi Express", "cuisine": "Yemeni & Arabic Mandi", "description": "Quick, no-fuss mandi plates for the weekday lunch rush, without compromising on flavour.", "address": "4 Madhapur Cross Road", "city": "Hyderabad", "cover": IMG["cover_taiz"], "rating": 4.1, "prep": 27, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_YEMENI_ARABIC},
    {"owner": ("Huda Qasim", "owner.yemendelight@homemandi.demo", "9000000015"), "name": "Yemen Delight Mandi House", "cuisine": "Yemeni & Arabic Mandi", "description": "Family-run since the owners' first stall, now serving generous mandi portions city-wide.", "address": "88 Vijayawada Ring Road", "city": "Vijayawada", "cover": IMG["cover_yemendelight"], "rating": 4.4, "prep": 33, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_YEMENI_ARABIC},

    # --- Arabic Mandi & Grills (existing: Arabian Nights Mandi) ---
    {"owner": ("Tariq Osman", "owner.goldengrill@homemandi.demo", "9000000016"), "name": "Golden Grill Arabia", "cuisine": "Arabic Mandi & Grills", "description": "Charcoal grills take centre stage here, alongside a full mandi menu.", "address": "12 Begumpet Road", "city": "Hyderabad", "cover": IMG["cover_goldengrill"], "rating": 4.4, "prep": 31, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_ARABIC_GRILLS},
    {"owner": ("Laila Mansour", "owner.albaitgrills@homemandi.demo", "9000000017"), "name": "Al Bait Arabic Grills", "cuisine": "Arabic Mandi & Grills", "description": "\"Al Bait\" means home - and that's the feeling this grill-and-mandi spot goes for.", "address": "31 Paradise Circle", "city": "Secunderabad", "cover": IMG["cover_albait"], "rating": 4.2, "prep": 29, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ARABIC_GRILLS},
    {"owner": ("Khalid Rahman", "owner.oasismandi@homemandi.demo", "9000000018"), "name": "Oasis Mandi & Grill House", "cuisine": "Arabic Mandi & Grills", "description": "A green-and-gold dining room serving mandi platters alongside skewered grills.", "address": "67 Kukatpally Housing Board", "city": "Hyderabad", "cover": IMG["cover_oasis"], "rating": 4.3, "prep": 30, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_ARABIC_GRILLS},
    {"owner": ("Sana Farooqi", "owner.habibigrill@homemandi.demo", "9000000019"), "name": "Habibi Grill Junction", "cuisine": "Arabic Mandi & Grills", "description": "A buzzing junction-corner favourite for after-work grills and mandi combos.", "address": "5 Guntur Bypass Road", "city": "Guntur", "cover": IMG["cover_habibi"], "rating": 4.0, "prep": 26, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ARABIC_GRILLS},

    # --- Mandi & Biryani (existing: Mandi Mahal) ---
    {"owner": ("Zubair Ahmed", "owner.hydbiryanimandi@homemandi.demo", "9000000020"), "name": "Hyderabad Biryani & Mandi House", "cuisine": "Mandi & Biryani", "description": "Two icons of slow-cooked rice, under one roof - mandi and Hyderabadi biryani.", "address": "9 Abids Road", "city": "Hyderabad", "cover": IMG["cover_hydbiryani"], "rating": 4.5, "prep": 37, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_BIRYANI},
    {"owner": ("Farah Jahan", "owner.paradisemandi@homemandi.demo", "9000000021"), "name": "Paradise Mandi Biryani", "cuisine": "Mandi & Biryani", "description": "A city favourite for celebratory biryani and mandi spreads alike.", "address": "21 Paradise Junction", "city": "Hyderabad", "cover": IMG["cover_paradise"], "rating": 4.6, "prep": 40, "min_order": 249, "menu": MENU_TEMPLATE + SPECIALTY_BIRYANI},
    {"owner": ("Shoaib Pasha", "owner.nizamsmandi@homemandi.demo", "9000000022"), "name": "Nizam's Mandi Biryani Corner", "cuisine": "Mandi & Biryani", "description": "Named for the old Nizam-era recipes this corner kitchen still swears by.", "address": "14 Secunderabad Clock Tower Road", "city": "Secunderabad", "cover": IMG["cover_nizams"], "rating": 4.3, "prep": 35, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_BIRYANI},
    {"owner": ("Ayesha Siddiqui", "owner.charminarmandi@homemandi.demo", "9000000023"), "name": "Charminar Biryani Mandi", "cuisine": "Mandi & Biryani", "description": "Old-city charm with a biryani-and-mandi combo menu built for sharing.", "address": "3 Vijayawada Besant Road", "city": "Vijayawada", "cover": IMG["cover_charminar"], "rating": 4.2, "prep": 32, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_BIRYANI},

    # --- Mandi & Middle Eastern (existing: Desert Spice Mandi) ---
    {"owner": ("Omar Shaheen", "owner.levantkitchen@homemandi.demo", "9000000024"), "name": "Levant Spice Kitchen", "cuisine": "Mandi & Middle Eastern", "description": "Levantine mezze meets Yemeni mandi in a menu built for sharing plates.", "address": "40 Himayath Nagar Cross", "city": "Hyderabad", "cover": IMG["cover_levant"], "rating": 4.4, "prep": 31, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_MIDDLE_EASTERN},
    {"owner": ("Rania Haddad", "owner.beirutnights@homemandi.demo", "9000000025"), "name": "Beirut Nights Mandi", "cuisine": "Mandi & Middle Eastern", "description": "An evening-dining favourite with hummus, falafel and a full mandi menu.", "address": "17 Secunderabad Market Street", "city": "Secunderabad", "cover": IMG["cover_beirutnights"], "rating": 4.3, "prep": 30, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_MIDDLE_EASTERN},
    {"owner": ("Bilal Farooq", "owner.casbahmandi@homemandi.demo", "9000000026"), "name": "Casbah Mandi House", "cuisine": "Mandi & Middle Eastern", "description": "A Casbah-style courtyard menu of grilled meats, mezze and mandi.", "address": "25 Tolichowki Circle", "city": "Hyderabad", "cover": IMG["cover_casbah"], "rating": 4.1, "prep": 28, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_MIDDLE_EASTERN},
    {"owner": ("Dina Kareem", "owner.spicetrail@homemandi.demo", "9000000027"), "name": "Arabian Spice Trail", "cuisine": "Mandi & Middle Eastern", "description": "A spice-forward menu tracing flavours from Yemen through the Levant.", "address": "60 Tirupati Temple Road", "city": "Tirupati", "cover": IMG["cover_spicetrail"], "rating": 4.2, "prep": 29, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_MIDDLE_EASTERN},

    # --- Royal Mandi (existing: Sultan's Mandi Court) ---
    {"owner": ("Nawab Ali Khan", "owner.nawabsmandi@homemandi.demo", "9000000028"), "name": "Nawab's Royal Mandi", "cuisine": "Royal Mandi", "description": "Fit-for-a-Nawab mandi platters served with ceremony and generous portions.", "address": "2 Banjara Hills Road No. 3", "city": "Hyderabad", "cover": IMG["cover_nawabs"], "rating": 4.6, "prep": 39, "min_order": 249, "menu": MENU_TEMPLATE + SPECIALTY_ROYAL},
    {"owner": ("Zeenat Mahal", "owner.maharajamandi@homemandi.demo", "9000000029"), "name": "Maharaja Mandi Palace", "cuisine": "Royal Mandi", "description": "Palace-style dining with elaborate mandi feasts for celebrations.", "address": "46 Secunderabad Palace Road", "city": "Secunderabad", "cover": IMG["cover_maharaja"], "rating": 4.5, "prep": 38, "min_order": 249, "menu": MENU_TEMPLATE + SPECIALTY_ROYAL},
    {"owner": ("Iqbal Mirza", "owner.imperialmandi@homemandi.demo", "9000000030"), "name": "Imperial Mandi Darbar", "cuisine": "Royal Mandi", "description": "A darbar-hall dining theme built around a generously spiced mandi menu.", "address": "70 Jubilee Hills Check Post", "city": "Hyderabad", "cover": IMG["cover_imperial"], "rating": 4.4, "prep": 37, "min_order": 249, "menu": MENU_TEMPLATE + SPECIALTY_ROYAL},
    {"owner": ("Shahana Begum", "owner.shahimandi@homemandi.demo", "9000000031"), "name": "Shahi Mandi House", "cuisine": "Royal Mandi", "description": "\"Shahi\" (royal) rice and meats, saffron-forward and generously plated.", "address": "18 Vijayawada MG Road", "city": "Vijayawada", "cover": IMG["cover_shahi"], "rating": 4.3, "prep": 36, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_ROYAL},

    # --- Hyderabadi-Mandi Fusion (existing: Old City Mandi Junction) ---
    {"owner": ("Mujeeb Rahman", "owner.deccanmandi@homemandi.demo", "9000000032"), "name": "Deccan Mandi Fusion", "cuisine": "Hyderabadi-Mandi Fusion", "description": "Deccan classics like haleem meet Yemeni mandi on one fusion menu.", "address": "11 Malakpet Main Road", "city": "Hyderabad", "cover": IMG["cover_deccan"], "rating": 4.3, "prep": 30, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_HYDERABADI_FUSION},
    {"owner": ("Nazia Sultana", "owner.golcondamandi@homemandi.demo", "9000000033"), "name": "Golconda Mandi Bites", "cuisine": "Hyderabadi-Mandi Fusion", "description": "Named for the historic fort, serving Hyderabadi starters alongside mandi.", "address": "3 Golconda Fort Road", "city": "Hyderabad", "cover": IMG["cover_golconda"], "rating": 4.1, "prep": 27, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_HYDERABADI_FUSION},
    {"owner": ("Waseem Qadri", "owner.chowmahallamandi@homemandi.demo", "9000000034"), "name": "Chowmahalla Mandi Corner", "cuisine": "Hyderabadi-Mandi Fusion", "description": "A corner eatery pairing mirchi ka salan with Yemeni-style mandi rice.", "address": "9 Chowmahalla Palace Lane", "city": "Hyderabad", "cover": IMG["cover_chowmahalla"], "rating": 4.2, "prep": 28, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_HYDERABADI_FUSION},
    {"owner": ("Rukhsar Jabeen", "owner.begumbazaarmandi@homemandi.demo", "9000000035"), "name": "Begum Bazaar Mandi House", "cuisine": "Hyderabadi-Mandi Fusion", "description": "A bustling bazaar-side kitchen known for kebabs and a hearty mandi spread.", "address": "27 Begum Bazaar Road", "city": "Hyderabad", "cover": IMG["cover_begumbazaar"], "rating": 4.0, "prep": 26, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_HYDERABADI_FUSION},

    # --- Mandi & Shawarma (existing: Al Noor Mandi) ---
    {"owner": ("Yasir Iqbal", "owner.shawarmastreet@homemandi.demo", "9000000036"), "name": "Shawarma Street Mandi", "cuisine": "Mandi & Shawarma", "description": "Street-style shawarma wraps alongside a full sit-down mandi menu.", "address": "15 Mehdipatnam Bus Stop Road", "city": "Hyderabad", "cover": IMG["cover_shawarmastreet"], "rating": 4.2, "prep": 24, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_SHAWARMA},
    {"owner": ("Hiba Rasheed", "owner.alfaisalshawarma@homemandi.demo", "9000000037"), "name": "Al Faisal Shawarma House", "cuisine": "Mandi & Shawarma", "description": "Generous shawarma plates and classic mandi, served fast and fresh.", "address": "38 Secunderabad Station Road", "city": "Secunderabad", "cover": IMG["cover_alfaisal"], "rating": 4.3, "prep": 25, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_SHAWARMA},
    {"owner": ("Firdaus Anwar", "owner.beirutshawarma@homemandi.demo", "9000000038"), "name": "Beirut Shawarma Corner", "cuisine": "Mandi & Shawarma", "description": "A Beirut-inspired corner shop for shawarma wraps and mandi platters.", "address": "6 Kukatpally Y Junction", "city": "Hyderabad", "cover": IMG["cover_beirutshawarma"], "rating": 4.1, "prep": 23, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_SHAWARMA},
    {"owner": ("Noor Jehan", "owner.noorshawarma@homemandi.demo", "9000000039"), "name": "Noor Shawarma & Mandi", "cuisine": "Mandi & Shawarma", "description": "A bright, family-friendly spot for rotisserie shawarma and mandi combos.", "address": "44 Guntur Arundelpet Road", "city": "Guntur", "cover": IMG["cover_noorshawarma"], "rating": 4.0, "prep": 24, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_SHAWARMA},

    # --- Mandi & Seafood Grills (existing: Vizag Mandi Bay) ---
    {"owner": ("Appala Naidu", "owner.bayviewseafood@homemandi.demo", "9000000040"), "name": "Bay View Seafood Mandi", "cuisine": "Mandi & Seafood Grills", "description": "Beachfront-style grilled seafood paired with classic mandi rice.", "address": "Beach Road, Near RK Beach", "city": "Visakhapatnam", "cover": IMG["cover_bayview"], "rating": 4.4, "prep": 34, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_SEAFOOD_GRILLS},
    {"owner": ("Seetha Mahalakshmi", "owner.coastalcatch@homemandi.demo", "9000000041"), "name": "Coastal Catch Mandi House", "cuisine": "Mandi & Seafood Grills", "description": "Daily-catch prawns and fish, grilled and served alongside mandi.", "address": "MVP Colony Main Road", "city": "Visakhapatnam", "cover": IMG["cover_coastalcatch"], "rating": 4.5, "prep": 35, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_SEAFOOD_GRILLS},
    {"owner": ("Durga Rao", "owner.fishermansmandi@homemandi.demo", "9000000042"), "name": "Fisherman's Mandi Grill", "cuisine": "Mandi & Seafood Grills", "description": "Run by a fishing family, serving the freshest grilled seafood platters in town.", "address": "Kakinada Port Road", "city": "Kakinada", "cover": IMG["cover_fishermans"], "rating": 4.3, "prep": 33, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_SEAFOOD_GRILLS},
    {"owner": ("Bhargavi Pattnaik", "owner.bluewavemandi@homemandi.demo", "9000000043"), "name": "Blue Wave Mandi & Grill", "cuisine": "Mandi & Seafood Grills", "description": "A breezy seaside-themed diner for grilled fish and mandi favourites.", "address": "Rushikonda Beach Road", "city": "Visakhapatnam", "cover": IMG["cover_bluewave"], "rating": 4.2, "prep": 32, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_SEAFOOD_GRILLS},

    # --- Mandi & Andhra Coastal (existing: Uddanam Mandi House) ---
    {"owner": ("Chandra Sekhar", "owner.srikakulamcoastal@homemandi.demo", "9000000044"), "name": "Srikakulam Coastal Mandi", "cuisine": "Mandi & Andhra Coastal", "description": "Srikakulam's fiery coastal curries served alongside a steady mandi menu.", "address": "Palakonda Road", "city": "Srikakulam", "cover": IMG["cover_srikakulamcoastal"], "rating": 4.2, "prep": 31, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_COASTAL},
    {"owner": ("Padmavathi Devi", "owner.konaseemacatch@homemandi.demo", "9000000045"), "name": "Konaseema Catch Mandi", "cuisine": "Mandi & Andhra Coastal", "description": "Prawn-forward Konaseema recipes paired with mandi classics.", "address": "Ramachandrapuram Road", "city": "Visakhapatnam", "cover": IMG["cover_konaseemacatch"], "rating": 4.3, "prep": 32, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_COASTAL},
    {"owner": ("Ganga Bhavani", "owner.bheemilibeach@homemandi.demo", "9000000046"), "name": "Bheemili Beach Mandi", "cuisine": "Mandi & Andhra Coastal", "description": "A laid-back beach-town kitchen serving Andhra fish fry and mandi.", "address": "Bheemili Beach Road", "city": "Srikakulam", "cover": IMG["cover_bheemili"], "rating": 4.1, "prep": 29, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_COASTAL},
    {"owner": ("Ravindra Varma", "owner.icchapurampoint@homemandi.demo", "9000000047"), "name": "Icchapuram Mandi Point", "cuisine": "Mandi & Andhra Coastal", "description": "A border-town favourite known for spicy fish fry and generous mandi plates.", "address": "Icchapuram Main Road", "city": "Visakhapatnam", "cover": IMG["cover_icchapuram"], "rating": 4.0, "prep": 28, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_COASTAL},

    # --- Mandi & Andhra Specials (existing: Godavari Mandi Mahal) ---
    {"owner": ("Satish Chandra", "owner.godavaridelta@homemandi.demo", "9000000048"), "name": "Godavari Delta Mandi", "cuisine": "Mandi & Andhra Specials", "description": "Delta-region gongura and mutton specials, served next to mandi standards.", "address": "Kotipalli Road", "city": "Rajahmundry", "cover": IMG["cover_godavaridelta"], "rating": 4.3, "prep": 33, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_SPECIALS},
    {"owner": ("Lakshmi Narayana", "owner.rajahmundryexpress@homemandi.demo", "9000000049"), "name": "Rajahmundry Mandi Express", "cuisine": "Mandi & Andhra Specials", "description": "Quick-serve Andhra thalis and mandi for the lunchtime office crowd.", "address": "Innespeta Main Road", "city": "Rajahmundry", "cover": IMG["cover_rajahmundryexpress"], "rating": 4.1, "prep": 27, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_SPECIALS},
    {"owner": ("Venkateswara Rao", "owner.kovvurkitchen@homemandi.demo", "9000000050"), "name": "Kovvur Mandi Kitchen", "cuisine": "Mandi & Andhra Specials", "description": "A riverside-town kitchen blending Andhra meals with mandi favourites.", "address": "Kovvur Bridge Road", "city": "Kakinada", "cover": IMG["cover_kovvur"], "rating": 4.2, "prep": 30, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_SPECIALS},
    {"owner": ("Anasuya Devi", "owner.eastgodavarimandi@homemandi.demo", "9000000051"), "name": "East Godavari Mandi House", "cuisine": "Mandi & Andhra Specials", "description": "East Godavari's pickle-and-curry traditions, paired with a mandi menu.", "address": "Dowleswaram Road", "city": "Rajahmundry", "cover": IMG["cover_eastgodavari"], "rating": 4.4, "prep": 34, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_ANDHRA_SPECIALS},

    # --- Mandi & Konaseema Flavours (existing: Kakinada Coastal Mandi) ---
    {"owner": ("Siva Prasad", "owner.amalapurammandi@homemandi.demo", "9000000052"), "name": "Amalapuram Mandi House", "cuisine": "Mandi & Konaseema Flavours", "description": "Coconut-forward Konaseema curries served alongside mandi rice.", "address": "Amalapuram Main Road", "city": "Kakinada", "cover": IMG["cover_amalapuram"], "rating": 4.2, "prep": 31, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_KONASEEMA},
    {"owner": ("Jyothi Lakshmi", "owner.konaseemadelta@homemandi.demo", "9000000053"), "name": "Konaseema Delta Mandi", "cuisine": "Mandi & Konaseema Flavours", "description": "Delta-grown produce and fresh catch, served in a Konaseema-mandi fusion menu.", "address": "Mummidivaram Canal Road", "city": "Rajahmundry", "cover": IMG["cover_konaseemadelta"], "rating": 4.3, "prep": 32, "min_order": 199, "menu": MENU_TEMPLATE + SPECIALTY_KONASEEMA},
    {"owner": ("Koteswara Rao", "owner.yanammandibay@homemandi.demo", "9000000054"), "name": "Yanam Mandi Bay", "cuisine": "Mandi & Konaseema Flavours", "description": "A former French-colony town's seafood traditions meet mandi dining.", "address": "Yanam Main Road", "city": "Kakinada", "cover": IMG["cover_yanam"], "rating": 4.1, "prep": 30, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_KONASEEMA},
    {"owner": ("Haritha Kumari", "owner.mummidivaramcorner@homemandi.demo", "9000000055"), "name": "Mummidivaram Mandi Corner", "cuisine": "Mandi & Konaseema Flavours", "description": "A village-corner favourite serving banana-leaf meals and mandi platters.", "address": "Mummidivaram Market Road", "city": "Kakinada", "cover": IMG["cover_mummidivaram"], "rating": 4.0, "prep": 29, "min_order": 149, "menu": MENU_TEMPLATE + SPECIALTY_KONASEEMA},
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
    for name, category_name, description, price, is_veg_flag, is_beverage_veg, image, serving_size in cfg.get("menu", MENU_TEMPLATE):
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
