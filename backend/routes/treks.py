from flask import Blueprint, request, jsonify
from database import db, cache
from models import Trek, TrekSlot

treks_bp = Blueprint('treks', __name__, url_prefix='/api/treks')

@treks_bp.route('', methods=['GET'])
def get_all_treks():
    """
    Public trek discovery endpoint.
    Supports filtering by search query, difficulty, location, and max duration.
    Uses caching for instant performance.
    """
    search = request.args.get('search', '').strip().lower()
    difficulty = request.args.get('difficulty', '').strip()
    location = request.args.get('location', '').strip().lower()
    max_duration = request.args.get('max_duration', type=int)
    max_price = request.args.get('max_price', type=float)

    cache_key = f"treks:list:{search or ''}:{difficulty or ''}:{location or ''}:{max_duration or ''}:{max_price or ''}"
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return jsonify({'success': True, 'source': 'cache', 'data': cached_data}), 200

    query = Trek.query.filter_by(is_active=True)

    if difficulty:
        query = query.filter(Trek.difficulty.ilike(difficulty))

    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))

    if max_duration:
        query = query.filter(Trek.duration_days <= max_duration)

    if max_price:
        query = query.filter(Trek.price <= max_price)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Trek.title.ilike(search_pattern)) | (Trek.location.ilike(search_pattern))
        )

    treks = query.order_by(Trek.id.asc()).all()
    result = [t.to_dict(include_slots=True) for t in treks]

    cache.set(cache_key, result, ttl_seconds=300)

    return jsonify({'success': True, 'source': 'database', 'data': result}), 200


@treks_bp.route('/<int:trek_id>', methods=['GET'])
def get_trek_details(trek_id):
    """
    Get detailed information for a single trek, including departure slots.
    """
    cache_key = f"trek:detail:{trek_id}"
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return jsonify({'success': True, 'source': 'cache', 'data': cached_data}), 200

    trek = db.session.get(Trek, trek_id)
    if not trek or not trek.is_active:
        return jsonify({'success': False, 'message': 'Trek expedition not found or inactive.'}), 404

    data = trek.to_dict(include_slots=True)
    cache.set(cache_key, data, ttl_seconds=300)

    return jsonify({'success': True, 'source': 'database', 'data': data}), 200
