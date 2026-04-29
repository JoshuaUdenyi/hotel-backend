from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class Staff(db.Model):
    __tablename__ = "staff"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), default="staff")  # admin | staff
    duty = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "duty": self.duty,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }


class Room(db.Model):
    __tablename__ = "rooms"
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(10), unique=True, nullable=False)
    type = db.Column(db.String(50), nullable=False)   # single | double | suite
    floor = db.Column(db.Integer)
    price_per_night = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="available")  # available | occupied | maintenance
    amenities = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "number": self.number,
            "type": self.type,
            "floor": self.floor,
            "price_per_night": self.price_per_night,
            "status": self.status,
            "amenities": self.amenities,
            "created_at": self.created_at.isoformat(),
        }


class Guest(db.Model):
    __tablename__ = "guests"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    id_type = db.Column(db.String(50))   # passport | national_id | drivers_license
    id_number = db.Column(db.String(100))
    nationality = db.Column(db.String(80))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking", back_populates="guest", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "id_type": self.id_type,
            "id_number": self.id_number,
            "nationality": self.nationality,
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
        }


class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey("guests.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), default="confirmed")  # confirmed | checked_in | checked_out | cancelled
    total_amount = db.Column(db.Float)
    special_requests = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    guest = db.relationship("Guest", back_populates="bookings")
    room = db.relationship("Room")
    payment = db.relationship("Payment", back_populates="booking", uselist=False)

    def to_dict(self):
        return {
            "id": self.id,
            "guest_id": self.guest_id,
            "guest_name": self.guest.full_name if self.guest else None,
            "room_id": self.room_id,
            "room_number": self.room.number if self.room else None,
            "check_in": self.check_in.isoformat(),
            "check_out": self.check_out.isoformat(),
            "status": self.status,
            "total_amount": self.total_amount,
            "special_requests": self.special_requests,
            "created_at": self.created_at.isoformat(),
        }


class Payment(db.Model):
    __tablename__ = "payments"
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(50))  # cash | card | transfer
    status = db.Column(db.String(30), default="pending")  # pending | paid | refunded
    notes = db.Column(db.Text)
    paid_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    booking = db.relationship("Booking", back_populates="payment")

    def to_dict(self):
        return {
            "id": self.id,
            "booking_id": self.booking_id,
            "amount": self.amount,
            "method": self.method,
            "status": self.status,
            "notes": self.notes,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
            "created_at": self.created_at.isoformat(),
        }
