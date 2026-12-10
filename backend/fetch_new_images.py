"""One-off script: find real, openly-licensed food/restaurant photos on Wikimedia Commons
for the new demo restaurants and menu items, download them, and convert to optimized local
WebP assets under frontend/public/images/ - same convention as fix_images.py. Not part of the
running application - run once, then discard.

Commons is used instead of Unsplash so every URL is looked up live via its API (never
guessed/hallucinated) and verified to actually exist before being counted as done.
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image

FRONTEND_PUBLIC = os.path.join(os.path.dirname(__file__), "..", "frontend", "public")
REST_DIR = os.path.join(FRONTEND_PUBLIC, "images", "restaurants")
MENU_DIR = os.path.join(FRONTEND_PUBLIC, "images", "menu")

UA = "HomeMandi-demo-image-fetch/1.0 (educational demo project; contact: demo@example.com)"
API = "https://commons.wikimedia.org/w/api.php"

# Commons files already used for the original 11 restaurants' images (see
# frontend/public/images/CREDITS.md) - never reuse these for new assets.
EXISTING_TITLES = {
    "File:Mint lassi.jpg",
    "File:Chicken Kuzhi Mandi.jpg",
    "File:Kabsa.jpg",
    "File:Shawarma-sandwich-01.jpg",
    "File:Andhra Combo Meal.JPG",
    "File:South Indian Chicken Biryani with Crispy Prawn Fry.jpg",
    "File:14th June 2014 Badar's Mix Platter.jpg",
    "File:Grilled chicken and rice lunch box of Lawson.jpg",
    "File:Tumbler of cola with ice.jpg",
}


def api_get(params: dict, retries: int = 3) -> dict:
    params = {**params, "format": "json"}
    url = API + "?" + urllib.parse.urlencode(params)
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read())
        except Exception as e:  # noqa: BLE001
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    raise last_err


BAD_EXT = (".svg", ".ogg", ".ogv", ".webm", ".pdf", ".tif", ".tiff", ".gif", ".djvu", ".djv")
GOOD_MIME = ("image/jpeg", "image/png", "image/webp")


def search_image_url(query: str, min_width: int = 900, target_width: int = 1600, tries: int = 8):
    """Search Commons file namespace for `query`, return (url, title, credit) for the
    first result that looks like a real photo of sane size, or (None, None, None).
    `credit` has the author/license metadata needed for attribution."""
    data = api_get({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": 6,
        "srlimit": tries,
    })
    hits = data.get("query", {}).get("search", [])
    for hit in hits:
        title = hit["title"]
        if title.lower().endswith(BAD_EXT):
            continue
        info = api_get({
            "action": "query",
            "titles": title,
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": target_width,
        })
        pages = info.get("query", {}).get("pages", {})
        for page in pages.values():
            infos = page.get("imageinfo")
            if not infos:
                continue
            ii = infos[0]
            if ii.get("mime", "") not in GOOD_MIME:
                continue
            width = ii.get("width", 0)
            if width < min_width:
                continue
            url = ii.get("thumburl") or ii.get("url")
            if not url:
                continue
            meta = ii.get("extmetadata", {})

            def mval(key):
                v = meta.get(key, {}).get("value", "")
                return re.sub("<[^<]+?>", "", v).strip() if v else ""

            credit = {
                "title": title,
                "page_url": f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
                "artist": mval("Artist") or "Unknown",
                "license": mval("LicenseShortName") or "see file page",
                "license_url": mval("LicenseUrl"),
            }
            return url, title, credit
    return None, None, None


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def save_webp(data: bytes, out_path: str, max_width: int, quality: int = 80):
    img = Image.open(io.BytesIO(data)).convert("RGB")
    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize((max_width, int(img.height * ratio)), Image.LANCZOS)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "WEBP", quality=quality, method=6)
    print(f"  wrote {out_path}  ({os.path.getsize(out_path)} bytes, {img.width}x{img.height})")


def resolve_and_save(entries: list[tuple[str, str, list[str]]], out_dir: str, max_width: int, used_titles: set):
    """entries: list of (output_slug, primary_query, fallback_queries). Returns
    {slug: credit_dict | None}. Re-running is safe: an existing file is kept (not
    re-downloaded), but its attribution is still resolved so the manifest stays complete.
    `used_titles` is shared across calls (and seeded with EXISTING_TITLES) so no new asset
    ever duplicates another new asset or one of the original 11 restaurants' images."""
    results = {}
    for slug, primary, fallbacks in entries:
        out_path = os.path.join(out_dir, f"{slug}.webp")
        already_have_file = os.path.exists(out_path)
        queries = [primary, *fallbacks]
        found = False
        for q in queries:
            try:
                url, title, credit = search_image_url(q)
            except Exception as e:  # noqa: BLE001
                print(f"  ! search failed for {slug} ({q}): {e}")
                time.sleep(1.0)
                continue
            if url and already_have_file:
                # File is already saved and won't change - record whatever attribution we
                # can find for it without letting a used_titles collision block that (the
                # collision check only matters for picking a NEW, not-yet-used photo).
                print(f"  skip download (already exists): {out_path}")
                used_titles.add(title)
                results[slug] = credit
                found = True
                break
            if url and title not in used_titles:
                try:
                    data = fetch(url)
                    save_webp(data, out_path, max_width)
                    used_titles.add(title)
                    results[slug] = credit
                    found = True
                    break
                except Exception as e:  # noqa: BLE001
                    print(f"  ! fetch failed for {slug} ({q}): {e}")
                    continue
            time.sleep(0.15)
        if not found:
            print(f"FAILED: {slug} - no usable image found for queries {queries}")
            results[slug] = None
    return results


