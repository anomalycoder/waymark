from datetime import datetime, date, timezone
from flask import Blueprint, jsonify, request
from database import db, cache
from models import User, Trek, TrekSlot, Booking, StaffAssignment
from auth_utils import require_role

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/stats', methods=['GET'])
@require_role('admin')
def get_admin_stats():
    """
    Get aggregated system statistics for the admin dashboard.
    Cached with Redis.
    """
    cache_key = "admin:stats"
    cached = cache.get(cache_key)
    if cached is not None:
        return jsonify({'success': True, 'source': 'cache', 'data': cached}), 200

    today = date.today()

    total_users = User.query.count()
    total_trekkers = User.query.filter_by(role='trekker').count()
    total_staff = User.query.filter_by(role='staff').count()

    total_treks = Trek.query.count()
    active_treks = Trek.query.filter_by(is_active=True).count()

    total_bookings = Booking.query.count()
    confirmed_bookings = Booking.query.filter_by(status='confirmed').count()
    cancelled_bookings = Booking.query.filter_by(status='cancelled').count()

    total_revenue = db.session.query(db.func.sum(Booking.total_price))\
        .filter(Booking.status == 'confirmed').scalar() or 0.0

    upcoming_slots = TrekSlot.query.filter(TrekSlot.start_date >= today).count()

    # Difficulty breakdown
    easy_treks = Trek.query.filter_by(difficulty='Easy').count()
    moderate_treks = Trek.query.filter_by(difficulty='Moderate').count()
    challenging_treks = Trek.query.filter_by(difficulty='Challenging').count()

    # Recent 5 bookings
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()

    # Popular treks ranking
    popular_treks = []
    for trek in Trek.query.filter_by(is_active=True).all():
        b_count = 0
        p_count = 0
        for slot in trek.slots:
            for b in slot.bookings:
                if b.status == 'confirmed':
                    b_count += 1
                    p_count += b.num_trekkers
        popular_treks.append({
            'id': trek.id,
            'title': trek.title,
            'location': trek.location,
            'difficulty': trek.difficulty,
            'bookings_count': b_count,
            'participants_count': p_count
        })
    popular_treks.sort(key=lambda x: (x['participants_count'], x['bookings_count']), reverse=True)

    # Staff performance
    staff_performance = []
    for staff in User.query.filter_by(role='staff').all():
        assignments = StaffAssignment.query.filter_by(staff_id=staff.id).all()
        completed_count = 0
        for a in assignments:
            if a.slot and (a.slot.status == 'completed' or (a.slot.end_date and a.slot.end_date < today)):
                completed_count += 1
        staff_performance.append({
            'id': staff.id,
            'full_name': staff.full_name or staff.username,
            'username': staff.username,
            'email': staff.email,
            'phone': staff.phone,
            'assigned_count': len(assignments),
            'completed_count': completed_count,
            'is_active': staff.is_active
        })

    # Recent activities log (bookings, staff, updates)
    recent_activities = []
    for b in recent_bookings:
        recent_activities.append({
            'type': 'booking',
            'icon': 'bi-ticket-perforated',
            'title': f"Booking #{b.id} ({b.status.capitalize()})",
            'description': f"{b.user.full_name or b.user.username} reserved {b.num_trekkers} seat(s) for {b.slot.trek.title if (b.slot and b.slot.trek) else 'Trek'}.",
            'time': b.created_at.strftime('%d %b, %H:%M') if b.created_at else 'Recent'
        })

    stats_data = {
        'total_users': total_users,
        'total_trekkers': total_trekkers,
        'total_staff': total_staff,
        'total_treks': total_treks,
        'active_treks': active_treks,
        'total_bookings': total_bookings,
        'confirmed_bookings': confirmed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'total_revenue': round(total_revenue, 2),
        'upcoming_slots': upcoming_slots,
        'cache_status': cache.get_status(),
        'difficulty_breakdown': {
            'Easy': easy_treks,
            'Moderate': moderate_treks,
            'Challenging': challenging_treks
        },
        'popular_treks': popular_treks[:5],
        'staff_performance': staff_performance,
        'recent_activities': recent_activities,
        'recent_bookings': [b.to_dict() for b in recent_bookings]
    }

    cache.set(cache_key, stats_data, ttl_seconds=120)

    return jsonify({'success': True, 'source': 'database', 'data': stats_data}), 200


