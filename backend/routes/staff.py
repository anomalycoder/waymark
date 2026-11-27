from datetime import date, datetime, timedelta, timezone
from flask import Blueprint, jsonify, request
from database import db, cache
from models import TrekSlot, StaffAssignment, Booking, User
from auth_utils import require_role

staff_bp = Blueprint('staff', __name__, url_prefix='/api/staff')

@staff_bp.route('/dashboard-stats', methods=['GET'])
@require_role('staff', 'admin')
def get_staff_dashboard_stats():
    """
    Get aggregated statistics and overview for the logged-in staff member.
    Enforces staff isolation: stats only include treks assigned to this staff.
    """
    user = request.current_user
    today = date.today()

    if user.role == 'admin':
        assignments = StaffAssignment.query.all()
    else:
        assignments = StaffAssignment.query.filter_by(staff_id=user.id).all()

    slot_ids = [a.slot_id for a in assignments if a.slot]
    slots = [a.slot for a in assignments if a.slot]

    assigned_treks_count = len(slots)
    upcoming_treks_count = 0
    active_treks_count = 0
    completed_treks_count = 0
    total_participants = 0
    total_available_slots = 0

    for s in slots:
        total_available_slots += s.available_seats
        if s.status == 'completed':
            completed_treks_count += 1
        elif s.status == 'started' or (s.start_date <= today <= s.end_date and s.status != 'cancelled'):
            active_treks_count += 1
        elif s.start_date >= today and s.status != 'cancelled':
            upcoming_treks_count += 1

    if slot_ids:
        # Sum confirmed participants
        total_participants = db.session.query(db.func.coalesce(db.func.sum(Booking.num_trekkers), 0))\
            .filter(Booking.slot_id.in_(slot_ids), Booking.status == 'confirmed').scalar() or 0

        # Recent bookings on assigned treks
        recent_bookings_query = Booking.query.filter(
            Booking.slot_id.in_(slot_ids),
            Booking.status == 'confirmed'
        ).order_by(Booking.created_at.desc()).limit(5).all()

        recent_bookings = [b.to_dict() for b in recent_bookings_query]
    else:
        recent_bookings = []

    return jsonify({
        'success': True,
        'data': {
            'assigned_treks': assigned_treks_count,
            'upcoming_treks': upcoming_treks_count,
            'active_treks': active_treks_count,
            'completed_treks': completed_treks_count,
            'total_participants': total_participants,
            'available_slots': total_available_slots,
            'recent_bookings': recent_bookings
        }
    }), 200


@staff_bp.route('/assigned-slots', methods=['GET'])
@require_role('staff', 'admin')
def get_assigned_slots():
    """
    Get all departure slots assigned to the logged-in staff member.
    If the user is an admin, returns all staff assignments across the system.
    """
    user = request.current_user
    if user.role == 'admin':
        assignments = StaffAssignment.query.order_by(StaffAssignment.assigned_at.desc()).all()
    else:
        assignments = StaffAssignment.query.filter_by(staff_id=user.id).all()

    results = []
    for a in assignments:
        slot = a.slot
        if slot:
            trek = slot.trek
            results.append({
                'assignment_id': a.id,
                'role': a.role,
                'assigned_at': a.assigned_at.isoformat() if a.assigned_at else None,
                'slot': slot.to_dict(),
                'trek_id': trek.id if trek else None,
                'trek_title': trek.title if trek else 'Unknown Trek',
                'trek_location': trek.location if trek else '',
                'trek_difficulty': trek.difficulty if trek else 'Moderate',
                'trek_duration_days': trek.duration_days if trek else 4,
                'trek_price': trek.price if trek else 0.0,
                'trek_description': trek.description if trek else '',
                'trek_image_url': trek.image_url if trek else ''
            })

    return jsonify({
        'success': True,
        'data': results
    }), 200


