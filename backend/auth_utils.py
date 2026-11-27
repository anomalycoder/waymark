from functools import wraps
from flask import request, session, jsonify, current_app
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from database import db
from models import User

def get_serializer():
    """Create serializer using app secret key."""
    secret_key = current_app.config.get('SECRET_KEY', 'trekmate-dev-secret-key-mad2-2026')
    return URLSafeTimedSerializer(secret_key, salt='trekmate-auth-salt')

def generate_token(user_id, role):
    """Generate a signed timed auth token for the user."""
    s = get_serializer()
    return s.dumps({'user_id': user_id, 'role': role})

def verify_token(token, max_age=86400):
    """Verify and decode auth token. Defaults to 24 hours validity."""
    s = get_serializer()
    try:
        data = s.loads(token, max_age=max_age)
        return data
    except (SignatureExpired, BadSignature, Exception):
        return None

def get_current_user():
    """
    Extract user from Bearer header or session cookie.
    Returns User instance or None.
    """
    # 1. Check Authorization Bearer header
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[7:].strip()
        data = verify_token(token)
        if data and 'user_id' in data:
            return db.session.get(User, data['user_id'])

    # 2. Check Flask session cookie
    user_id = session.get('user_id')
    if user_id:
        return db.session.get(User, user_id)

    return None

def require_auth(f):
    """Decorator requiring a valid logged-in user."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'Authentication required. Please sign in.'}), 401
        if user.is_active is False:
            return jsonify({'success': False, 'message': 'Your account has been deactivated. Please contact administrator.'}), 403
        request.current_user = user
        return f(*args, **kwargs)
    return decorated

def require_role(*allowed_roles):
    """Decorator requiring specific role(s) (e.g. 'admin', 'staff', 'trekker')."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({'success': False, 'message': 'Authentication required.'}), 401
            if user.is_active is False:
                return jsonify({'success': False, 'message': 'Your account has been deactivated. Please contact administrator.'}), 403
            if user.role not in allowed_roles:
                return jsonify({'success': False, 'message': f'Access forbidden. Role {allowed_roles} required.'}), 403
            request.current_user = user
            return f(*args, **kwargs)
        return decorated
    return decorator
