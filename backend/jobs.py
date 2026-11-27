import os
import time
import threading
import logging
from datetime import date, timedelta, datetime
import schedule
from email_service import send_email

logger = logging.getLogger('trekmate.jobs')

# Cache set to avoid sending duplicate reminders within the same scheduled period
# Structure: set of (booking_id, departure_date_str, reminder_date_str)
_SENT_REMINDER_KEYS = set()
_reminders_lock = threading.Lock()

def send_daily_trek_reminders(app, window_days=3):
    """
    Daily scheduled reminder system:
    1. Identifies users with confirmed upcoming trek departures within window_days.
    2. Compiles trek details and essential trekking instructions.
    3. Dispatches reminder via email using configured SMTP service.
    4. Prevents duplicate reminders for the same scheduled window.
    """
    sent_count = 0
    today = date.today()
    upcoming_window = today + timedelta(days=window_days)

    with app.app_context():
        try:
            from models import Booking, TrekSlot

            # Query active, confirmed bookings for upcoming departure slots
            bookings = Booking.query.join(TrekSlot).filter(
                Booking.status == 'confirmed',
                TrekSlot.start_date >= today,
                TrekSlot.start_date <= upcoming_window
            ).all()

            logger.info(
                f"[Scheduler] Daily Trek Reminder Check: Found {len(bookings)} "
                f"confirmed booking(s) departing between {today} and {upcoming_window}."
            )

            for b in bookings:
                user = b.user
                slot = b.slot
                trek = slot.trek if slot else None

                if not user or not user.email or not slot or not trek:
                    continue

                # Duplicate reminder prevention key
                reminder_key = (b.id, slot.start_date.isoformat(), today.isoformat())
                with _reminders_lock:
                    if reminder_key in _SENT_REMINDER_KEYS:
                        logger.info(f"[Scheduler] Skipping duplicate reminder for booking #{b.id} ({user.email}).")
                        continue
                    _SENT_REMINDER_KEYS.add(reminder_key)

                # Compose reminder content
                subject = f"TrekMate Reminder: Your expedition to {trek.title} begins on {slot.start_date}"

                body_text = f"""Hello {user.full_name or user.username},

This is an automated reminder from TrekMate regarding your upcoming Himalayan expedition.

EXPEDITION DETAILS:
- Trek: {trek.title}
- Location: {trek.location}
- Difficulty: {trek.difficulty}
- Departure Date: {slot.start_date.strftime('%A, %d %B %Y')}
- Return Date: {slot.end_date.strftime('%A, %d %B %Y')}
- Reserved Seats: {b.num_trekkers} Person(s)
- Booking Reference: TM-BK-{b.id:04d}

ESSENTIAL TREKKING INSTRUCTIONS:
1. Carry a valid government-issued photo ID (mandatory at forest checkposts).
2. Proper high-ankle waterproof trekking boots are strictly required on trail.
3. Keep yourself well-hydrated: drink at least 3-4 liters of water daily.
4. Pack warm synthetic/down layers, waterproof poncho, and headlamp with spare batteries.
5. Arrive at the designated basecamp at least 1 hour prior to scheduled departure.
6. Strictly adhere to your assigned field guide's mountain safety instructions.

We look forward to guiding you on an unforgettable summit journey!

Warm regards,
TrekMate Expedition Team
https://trekmate.in
"""

                body_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F5F4EF; color: #24352D; margin: 0; padding: 20px; }}
        .card {{ background: #FFFFFF; border: 1px solid #E7E5DC; border-radius: 8px; max-width: 600px; margin: 0 auto; padding: 24px; }}
        .header {{ border-bottom: 2px solid #123B2D; padding-bottom: 12px; margin-bottom: 20px; }}
        .header h1 {{ color: #123B2D; font-size: 20px; margin: 0; }}
        .details-box {{ background: #F0EFE8; border-radius: 6px; padding: 16px; margin: 16px 0; }}
        .details-box table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
        .details-box td {{ padding: 6px 0; }}
        .details-box td.label {{ color: #747A72; font-weight: 500; width: 35%; }}
        .details-box td.value {{ color: #24352D; font-weight: 600; }}
        .instructions {{ background: #EDF7F1; border-left: 4px solid #123B2D; padding: 12px 16px; margin: 16px 0; font-size: 13px; }}
        .instructions ol {{ margin: 8px 0 0 16px; padding: 0; }}
        .instructions li {{ margin-bottom: 4px; }}
        .footer {{ font-size: 12px; color: #747A72; text-align: center; margin-top: 20px; border-top: 1px solid #E7E5DC; padding-top: 12px; }}
    </style>
</head>
<body>
    <div class="card">
        <div class="header">
            <h1>🌲 TrekMate Upcoming Expedition Briefing</h1>
        </div>
        <p>Hello <strong>{user.full_name or user.username}</strong>,</p>
        <p>Your scheduled high-altitude expedition is departing soon! Please review your itinerary and preparation guidelines below:</p>

        <div class="details-box">
            <table>
                <tr><td class="label">Expedition</td><td class="value">{trek.title}</td></tr>
                <tr><td class="label">Trail Location</td><td class="value">{trek.location}</td></tr>
                <tr><td class="label">Difficulty</td><td class="value">{trek.difficulty} ({trek.duration_days} Days)</td></tr>
                <tr><td class="label">Departure Date</td><td class="value">{slot.start_date.strftime('%d %B %Y')}</td></tr>
                <tr><td class="label">Reserved Passes</td><td class="value">{b.num_trekkers} Trekker(s)</td></tr>
                <tr><td class="label">Permit ID</td><td class="value">TM-BK-{b.id:04d}</td></tr>
            </table>
        </div>

        <div class="instructions">
            <strong>Mandatory Trekking Instructions:</strong>
            <ol>
                <li>Carry a valid government photo ID for forest entry checkpoint verification.</li>
                <li>Wear broken-in trekking boots with ankle support; pack thermal & waterproof layers.</li>
                <li>Maintain acclimatization hydration: drink at least 3-4 liters of water daily.</li>
                <li>Report at the basecamp assembly location at least 1 hour prior to departure.</li>
                <li>Follow the safety protocol and trail instructions of your certified TrekMate Guide.</li>
            </ol>
        </div>

        <div class="footer">
            TrekMate Mountain Expeditions &middot; Safety &middot; Stewardship &middot; Summits
        </div>
    </div>
</body>
</html>"""

                # Send via SMTP
                success, msg = send_email(user.email, subject, body_text, body_html, app=app)
                if success:
                    sent_count += 1
                    logger.info(f"[Scheduler] Sent reminder email for trek '{trek.title}' to {user.email}")
                else:
                    logger.warning(f"[Scheduler] Failed to send reminder email to {user.email}: {msg}")

        except Exception as e:
            logger.error(f"[Scheduler] Error executing daily trek reminders: {e}")

    return sent_count


def generate_and_send_monthly_report(app):
    """
    Monthly activity report for Admin:
    1. Runs automatically on the 1st of every month (or manually triggered for verification).
    2. Queries actual SQLite database records for:
       - Number of treks conducted
       - Number of users participated
       - Popular treks list
    3. Generates professional HTML report.
    4. Sends report via email to the configured Admin email address.
    """
    with app.app_context():
        try:
            from models import Booking, User, Trek, TrekSlot
            from database import db

            today = date.today()
            # Month range: start of current month (or past 30 days)
            start_of_month = date(today.year, today.month, 1)
            end_of_month = today

            # 1. Number of treks conducted (treks with departure slots)
            active_treks_count = Trek.query.filter_by(is_active=True).count()
            slots_conducted = TrekSlot.query.count()

            # 2. Number of users participated (total participants in confirmed bookings)
            total_participants = db.session.query(db.func.sum(Booking.num_trekkers))\
                .filter(Booking.status == 'confirmed').scalar() or 0

            total_registered_users = User.query.filter_by(role='trekker').count()

            # 3. Popular treks: group bookings by trek and calculate totals
            popular_treks_raw = db.session.query(
                Trek.id,
                Trek.title,
                Trek.location,
                Trek.difficulty,
                db.func.count(Booking.id).label('booking_count'),
                db.func.coalesce(db.func.sum(Booking.num_trekkers), 0).label('participant_sum'),
                db.func.coalesce(db.func.sum(Booking.total_price), 0.0).label('revenue_sum')
            ).join(TrekSlot, TrekSlot.trek_id == Trek.id)\
             .join(Booking, Booking.slot_id == TrekSlot.id)\
             .filter(Booking.status == 'confirmed')\
             .group_by(Trek.id)\
             .order_by(db.desc('participant_sum'))\
             .limit(5).all()

            popular_treks = []
            for row in popular_treks_raw:
                popular_treks.append({
                    'id': row.id,
                    'title': row.title,
                    'location': row.location,
                    'difficulty': row.difficulty,
                    'bookings': row.booking_count,
                    'participants': row.participant_sum,
                    'revenue': float(row.revenue_sum)
                })

            # If no bookings yet, fallback to popular catalog listing
            if not popular_treks:
                catalog_treks = Trek.query.filter_by(is_active=True).limit(5).all()
                for t in catalog_treks:
                    popular_treks.append({
                        'id': t.id,
                        'title': t.title,
                        'location': t.location,
                        'difficulty': t.difficulty,
                        'bookings': 0,
                        'participants': 0,
                        'revenue': 0.0
                    })

            # Generate HTML report
            rows_html = "".join([
                f"<tr>"
                f"<td style='padding: 8px; border-bottom: 1px solid #E7E5DC;'><strong>{t['title']}</strong><br><small style='color: #747A72;'>{t['location']}</small></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #E7E5DC;'>{t['difficulty']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #E7E5DC; text-align: center;'>{t['bookings']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #E7E5DC; text-align: center;'><strong>{t['participants']}</strong></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #E7E5DC; text-align: right;'>₹{t['revenue']:,.2f}</td>"
                f"</tr>"
                for t in popular_treks
            ])

            html_report = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>TrekMate Monthly Activity Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F5F4EF; color: #24352D; margin: 0; padding: 24px; }}
        .card {{ background: #FFFFFF; border: 1px solid #E7E5DC; border-radius: 8px; max-width: 680px; margin: 0 auto; padding: 28px; }}
        .header {{ border-bottom: 2px solid #123B2D; padding-bottom: 16px; margin-bottom: 24px; }}
        .header h1 {{ color: #123B2D; margin: 0; font-size: 22px; }}
        .meta {{ color: #747A72; font-size: 13px; margin-top: 4px; }}
        .stat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 24px; }}
        .stat-box {{ background: #F0EFE8; border-radius: 6px; padding: 14px; border: 1px solid #E7E5DC; }}
        .stat-label {{ font-size: 12px; color: #747A72; font-weight: 500; text-transform: uppercase; letter-spacing: 0.03em; }}
        .stat-value {{ font-size: 24px; font-weight: 700; color: #123B2D; margin-top: 4px; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
        th {{ background: #F0EFE8; color: #24352D; text-align: left; padding: 10px 8px; font-size: 12px; border-bottom: 2px solid #E7E5DC; }}
        .footer {{ font-size: 12px; color: #747A72; text-align: center; margin-top: 28px; border-top: 1px solid #E7E5DC; padding-top: 14px; }}
    </style>
</head>
<body>
    <div class="card">
        <div class="header">
            <h1>🌲 TrekMate Monthly Executive Activity Report</h1>
            <div class="meta">Report Range: {start_of_month.strftime('%d %B %Y')} &mdash; {end_of_month.strftime('%d %B %Y')} &middot; Generated {today.strftime('%d %B %Y')}</div>
        </div>

        <div class="stat-grid">
            <div class="stat-box">
                <div class="stat-label">1. Treks Conducted</div>
                <div class="stat-value">{active_treks_count} Trails</div>
                <small style="color: #747A72; font-size: 11px;">{slots_conducted} scheduled batches</small>
            </div>
            <div class="stat-box">
                <div class="stat-label">2. Users Participated</div>
                <div class="stat-value">{total_participants} Trekkers</div>
                <small style="color: #747A72; font-size: 11px;">{total_registered_users} registered explorers</small>
            </div>
            <div class="stat-box">
                <div class="stat-label">Total Revenue</div>
                <div class="stat-value">₹{sum(t['revenue'] for t in popular_treks):,.0f}</div>
                <small style="color: #747A72; font-size: 11px;">Confirmed permits</small>
            </div>
        </div>

        <h2 style="font-size: 16px; color: #123B2D; margin: 0 0 12px 0;">3. Popular Mountain Treks</h2>
        <table>
            <thead>
                <tr>
                    <th>Expedition</th>
                    <th>Grade</th>
                    <th style="text-align: center;">Bookings</th>
                    <th style="text-align: center;">Trekkers</th>
                    <th style="text-align: right;">Revenue</th>
                </tr>
            </thead>
            <tbody>
                {rows_html}
            </tbody>
        </table>

        <div class="footer">
            TrekMate Operational Intelligence &middot; Automated Monthly Report &middot; Confidential
        </div>
    </div>
</body>
</html>"""

            # Save report to reports directory
            reports_dir = os.path.join(app.root_path, 'reports')
            os.makedirs(reports_dir, exist_ok=True)
            report_path = os.path.join(reports_dir, f"report_{today.strftime('%Y_%m')}.html")
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_report)

            logger.info(f"[Scheduler] Monthly report HTML generated at: {report_path}")

            # Send email to Admin
            admin_email = app.config.get('ADMIN_EMAIL', 'admin@trekmate.in')
            subject = f"TrekMate Monthly Activity Report - {today.strftime('%B %Y')}"
            body_text = (
                f"TrekMate Monthly Activity Report ({today.strftime('%B %Y')})\n"
                f"1. Number of treks conducted: {active_treks_count} ({slots_conducted} departure slots)\n"
                f"2. Number of users participated: {total_participants} confirmed trekkers\n"
                f"3. Popular treks: {', '.join([t['title'] for t in popular_treks[:3]])}\n\n"
                f"Please review the attached HTML report for detailed metrics."
            )

            success, msg = send_email(admin_email, subject, body_text, html_report, app=app)
            logger.info(f"[Scheduler] Sent monthly activity report email to {admin_email}: {success} ({msg})")

            return {
                'success': True,
                'treks_conducted': active_treks_count,
                'participants_count': total_participants,
                'popular_treks': popular_treks,
                'report_path': report_path,
                'email_sent': success,
                'admin_email': admin_email
            }

        except Exception as e:
            logger.error(f"[Scheduler] Error generating monthly report: {e}")
            return {'success': False, 'error': str(e)}


def _check_and_run_monthly_job(app):
    """Checks if today is the first day of the month and runs monthly report."""
    if date.today().day == 1:
        logger.info("[Scheduler] First day of the month detected. Triggering monthly report.")
        generate_and_send_monthly_report(app)


def _scheduler_loop(app):
    """Background thread loop managing scheduled execution."""
    # 1. Daily trek reminder runs every day at 08:00
    schedule.every().day.at("08:00").do(send_daily_trek_reminders, app=app)

    # 2. Also run periodic check every 6 hours
    schedule.every(6).hours.do(send_daily_trek_reminders, app=app)

    # 3. Monthly report runs on the 1st day of every month at 00:05
    schedule.every().day.at("00:05").do(_check_and_run_monthly_job, app=app)

    logger.info("[Scheduler] TrekMate background jobs initialized.")
    while True:
        try:
            schedule.run_pending()
            time.sleep(10)
        except Exception as e:
            logger.error(f"[Scheduler] Unexpected scheduler error: {e}")
            time.sleep(15)


def start_background_jobs(app):
    """
    Start the background job scheduler in a daemon thread.
    Stops automatically when Flask process terminates.
    """
    job_thread = threading.Thread(
        target=_scheduler_loop,
        args=(app,),
        daemon=True,
        name="TrekMate-JobScheduler"
    )
    job_thread.start()
    logger.info("[Scheduler] Background scheduler thread spawned successfully.")
    return job_thread