# ---------------------------------------------------------------------------
# New restaurant covers: 4 per existing cuisine category, each with a distinct query.
# ---------------------------------------------------------------------------
COVER_ENTRIES = [
    # Yemeni & Arabic Mandi
    ("cover-zamzam-yemeni-mandi", "yemeni mandi rice chicken", ["arabic rice chicken dish", "roasted chicken rice platter"]),
    ("cover-sanaa-royal-mandi", "arabic rice lamb dish", ["lamb rice platter", "middle eastern rice meat"]),
    ("cover-taiz-mandi-express", "chicken rice platter restaurant table", ["roast chicken dinner plate", "arabic chicken rice"]),
    ("cover-yemen-delight-mandi", "whole roasted chicken rice", ["chicken mandi rice dish", "arabic roast chicken"]),
    # Arabic Mandi & Grills
    ("cover-golden-grill-arabia", "mixed grill platter meat", ["grilled meat platter", "bbq meat platter"]),
    ("cover-albait-arabic-grills", "charcoal grilled lamb chops", ["grilled lamb chops", "grilled meat skewers"]),
    ("cover-oasis-mandi-grill", "arabic grilled chicken skewers", ["chicken skewers grill", "grilled chicken kebab"]),
    ("cover-habibi-grill-junction", "grilled kebab platter", ["kebab platter", "seekh kebab plate"]),
    # Mandi & Biryani
    ("cover-hyderabad-biryani-mandi", "biryani restaurant serving table", ["spiced rice dish indian", "dum biryani pot"]),
    ("cover-paradise-mandi-biryani", "chicken biryani plate garnish", ["chicken biryani plate", "biryani garnish egg"]),
    ("cover-nizams-mandi-biryani", "mutton biryani handi", ["mutton biryani", "biryani handi"]),
    ("cover-charminar-biryani-mandi", "biryani rice closeup", ["biryani rice grains", "indian biryani closeup"]),
    # Mandi & Middle Eastern
    ("cover-levant-spice-kitchen", "middle eastern mezze platter", ["mezze platter", "arabic appetizer platter"]),
    ("cover-beirut-nights-mandi", "hummus falafel platter", ["falafel plate", "hummus plate"]),
    ("cover-casbah-mandi-house", "middle eastern grilled meat platter", ["lebanese grilled meat", "arabic mixed platter"]),
    ("cover-arabian-spice-trail", "middle eastern grilled meat plate", ["lebanese food platter", "arabic spiced rice dish"]),
    # Royal Mandi
    ("cover-nawabs-royal-mandi", "indian wedding feast food", ["royal thali platter india", "lavish indian buffet spread"]),
    ("cover-maharaja-mandi-palace", "indian fine dining platter", ["banquet food spread india", "maharaja thali"]),
    ("cover-imperial-mandi-darbar", "lamb roast platter rice", ["roast lamb platter", "lamb rice feast"]),
    ("cover-shahi-mandi-house", "mughlai biryani rice dish", ["indian royal feast rice", "mughlai rice platter"]),
    # Hyderabadi-Mandi Fusion
    ("cover-deccan-mandi-fusion", "hyderabadi haleem", ["haleem dish", "mutton haleem"]),
    ("cover-golconda-mandi-bites", "hyderabadi chicken 65", ["chicken 65", "fried chicken indian starter"]),
    ("cover-chowmahalla-mandi-corner", "hyderabadi curry gravy dish", ["andhra curry gravy dish", "indian spicy curry bowl"]),
    ("cover-begumbazaar-mandi-house", "hyderabadi kebab platter", ["shami kebab plate", "indian kebab platter", "kebab plate indian", "grilled meat skewers plate", "tandoori kebab"]),
    # Mandi & Shawarma
    ("cover-shawarma-street-mandi", "shawarma stall street food", ["street food grilled meat wrap", "shawarma stand"]),
    ("cover-alfaisal-shawarma-house", "shawarma plate fries", ["shawarma with fries", "arabic shawarma plate"]),
    ("cover-beirut-shawarma-corner", "beef shawarma plate", ["beef shawarma", "lebanese shawarma plate"]),
    ("cover-noor-shawarma-mandi", "shawarma rotisserie chicken", ["rotisserie chicken", "shawarma spit chicken"]),
    # Mandi & Seafood Grills
    ("cover-bayview-seafood-mandi", "grilled fish platter", ["grilled whole fish", "fish platter grilled"]),
    ("cover-coastal-catch-mandi", "grilled prawns seafood", ["grilled prawns", "prawn skewers grilled"]),
    ("cover-fishermans-mandi-grill", "seafood platter grilled", ["mixed seafood platter", "seafood grill plate"]),
    ("cover-bluewave-mandi-grill", "grilled fish lemon herbs", ["grilled fish lemon", "baked fish herbs"]),
    # Mandi & Andhra Coastal
    ("cover-srikakulam-coastal-mandi", "andhra fish curry", ["fish curry indian", "south indian fish curry"]),
    ("cover-konaseema-catch-mandi", "prawns curry andhra", ["prawn curry indian", "shrimp curry south indian"]),
    ("cover-bheemili-beach-mandi", "andhra seafood fry", ["fish fry indian", "south indian seafood fry"]),
    ("cover-icchapuram-mandi-point", "andhra style fish fry", ["fried fish indian spicy", "fish fry plate"]),
    # Mandi & Andhra Specials
    ("cover-godavari-delta-mandi", "andhra mutton curry", ["mutton curry indian", "spicy mutton curry"]),
    ("cover-rajahmundry-mandi-express", "andhra chicken curry rice", ["chicken curry rice indian", "south indian chicken curry"]),
    ("cover-kovvur-mandi-kitchen", "south indian meal plate rice", ["indian rice meal curries", "south indian lunch plate"]),
    ("cover-eastgodavari-mandi-house", "andhra meals thali", ["south indian thali", "andhra thali meal"]),
    # Mandi & Konaseema Flavours
    ("cover-amalapuram-mandi-house", "coconut curry south indian", ["coconut based curry", "south indian coconut curry"]),
    ("cover-konaseema-delta-mandi", "andhra fish fry coconut", ["coastal fish curry coconut", "kerala fish curry"]),
    ("cover-yanam-mandi-bay", "crab curry indian", ["crab masala", "seafood crab curry"]),
    ("cover-mummidivaram-mandi-corner", "banana leaf meal south indian", ["banana leaf meal", "south indian banana leaf food"]),
]

