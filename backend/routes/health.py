from datetime import datetime, timezone
from flask import Blueprint, jsonify
from database import cache, db

health_bp = Blueprint('health', __name__, url_prefix='/api')

@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify Flask API, database, and Redis cache status.
    """
    # Verify database connection
    db_status = "connected"
    try:
        # Simple lightweight query to check SQLite responsiveness
        db.session.execute(db.text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {str(e)}"

    # Check Redis status
    redis_status = cache.get_status()

    return jsonify({
        "status": "ok",
        "service": "TrekMate Backend API",
        "database": db_status,
        "redis": redis_status,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200