@admin_bp.route('/treks', methods=['GET'])
@require_role('admin')
def get_all_treks_admin():
    """List all treks including inactive for inventory management."""
    treks = Trek.query.order_by(Trek.id.desc()).all()
    return jsonify({
        'success': True,
        'data': [t.to_dict(include_slots=True) for t in treks]
    }), 200


@admin_bp.route('/treks', methods=['POST'])
@require_role('admin')
def create_trek():
    """Create a new trek catalog entry."""
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    location = data.get('location', '').strip()

    if not title or not location:
        return jsonify({'success': False, 'message': 'Title and location are required.'}), 400

    description = data.get('description', '').strip()
    instructions = data.get('instructions', '').strip()
    if instructions:
        description = f"{description}\n\n[MANDATORY GEAR & INSTRUCTIONS]:\n{instructions}".strip()

    trek = Trek(
        title=title,
        location=location,
        difficulty=data.get('difficulty', 'Moderate'),
        duration_days=int(data.get('duration_days', 4)),
        price=float(data.get('price', 0.0)),
        max_participants=int(data.get('max_participants', 15)),
        image_url=data.get('image_url', '').strip(),
        description=description,
        is_active=bool(data.get('is_active', True))
    )

    db.session.add(trek)
    db.session.flush()

    # Automatically create initial departure slot and staff assignment if provided
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    if start_date_str and end_date_str:
        try:
            s_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            e_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            capacity = int(data.get('available_slots') or trek.max_participants)
            slot = TrekSlot(
                trek_id=trek.id,
                start_date=s_date,
                end_date=e_date,
                max_capacity=capacity,
                booked_count=0,
                status='available'
            )
            db.session.add(slot)
            db.session.flush()

            staff_id = data.get('staff_id')
            if staff_id:
                assignment = StaffAssignment(
                    staff_id=int(staff_id),
                    slot_id=slot.id,
                    role='Lead Guide'
                )
                db.session.add(assignment)
        except Exception:
            pass

    db.session.commit()

    # Invalidate cache
    cache.delete("admin:stats")
    cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': 'Trek created successfully.', 'data': trek.to_dict()}), 201


@admin_bp.route('/treks/<int:trek_id>', methods=['PUT'])
@require_role('admin')
def update_trek(trek_id):
    """Update trek attributes."""
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return jsonify({'success': False, 'message': 'Trek not found.'}), 404

    data = request.get_json() or {}
    if 'title' in data:
        trek.title = data['title'].strip()
    if 'location' in data:
        trek.location = data['location'].strip()
    if 'difficulty' in data:
        trek.difficulty = data['difficulty']
    if 'duration_days' in data:
        trek.duration_days = int(data['duration_days'])
    if 'price' in data:
        trek.price = float(data['price'])
    if 'max_participants' in data:
        trek.max_participants = int(data['max_participants'])
    if 'image_url' in data:
        trek.image_url = data['image_url'].strip()
    if 'description' in data:
        trek.description = data['description'].strip()
    if 'is_active' in data:
        trek.is_active = bool(data['is_active'])

    db.session.commit()

    # Invalidate cache
    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{trek.id}")
    cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': 'Trek updated successfully.', 'data': trek.to_dict()}), 200


@admin_bp.route('/treks/<int:trek_id>/toggle-status', methods=['PUT'])
@require_role('admin')
def toggle_trek_status(trek_id):
    """Toggle a trek's active status (activate/deactivate)."""
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return jsonify({'success': False, 'message': 'Trek not found.'}), 404

    trek.is_active = not trek.is_active
    db.session.commit()

    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{trek_id}")
    cache.delete("treks:list:*")

    status_str = "activated" if trek.is_active else "deactivated"
    return jsonify({
        'success': True,
        'message': f"Trek '{trek.title}' has been {status_str}.",
        'data': trek.to_dict()
    }), 200