# ---------------------------------------------------------------------------
# New shared menu-item dish photos, reused across restaurants whose theme matches.
# ---------------------------------------------------------------------------
MENU_ENTRIES = [
    ("shawarma-wrap", "chicken shawarma wrap", ["shawarma wrap sandwich"]),
    ("shawarma-plate", "shawarma plate with rice", ["shawarma rice plate"]),
    ("hummus", "hummus plate", ["hummus dish"]),
    ("falafel", "falafel plate", ["falafel balls plate"]),
    ("mixed-grill", "mixed grill platter", ["bbq grill platter meat", "grilled meat platter assorted", "barbecue meat plate", "grilled meat skewers plate"]),
    ("lamb-chops", "grilled lamb chops", ["lamb chops plate"]),
    ("kebab-platter-2", "seekh kebab platter", ["grilled kebab plate"]),
    ("grilled-fish", "grilled whole fish plate", ["grilled fish dish"]),
    ("prawns-curry", "prawn curry dish", ["shrimp curry plate", "shrimp curry bowl", "prawn masala curry", "south indian prawn curry", "prawn curry", "shrimp dish", "prawns dish", "seafood curry"]),
    ("seafood-platter", "mixed seafood platter", ["seafood grill plate"]),
    ("hyderabadi-biryani", "hyderabadi dum biryani", ["chicken biryani plate"]),
    ("haleem", "mutton haleem dish", ["haleem bowl"]),
    ("chicken-65", "chicken 65 starter", ["fried chicken indian starter", "indian fried chicken starter", "spicy fried chicken bites", "chicken fry indian"]),
    ("mirchi-salan", "mirchi ka salan", ["green chilli curry indian"]),
    ("gongura-mutton", "andhra mutton curry", ["spicy mutton curry indian"]),
    ("andhra-thali", "south indian thali meal", ["andhra meal thali"]),
    ("royal-platter", "royal indian feast platter", ["mughlai platter food"]),
    ("saffron-rice", "saffron rice dish", ["yellow saffron rice"]),
]


def main():
    used_titles = set(EXISTING_TITLES)
    print("== Restaurant covers ==")
    cover_results = resolve_and_save(COVER_ENTRIES, REST_DIR, max_width=1600, used_titles=used_titles)
    print("\n== Menu item photos ==")
    menu_results = resolve_and_save(MENU_ENTRIES, MENU_DIR, max_width=1000, used_titles=used_titles)

    manifest = {
        "restaurants": {f"{k}.webp": v for k, v in cover_results.items() if v},
        "menu": {f"{k}.webp": v for k, v in menu_results.items() if v},
    }
    manifest_path = os.path.join(os.path.dirname(__file__), "image_credits_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nWrote attribution manifest: {manifest_path}")

    print("\n== Summary ==")
    failed = [k for k, v in {**cover_results, **menu_results}.items() if v is None]
    print(f"Covers: {len(cover_results)}, Menu: {len(menu_results)}, Failed: {len(failed)}")
    if failed:
        print("Failed slugs:", failed)
        sys.exit(1)


if __name__ == "__main__":
    main()
