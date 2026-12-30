"""Add sample packages:  python seed.py   (safe to run again)"""
import secrets
from datetime import datetime, timezone

from werkzeug.security import generate_password_hash

DEMO_EMAIL = "demo@payanam.test"

# name, city, price, days, category, image
SAMPLES = [
    ("Gardens and City Lights", "Singapore", 24500, 3, "Family", "singapore-day"),
    ("Marina Evening Escape", "Singapore", 31200, 4, "Couple", "singapore-sunset"),
    ("Singapore After Dark", "Singapore", 27800, 4, "Friends", "singapore-night"),
    ("Island Temples and Beaches", "Bali", 21900, 5, "Family", "bali-day"),
    ("Bali Sunset Retreat", "Bali", 29400, 6, "Couple", "bali-sunset"),
    ("Volcano Sunrise Trek", "Bali", 18600, 4, "Solo", "bali-night"),
    ("Temples of Bangkok", "Bangkok", 15900, 3, "Family", "bangkok-day"),
    ("Riverside Bangkok", "Bangkok", 19700, 4, "Couple", "bangkok-sunset"),
    ("Bangkok Night Markets", "Bangkok", 14300, 3, "Friends", "bangkok-night"),
    ("Old Quarter Walks", "Hanoi", 17200, 4, "Solo", "hanoi-day"),
    ("Hanoi Lakeside Holiday", "Hanoi", 22800, 5, "Family", "hanoi-sunset"),
    ("Lantern Nights in Hanoi", "Hanoi", 19900, 4, "Couple", "hanoi-night"),
    ("Kuala Lumpur Family Break", "Kuala Lumpur", 18400, 3, "Family", "kuala-lumpur-day"),
    ("Twin Towers Weekend", "Kuala Lumpur", 16700, 3, "Friends", "kuala-lumpur-sunset"),
    ("KL Skyline Nights", "Kuala Lumpur", 20500, 4, "Couple", "kuala-lumpur-night"),
    ("Phuket Island Hopping", "Phuket", 23600, 4, "Friends", "phuket-day"),
    ("Longtail Sunset Cruise", "Phuket", 28900, 5, "Couple", "phuket-sunset"),
    ("Quiet Bays of Phuket", "Phuket", 20100, 4, "Solo", "phuket-night"),
]


def seed(db):
    """Return (packages added, demo password or None if the demo user already existed)."""
    now = datetime.now(timezone.utc)
    password = None
    user = db.users.find_one({"email": DEMO_EMAIL})
    if user is None:
        password = secrets.token_urlsafe(9)
        user = {
            "name": "Payanam Team",
            "email": DEMO_EMAIL,
            "password_hash": generate_password_hash(password),
            "created_at": now,
        }
        db.users.insert_one(user)

    added = 0
    for name, city, price, days, category, image in SAMPLES:
        if db.packages.find_one({"package_name": name, "created_by.id": user["_id"]}):
            continue
        db.packages.insert_one({
            "package_name": name,
            "city_name": city,
            "package_price": price,
            "package_total_days": days,
            "package_category": category,
            "package_image": f"/uploads/samples/{image}.jpg",
            "created_by": {"id": user["_id"], "name": user["name"]},
            "created_at": now,
        })
        added += 1
    return added, password


if __name__ == "__main__":
    from app import create_app

    added, password = seed(create_app().db)
    print(f"Added {added} sample packages.")
    if password:
        print(f"Demo login: {DEMO_EMAIL}  password: {password}")
        print("Note the password now; it is not stored in readable form.")