@admin_bp.route('/treks/<int:trek_id>', methods=['DELETE'])
@require_role('admin')
def delete_trek(trek_id):
    """Delete or deactivate a trek."""
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return jsonify({'success': False, 'message': 'Trek not found.'}), 404

    db.session.delete(trek)
    db.session.commit()

    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{trek_id}")
    cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': 'Trek removed successfully.'}), 200


@admin_bp.route('/slots', methods=['POST'])
@require_role('admin')
def create_slot():
    """Create a departure slot for a trek."""
    data = request.get_json() or {}
    trek_id = data.get('trek_id')
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    max_capacity = int(data.get('max_capacity', 15))

    if not trek_id or not start_date_str or not end_date_str:
        return jsonify({'success': False, 'message': 'Trek ID, start date, and end date are required.'}), 400

    trek = db.session.get(Trek, trek_id)
    if not trek:
        return jsonify({'success': False, 'message': 'Trek not found.'}), 404

    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'success': False, 'message': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    if end_date < start_date:
        return jsonify({'success': False, 'message': 'End date cannot be earlier than start date.'}), 400

    slot = TrekSlot(
        trek_id=trek_id,
        start_date=start_date,
        end_date=end_date,
        max_capacity=max_capacity,
        booked_count=0,
        status='available'
    )
    db.session.add(slot)
    db.session.commit()

    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{trek_id}")
    cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': 'Slot created successfully.', 'data': slot.to_dict()}), 201


@admin_bp.route('/slots/<int:slot_id>', methods=['DELETE'])
@require_role('admin')
def delete_slot(slot_id):
    """Delete a slot if no confirmed bookings exist."""
    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Slot not found.'}), 404

    confirmed_bookings = Booking.query.filter_by(slot_id=slot_id, status='confirmed').count()
    if confirmed_bookings > 0:
        return jsonify({'success': False, 'message': 'Cannot delete slot with active confirmed bookings.'}), 400

    trek_id = slot.trek_id
    db.session.delete(slot)
    db.session.commit()

    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{trek_id}")
    cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': 'Slot deleted successfully.'}), 200


@admin_bp.route('/slots/<int:slot_id>/participants', methods=['GET'])
@require_role('admin')
def get_slot_participants(slot_id):
    """Get list of registered participants/bookings for a specific departure slot."""
    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Slot not found.'}), 404

    bookings = Booking.query.filter_by(slot_id=slot_id).order_by(Booking.created_at.desc()).all()
    return jsonify({
        'success': True,
        'slot': slot.to_dict(),
        'participants': [b.to_dict() for b in bookings]
    }), 200


@admin_bp.route('/slots/<int:slot_id>/status', methods=['PUT'])
@require_role('admin')
def update_slot_status(slot_id):
    """Update departure slot status ('available', 'full', 'completed', 'cancelled')."""
    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Slot not found.'}), 404

    data = request.get_json() or {}
    new_status = data.get('status')
    if new_status not in ('available', 'full', 'completed', 'cancelled'):
        return jsonify({'success': False, 'message': 'Invalid slot status.'}), 400

    slot.status = new_status
    db.session.commit()

    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{slot.trek_id}")
    cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': f'Slot status updated to {new_status}.', 'data': slot.to_dict()}), 200


@admin_bp.route('/users', methods=['GET'])
@require_role('admin')
def get_all_users():
    """List all registered users with optional search."""
    search = request.args.get('search', '').strip().lower()
    query = User.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (User.username.ilike(pattern)) |
            (User.email.ilike(pattern)) |
            (User.full_name.ilike(pattern))
        )
    users = query.order_by(User.created_at.desc()).all()
    return jsonify({
        'success': True,
        'data': [u.to_dict() for u in users]
    }), 200


