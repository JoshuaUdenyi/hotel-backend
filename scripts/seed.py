"""
Run once to create an admin account and seed demo data.
Usage: python scripts/seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import inspect, text
from app import create_app, db
from app.models import Staff, Room, Guest, Booking, Payment
from datetime import date, timedelta

# ── Database URL fix ────────────────────────────────────────────────────────
# Railway exposes DATABASE_URL with the legacy "postgres://" scheme.
# SQLAlchemy 1.4+ requires "postgresql://".  Patch the env var before
# create_app() reads it so the fix applies everywhere.
_db_url = os.environ.get("DATABASE_URL", "")
if _db_url.startswith("postgres://"):
    os.environ["DATABASE_URL"] = _db_url.replace("postgres://", "postgresql://", 1)
    print(f"🔧 Rewrote DATABASE_URL scheme: postgres:// → postgresql://")

app = create_app()

with app.app_context():
    # ── 1. Create tables ────────────────────────────────────────────────────
    print("⏳ Running db.create_all() …")
    db.create_all()

    # Flush the DDL to the server and confirm the tables are visible.
    db.session.execute(text("COMMIT"))

    inspector = inspect(db.engine)
    existing_tables = inspector.get_table_names()
    expected_tables = {"staff", "rooms", "guests", "bookings", "payments"}
    missing = expected_tables - set(existing_tables)

    if missing:
        print(f"❌ Table creation failed — missing tables: {missing}", file=sys.stderr)
        sys.exit(1)

    print(f"✅ All tables present: {sorted(existing_tables)}")

    # ── 2. Seed data ────────────────────────────────────────────────────────
    try:
        # Admin user
        if not Staff.query.filter_by(email="admin@hotel.com").first():
            admin = Staff(name="Admin", email="admin@hotel.com", role="admin", duty="Hotel Manager")
            admin.set_password("admin123")
            db.session.add(admin)
            print("✅ Admin created: admin@hotel.com / admin123")
        else:
            print("ℹ️  Admin already exists, skipping")

        # Demo rooms
        room_data = [
            {"number": "101", "type": "single", "floor": 1, "price_per_night": 50.0,  "amenities": "WiFi, TV"},
            {"number": "102", "type": "single", "floor": 1, "price_per_night": 50.0,  "amenities": "WiFi, TV"},
            {"number": "201", "type": "double", "floor": 2, "price_per_night": 90.0,  "amenities": "WiFi, TV, Mini-bar"},
            {"number": "202", "type": "double", "floor": 2, "price_per_night": 90.0,  "amenities": "WiFi, TV, Mini-bar"},
            {"number": "301", "type": "suite",  "floor": 3, "price_per_night": 200.0, "amenities": "WiFi, TV, Jacuzzi, Mini-bar"},
        ]
        rooms_added = 0
        for rd in room_data:
            if not Room.query.filter_by(number=rd["number"]).first():
                db.session.add(Room(**rd))
                rooms_added += 1
        print(f"✅ {rooms_added} new demo room(s) added (skipped {len(room_data) - rooms_added} existing)")

        # Demo guest
        if not Guest.query.filter_by(email="john@example.com").first():
            guest = Guest(
                full_name="John Doe",
                email="john@example.com",
                phone="+1-555-0001",
                id_type="passport",
                id_number="AB123456",
                nationality="American",
            )
            db.session.add(guest)
            print("✅ Demo guest created: John Doe")
        else:
            print("ℹ️  Demo guest already exists, skipping")

        db.session.commit()
        print("\n🎉 Seed complete. Login with admin@hotel.com / admin123")

    except Exception as exc:
        db.session.rollback()
        print(f"❌ Seed failed: {exc}", file=sys.stderr)
        sys.exit(1)