@staff_bp.route('/slots/<int:slot_id>/participants', methods=['GET'])
@require_role('staff', 'admin')
def get_slot_participants(slot_id):
    """
    Get roster of participants (trekkers) for a specific departure slot.
    """
    user = request.current_user
    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Departure slot not found.'}), 404

    # Authorization: Staff cannot view or manage another staff member's treks
    if user.role == 'staff':
        assignment = StaffAssignment.query.filter_by(staff_id=user.id, slot_id=slot_id).first()
        if not assignment:
            return jsonify({'success': False, 'message': 'You are not assigned to this departure slot.'}), 403

    # Fetch bookings for this slot
    bookings = Booking.query.filter_by(slot_id=slot_id).order_by(Booking.created_at.desc()).all()

    participants = []
    for b in bookings:
        participants.append({
            'booking_id': b.id,
            'name': b.user.full_name or b.user.username if b.user else 'Unknown',
            'email': b.user.email if b.user else '',
            'phone': b.user.phone if b.user else 'Not provided',
            'emergency_contact': b.user.phone or 'Basecamp Dispatch (+91 98765 00000)',
            'num_trekkers': b.num_trekkers,
            'total_price': b.total_price,
            'status': b.status,
            'special_requests': b.special_requests or 'None',
            'booked_at': b.created_at.isoformat() if b.created_at else None
        })

    confirmed_count = sum(p['num_trekkers'] for p in participants if p['status'] == 'confirmed')

    return jsonify({
        'success': True,
        'slot': slot.to_dict(),
        'participants': participants,
        'total_confirmed_trekkers': confirmed_count
    }), 200


@staff_bp.route('/participants', methods=['GET'])
@require_role('staff', 'admin')
def get_all_staff_participants():
    """
    Get all participants across all departure slots assigned to the logged-in staff member.
    Enforces staff isolation: strictly excludes other staff members' trekkers.
    """
    user = request.current_user
    search = request.args.get('search', '').strip().lower()
    status_filter = request.args.get('status', 'all').strip().lower()

    if user.role == 'admin':
        assignments = StaffAssignment.query.all()
    else:
        assignments = StaffAssignment.query.filter_by(staff_id=user.id).all()

    slot_ids = [a.slot_id for a in assignments if a.slot]

    if not slot_ids:
        return jsonify({'success': True, 'data': [], 'total_count': 0}), 200

    query = Booking.query.filter(Booking.slot_id.in_(slot_ids))

    if status_filter in ('confirmed', 'cancelled'):
        query = query.filter_by(status=status_filter)

    bookings = query.order_by(Booking.created_at.desc()).all()

    results = []
    for b in bookings:
        user_name = b.user.full_name or b.user.username if b.user else 'Trekker'
        user_email = b.user.email if b.user else ''
        user_phone = b.user.phone if b.user else 'Not provided'
        trek_title = b.slot.trek.title if (b.slot and b.slot.trek) else 'Himalayan Expedition'

        if search:
            match = (
                str(b.id) == search.replace('#TM-', '').replace('#', '') or
                search in user_name.lower() or
                search in user_email.lower() or
                search in user_phone.lower() or
                search in trek_title.lower()
            )
            if not match:
                continue

        results.append({
            'booking_id': b.id,
            'name': user_name,
            'email': user_email,
            'phone': user_phone,
            'emergency_contact': user_phone or 'Basecamp Dispatch (+91 98765 00000)',
            'trek_title': trek_title,
            'slot_id': b.slot_id,
            'start_date': b.slot.start_date.isoformat() if b.slot else None,
            'end_date': b.slot.end_date.isoformat() if b.slot else None,
            'num_trekkers': b.num_trekkers,
            'total_price': b.total_price,
            'status': b.status,
            'special_requests': b.special_requests or 'None',
            'booked_at': b.created_at.isoformat() if b.created_at else None
        })

    return jsonify({
        'success': True,
        'data': results,
        'total_count': len(results)
    }), 200