@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['PUT'])
@require_role('admin')
def toggle_user_status(user_id):
    """
    Deactivate or reactivate a user/staff account.
    Prevents an admin from deactivating themselves or the last active admin.
    """
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404

    if user.id == request.current_user.id:
        return jsonify({'success': False, 'message': 'Administrators cannot deactivate their own active account.'}), 400

    if user.role == 'admin' and user.is_active:
        active_admins = User.query.filter_by(role='admin', is_active=True).count()
        if active_admins <= 1:
            return jsonify({'success': False, 'message': 'Cannot deactivate the sole active platform administrator.'}), 400

    user.is_active = not user.is_active
    db.session.commit()

    cache.delete("admin:stats")

    status_str = "activated" if user.is_active else "deactivated"
    return jsonify({
        'success': True,
        'message': f"Account for {user.username} has been {status_str}.",
        'data': user.to_dict()
    }), 200


@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@require_role('admin')
def get_user_details(user_id):
    """
    Get full profile details, trek statistics, and complete booking history for a user.
    """
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404

    today = date.today()
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.created_at.desc()).all()

    completed_count = 0
    upcoming_count = 0
    cancelled_count = 0
    for b in bookings:
        if b.status == 'cancelled':
            cancelled_count += 1
        elif b.slot and b.slot.end_date and b.slot.end_date < today:
            completed_count += 1
        elif b.slot and b.slot.start_date and b.slot.start_date >= today:
            upcoming_count += 1

    return jsonify({
        'success': True,
        'data': {
            'user': user.to_dict(),
            'total_bookings': len(bookings),
            'completed_treks': completed_count,
            'upcoming_treks': upcoming_count,
            'cancelled_bookings': cancelled_count,
            'booking_history': [b.to_dict() for b in bookings]
        }
    }), 200


@admin_bp.route('/staff/<int:staff_id>', methods=['PUT'])
@require_role('admin')
def update_staff_profile(staff_id):
    """Admin endpoint to edit a staff member's profile."""
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return jsonify({'success': False, 'message': 'Staff member not found.'}), 404

    data = request.get_json() or {}
    if 'full_name' in data and data['full_name'].strip():
        staff.full_name = data['full_name'].strip()
    if 'email' in data and data['email'].strip():
        new_email = data['email'].strip().lower()
        if new_email != staff.email:
            existing = User.query.filter_by(email=new_email).first()
            if existing:
                return jsonify({'success': False, 'message': 'Email is already in use.'}), 409
            staff.email = new_email
    if 'phone' in data:
        staff.phone = data['phone'].strip()
    if 'password' in data and data['password']:
        if len(data['password']) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters.'}), 400
        staff.set_password(data['password'])

    db.session.commit()
    cache.delete("admin:stats")

    return jsonify({
        'success': True,
        'message': f'Staff profile for {staff.full_name or staff.username} updated.',
        'data': staff.to_dict()
    }), 200


@admin_bp.route('/staff', methods=['GET'])
@require_role('admin')
def get_staff_users():
    """List all staff accounts with optional search."""
    search = request.args.get('search', '').strip().lower()
    query = User.query.filter_by(role='staff')
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (User.username.ilike(pattern)) |
            (User.email.ilike(pattern)) |
            (User.full_name.ilike(pattern))
        )
    staff = query.order_by(User.full_name.asc()).all()
    return jsonify({
        'success': True,
        'data': [s.to_dict() for s in staff]
    }), 200


@admin_bp.route('/staff', methods=['POST'])
@require_role('admin')
def create_staff_user():
    """
    Admin-only endpoint to create a new staff guide account.
    """
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    full_name = data.get('full_name', '').strip() or username
    phone = data.get('phone', '').strip()

    if not username or not email or not password:
        return jsonify({'success': False, 'message': 'Username, email, and password are required.'}), 400

    if len(password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters long.'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username is already taken.'}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email is already registered.'}), 409

    staff = User(
        username=username,
        email=email,
        full_name=full_name,
        phone=phone,
        role='staff',
        is_active=True
    )
    staff.set_password(password)

    db.session.add(staff)
    db.session.commit()

    cache.delete("admin:stats")

    return jsonify({
        'success': True,
        'message': f'Staff member {staff.full_name or staff.username} created successfully.',
        'data': staff.to_dict()
    }), 201


