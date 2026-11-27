import os
import io
import csv
import uuid
import time
import threading
from datetime import date
from flask import Blueprint, jsonify, request, Response, send_file, current_app
from database import db
from models import Booking, TrekSlot, User
from auth_utils import require_auth

user_bp = Blueprint('user', __name__, url_prefix='/api/user')

# In-memory dictionary tracking asynchronous CSV export background jobs
# Structure: { job_id: { 'job_id': ..., 'user_id': ..., 'status': 'processing'|'completed'|'failed', ... } }
EXPORT_JOBS = {}
_jobs_lock = threading.Lock()


def _async_generate_csv(app, user_id, job_id):
    """
    Background worker thread: generates the user-specific CSV file asynchronously.
    """
    with app.app_context():
        try:
            # Query actual booking records for this user
            user = db.session.get(User, user_id)
            bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.created_at.desc()).all()

            # Ensure user exports directory exists
            exports_dir = os.path.join(app.root_path, 'exports', f"user_{user_id}")
            os.makedirs(exports_dir, exist_ok=True)

            filename = f"trekmate_bookings_{user_id}_{job_id[:8]}.csv"
            file_path = os.path.join(exports_dir, filename)

            # Write CSV file with the exact required columns:
            # User ID, Trek Name, Location, Booking Status, Dates
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'User ID',
                    'Trek Name',
                    'Location',
                    'Booking Status',
                    'Dates'
                ])

                for b in bookings:
                    trek = b.slot.trek if (b.slot and b.slot.trek) else None
                    slot = b.slot
                    dates_str = f"{slot.start_date.isoformat()} to {slot.end_date.isoformat()}" if (slot and slot.start_date and slot.end_date) else 'N/A'

                    writer.writerow([
                        user_id,
                        trek.title if trek else 'N/A',
                        trek.location if trek else 'N/A',
                        b.status.capitalize(),
                        dates_str
                    ])

            with _jobs_lock:
                EXPORT_JOBS[job_id]['status'] = 'completed'
                EXPORT_JOBS[job_id]['file_path'] = file_path
                EXPORT_JOBS[job_id]['completed_at'] = time.time()

        except Exception as e:
            with _jobs_lock:
                EXPORT_JOBS[job_id]['status'] = 'failed'
                EXPORT_JOBS[job_id]['error'] = str(e)


@user_bp.route('/bookings', methods=['GET'])
@require_auth
def get_user_bookings():
    """Get all bookings for the authenticated trekker."""
    user = request.current_user
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.created_at.desc()).all()
    return jsonify({
        'success': True,
        'data': [b.to_dict() for b in bookings]
    }), 200


@user_bp.route('/bookings/export-csv', methods=['POST'])
@require_auth
def trigger_export_user_bookings_csv():
    """
    Trigger an asynchronous background job to export the user's booking history to CSV.
    Returns HTTP 202 Accepted with a unique job ID.
    """
    user = request.current_user
    job_id = str(uuid.uuid4())

    with _jobs_lock:
        EXPORT_JOBS[job_id] = {
            'job_id': job_id,
            'user_id': user.id,
            'status': 'processing',
            'created_at': time.time(),
            'file_path': None,
            'error': None
        }

    # Spawn background worker thread
    app_obj = current_app._get_current_object()
    worker_thread = threading.Thread(
        target=_async_generate_csv,
        args=(app_obj, user.id, job_id),
        daemon=True,
        name=f"CSVExportWorker-{job_id[:8]}"
    )
    worker_thread.start()

    return jsonify({
        'success': True,
        'job_id': job_id,
        'status': 'processing',
        'message': 'Booking history CSV export job queued in the background.'
    }), 202


@user_bp.route('/bookings/export-csv/status/<job_id>', methods=['GET'])
@require_auth
def check_export_status(job_id):
    """
    Check the status of an ongoing CSV export background job.
    Enforces user isolation: only the owner of the job can check its status.
    """
    user = request.current_user
    with _jobs_lock:
        job = EXPORT_JOBS.get(job_id)

    if not job:
        return jsonify({'success': False, 'message': 'Export job not found.'}), 404

    # Security: strict user isolation
    if job['user_id'] != user.id:
        return jsonify({'success': False, 'message': 'Unauthorized to access this export job.'}), 403

    status = job['status']
    download_url = f"/api/user/bookings/export-csv/download/{job_id}" if status == 'completed' else None

    return jsonify({
        'success': True,
        'job_id': job_id,
        'status': status,
        'download_url': download_url,
        'error': job.get('error')
    }), 200


@user_bp.route('/bookings/export-csv/download/<job_id>', methods=['GET'])
@require_auth
def download_export_csv(job_id):
    """
    Download the generated CSV file from a completed export job.
    Enforces user isolation: prevents another user from accessing the file.
    """
    user = request.current_user
    with _jobs_lock:
        job = EXPORT_JOBS.get(job_id)

    if not job:
        return jsonify({'success': False, 'message': 'Export job not found.'}), 404

    # Security: strict user isolation
    if job['user_id'] != user.id:
        return jsonify({'success': False, 'message': 'Unauthorized to download this file.'}), 403

    if job['status'] != 'completed' or not job.get('file_path'):
        return jsonify({'success': False, 'message': f"Export is not ready (status: {job['status']})."}), 400

    file_path = job['file_path']
    if not os.path.exists(file_path):
        return jsonify({'success': False, 'message': 'Generated export file is missing.'}), 404

    return send_file(
        file_path,
        mimetype='text/csv; charset=utf-8',
        as_attachment=True,
        download_name=f"trekmate_bookings_{user.username}.csv"
    )


