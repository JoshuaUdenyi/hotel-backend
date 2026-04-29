from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Booking, Room, Guest
from datetime import datetime, date

bookings_bp = Blueprint("bookings", __name__)


def calc_total(room_id, check_in, check_out):
    room = Room.query.get(room_id)
    if not room:
        return 0
    nights = (check_out - check_in).days
    return round(room.price_per_night * max(nights, 1), 2)


@bookings_bp.route("/", methods=["GET"])
@jwt_required()
def get_bookings():
    status = request.args.get("status")
    query = Booking.query
    if status:
        query = query.filter_by(status=status)
    bookings = query.order_by(Booking.check_in.desc()).all()
    return jsonify([b.to_dict() for b in bookings])


@bookings_bp.route("/<int:booking_id>", methods=["GET"])
@jwt_required()
def get_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    return jsonify(booking.to_dict())


@bookings_bp.route("/", methods=["POST"])
@jwt_required()
def create_booking():
    data = request.get_json()
    for field in ["guest_id", "room_id", "check_in", "check_out"]:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    check_in = date.fromisoformat(data["check_in"])
    check_out = date.fromisoformat(data["check_out"])

    if check_out <= check_in:
        return jsonify({"error": "check_out must be after check_in"}), 400

    # Check room availability for these dates
    conflict = Booking.query.filter(
        Booking.room_id == data["room_id"],
        Booking.status.notin_(["cancelled", "checked_out"]),
        Booking.check_in < check_out,
        Booking.check_out > check_in,
    ).first()

    if conflict:
        return jsonify({"error": "Room is not available for selected dates"}), 409

    total = calc_total(data["room_id"], check_in, check_out)
    booking = Booking(
        guest_id=data["guest_id"],
        room_id=data["room_id"],
        check_in=check_in,
        check_out=check_out,
        status="confirmed",
        total_amount=total,
        special_requests=data.get("special_requests"),
    )
    db.session.add(booking)
    db.session.commit()
    return jsonify(booking.to_dict()), 201


@bookings_bp.route("/<int:booking_id>", methods=["PUT"])
@jwt_required()
def update_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    data = request.get_json()

    if "check_in" in data:
        booking.check_in = date.fromisoformat(data["check_in"])
    if "check_out" in data:
        booking.check_out = date.fromisoformat(data["check_out"])
    if "special_requests" in data:
        booking.special_requests = data["special_requests"]
    if "status" in data:
        booking.status = data["status"]

    # Recalculate total if dates changed
    booking.total_amount = calc_total(booking.room_id, booking.check_in, booking.check_out)
    db.session.commit()
    return jsonify(booking.to_dict())


@bookings_bp.route("/<int:booking_id>/checkin", methods=["POST"])
@jwt_required()
def check_in(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status != "confirmed":
        return jsonify({"error": "Booking must be 'confirmed' to check in"}), 400
    booking.status = "checked_in"
    booking.room.status = "occupied"
    db.session.commit()
    return jsonify({"message": "Guest checked in", "booking": booking.to_dict()})


@bookings_bp.route("/<int:booking_id>/checkout", methods=["POST"])
@jwt_required()
def check_out(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status != "checked_in":
        return jsonify({"error": "Guest must be checked in to check out"}), 400
    booking.status = "checked_out"
    booking.room.status = "available"
    db.session.commit()
    return jsonify({"message": "Guest checked out", "booking": booking.to_dict()})


@bookings_bp.route("/<int:booking_id>", methods=["DELETE"])
@jwt_required()
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.status = "cancelled"
    if booking.room.status == "occupied":
        booking.room.status = "available"
    db.session.commit()
    return jsonify({"message": "Booking cancelled"})
