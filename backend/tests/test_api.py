import sys
import os
import unittest
import json

# Ensure backend root is on path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import create_app
from database import db, cache
from models import User, Trek, TrekSlot, Booking, StaffAssignment

class TrekMateBackendTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create test app with in-memory SQLite database
        cls.app = create_app(config_overrides={
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'REDIS_ENABLED': False
        })
        cls.client = cls.app.test_client()

    def setUp(self):
        with self.app.app_context():
            db.create_all()
            from seed import seed_database
            seed_database()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            cache.clear()

    # --- Phase 1 & Health ---
    def test_01_health_check(self):
        res = self.client.get('/api/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn(data.get('status'), ('ok', 'healthy'))

    # --- Phase 3: Authentication ---
    def test_02_auth_admin_login(self):
        res = self.client.post('/api/auth/login', json={
            'email': 'admin@trekmate.in',
            'password': 'Admin@123'
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['user']['role'], 'admin')
        self.assertIn('token', data)

    def test_03_auth_registration_and_me(self):
        # Register new user
        reg_res = self.client.post('/api/auth/register', json={
            'username': 'mountain_lover',
            'email': 'lover@himalayas.org',
            'password': 'SecretPass@123',
            'full_name': 'Rohan Sen',
            'phone': '+91 9123456789'
        })
        self.assertEqual(reg_res.status_code, 201)
        reg_data = reg_res.get_json()
        self.assertTrue(reg_data['success'])
        token = reg_data['token']

        # Access /api/auth/me with Bearer token
        me_res = self.client.get('/api/auth/me', headers={
            'Authorization': f'Bearer {token}'
        })
        self.assertEqual(me_res.status_code, 200)
        me_data = me_res.get_json()
        self.assertEqual(me_data['user']['username'], 'mountain_lover')
        self.assertEqual(me_data['user']['role'], 'trekker')

    def test_04_auth_invalid_login(self):
        res = self.client.post('/api/auth/login', json={
            'email': 'admin@trekmate.in',
            'password': 'WrongPassword!'
        })
        self.assertEqual(res.status_code, 401)

    # --- Phase 4 & 6: Treks Discovery & Filtering ---
    def test_05_trek_catalog_and_filtering(self):
        # Get all treks
        res = self.client.get('/api/treks')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreaterEqual(len(data['data']), 6)

        # Filter by difficulty
        res_diff = self.client.get('/api/treks?difficulty=Easy')
        data_diff = res_diff.get_json()
        for trek in data_diff['data']:
            self.assertEqual(trek['difficulty'], 'Easy')

        # Filter by search
        res_search = self.client.get('/api/treks?search=Hampta')
        data_search = res_search.get_json()
        self.assertEqual(len(data_search['data']), 1)
        self.assertIn('Hampta', data_search['data'][0]['title'])

    # --- Phase 7: Booking System & Validations ---
    def test_06_booking_flow_and_validations(self):
        # Login as trekker
        login_res = self.client.post('/api/auth/login', json={
            'email': 'trekker@trekmate.in',
            'password': 'Trekker@123'
        })
        token = login_res.get_json()['token']
        headers = {'Authorization': f'Bearer {token}'}

        # Find a slot with 0 booked count
        with self.app.app_context():
            slot = TrekSlot.query.filter(TrekSlot.booked_count == 0).first()
            slot_id = slot.id
            max_cap = slot.max_capacity

        # 1. Attempt overbooking (max_capacity + 1)
        overbook_res = self.client.post('/api/bookings', json={
            'slot_id': slot_id,
            'num_trekkers': max_cap + 1
        }, headers=headers)
        self.assertEqual(overbook_res.status_code, 400)
        self.assertIn('remaining', overbook_res.get_json()['message'])

        # 2. Valid booking
        book_res = self.client.post('/api/bookings', json={
            'slot_id': slot_id,
            'num_trekkers': 3,
            'special_requests': 'First aid kit needed'
        }, headers=headers)
        self.assertEqual(book_res.status_code, 201)
        book_data = book_res.get_json()
        booking_id = book_data['data']['id']

        # 3. Duplicate booking attempt on same slot
        dup_res = self.client.post('/api/bookings', json={
            'slot_id': slot_id,
            'num_trekkers': 1
        }, headers=headers)
        self.assertEqual(dup_res.status_code, 409)

        # 4. View in user dashboard
        user_bookings_res = self.client.get('/api/user/bookings', headers=headers)
        self.assertEqual(user_bookings_res.status_code, 200)
        user_bookings = user_bookings_res.get_json()['data']
        self.assertTrue(any(b['id'] == booking_id for b in user_bookings))

        # 5. Cancellation
        cancel_res = self.client.post(f'/api/bookings/{booking_id}/cancel', headers=headers)
        self.assertEqual(cancel_res.status_code, 200)

        # Verify seats were released
        with self.app.app_context():
            updated_slot = db.session.get(TrekSlot, slot_id)
            self.assertEqual(updated_slot.booked_count, 0)

    # --- Phase 4: Admin Capabilities ---
    def test_07_admin_operations(self):
        # Login as admin
        admin_login = self.client.post('/api/auth/login', json={
            'email': 'admin@trekmate.in',
            'password': 'Admin@123'
        })
        admin_token = admin_login.get_json()['token']
        admin_headers = {'Authorization': f'Bearer {admin_token}'}

        # Check admin stats
        stats_res = self.client.get('/api/admin/stats', headers=admin_headers)
        self.assertEqual(stats_res.status_code, 200)
        stats = stats_res.get_json()['data']
        self.assertGreater(stats['total_treks'], 0)
        self.assertGreater(stats['total_users'], 0)

        # Create new trek
        new_trek_res = self.client.post('/api/admin/treks', json={
            'title': 'Kuari Pass Winter Trek',
            'location': 'Joshimath, Uttarakhand',
            'difficulty': 'Moderate',
            'duration_days': 5,
            'price': 8999.0,
            'max_participants': 12,
            'description': 'Lord Curzon trail offering panoramic views of Nanda Devi sanctuary.'
        }, headers=admin_headers)
        self.assertEqual(new_trek_res.status_code, 201)
        new_trek_id = new_trek_res.get_json()['data']['id']

        # Add slot to newly created trek
        new_slot_res = self.client.post('/api/admin/slots', json={
            'trek_id': new_trek_id,
            'start_date': '2026-12-10',
            'end_date': '2026-12-15',
            'max_capacity': 12
        }, headers=admin_headers)
        self.assertEqual(new_slot_res.status_code, 201)

        # Generate report
        report_res = self.client.get('/api/admin/report', headers=admin_headers)
        self.assertEqual(report_res.status_code, 200)

    # --- Phase 5: Staff Capabilities ---
    def test_08_staff_dashboard(self):
        # Login as staff
        staff_login = self.client.post('/api/auth/login', json={
            'email': 'staff@trekmate.in',
            'password': 'Staff@123'
        })
        staff_token = staff_login.get_json()['token']
        staff_headers = {'Authorization': f'Bearer {staff_token}'}

        # View assigned slots
        assigned_res = self.client.get('/api/staff/assigned-slots', headers=staff_headers)
        self.assertEqual(assigned_res.status_code, 200)
        assignments = assigned_res.get_json()['data']
        self.assertGreaterEqual(len(assignments), 1)

        first_slot_id = assignments[0]['slot']['id']

        # View participant roster
        roster_res = self.client.get(f'/api/staff/slots/{first_slot_id}/participants', headers=staff_headers)
        self.assertEqual(roster_res.status_code, 200)
        roster_data = roster_res.get_json()
        self.assertIn('participants', roster_data)

    def test_09_role_access_control(self):
        # Trekker trying to access admin endpoint
        trekker_login = self.client.post('/api/auth/login', json={
            'email': 'trekker@trekmate.in',
            'password': 'Trekker@123'
        })
        trekker_token = trekker_login.get_json()['token']

        forbidden_res = self.client.get('/api/admin/stats', headers={
            'Authorization': f'Bearer {trekker_token}'
        })
        self.assertEqual(forbidden_res.status_code, 403)

    def test_10_admin_create_staff(self):
        # Login as admin
        admin_login = self.client.post('/api/auth/login', json={
            'email': 'admin@trekmate.in',
            'password': 'Admin@123'
        })
        admin_token = admin_login.get_json()['token']
        admin_headers = {'Authorization': f'Bearer {admin_token}'}

        # Create new staff guide
        create_res = self.client.post('/api/admin/staff', json={
            'username': 'guide_sunita',
            'email': 'sunita@trekmate.in',
            'password': 'Sunita@12345',
            'full_name': 'Sunita Rawat',
            'phone': '+91 9988776655'
        }, headers=admin_headers)
        self.assertEqual(create_res.status_code, 201)
        data = create_res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['role'], 'staff')
        self.assertEqual(data['data']['username'], 'guide_sunita')

        # Verify new staff can log in
        staff_login = self.client.post('/api/auth/login', json={
            'email': 'sunita@trekmate.in',
            'password': 'Sunita@12345'
        })
        self.assertEqual(staff_login.status_code, 200)

    def test_11_admin_toggle_user_status_and_login_block(self):
        # Login as admin
        admin_login = self.client.post('/api/auth/login', json={
            'email': 'admin@trekmate.in',
            'password': 'Admin@123'
        })
        admin_token = admin_login.get_json()['token']
        admin_headers = {'Authorization': f'Bearer {admin_token}'}

        with self.app.app_context():
            user = User.query.filter_by(role='trekker').first()
            user_id = user.id
            user_email = user.email

        # Deactivate user
        deact_res = self.client.put(f'/api/admin/users/{user_id}/toggle-status', headers=admin_headers)
        self.assertEqual(deact_res.status_code, 200)
        self.assertFalse(deact_res.get_json()['data']['is_active'])

        # Attempt login with deactivated user
        login_res = self.client.post('/api/auth/login', json={
            'email': user_email,
            'password': 'Trekker@123'
        })
        self.assertEqual(login_res.status_code, 403)
        self.assertIn('deactivated', login_res.get_json()['message'])

        # Reactivate user
        react_res = self.client.put(f'/api/admin/users/{user_id}/toggle-status', headers=admin_headers)
        self.assertEqual(react_res.status_code, 200)
        self.assertTrue(react_res.get_json()['data']['is_active'])

        # Login succeeds after reactivation
        login_again_res = self.client.post('/api/auth/login', json={
            'email': user_email,
            'password': 'Trekker@123'
        })
        self.assertEqual(login_again_res.status_code, 200)

    def test_12_admin_search_users_and_staff(self):
        admin_login = self.client.post('/api/auth/login', json={
            'email': 'admin@trekmate.in',
            'password': 'Admin@123'
        })
        admin_headers = {'Authorization': f"Bearer {admin_login.get_json()['token']}"}

        # Search users by name query
        res = self.client.get('/api/admin/users?search=Ananya', headers=admin_headers)
        self.assertEqual(res.status_code, 200)
        users = res.get_json()['data']
        self.assertGreaterEqual(len(users), 1)
        self.assertEqual(users[0]['username'], 'ananya_t')

        # Search staff
        staff_res = self.client.get('/api/admin/staff?search=Ramesh', headers=admin_headers)
        self.assertEqual(staff_res.status_code, 200)
        staff = staff_res.get_json()['data']
        self.assertGreaterEqual(len(staff), 1)
        self.assertIn('Ramesh', staff[0]['full_name'])

    def test_13_staff_unassigned_slot_access_denied(self):
        # Create second staff guide not assigned to any slots
        with self.app.app_context():
            unassigned_staff = User(
                username='unassigned_guide',
                email='unassigned@trekmate.in',
                role='staff',
                is_active=True
            )
            unassigned_staff.set_password('Pass@123')
            db.session.add(unassigned_staff)
            db.session.commit()

            # Find a slot that is assigned to Ramesh (staff_id=2)
            first_slot = TrekSlot.query.first()
            slot_id = first_slot.id

        # Login as unassigned staff
        login_res = self.client.post('/api/auth/login', json={
            'email': 'unassigned@trekmate.in',
            'password': 'Pass@123'
        })
        unassigned_token = login_res.get_json()['token']
        unassigned_headers = {'Authorization': f'Bearer {unassigned_token}'}

        # Attempt to view participants for slot they are not assigned to
        roster_res = self.client.get(f'/api/staff/slots/{slot_id}/participants', headers=unassigned_headers)
        self.assertEqual(roster_res.status_code, 403)
        self.assertIn('not assigned', roster_res.get_json()['message'])

        # Attempt to update status for slot they are not assigned to
        status_res = self.client.put(f'/api/staff/slots/{slot_id}/status', json={
            'status': 'completed'
        }, headers=unassigned_headers)
        self.assertEqual(status_res.status_code, 403)

    def test_14_user_export_bookings_csv(self):
        # Login as trekker with existing booking
        login_res = self.client.post('/api/auth/login', json={
            'email': 'trekker@trekmate.in',
            'password': 'Trekker@123'
        })
        token = login_res.get_json()['token']
        headers = {'Authorization': f'Bearer {token}'}

        # Request CSV export
        export_res = self.client.get('/api/user/bookings/export-csv', headers=headers)
        self.assertEqual(export_res.status_code, 200)
        self.assertIn('text/csv', export_res.content_type)
        self.assertIn('Content-Disposition', export_res.headers)
        csv_text = export_res.data.decode('utf-8')
        self.assertIn('User ID,Trek Name,Location,Booking Status,Dates', csv_text)

    def test_15_treks_advanced_filtering(self):
        # Filter by location
        loc_res = self.client.get('/api/treks?location=Manali')
        self.assertEqual(loc_res.status_code, 200)
        for trek in loc_res.get_json()['data']:
            self.assertIn('manali', trek['location'].lower())

        # Filter by max duration
        dur_res = self.client.get('/api/treks?max_duration=4')
        self.assertEqual(dur_res.status_code, 200)
        for trek in dur_res.get_json()['data']:
            self.assertLessEqual(trek['duration_days'], 4)

if __name__ == '__main__':
    unittest.main()