@admin_bp.route('/assignments', methods=['POST'])
@require_role('admin')
def create_staff_assignment():
    """Assign a staff member to a departure slot."""
    data = request.get_json() or {}
    staff_id = data.get('staff_id')
    slot_id = data.get('slot_id')
    role = data.get('role', 'Lead Guide').strip()

    if not staff_id or not slot_id:
        return jsonify({'success': False, 'message': 'Staff ID and Slot ID are required.'}), 400

    staff = db.session.get(User, staff_id)
    if not staff or staff.role not in ('staff', 'admin'):
        return jsonify({'success': False, 'message': 'Invalid staff member selected.'}), 400

    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Slot not found.'}), 404

    # Prevent duplicate assignment of the same staff to the same slot
    existing = StaffAssignment.query.filter_by(staff_id=staff_id, slot_id=slot_id).first()
    if existing:
        return jsonify({'success': False, 'message': 'Staff is already assigned to this slot.'}), 409

    assignment = StaffAssignment(
        staff_id=staff_id,
        slot_id=slot_id,
        role=role
    )
    db.session.add(assignment)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Assigned {staff.full_name or staff.username} as {role}.',
        'data': assignment.to_dict()
    }), 201


@admin_bp.route('/assignments/<int:assignment_id>', methods=['DELETE'])
@require_role('admin')
def remove_staff_assignment(assignment_id):
    """Remove a staff assignment."""
    assignment = db.session.get(StaffAssignment, assignment_id)
    if not assignment:
        return jsonify({'success': False, 'message': 'Assignment not found.'}), 404

    db.session.delete(assignment)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Staff assignment removed.'}), 200


@admin_bp.route('/bookings', methods=['GET'])
@require_role('admin')
def get_all_bookings():
    """List all bookings across the platform."""
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return jsonify({
        'success': True,
        'data': [b.to_dict() for b in bookings]
    }), 200


@admin_bp.route('/bookings/<int:booking_id>/status', methods=['PUT'])
@require_role('admin')
def update_booking_status(booking_id):
    """Admin endpoint to update booking status."""
    booking = db.session.get(Booking, booking_id)
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found.'}), 404

    data = request.get_json() or {}
    new_status = data.get('status', '').strip().lower()
    if new_status not in ('confirmed', 'cancelled'):
        return jsonify({'success': False, 'message': 'Status must be confirmed or cancelled.'}), 400

    old_status = booking.status
    if old_status != new_status:
        booking.status = new_status
        slot = booking.slot
        if slot:
            if new_status == 'cancelled' and old_status == 'confirmed':
                slot.booked_count = max(0, slot.booked_count - booking.num_trekkers)
                if slot.status == 'full':
                    slot.status = 'available'
            elif new_status == 'confirmed' and old_status == 'cancelled':
                slot.booked_count += booking.num_trekkers
                if slot.booked_count >= slot.max_capacity:
                    slot.status = 'full'
        db.session.commit()

        cache.delete("admin:stats")
        cache.delete("treks:list:*")

    return jsonify({'success': True, 'message': f'Booking status set to {new_status}.', 'data': booking.to_dict()}), 200


@admin_bp.route('/report', methods=['GET'])
@require_role('admin')
def generate_admin_report():
    """
    Generate an executive operational report summarizing platform performance.
    """
    total_trekkers = User.query.filter_by(role='trekker').count()
    active_treks = Trek.query.filter_by(is_active=True).count()
    confirmed_bookings = Booking.query.filter_by(status='confirmed').count()
    total_revenue = db.session.query(db.func.sum(Booking.total_price))\
        .filter(Booking.status == 'confirmed').scalar() or 0.0

    return jsonify({
        'success': True,
        'report': {
            'generated_at': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),
            'summary': {
                'active_treks': active_treks,
                'registered_trekkers': total_trekkers,
                'confirmed_bookings': confirmed_bookings,
                'gross_revenue': f"₹{total_revenue:,.2f}"
            },
            'status': 'Generated successfully.'
        }
    }), 200