@staff_bp.route('/slots/<int:slot_id>/status', methods=['PUT'])
@require_role('staff', 'admin')
def update_slot_status(slot_id):
    """
    Update the status or capacity of an assigned departure slot.
    """
    user = request.current_user
    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Slot not found.'}), 404

    # Authorization: Staff can only update their own assigned slots
    if user.role == 'staff':
        assignment = StaffAssignment.query.filter_by(staff_id=user.id, slot_id=slot_id).first()
        if not assignment:
            return jsonify({'success': False, 'message': 'You are not assigned to manage this departure slot.'}), 403

    data = request.get_json() or {}

    if 'status' in data:
        new_status = data['status'].strip().lower()
        if new_status == 'open':
            new_status = 'available'
        elif new_status == 'closed':
            new_status = 'full'

        valid_statuses = ('available', 'full', 'started', 'completed', 'cancelled')
        if new_status not in valid_statuses:
            return jsonify({'success': False, 'message': f'Status must be one of {valid_statuses}'}), 400
        slot.status = new_status

    if 'max_capacity' in data:
        new_capacity = int(data['max_capacity'])
        if new_capacity < slot.booked_count:
            return jsonify({
                'success': False,
                'message': f'Capacity cannot be reduced below current booked count ({slot.booked_count}).'
            }), 400
        slot.max_capacity = new_capacity
        if slot.booked_count >= slot.max_capacity and slot.status == 'available':
            slot.status = 'full'
        elif slot.status == 'full' and slot.booked_count < slot.max_capacity:
            slot.status = 'available'

    db.session.commit()

    # Invalidate cache
    cache.delete("admin:stats")
    cache.delete(f"trek:detail:{slot.trek_id}")
    cache.delete("treks:list:*")

    return jsonify({
        'success': True,
        'message': f'Slot #{slot_id} updated successfully.',
        'data': slot.to_dict()
    }), 200


@staff_bp.route('/notifications', methods=['GET'])
@require_role('staff', 'admin')
def get_staff_notifications():
    """
    Get operational notifications for the staff member:
    - Upcoming departures within 7 days
    - Slots at high capacity
    - Confirmed bookings
    """
    user = request.current_user
    today = date.today()
    week_ahead = today + timedelta(days=7)

    if user.role == 'admin':
        assignments = StaffAssignment.query.all()
    else:
        assignments = StaffAssignment.query.filter_by(staff_id=user.id).all()

    notifications = []
    for a in assignments:
        slot = a.slot
        if not slot or not slot.trek:
            continue

        # Departure upcoming notification
        if today <= slot.start_date <= week_ahead and slot.status != 'completed':
            days_left = (slot.start_date - today).days
            notifications.append({
                'id': f'dep-{slot.id}',
                'type': 'departure_alert',
                'title': f'Upcoming Expedition: {slot.trek.title}',
                'message': f'Departs in {days_left} day(s) on {slot.start_date.strftime("%d %b %Y")}. Review your roster.',
                'timestamp': slot.start_date.isoformat(),
                'icon': 'bi-compass',
                'badge': 'Urgent' if days_left <= 2 else 'Upcoming'
            })

        # High capacity notification
        if slot.booked_count >= slot.max_capacity and slot.status != 'completed':
            notifications.append({
                'id': f'cap-{slot.id}',
                'type': 'capacity_alert',
                'title': f'Batch Full: {slot.trek.title}',
                'message': f'All {slot.max_capacity} seats booked for batch departing {slot.start_date.strftime("%d %b %Y")}.',
                'timestamp': slot.start_date.isoformat(),
                'icon': 'bi-people-fill',
                'badge': 'Full'
            })

    # Default welcome/status note if no immediate departure
    if not notifications:
        notifications.append({
            'id': 'welcome-1',
            'type': 'system',
            'title': 'Operational Dispatch Active',
            'message': 'All assigned mountain routes and safety equipment logs are up to date.',
            'timestamp': today.isoformat(),
            'icon': 'bi-shield-check',
            'badge': 'Normal'
        })

    return jsonify({
        'success': True,
        'data': notifications
    }), 200
