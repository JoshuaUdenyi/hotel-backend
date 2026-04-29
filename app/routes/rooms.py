from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Room

rooms_bp = Blueprint("rooms", __name__)


@rooms_bp.route("/", methods=["GET"])
@jwt_required()
def get_rooms():
    status = request.args.get("status")
    query = Room.query
    if status:
        query = query.filter_by(status=status)
    rooms = query.order_by(Room.number).all()
    return jsonify([r.to_dict() for r in rooms])


@rooms_bp.route("/<int:room_id>", methods=["GET"])
@jwt_required()
def get_room(room_id):
    room = Room.query.get_or_404(room_id)
    return jsonify(room.to_dict())


@rooms_bp.route("/", methods=["POST"])
@jwt_required()
def create_room():
    data = request.get_json()
    for field in ["number", "type", "price_per_night"]:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    if Room.query.filter_by(number=data["number"]).first():
        return jsonify({"error": "Room number already exists"}), 409

    room = Room(
        number=data["number"],
        type=data["type"],
        floor=data.get("floor"),
        price_per_night=data["price_per_night"],
        status=data.get("status", "available"),
        amenities=data.get("amenities"),
    )
    db.session.add(room)
    db.session.commit()
    return jsonify(room.to_dict()), 201


@rooms_bp.route("/<int:room_id>", methods=["PUT"])
@jwt_required()
def update_room(room_id):
    room = Room.query.get_or_404(room_id)
    data = request.get_json()
    for field in ["number", "type", "floor", "price_per_night", "status", "amenities"]:
        if field in data:
            setattr(room, field, data[field])
    db.session.commit()
    return jsonify(room.to_dict())


@rooms_bp.route("/<int:room_id>", methods=["DELETE"])
@jwt_required()
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    return jsonify({"message": "Room deleted"})