@user_bp.route('/bookings/export-csv', methods=['GET'])
@require_auth
def legacy_export_user_bookings_csv():
    """
    Direct synchronous endpoint fallback.
    """
    user = request.current_user
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['User ID', 'Trek Name', 'Location', 'Booking Status', 'Dates'])

    for b in bookings:
        trek = b.slot.trek if (b.slot and b.slot.trek) else None
        slot = b.slot
        dates_str = f"{slot.start_date.isoformat()} to {slot.end_date.isoformat()}" if (slot and slot.start_date and slot.end_date) else 'N/A'
        writer.writerow([
            user.id,
            trek.title if trek else 'N/A',
            trek.location if trek else 'N/A',
            b.status.capitalize(),
            dates_str
        ])

    csv_data = output.getvalue()
    output.close()

    return Response(
        csv_data,
        mimetype='text/csv; charset=utf-8',
        headers={
            'Content-Disposition': f'attachment; filename=trekmate_bookings_{user.username}.csv',
            'X-Export-Status': 'completed'
        }
    )

@user_bp.route('/stats', methods=['GET'])
@require_auth
def get_user_stats():
    """Get personalized dashboard summary statistics for the user."""
    user = request.current_user
    today = date.today()

    all_bookings = Booking.query.filter_by(user_id=user.id).all()
    total_bookings = len(all_bookings)

    upcoming_count = 0
    completed_count = 0
    cancelled_count = 0
    unique_locations = set()

    for b in all_bookings:
        if b.slot and b.slot.trek and b.slot.trek.location:
            unique_locations.add(b.slot.trek.location)

        if b.status == 'cancelled':
            cancelled_count += 1
        elif b.slot and b.slot.start_date and b.slot.start_date >= today:
            upcoming_count += 1
        else:
            completed_count += 1

    return jsonify({
        'success': True,
        'data': {
            'total_bookings': total_bookings,
            'upcoming_treks': upcoming_count,
            'completed_treks': completed_count,
            'cancelled_bookings': cancelled_count,
            'places_explored': len(unique_locations),
            'unique_locations': list(unique_locations),
            'user': user.to_dict()
        }
    }), 200


@user_bp.route('/notifications', methods=['GET'])
@require_auth
def get_user_notifications():
    """
    Get timely alerts and notifications for the user:
    - Upcoming trek departures in the next 7 days
    - Active booking confirmations
    - Cancellation updates
    """
    user = request.current_user
    today = date.today()
    all_bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.created_at.desc()).all()

    notifications = []
    for b in all_bookings:
        slot = b.slot
        trek = slot.trek if slot else None
        if not slot or not trek:
            continue

        # Upcoming departure reminder within 7 days
        if b.status == 'confirmed' and slot.start_date >= today:
            days_left = (slot.start_date - today).days
            if days_left <= 7:
                notifications.append({
                    'id': f'upc-{b.id}',
                    'type': 'upcoming_departure',
                    'title': f'Upcoming Expedition: {trek.title}',
                    'message': f'Your mountain journey starts in {days_left} day(s) on {slot.start_date.strftime("%d %B %Y")}. Please review your packing instructions.',
                    'timestamp': slot.start_date.isoformat(),
                    'badge': 'Departure Soon',
                    'icon': 'bi-compass'
                })

        # Booking confirmation notice
        if b.status == 'confirmed':
            notifications.append({
                'id': f'conf-{b.id}',
                'type': 'booking_confirmation',
                'title': f'Booking Confirmed (#TM-{b.id})',
                'message': f'Permit secured for {trek.title} ({b.num_trekkers} Person(s)). Scheduled for {slot.start_date.strftime("%d %b %Y")}.',
                'timestamp': b.created_at.isoformat() if b.created_at else None,
                'badge': 'Confirmed',
                'icon': 'bi-check-circle-fill'
            })
        elif b.status == 'cancelled':
            notifications.append({
                'id': f'canc-{b.id}',
                'type': 'booking_cancellation',
                'title': f'Booking Cancelled (#TM-{b.id})',
                'message': f'Reservation for {trek.title} was cancelled. Reserved slots have been released.',
                'timestamp': b.created_at.isoformat() if b.created_at else None,
                'badge': 'Cancelled',
                'icon': 'bi-x-circle'
            })

    if not notifications:
        notifications.append({
            'id': 'welcome-trekker',
            'type': 'welcome',
            'title': 'Welcome to TrekMate!',
            'message': 'Discover pristine Himalayan trails, view upcoming departure batches, and reserve your mountain permits.',
            'timestamp': today.isoformat(),
            'badge': 'Explore',
            'icon': 'bi-backpack'
        })

    return jsonify({
        'success': True,
        'data': notifications[:15]
    }), 200
