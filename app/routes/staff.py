from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Staff

staff_bp = Blueprint("staff", __name__)


@staff_bp.route("/", methods=["GET"])
@jwt_required()
def get_staff():
    staff = Staff.query.order_by(Staff.name).all()
    return jsonify([s.to_dict() for s in staff])


@staff_bp.route("/<int:staff_id>", methods=["GET"])
@jwt_required()
def get_staff_member(staff_id):
    s = Staff.query.get_or_404(staff_id)
    return jsonify(s.to_dict())


@staff_bp.route("/", methods=["POST"])
@jwt_required()
def create_staff():
    data = request.get_json()
    for field in ["name", "email", "password"]:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    if Staff.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already in use"}), 409

    s = Staff(
        name=data["name"],
        email=data["email"],
        role=data.get("role", "staff"),
        duty=data.get("duty"),
    )
    s.set_password(data["password"])
    db.session.add(s)
    db.session.commit()
    return jsonify(s.to_dict()), 201


@staff_bp.route("/<int:staff_id>", methods=["PUT"])
@jwt_required()
def update_staff(staff_id):
    s = Staff.query.get_or_404(staff_id)
    data = request.get_json()
    for field in ["name", "email", "role", "duty", "is_active"]:
        if field in data:
            setattr(s, field, data[field])
    if "password" in data:
        s.set_password(data["password"])
    db.session.commit()
    return jsonify(s.to_dict())


@staff_bp.route("/<int:staff_id>", methods=["DELETE"])
@jwt_required()
def deactivate_staff(staff_id):
    s = Staff.query.get_or_404(staff_id)
    s.is_active = False
    db.session.commit()
    return jsonify({"message": "Staff deactivated"})
