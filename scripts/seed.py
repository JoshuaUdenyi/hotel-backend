"""
Run once to create an admin account and seed demo data.
Usage: python scripts/seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Staff, Room, Guest, Booking, Payment
from datetime import date, timedelta

app = create_app()

with app.app_context():
    db.create_all()

    # Admin user
    if not Staff.query.filter_by(email="admin@hotel.com").first():
        admin = Staff(name="Admin", email="admin@hotel.com", role="admin", duty="Hotel Manager")
        admin.set_password("admin123")
        db.session.add(admin)
        print("✅ Admin created: admin@hotel.com / admin123")

    # Demo rooms
    room_data = [
        {"number": "101", "type": "single", "floor": 1, "price_per_night": 50.0, "amenities": "WiFi, TV"},
        {"number": "102", "type": "single", "floor": 1, "price_per_night": 50.0, "amenities": "WiFi, TV"},
        {"number": "201", "type": "double", "floor": 2, "price_per_night": 90.0, "amenities": "WiFi, TV, Mini-bar"},
        {"number": "202", "type": "double", "floor": 2, "price_per_night": 90.0, "amenities": "WiFi, TV, Mini-bar"},
        {"number": "301", "type": "suite",  "floor": 3, "price_per_night": 200.0, "amenities": "WiFi, TV, Jacuzzi, Mini-bar"},
    ]
    for rd in room_data:
        if not Room.query.filter_by(number=rd["number"]).first():
            db.session.add(Room(**rd))
    print("✅ 5 demo rooms created")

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
    
    db.session.commit()
    print("✅ Demo guest created")
    print("\n🎉 Seed complete. Login with admin@hotel.com / admin123")
