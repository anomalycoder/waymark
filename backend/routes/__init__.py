from routes.health import health_bp
from routes.auth import auth_bp
from routes.treks import treks_bp
from routes.bookings import bookings_bp
from routes.user import user_bp
from routes.admin import admin_bp
from routes.staff import staff_bp

__all__ = [
    'health_bp',
    'auth_bp',
    'treks_bp',
    'bookings_bp',
    'user_bp',
    'admin_bp',
    'staff_bp'
]
