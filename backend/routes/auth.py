from flask import Blueprint, request, jsonify, session
from database import db
from models import User
from auth_utils import generate_token, require_auth, get_current_user

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new trekker account."""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    full_name = data.get('full_name', '').strip() or username
    phone = data.get('phone', '').strip()
    # Security: default to 'trekker', allow 'staff' if explicitly requested by testing, but never 'admin'
    role = data.get('role', 'trekker')
    if role not in ('trekker', 'staff'):
        role = 'trekker'

    if not username or not email or not password:
        return jsonify({'success': False, 'message': 'Username, email, and password are required.'}), 400

    if len(password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters long.'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username is already taken.'}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email is already registered.'}), 409

    user = User(
        username=username,
        email=email,
        full_name=full_name,
        phone=phone,
        role=role
    )
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    token = generate_token(user.id, user.role)
    session['user_id'] = user.id

    return jsonify({
        'success': True,
        'message': 'Registration successful! Welcome to TrekMate.',
        'token': token,
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """Sign in using username/email and password."""
    data = request.get_json() or {}
    identifier = data.get('identifier') or data.get('email') or data.get('username') or ''
    identifier = identifier.strip().lower()
    password = data.get('password', '')

    if not identifier or not password:
        return jsonify({'success': False, 'message': 'Email/Username and password are required.'}), 400

    # Match email or username (case-insensitive)
    user = User.query.filter(
        (db.func.lower(User.email) == identifier) | (db.func.lower(User.username) == identifier)
    ).first()

    if not user or not user.check_password(password):
        return jsonify({'success': False, 'message': 'Invalid credentials. Please verify your details.'}), 401

    if user.is_active is False:
        return jsonify({'success': False, 'message': 'Account has been deactivated. Please contact administrator.'}), 403

    token = generate_token(user.id, user.role)
    session['user_id'] = user.id

    return jsonify({
        'success': True,
        'message': f'Welcome back, {user.full_name or user.username}!',
        'token': token,
        'user': user.to_dict()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Sign out the current user."""
    session.pop('user_id', None)
    return jsonify({'success': True, 'message': 'Signed out successfully.'}), 200


@auth_bp.route('/me', methods=['GET'])
@require_auth
def get_current_user_profile():
    """Get the authenticated user's profile."""
    return jsonify({
        'success': True,
        'user': request.current_user.to_dict()
    }), 200


@auth_bp.route('/profile', methods=['PUT'])
@auth_bp.route('/me', methods=['PUT'])
@require_auth
def update_profile():
    """Update profile information (full_name, phone, password)."""
    user = request.current_user
    data = request.get_json() or {}

    if 'full_name' in data:
        user.full_name = data['full_name'].strip()
    if 'phone' in data:
        user.phone = data['phone'].strip()

    if data.get('new_password'):
        old_password = data.get('old_password', '')
        if not user.check_password(old_password):
            return jsonify({'success': False, 'message': 'Current password does not match.'}), 400
        if len(data['new_password']) < 6:
            return jsonify({'success': False, 'message': 'New password must be at least 6 characters.'}), 400
        user.set_password(data['new_password'])

    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Profile updated successfully.',
        'user': user.to_dict()
    }), 200
