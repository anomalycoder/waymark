from datetime import date
from flask import Blueprint, request, jsonify
from database import db, cache
from models import Booking, TrekSlot
from auth_utils import require_auth, require_role

bookings_bp = Blueprint('bookings', __name__, url_prefix='/api/bookings')

@bookings_bp.route('', methods=['POST'])
@require_role('trekker', 'user')
def create_booking():
    """
    Create a new trek booking with strict validation:
    - Slot must exist and be available
    - Prevent overbooking beyond max_capacity
    - Prevent duplicate active booking for the same slot by the same user
    - Atomic seat count increment and status update
    - Invalidate relevant cache entries
    """
    data = request.get_json() or {}
    slot_id = data.get('slot_id')
    num_trekkers = int(data.get('num_trekkers', 1))
    special_requests = data.get('special_requests', '').strip()

    if not slot_id:
        return jsonify({'success': False, 'message': 'Slot ID is required.'}), 400

    if num_trekkers < 1:
        return jsonify({'success': False, 'message': 'Number of trekkers must be at least 1.'}), 400

    # 1. Fetch departure slot
    slot = db.session.get(TrekSlot, slot_id)
    if not slot:
        return jsonify({'success': False, 'message': 'Selected departure slot was not found.'}), 404

    # 2. Check duplicate booking prevention
    existing_booking = Booking.query.filter_by(
        user_id=request.current_user.id,
        slot_id=slot.id,
        status='confirmed'
    ).first()
    if existing_booking:
        return jsonify({
            'success': False,
            'message': 'You already have an active confirmed booking for this exact departure slot.'
        }), 409

    # 3. Check slot status
    if slot.status.lower() not in ('available', 'open'):
        return jsonify({
            'success': False,
            'message': f'This slot is currently {slot.status} and cannot accept new bookings.'
        }), 400

    # Check date isn't in past
    if slot.start_date < date.today():
        return jsonify({'success': False, 'message': 'Cannot book past departure dates.'}), 400

    # 4. Check overbooking prevention
    remaining_seats = slot.available_seats
    if slot.booked_count + num_trekkers > slot.max_capacity:
        return jsonify({
            'success': False,
            'message': f'Not enough seats available. Only {remaining_seats} seat(s) remaining for this departure.'
        }), 400

    try:
        # 5. Calculate price
        unit_price = slot.trek.price if (slot.trek and slot.trek.price) else 0.0
        total_price = round(unit_price * num_trekkers, 2)

        # 6. Create booking
        booking = Booking(
            user_id=request.current_user.id,
            slot_id=slot.id,
            num_trekkers=num_trekkers,
            total_price=total_price,
            status='confirmed',
            special_requests=special_requests
        )

        # 7. Update slot availability atomically
        slot.booked_count += num_trekkers
        if slot.booked_count >= slot.max_capacity:
            slot.status = 'full'

        db.session.add(booking)
        db.session.commit()

        # 8. Invalidate Redis cache
        cache.delete("admin:stats")
        cache.delete(f"trek:detail:{slot.trek_id}")
        cache.delete("treks:list:*")

        return jsonify({
            'success': True,
            'message': f'Booking confirmed for {slot.trek.title if slot.trek else "Trek"}!',
            'data': booking.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Failed to process booking: {str(e)}'}), 500


@bookings_bp.route('/<int:booking_id>/cancel', methods=['POST'])
@require_auth
def cancel_booking(booking_id):
    """
    Cancel an existing booking:
    - User must own the booking, or be Admin
    - Booking must be 'confirmed'
    - Decrement booked_count and restore 'available' status if previously 'full'
    - Invalidate cache
    """
    booking = db.session.get(Booking, booking_id)
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found.'}), 404

    # Authorization check
    if booking.user_id != request.current_user.id and request.current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized to cancel this booking.'}), 403

    # Eligibility check
    if booking.status != 'confirmed':
        return jsonify({'success': False, 'message': f'Cannot cancel booking with status: {booking.status}.'}), 400

    slot = booking.slot
    if slot and slot.start_date < date.today():
        return jsonify({'success': False, 'message': 'Past departures cannot be cancelled.'}), 400

    try:
        booking.status = 'cancelled'

        if slot:
            slot.booked_count = max(0, slot.booked_count - booking.num_trekkers)
            if slot.status == 'full' and slot.booked_count < slot.max_capacity:
                slot.status = 'available'

        db.session.commit()

        # Invalidate cache
        cache.delete("admin:stats")
        if slot:
            cache.delete(f"trek:detail:{slot.trek_id}")
        cache.delete("treks:list:*")

        return jsonify({
            'success': True,
            'message': 'Booking cancelled successfully. Seats have been released.',
            'data': booking.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Cancellation failed: {str(e)}'}), 500
