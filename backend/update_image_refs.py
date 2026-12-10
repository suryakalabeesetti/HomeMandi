"""One-off script: point restaurant/menu-item image columns at the new local WebP
assets under frontend/public/images/, instead of the Unsplash URLs. Idempotent -
safe to re-run. Does not touch any other column, row, or table."""
from app.database import SessionLocal
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem

REST_COVER = {
    "royal-mandi-house": "/images/restaurants/royal-mandi-house.webp",
    "arabian-nights-mandi": "/images/restaurants/arabian-nights-mandi.webp",
    "mandi-mahal": "/images/restaurants/mandi-mahal.webp",
    "desert-spice-mandi": "/images/restaurants/desert-spice-mandi.webp",
    "sultans-mandi-court": "/images/restaurants/sultans-mandi-court.webp",
    "old-city-mandi-junction": "/images/restaurants/old-city-mandi-junction.webp",
    "al-noor-mandi": "/images/restaurants/al-noor-mandi.webp",
    "vizag-mandi-bay": "/images/restaurants/vizag-mandi-bay.webp",
    "uddanam-mandi-house": "/images/restaurants/uddanam-mandi-house.webp",
    "godavari-mandi-mahal": "/images/restaurants/godavari-mandi-mahal.webp",
    "kakinada-coastal-mandi": "/images/restaurants/kakinada-coastal-mandi.webp",
}

ITEM_IMAGE = {
    "Chicken Mandi": "/images/menu/chicken-mandi.webp",
    "Mutton Mandi": "/images/menu/mutton-mandi.webp",
    "Special Mandi": "/images/menu/special-mandi.webp",
    "Family Mandi Platter": "/images/menu/family-mandi-platter.webp",
    "Chicken Kebab Starter": "/images/menu/chicken-kebab-starter.webp",
    "Mandi Soup": "/images/menu/mandi-soup.webp",
    "Grilled Chicken Combo": "/images/menu/grilled-chicken-combo.webp",
    "Roasted Chicken Mandi": "/images/menu/roasted-chicken-mandi.webp",
    "Mutton Curry Mandi": "/images/menu/mutton-curry-mandi.webp",
    "Arabic Salad": "/images/menu/arabic-salad.webp",
    "Mint Lassi": "/images/menu/mint-lassi.webp",
    "Arabic Tea": "/images/menu/arabic-tea.webp",
    "Soft Drink": "/images/menu/soft-drink.webp",
    "Rice Platter": "/images/menu/rice-platter.webp",
}


def main():
    db = SessionLocal()
    rest_updated = 0
    for r in db.query(Restaurant).all():
        new_cover = REST_COVER.get(r.slug)
        if new_cover and r.cover_image != new_cover:
            r.cover_image = new_cover
            rest_updated += 1

    item_updated = 0
    for i in db.query(MenuItem).all():
        new_image = ITEM_IMAGE.get(i.name)
        if new_image and i.image != new_image:
            i.image = new_image
            item_updated += 1

    db.commit()
    print(f"Restaurants updated: {rest_updated}")
    print(f"Menu items updated: {item_updated}")
    db.close()


if __name__ == "__main__":
    main()
