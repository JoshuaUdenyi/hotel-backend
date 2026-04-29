from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Room, Booking, Payment, Guest
from datetime import date
from sqlalchemy import func

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/", methods=["GET"])
@jwt_required()
def dashboard():
    today = date.today()

    # Room stats
    total_rooms = Room.query.count()
    occupied = Room.query.filter_by(status="occupied").count()
    available = Room.query.filter_by(status="available").count()
    maintenance = Room.query.filter_by(status="maintenance").count()
    occupancy_rate = round((occupied / total_rooms * 100), 1) if total_rooms else 0

    # Bookings today
    checkins_today = Booking.query.filter(
        Booking.check_in == today, Booking.status == "confirmed"
    ).count()
    checkouts_today = Booking.query.filter(
        Booking.check_out == today, Booking.status == "checked_in"
    ).count()

    # Revenue
    revenue_result = db.session.query(func.sum(Payment.amount)).filter_by(status="paid").scalar()
    total_revenue = round(revenue_result or 0, 2)

    # Recent bookings
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()

    return jsonify({
        "rooms": {
            "total": total_rooms,
            "occupied": occupied,
            "available": available,
            "maintenance": maintenance,
            "occupancy_rate": occupancy_rate,
        },
        "bookings": {
            "checkins_today": checkins_today,
            "checkouts_today": checkouts_today,
            "total_active": Booking.query.filter_by(status="checked_in").count(),
        },
        "revenue": {
            "total_collected": total_revenue,
            "pending": round(
                db.session.query(func.sum(Payment.amount)).filter_by(status="pending").scalar() or 0, 2
            ),
        },
        "guests": {
            "total": Guest.query.count(),
        },
        "recent_bookings": [b.to_dict() for b in recent_bookings],
    })
