from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Guest

guests_bp = Blueprint("guests", __name__)


@guests_bp.route("/", methods=["GET"])
@jwt_required()
def get_guests():
    search = request.args.get("search", "")
    if search:
        guests = Guest.query.filter(Guest.full_name.ilike(f"%{search}%")).all()
    else:
        guests = Guest.query.order_by(Guest.full_name).all()
    return jsonify([g.to_dict() for g in guests])


@guests_bp.route("/<int:guest_id>", methods=["GET"])
@jwt_required()
def get_guest(guest_id):
    guest = Guest.query.get_or_404(guest_id)
    return jsonify(guest.to_dict())


@guests_bp.route("/", methods=["POST"])
@jwt_required()
def create_guest():
    data = request.get_json()
    if not data.get("full_name"):
        return jsonify({"error": "'full_name' is required"}), 400

    guest = Guest(
        full_name=data["full_name"],
        email=data.get("email"),
        phone=data.get("phone"),
        id_type=data.get("id_type"),
        id_number=data.get("id_number"),
        nationality=data.get("nationality"),
        notes=data.get("notes"),
    )
    db.session.add(guest)
    db.session.commit()
    return jsonify(guest.to_dict()), 201


@guests_bp.route("/<int:guest_id>", methods=["PUT"])
@jwt_required()
def update_guest(guest_id):
    guest = Guest.query.get_or_404(guest_id)
    data = request.get_json()
    for field in ["full_name", "email", "phone", "id_type", "id_number", "nationality", "notes"]:
        if field in data:
            setattr(guest, field, data[field])
    db.session.commit()
    return jsonify(guest.to_dict())


@guests_bp.route("/<int:guest_id>", methods=["DELETE"])
@jwt_required()
def delete_guest(guest_id):
    guest = Guest.query.get_or_404(guest_id)
    db.session.delete(guest)
    db.session.commit()
    return jsonify({"message": "Guest deleted"})
