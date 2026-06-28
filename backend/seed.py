"""
Seed script — run once to populate the database with an admin account and sample data.

Usage:
    python seed.py
"""

from app.database import SessionLocal, engine
from app import models
from app.core.security import hash_password

# Create all tables
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # ── Admin user ──────────────────────────────────────────────
    if not db.query(models.User).filter(models.User.email == "admin@restaurant.com").first():
        admin = models.User(
            full_name = "Restaurant Admin",
            email     = "admin@restaurant.com",
            password  = hash_password("admin123"),
            role      = models.UserRole.admin,
        )
        db.add(admin)
        print("✅ Admin user created  →  admin@restaurant.com / admin123")
    else:
        print("ℹ️  Admin user already exists")

    # ── Sample tables ───────────────────────────────────────────
    tables = [
        {"table_number": "T01", "capacity": 2,  "location": "Indoor"},
        {"table_number": "T02", "capacity": 4,  "location": "Indoor"},
        {"table_number": "T03", "capacity": 4,  "location": "Outdoor"},
        {"table_number": "T04", "capacity": 6,  "location": "Outdoor"},
        {"table_number": "T05", "capacity": 8,  "location": "Private Room"},
        {"table_number": "T06", "capacity": 2,  "location": "Rooftop"},
        {"table_number": "T07", "capacity": 10, "location": "Private Room"},
    ]
    for t in tables:
        if not db.query(models.Table).filter(models.Table.table_number == t["table_number"]).first():
            db.add(models.Table(**t))
    print("✅ Sample tables created")

    # ── Sample menu ─────────────────────────────────────────────
    menu_items = [
        # Starters
        {"name": "Garlic Bread",          "category": "Starter", "price": 3.50,  "description": "Toasted bread with garlic butter"},
        {"name": "Caesar Salad",           "category": "Starter", "price": 5.00,  "description": "Romaine lettuce, croutons, parmesan"},
        {"name": "Soup of the Day",        "category": "Starter", "price": 4.50,  "description": "Chef's daily soup selection"},
        # Mains
        {"name": "Grilled Chicken",        "category": "Main",    "price": 12.50, "description": "Herb-marinated grilled chicken breast"},
        {"name": "Beef Burger",            "category": "Main",    "price": 11.00, "description": "Angus beef patty, lettuce, tomato, cheese"},
        {"name": "Pasta Carbonara",        "category": "Main",    "price": 10.00, "description": "Creamy carbonara with bacon"},
        {"name": "Grilled Salmon",         "category": "Main",    "price": 14.50, "description": "Atlantic salmon with seasonal vegetables"},
        {"name": "Vegetable Stir Fry",    "category": "Main",    "price": 9.50,  "description": "Seasonal vegetables in oyster sauce"},
        # Desserts
        {"name": "Chocolate Lava Cake",   "category": "Dessert", "price": 6.00,  "description": "Warm chocolate cake with vanilla ice cream"},
        {"name": "Cheesecake",            "category": "Dessert", "price": 5.50,  "description": "New York-style cheesecake"},
        {"name": "Ice Cream (3 scoops)",  "category": "Dessert", "price": 4.00,  "description": "Choice of flavours"},
        # Drinks
        {"name": "Fresh Orange Juice",    "category": "Drink",   "price": 3.00,  "description": "Freshly squeezed"},
        {"name": "Sparkling Water",       "category": "Drink",   "price": 2.00,  "description": "500ml bottle"},
        {"name": "Soft Drink",            "category": "Drink",   "price": 2.50,  "description": "Coke, Sprite, Fanta"},
        {"name": "Coffee",                "category": "Drink",   "price": 2.80,  "description": "Espresso, Latte, or Cappuccino"},
    ]
    for m in menu_items:
        if not db.query(models.Menu).filter(models.Menu.name == m["name"]).first():
            db.add(models.Menu(**m))
    print("✅ Sample menu items created")

    db.commit()
    print("\n🎉 Database seeded successfully!")

except Exception as e:
    db.rollback()
    print(f"❌ Seeding failed: {e}")
finally:
    db.close()