@admin_bp.route('/trigger-monthly-report', methods=['POST'])
@require_role('admin')
def trigger_monthly_report():
    """
    Manual trigger to generate and dispatch monthly activity report.
    """
    from flask import current_app
    from jobs import generate_and_send_monthly_report
    res = generate_and_send_monthly_report(current_app._get_current_object())
    return jsonify({
        'success': res.get('success', False),
        'message': 'Monthly activity report executed and dispatched.',
        'data': res
    }), 200


@admin_bp.route('/trigger-daily-reminders', methods=['POST'])
@require_role('admin')
def trigger_daily_reminders():
    """
    Manual trigger for testing daily upcoming trek reminders and email delivery.
    """
    from flask import current_app
    from jobs import send_daily_trek_reminders
    sent_count = send_daily_trek_reminders(current_app._get_current_object())
    return jsonify({
        'success': True,
        'message': f'Daily trek reminders executed. Dispatched {sent_count} reminder email(s).',
        'reminders_sent': sent_count
    }), 200


@admin_bp.route('/system-activity-logs', methods=['GET'])
@require_role('admin')
def get_system_activity_logs():
    """
    Get automated activities, background jobs status, and recent email delivery logs.
    """
    from email_service import get_delivered_emails
    delivered = get_delivered_emails()
    delivered_formatted = []
    for item in reversed(delivered[-15:]):
        timestamp = item.get('timestamp')
        time_str = datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC') if timestamp else 'Recent'
        to_recipients = item.get('to', [])
        to_str = ", ".join(to_recipients) if isinstance(to_recipients, list) else str(to_recipients)
        delivered_formatted.append({
            'from': item.get('from', 'noreply@trekmate.in'),
            'to': to_str,
            'subject': item.get('subject', 'TrekMate Notification'),
            'timestamp': timestamp,
            'time_str': time_str,
            'status': 'Delivered' if item.get('delivered') else 'Queued'
        })

    jobs = [
        {
            'name': 'Daily Trek Departure Reminders',
            'schedule': 'Every day at 08:00 UTC (and every 6 hours)',
            'type': 'Scheduled Background Task',
            'target': 'Trekkers with confirmed departures in next 72 hours',
            'purpose': 'Sends itinerary, check-in alerts, and essential mountain packing instructions.',
            'status': 'Active (Daemon Thread)',
            'last_run': 'Automated loop active'
        },
        {
            'name': 'Monthly Activity & Performance Report',
            'schedule': '1st of every month at 00:05 UTC',
            'type': 'Automated Scheduled Report',
            'target': 'admin@trekmate.in',
            'purpose': 'Compiles treks conducted, participant volumes, revenue, and popular destinations.',
            'status': 'Active (Daemon Thread)',
            'last_run': 'First day of month'
        },
        {
            'name': 'Asynchronous Booking CSV Exporter',
            'schedule': 'On-demand background job',
            'type': 'Thread Pool Worker',
            'target': 'Admin Dashboard Export',
            'purpose': 'Streams full booking records to downloadable CSV without blocking web workers.',
            'status': 'Online / Ready',
            'last_run': 'Triggered on user demand'
        },
        {
            'name': 'Local SMTP & Notification Delivery Engine',
            'schedule': 'Real-time dispatch',
            'type': 'SMTP Socket Service',
            'target': '127.0.0.1:1025 / SMTP Relay',
            'purpose': 'Delivers booking confirmations, reminders, and executive reports.',
            'status': 'Connected & Active',
            'last_run': f'{len(delivered)} emails delivered'
        }
    ]

    return jsonify({
        'success': True,
        'jobs': jobs,
        'email_logs': delivered_formatted,
        'total_delivered_count': len(delivered)
    }), 200
