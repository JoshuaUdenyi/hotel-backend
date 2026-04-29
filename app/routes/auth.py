from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import Staff

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new staff member (admin only in production — open for setup)."""
    data = request.get_json()
    required = ["name", "email", "password"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    if Staff.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already registered"}), 409

    staff = Staff(
        name=data["name"],
        email=data["email"],
        role=data.get("role", "staff"),
        duty=data.get("duty"),
    )
    staff.set_password(data["password"])
    db.session.add(staff)
    db.session.commit()
    return jsonify({"message": "Staff created", "staff": staff.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Login and receive a JWT token."""
    data = request.get_json()
    staff = Staff.query.filter_by(email=data.get("email")).first()
    if not staff or not staff.check_password(data.get("password", "")):
        return jsonify({"error": "Invalid email or password"}), 401
    if not staff.is_active:
        return jsonify({"error": "Account deactivated"}), 403

    token = create_access_token(identity=str(staff.id))
    return jsonify({
        "access_token": token,
        "staff": staff.to_dict()
    })


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Get currently logged-in staff info."""
    staff_id = get_jwt_identity()
    staff = Staff.query.get_or_404(staff_id)
    return jsonify(staff.to_dict())
