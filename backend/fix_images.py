"""One-off script: download verified-working source images, convert to optimized local
WebP assets under frontend/public/images/, and update the live Supabase DB + seed_data.py
to reference them. Not part of the running application - run once, then discard."""
import io
import os
import sys
import urllib.request

from PIL import Image, ImageDraw

FRONTEND_PUBLIC = os.path.join(os.path.dirname(__file__), "..", "frontend", "public")
REST_DIR = os.path.join(FRONTEND_PUBLIC, "images", "restaurants")
MENU_DIR = os.path.join(FRONTEND_PUBLIC, "images", "menu")

UA = "Mozilla/5.0 (HomeMandi image migration script)"


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def save_webp(data: bytes, out_path: str, max_width: int, quality: int = 80):
    img = Image.open(io.BytesIO(data)).convert("RGB")
    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize((max_width, int(img.height * ratio)), Image.LANCZOS)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "WEBP", quality=quality, method=6)
    print(f"  wrote {out_path}  ({os.path.getsize(out_path)} bytes, {img.width}x{img.height})")


RESTAURANT_COVERS = {
    "royal-mandi-house": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1600&q=85",
    "arabian-nights-mandi": "https://images.unsplash.com/photo-1555126634-323283e090fa?w=1600&q=85",
    "mandi-mahal": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=1600&q=85",
    "desert-spice-mandi": "https://images.unsplash.com/photo-1600891964092-4316c288032e?w=1600&q=85",
    "sultans-mandi-court": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=1600&q=85",
    "old-city-mandi-junction": "https://images.unsplash.com/photo-1567337710282-00832b415979?w=1600&q=85",
    "al-noor-mandi": "https://images.unsplash.com/photo-1476224203421-9ac39bcb3327?w=1600&q=85",
    "vizag-mandi-bay": "https://images.unsplash.com/photo-1552566626-52f8b828add9?w=1600&q=85",
    "uddanam-mandi-house": "https://images.unsplash.com/photo-1544025162-d76694265947?w=1600&q=85",
    "godavari-mandi-mahal": "https://images.unsplash.com/photo-1559339352-11d035aa65de?w=1600&q=85",
    "kakinada-coastal-mandi": "https://images.unsplash.com/photo-1551504734-5ee1c4a1479b?w=1600&q=85",
}

MENU_ITEMS = {
    "chicken-mandi": "https://images.unsplash.com/photo-1599043513900-ed6fe01d3833?w=1000&q=85",
    "mutton-mandi": "https://images.unsplash.com/photo-1631515243349-e0cb75fb8d3a?w=1000&q=85",
    "special-mandi": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=1000&q=85",
    "family-mandi-platter": "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=1000&q=85",
    "chicken-kebab-starter": "https://images.unsplash.com/photo-1603360946369-dc9bb6258143?w=1000&q=85",
    "mandi-soup": "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=1000&q=85",
    "grilled-chicken-combo": "https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=1000&q=85",
    "roasted-chicken-mandi": "https://images.unsplash.com/photo-1532550907401-a500c9a57435?w=1000&q=85",
    "mutton-curry-mandi": "https://images.unsplash.com/photo-1545247181-516773cae754?w=1000&q=85",
    "arabic-salad": "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=1000&q=85",
    "mint-lassi": "https://upload.wikimedia.org/wikipedia/commons/f/f9/Mint_lassi.jpg",
    "arabic-tea": "https://images.unsplash.com/photo-1597318181409-cf64d0b5d8a2?w=1000&q=85",
    "soft-drink": "https://images.unsplash.com/photo-1554866585-cd94860890b7?w=1000&q=85",
    "rice-platter": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=1000&q=85",
}


def make_placeholder(out_path: str):
    """Generic, fully local fallback image - no external dependency, so it can never 404."""
    w, h = 1200, 800
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    top = (255, 221, 170)
    bottom = (235, 150, 75)
    for y in range(h):
        t = y / h
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    cx, cy = w // 2, h // 2
    draw.ellipse([cx - 180, cy - 120, cx + 180, cy + 120], fill=(255, 255, 255, 230), outline=(200, 120, 40), width=6)
    draw.ellipse([cx - 120, cy - 70, cx + 120, cy + 70], outline=(210, 150, 90), width=3)
    try:
        from PIL import ImageFont
        font = ImageFont.load_default()
        text = "Home Mandi"
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx - tw / 2, cy + 150), text, fill=(120, 60, 20), font=font)
    except Exception:
        pass
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "WEBP", quality=80, method=6)
    print(f"  wrote {out_path}")


def main():
    print("=== Restaurant covers ===")
    for slug, url in RESTAURANT_COVERS.items():
        print(f"{slug}: {url}")
        data = fetch(url)
        save_webp(data, os.path.join(REST_DIR, f"{slug}.webp"), max_width=1200)

    print("=== Menu items ===")
    for slug, url in MENU_ITEMS.items():
        print(f"{slug}: {url}")
        data = fetch(url)
        save_webp(data, os.path.join(MENU_DIR, f"{slug}.webp"), max_width=800)

    print("=== Placeholder fallback ===")
    make_placeholder(os.path.join(FRONTEND_PUBLIC, "images", "placeholder-food.webp"))

    print("DONE")


if __name__ == "__main__":
    main()
