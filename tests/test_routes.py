"""
Route Tests for HelpNest
"""
import unittest
from app import create_app, db
from models import User, HelpRequest

class RouteTestCase(unittest.TestCase):
    """Test application routes"""
    
    def setUp(self):
        """Set up test client"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        
    def test_home_page(self):
        """Test home page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'HelpNest', response.data)
        
    def test_login_page(self):
        """Test login page loads"""
        response = self.client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
        
    def test_register_page(self):
        """Test register page loads"""
        response = self.client.get('/auth/register')
        self.assertEqual(response.status_code, 200)
        
    def test_protected_route_redirect(self):
        """Test that protected routes redirect to login"""
        response = self.client.get('/elderly/dashboard')
        self.assertEqual(response.status_code, 302)  # Redirect
        
    def test_admin_dashboard_requires_admin(self):
        """Test admin dashboard requires admin role"""
        # Create and login as volunteer
        volunteer = User(name='Vol', age=25, email='v@test.com',
                        phone='1234567890', role='volunteer', verified=True)
        volunteer.set_password('pass')
        db.session.add(volunteer)
        db.session.commit()
        
        self.client.post('/auth/login', data={
            'email': 'v@test.com',
            'password': 'pass'
        })
        
        # Try to access admin dashboard
        response = self.client.get('/admin/dashboard')
        self.assertIn(response.status_code, [302, 403])  # Redirect or Forbidden
        
    def test_404_error_handler(self):
        """Test 404 error page"""
        response = self.client.get('/nonexistent-page')
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()
