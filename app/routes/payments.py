from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Payment
from datetime import datetime

payments_bp = Blueprint("payments", __name__)


@payments_bp.route("/", methods=["GET"])
@jwt_required()
def get_payments():
    status = request.args.get("status")
    query = Payment.query
    if status:
        query = query.filter_by(status=status)
    payments = query.order_by(Payment.created_at.desc()).all()
    return jsonify([p.to_dict() for p in payments])


@payments_bp.route("/<int:payment_id>", methods=["GET"])
@jwt_required()
def get_payment(payment_id):
    p = Payment.query.get_or_404(payment_id)
    return jsonify(p.to_dict())


@payments_bp.route("/", methods=["POST"])
@jwt_required()
def create_payment():
    data = request.get_json()
    for field in ["booking_id", "amount"]:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    p = Payment(
        booking_id=data["booking_id"],
        amount=data["amount"],
        method=data.get("method", "cash"),
        status=data.get("status", "pending"),
        notes=data.get("notes"),
    )
    if data.get("status") == "paid":
        p.paid_at = datetime.utcnow()

    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201


@payments_bp.route("/<int:payment_id>", methods=["PUT"])
@jwt_required()
def update_payment(payment_id):
    p = Payment.query.get_or_404(payment_id)
    data = request.get_json()
    for field in ["amount", "method", "status", "notes"]:
        if field in data:
            setattr(p, field, data[field])
    if data.get("status") == "paid" and not p.paid_at:
        p.paid_at = datetime.utcnow()
    db.session.commit()
    return jsonify(p.to_dict())


@payments_bp.route("/<int:payment_id>", methods=["DELETE"])
@jwt_required()
def delete_payment(payment_id):
    p = Payment.query.get_or_404(payment_id)
    db.session.delete(p)
    db.session.commit()
    return jsonify({"message": "Payment record deleted"})
