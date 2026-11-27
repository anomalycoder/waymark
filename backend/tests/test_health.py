import unittest
import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from database import db

class HealthEndpointTestCase(unittest.TestCase):
    """Test case verifying backend health check endpoint."""

    def setUp(self):
        self.app = create_app(config_overrides={
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'REDIS_ENABLED': False
        })
        self.client = self.app.test_client()

    def test_health_check_returns_200_and_json(self):
        """GET /api/health should return 200 with status ok and service name."""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('service'), 'TrekMate Backend API')
        self.assertEqual(data.get('database'), 'connected')

if __name__ == '__main__':
    unittest.main()
