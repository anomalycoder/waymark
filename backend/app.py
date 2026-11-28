import os
import logging
from flask import Flask
from flask_cors import CORS
from config import Config
from database import db, cache
import models  # Ensure all SQLAlchemy models are registered
from routes import (
    health_bp,
    auth_bp,
    treks_bp,
    bookings_bp,
    user_bp,
    admin_bp,
    staff_bp
)
from jobs import start_background_jobs
from seed import seed_database

# Configure clear and informative application logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger('trekmate')


def create_app(config_class=Config, config_overrides=None):
    """
    Application factory for TrekMate Flask backend.
    Initializes database, Redis cache, blueprints, and background tasks.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    if config_overrides:
        app.config.update(config_overrides)

    # Initialize CORS for frontend communication with credentials (cookies & Bearer tokens)
    CORS(
        app,
        supports_credentials=True,
        origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000"
        ]
    )

    # Initialize Database
    db.init_app(app)

    # Initialize Redis Cache (only if not testing)
    if not app.config.get('TESTING', False):
        cache.init_app(app)

    # Register API blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(treks_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)

    # Automatically create SQLite database, tables, and seed initial data on startup
    with app.app_context():
        db.create_all()
        logger.info("SQLite database schema verified / created automatically.")
        seed_database()

    # Start background job scheduler (avoid duplicate thread during Werkzeug reloader, testing, or serverless Vercel)
    if not app.config.get('TESTING', False) and not os.getenv('VERCEL'):
        if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
            start_background_jobs(app)

    return app


# Main entry point for direct execution
app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"Starting TrekMate Flask API on http://127.0.0.1:{port}")
    app.run(host='127.0.0.1', port=port, debug=True)
