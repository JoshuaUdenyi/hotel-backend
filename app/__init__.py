from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import os

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)

    # Config
    # Railway provides DATABASE_URL with the legacy "postgres://" scheme;
    # SQLAlchemy 1.4+ requires "postgresql://".
    database_url = os.environ.get("DATABASE_URL", "sqlite:///hotel.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "super-secret-change-in-prod")

    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.rooms import rooms_bp
    from app.routes.guests import guests_bp
    from app.routes.bookings import bookings_bp
    from app.routes.staff import staff_bp
    from app.routes.payments import payments_bp
    from app.routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(rooms_bp, url_prefix="/api/rooms")
    app.register_blueprint(guests_bp, url_prefix="/api/guests")
    app.register_blueprint(bookings_bp, url_prefix="/api/bookings")
    app.register_blueprint(staff_bp, url_prefix="/api/staff")
    app.register_blueprint(payments_bp, url_prefix="/api/payments")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")

    with app.app_context():
        db.create_all()

    return app
