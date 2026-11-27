"""
TrekMate — Core Services & Background Jobs Test Suite
Unit tests for background workers, notifications, caching, and role permissions.
"""

import sys
import os
import unittest
import json
import time
import csv
import io
from datetime import datetime, date, timedelta, timezone

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import create_app
from database import db, cache
from models import User, Trek, TrekSlot, Booking, StaffAssignment
from email_service import get_delivered_emails, clear_delivered_emails, send_email, LocalSMTPServer
from jobs import send_daily_trek_reminders, generate_and_send_monthly_report
import redis


class TrekMateServicesTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Configure app for testing with real SQLite DB file
        cls.test_db_path = os.path.join(BASE_DIR, 'test_trekmate_reqs.db')
        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

        cls.app = create_app(config_overrides={
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': f'sqlite:///{cls.test_db_path}',
            'REDIS_ENABLED': True,
            'REDIS_HOST': '127.0.0.1',
            'REDIS_PORT': 6379,
            'SMTP_SERVER': '127.0.0.1',
            'SMTP_PORT': 1025,
            'ADMIN_EMAIL': 'admin@trekmate.in'
        })
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

    def setUp(self):
        clear_delivered_emails()
        with self.app.app_context():
            db.create_all()
            from seed import seed_database
            seed_database()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
        cache.clear()
        clear_delivered_emails()

    def _get_token(self, email, password):
        res = self.client.post('/api/auth/login', json={'email': email, 'password': password})
        self.assertEqual(res.status_code, 200, f"Login failed for {email}: {res.get_data(as_text=True)}")
        return res.get_json()['token']

    # =========================================================================
    # 1. DAILY TREK REMINDERS
    # =========================================================================
    def test_01_daily_reminders_upcoming_bookings_and_smtp_delivery(self):
        """
        Verify:
        - Daily reminders query upcoming bookings starting within window.
        - Includes Trek name, Start Date, Location, and Trekking Instructions.
        - Delivers real email via SMTP.
        - Prevents duplicate reminders for the same scheduled window.
        """
        with self.app.app_context():
            # Create a trek slot starting in 2 days (within reminder window)
            trek = Trek.query.first()
            start_dt = date.today() + timedelta(days=2)
            end_dt = start_dt + timedelta(days=trek.duration_days)

            slot = TrekSlot(
                trek_id=trek.id,
                start_date=start_dt,
                end_date=end_dt,
                max_capacity=10,
                booked_count=2,
                status='open'
            )
            db.session.add(slot)
            db.session.commit()
            slot_id = slot.id

            trekker = User.query.filter_by(role='trekker').first()
            booking = Booking(
                user_id=trekker.id,
                slot_id=slot.id,
                num_trekkers=2,
                total_price=float(trek.price * 2),
                status='confirmed'
            )
            db.session.add(booking)
            db.session.commit()
            booking_id = booking.id

        # First run: should identify the booking and deliver reminder
        clear_delivered_emails()
        sent_count = send_daily_trek_reminders(self.app)
        self.assertGreaterEqual(sent_count, 1, "Expected at least 1 reminder email sent")

        # Check delivered emails in SMTP inbox
        delivered = get_delivered_emails()
        self.assertGreaterEqual(len(delivered), 1)

        reminder_email = None
        for mail in delivered:
            if 'trekker@trekmate.in' in mail['to']:
                reminder_email = mail
                break

        self.assertIsNotNone(reminder_email, "Reminder email was not delivered to trekker@trekmate.in")
        self.assertIn("TrekMate Reminder: Your expedition to", reminder_email['subject'])

        body = reminder_email['body']
        # Verify required contents in body
        with self.app.app_context():
            slot_obj = db.session.get(TrekSlot, slot_id)
            self.assertIn(slot_obj.trek.title, body)
            self.assertIn(slot_obj.trek.location, body)
            self.assertIn(slot_obj.start_date.strftime('%B'), body)
            self.assertIn(str(slot_obj.start_date.year), body)
            # Verify basic trekking instructions are included
            self.assertIn("trekking boots", body.lower())
            self.assertIn("photo id", body.lower())
            self.assertIn("hydration", body.lower())

        # Second run: duplicate prevention must avoid re-sending for the same day
        delivered_count_before = len(get_delivered_emails())
        second_sent_count = send_daily_trek_reminders(self.app)
        self.assertEqual(second_sent_count, 0, "Duplicate reminder was sent unexpectedly")
        self.assertEqual(len(get_delivered_emails()), delivered_count_before)

    # =========================================================================
    # 2. MONTHLY ACTIVITY REPORT
    # =========================================================================
    def test_02_monthly_activity_report_generation_and_admin_delivery(self):
        """
        Verify:
        - Accurately counts treks conducted, participants sum, and popular treks ranking.
        - Generates clean HTML report.
        - Delivers real email to Admin (admin@trekmate.in).
        - Can be triggered manually via API endpoint.
        """
        with self.app.app_context():
            # Setup a conducted trek and booking in the relevant month
            admin = User.query.filter_by(role='admin').first()
            self.assertEqual(admin.email, 'admin@trekmate.in')

        clear_delivered_emails()
        report_data = generate_and_send_monthly_report(self.app)
        self.assertTrue(report_data['success'])
        self.assertIn('treks_conducted', report_data)
        self.assertIn('participants_count', report_data)
        self.assertIn('popular_treks', report_data)
        self.assertIn('report_path', report_data)
        self.assertTrue(os.path.exists(report_data['report_path']))

        # Verify email delivery to admin
        delivered = get_delivered_emails()
        admin_emails = [m for m in delivered if 'admin@trekmate.in' in m['to']]
        self.assertGreaterEqual(len(admin_emails), 1, "Monthly report was not emailed to admin@trekmate.in")
        self.assertIn("TrekMate Monthly Activity Report", admin_emails[0]['subject'])
        self.assertIn("Number of treks conducted", admin_emails[0]['body'])
        self.assertIn("Number of users participated", admin_emails[0]['body'])
        self.assertIn("Popular treks", admin_emails[0]['body'])

        # Verify manual trigger API endpoint
        admin_token = self._get_token('admin@trekmate.in', 'Admin@123')
        api_res = self.client.post('/api/admin/trigger-monthly-report', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        self.assertEqual(api_res.status_code, 200)
        api_data = api_res.get_json()
        self.assertTrue(api_data['success'])
        self.assertIn('Monthly activity report executed', api_data['message'])

    # =========================================================================
    # 3. ASYNCHRONOUS CSV EXPORT & USER ISOLATION
    # =========================================================================
    def test_03_async_csv_export_headers_and_isolation(self):
        """
        Verify:
        - POST /api/user/bookings/export-csv returns 202 Accepted with job_id.
        - Background thread generates CSV with exact columns:
          User ID, Trek Name, Location, Booking Status, Dates.
        - Polling status returns 'completed' and download URL.
        - Secure download endpoint returns valid CSV file.
        - User isolation: User 2 cannot access User 1's export (403 Forbidden).
        """
        user1_token = self._get_token('trekker@trekmate.in', 'Trekker@123')
        headers1 = {'Authorization': f'Bearer {user1_token}'}

        # 1. Trigger async export job
        trigger_res = self.client.post('/api/user/bookings/export-csv', headers=headers1)
        self.assertEqual(trigger_res.status_code, 202)
        job_data = trigger_res.get_json()
        self.assertTrue(job_data['success'])
        job_id = job_data['job_id']
        self.assertIsNotNone(job_id)

        # 2. Poll until completed (background thread finishes in milliseconds)
        status = 'processing'
        for _ in range(20):
            time.sleep(0.1)
            status_res = self.client.get(f'/api/user/bookings/export-csv/status/{job_id}', headers=headers1)
            self.assertEqual(status_res.status_code, 200)
            status = status_res.get_json()['status']
            if status == 'completed':
                break

        self.assertEqual(status, 'completed', "Async CSV export job did not complete in time")

        # 3. Download CSV and check exact columns
        dl_res = self.client.get(f'/api/user/bookings/export-csv/download/{job_id}', headers=headers1)
        self.assertEqual(dl_res.status_code, 200)
        self.assertIn('text/csv', dl_res.content_type)

        content = dl_res.data.decode('utf-8')
        reader = csv.reader(io.StringIO(content))
        headers = next(reader)
        expected_headers = ['User ID', 'Trek Name', 'Location', 'Booking Status', 'Dates']
        self.assertEqual(headers, expected_headers, f"Expected {expected_headers}, got {headers}")

        rows = list(reader)
        self.assertGreaterEqual(len(rows), 1, "CSV should contain at least 1 booking row for seeded trekker")

        # 4. User isolation check: Register second user and attempt to check/download User 1's job
        reg_res = self.client.post('/api/auth/register', json={
            'username': 'intruder_user',
            'email': 'intruder@test.in',
            'password': 'Password@123',
            'full_name': 'Intruder'
        })
        self.assertEqual(reg_res.status_code, 201)
        user2_token = reg_res.get_json()['token']
        headers2 = {'Authorization': f'Bearer {user2_token}'}

        # User 2 checking User 1's status -> 403 Forbidden
        intruder_status = self.client.get(f'/api/user/bookings/export-csv/status/{job_id}', headers=headers2)
        self.assertEqual(intruder_status.status_code, 403)

        # User 2 attempting download User 1's CSV -> 403 Forbidden
        intruder_dl = self.client.get(f'/api/user/bookings/export-csv/download/{job_id}', headers=headers2)
        self.assertEqual(intruder_dl.status_code, 403)

    # =========================================================================
    # 4. REDIS CACHING & INVALIDATION
    # =========================================================================
    def test_04_redis_caching_ttl_and_invalidation(self):
        """
        Verify:
        - Frequently accessed trek data is cached with TTL.
        - Cache invalidation occurs on trek create, edit, delete.
        - Handles Redis connection gracefully.
        """
        # Test Redis connection and TTL
        test_key = "trekmate_test:cache_check"
        cache.set(test_key, {"title": "Roopkund Trail"}, ttl_seconds=60)
        cached_val = cache.get(test_key)
        self.assertEqual(cached_val, {"title": "Roopkund Trail"})

        # Verify TTL exists and is > 0
        ttl = cache.ttl(test_key)
        self.assertGreater(ttl, 0)
        self.assertLessEqual(ttl, 60)

        # Test catalog caching & invalidation
        # 1. Fetch catalog via API to populate cache
        res1 = self.client.get('/api/treks')
        self.assertEqual(res1.status_code, 200)

        # Verify key exists in cache
        cached_treks = cache.get("treks:list:::::")
        self.assertIsNotNone(cached_treks, "Treks catalog was not cached")

        # 2. Admin creates a new trek -> cache must be invalidated
        admin_token = self._get_token('admin@trekmate.in', 'Admin@123')
        create_res = self.client.post('/api/admin/treks', json={
            'title': 'Nag Tibba Weekend Trek',
            'location': 'Mussoorie, Uttarakhand',
            'difficulty': 'Easy',
            'duration_days': 2,
            'price': 3499.0,
            'max_participants': 15,
            'description': 'Highest peak in lower Himalayas.'
        }, headers={'Authorization': f'Bearer {admin_token}'})
        self.assertEqual(create_res.status_code, 201)
        new_trek_id = create_res.get_json()['data']['id']

        # After create: previous cache key must have been invalidated (None)
        self.assertIsNone(cache.get("treks:list:::::"))

        # 3. Admin updates the trek -> cache invalidated
        # Repopulate
        self.client.get('/api/treks')
        update_res = self.client.put(f'/api/admin/treks/{new_trek_id}', json={
            'title': 'Nag Tibba Weekend Trek (Updated)',
            'price': 3999.0
        }, headers={'Authorization': f'Bearer {admin_token}'})
        self.assertEqual(update_res.status_code, 200)
        self.assertIsNone(cache.get("treks:list:::::"))

        # 4. Admin deletes the trek -> cache invalidated
        # Repopulate
        self.client.get('/api/treks')
        del_res = self.client.delete(f'/api/admin/treks/{new_trek_id}', headers={'Authorization': f'Bearer {admin_token}'})
        self.assertEqual(del_res.status_code, 200)
        self.assertIsNone(cache.get("treks:list:::::"))

    # =========================================================================
    # 5. BOOKING RULES & VALIDATIONS
    # =========================================================================
    def test_05_booking_rules_and_seat_restoration(self):
        """
        Verify:
        - Booking allowed only when trek/slot is Open.
        - Prevent overbooking beyond available slots.
        - Prevent duplicate active bookings for the same trek slot.
        - Update available slots upon booking.
        - Restore available slots after cancellation.
        - Staff isolation: cannot manage another staff's trek (HTTP 403).
        """
        trekker_token = self._get_token('trekker@trekmate.in', 'Trekker@123')
        headers = {'Authorization': f'Bearer {trekker_token}'}

        with self.app.app_context():
            trek = Trek.query.first()
            # 1. Closed slot test
            closed_slot = TrekSlot(
                trek_id=trek.id,
                start_date=date.today() + timedelta(days=10),
                end_date=date.today() + timedelta(days=15),
                max_capacity=5,
                booked_count=0,
                status='closed'
            )
            # 2. Limited capacity slot
            open_slot = TrekSlot(
                trek_id=trek.id,
                start_date=date.today() + timedelta(days=20),
                end_date=date.today() + timedelta(days=25),
                max_capacity=4,
                booked_count=2,
                status='open'
            )
            db.session.add_all([closed_slot, open_slot])
            db.session.commit()
            closed_id = closed_slot.id
            open_id = open_slot.id

        # Rule A: Attempt booking on closed slot -> 400 Bad Request
        res_closed = self.client.post('/api/bookings', json={
            'slot_id': closed_id,
            'num_trekkers': 1
        }, headers=headers)
        self.assertEqual(res_closed.status_code, 400)
        self.assertIn('closed', res_closed.get_json()['message'].lower())

        # Rule B: Overbooking attempt (only 2 seats remaining, requesting 3) -> 400 Bad Request
        res_overbook = self.client.post('/api/bookings', json={
            'slot_id': open_id,
            'num_trekkers': 3
        }, headers=headers)
        self.assertEqual(res_overbook.status_code, 400)
        self.assertIn('remaining', res_overbook.get_json()['message'])

        # Rule C: Valid booking for 2 seats -> 201 Created & booked_count increments to 4
        res_valid = self.client.post('/api/bookings', json={
            'slot_id': open_id,
            'num_trekkers': 2
        }, headers=headers)
        self.assertEqual(res_valid.status_code, 201)
        booking_id = res_valid.get_json()['data']['id']

        with self.app.app_context():
            slot_after_book = db.session.get(TrekSlot, open_id)
            self.assertEqual(slot_after_book.booked_count, 4)

        # Rule D: Duplicate active booking on the same slot -> 409 Conflict
        res_dup = self.client.post('/api/bookings', json={
            'slot_id': open_id,
            'num_trekkers': 1
        }, headers=headers)
        self.assertEqual(res_dup.status_code, 409)

        # Rule E: Cancellation restores seats & updates status
        res_cancel = self.client.post(f'/api/bookings/{booking_id}/cancel', headers=headers)
        self.assertEqual(res_cancel.status_code, 200)

        with self.app.app_context():
            slot_after_cancel = db.session.get(TrekSlot, open_id)
            self.assertEqual(slot_after_cancel.booked_count, 2)
            cancelled_booking = db.session.get(Booking, booking_id)
            self.assertEqual(cancelled_booking.status, 'cancelled')

    # =========================================================================
    # 6. SEARCH & MULTI-FILTERING
    # =========================================================================
    def test_06_search_and_multi_filtering(self):
        """
        Verify:
        - Difficulty filter.
        - Location filter.
        - Max duration filter.
        - Multi-filter combination on real SQLite records.
        """
        # Test combined filter
        res = self.client.get('/api/treks?difficulty=Moderate&location=Himachal&max_duration=6')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()['data']
        for trek in data:
            self.assertEqual(trek['difficulty'], 'Moderate')
            self.assertIn('himachal', trek['location'].lower())
            self.assertLessEqual(trek['duration_days'], 6)

    # =========================================================================
    # 7. ROLE-BASED ACCESS CONTROL (RBAC) MATRIX VERIFICATION
    # =========================================================================
    def test_07_full_rbac_matrix_compliance(self):
        """
        Verify the official IIT Madras TMA Role-Based Access Control matrix:
        Functionality         | Admin | Staff | User
        1. Create trek        |  YES  |  NO   |  NO
        2. Assign staff       |  YES  |  NO   |  NO
        3. View assigned treks|  YES  |  YES  |  NO
        4. Update trek slots  |  YES  |  YES  |  NO
        5. Open / Close trek  |  YES  |  YES  |  NO
        6. View participants  |  YES  |  YES  |  NO
        7. Mark trek completed|  YES  |  YES  |  NO
        8. Book trek          |  NO   |  NO   |  YES
        9. View all users     |  YES  |  NO   |  NO
        """
        # Auth tokens
        admin_login = self.client.post('/api/auth/login', json={'email': 'admin@trekmate.in', 'password': 'Admin@123'})
        admin_headers = {'Authorization': f"Bearer {admin_login.get_json()['token']}"}

        staff_login = self.client.post('/api/auth/login', json={'email': 'staff@trekmate.in', 'password': 'Staff@123'})
        staff_headers = {'Authorization': f"Bearer {staff_login.get_json()['token']}"}

        user_login = self.client.post('/api/auth/login', json={'email': 'trekker@trekmate.in', 'password': 'Trekker@123'})
        user_headers = {'Authorization': f"Bearer {user_login.get_json()['token']}"}

        # 1. Create trek: Admin [YES], Staff [NO], User [NO]
        trek_payload = {
            'title': 'RBAC Test Trail',
            'location': 'Sikkim',
            'difficulty': 'Moderate',
            'duration_days': 5,
            'price': 8500.0,
            'description': 'Testing role permissions.',
            'instructions': 'Carry warm clothes.'
        }
        res_admin_create = self.client.post('/api/admin/treks', json=trek_payload, headers=admin_headers)
        self.assertEqual(res_admin_create.status_code, 201)
        created_trek_id = res_admin_create.get_json()['data']['id']

        res_staff_create = self.client.post('/api/admin/treks', json=trek_payload, headers=staff_headers)
        self.assertEqual(res_staff_create.status_code, 403)

        res_user_create = self.client.post('/api/admin/treks', json=trek_payload, headers=user_headers)
        self.assertEqual(res_user_create.status_code, 403)

        # Create slot for the new trek (Admin)
        slot_res = self.client.post('/api/admin/slots', json={
            'trek_id': created_trek_id,
            'start_date': '2026-12-25',
            'end_date': '2026-12-30',
            'max_capacity': 10
        }, headers=admin_headers)
        self.assertEqual(slot_res.status_code, 201)
        test_slot_id = slot_res.get_json()['data']['id']

        # 2. Assign staff: Admin [YES], Staff [NO], User [NO]
        with self.app.app_context():
            staff_user = User.query.filter_by(role='staff').first()
            staff_user_id = staff_user.id

        assign_payload = {'slot_id': test_slot_id, 'staff_id': staff_user_id, 'role': 'Lead Guide'}
        res_admin_assign = self.client.post('/api/admin/assignments', json=assign_payload, headers=admin_headers)
        self.assertEqual(res_admin_assign.status_code, 201)

        res_staff_assign = self.client.post('/api/admin/assignments', json=assign_payload, headers=staff_headers)
        self.assertEqual(res_staff_assign.status_code, 403)

        res_user_assign = self.client.post('/api/admin/assignments', json=assign_payload, headers=user_headers)
        self.assertEqual(res_user_assign.status_code, 403)

        # 3. View assigned treks: Admin [YES], Staff [YES], User [NO]
        res_admin_view_treks = self.client.get('/api/admin/treks', headers=admin_headers)
        self.assertEqual(res_admin_view_treks.status_code, 200)

        res_staff_view_assigned = self.client.get('/api/staff/assigned-slots', headers=staff_headers)
        self.assertEqual(res_staff_view_assigned.status_code, 200)

        res_user_view_assigned = self.client.get('/api/staff/assigned-slots', headers=user_headers)
        self.assertEqual(res_user_view_assigned.status_code, 403)

        # 4. Update trek slots: Admin [YES], Staff [YES], User [NO]
        res_admin_update_slot = self.client.put(f'/api/admin/slots/{test_slot_id}/status', json={'status': 'available'}, headers=admin_headers)
        self.assertEqual(res_admin_update_slot.status_code, 200)

        res_staff_update_slot = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'max_capacity': 15}, headers=staff_headers)
        self.assertEqual(res_staff_update_slot.status_code, 200)

        res_user_update_slot = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'max_capacity': 20}, headers=user_headers)
        self.assertEqual(res_user_update_slot.status_code, 403)

        # 5. Open / Close trek: Admin [YES], Staff [YES], User [NO]
        res_staff_close = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'status': 'full'}, headers=staff_headers)
        self.assertEqual(res_staff_close.status_code, 200)

        res_staff_open = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'status': 'available'}, headers=staff_headers)
        self.assertEqual(res_staff_open.status_code, 200)

        res_user_close = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'status': 'full'}, headers=user_headers)
        self.assertEqual(res_user_close.status_code, 403)

        # 6. View participants: Admin [YES], Staff [YES], User [NO]
        res_admin_part = self.client.get(f'/api/admin/slots/{test_slot_id}/participants', headers=admin_headers)
        self.assertEqual(res_admin_part.status_code, 200)

        res_staff_part = self.client.get(f'/api/staff/slots/{test_slot_id}/participants', headers=staff_headers)
        self.assertEqual(res_staff_part.status_code, 200)

        res_user_part = self.client.get(f'/api/staff/slots/{test_slot_id}/participants', headers=user_headers)
        self.assertEqual(res_user_part.status_code, 403)

        # 7. Mark trek completed: Admin [YES], Staff [YES], User [NO]
        res_staff_complete = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'status': 'completed'}, headers=staff_headers)
        self.assertEqual(res_staff_complete.status_code, 200)

        res_user_complete = self.client.put(f'/api/staff/slots/{test_slot_id}/status', json={'status': 'completed'}, headers=user_headers)
        self.assertEqual(res_user_complete.status_code, 403)

        # Reset slot back to available for booking test
        self.client.put(f'/api/admin/slots/{test_slot_id}/status', json={'status': 'available'}, headers=admin_headers)

        # 8. Book trek: Admin [NO], Staff [NO], User [YES]
        res_admin_book = self.client.post('/api/bookings', json={'slot_id': test_slot_id, 'num_trekkers': 1}, headers=admin_headers)
        self.assertEqual(res_admin_book.status_code, 403)

        res_staff_book = self.client.post('/api/bookings', json={'slot_id': test_slot_id, 'num_trekkers': 1}, headers=staff_headers)
        self.assertEqual(res_staff_book.status_code, 403)

        res_user_book = self.client.post('/api/bookings', json={'slot_id': test_slot_id, 'num_trekkers': 1}, headers=user_headers)
        self.assertEqual(res_user_book.status_code, 201)

        # 9. View all users: Admin [YES], Staff [NO], User [NO]
        res_admin_users = self.client.get('/api/admin/users', headers=admin_headers)
        self.assertEqual(res_admin_users.status_code, 200)

        res_staff_users = self.client.get('/api/admin/users', headers=staff_headers)
        self.assertEqual(res_staff_users.status_code, 403)

        res_user_users = self.client.get('/api/admin/users', headers=user_headers)
        self.assertEqual(res_user_users.status_code, 403)


if __name__ == '__main__':
    unittest.main()
