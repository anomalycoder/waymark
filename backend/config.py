import os
from dotenv import load_dotenv

# Determine backend base directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Load environment variables from .env if present
load_dotenv(os.path.join(BASE_DIR, '.env'))

class Config:
    """Base application configuration."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'trekmate-dev-secret-key-mad2-2026')

    # SQLite Database Configuration (programmatic, stored directly in backend folder or /tmp on Vercel)
    if os.getenv('VERCEL'):
        _db_path = '/tmp/trekmate.db'
    else:
        _db_path = os.path.join(BASE_DIR, 'trekmate.db').replace('\\', '/')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL') or f"sqlite:///{_db_path}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session Configuration (Flask session support)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = False  # Set to True in HTTPS production

    # Redis Cache Configuration
    REDIS_HOST = os.getenv('REDIS_HOST', '127.0.0.1')
    REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB = int(os.getenv('REDIS_DB', 0))
    REDIS_ENABLED = os.getenv('REDIS_ENABLED', 'True').lower() in ('true', '1', 'yes')

    # SMTP Email Configuration (configurable via environment variables)
    SMTP_SERVER = os.getenv('SMTP_SERVER', '127.0.0.1')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 1025))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    SMTP_USE_TLS = os.getenv('SMTP_USE_TLS', 'False').lower() in ('true', '1', 'yes')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@trekmate.in')
    ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', 'admin@trekmate.in')

    # CORS Frontend Origins
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:5173')
