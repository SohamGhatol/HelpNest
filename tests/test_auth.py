"""
Authentication Tests for HelpNest
"""
import unittest
from app import create_app, db
from models import User
from flask_login import current_user

class AuthTestCase(unittest.TestCase):
    """Test authentication functionality"""
    
    def setUp(self):
        """Set up test client and database"""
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
        
    def test_user_registration_elderly(self):
        """Test elderly user registration"""
        response = self.client.post('/auth/register', data={
            'name': 'Test Elderly',
            'age': 70,
            'email': 'elderly@test.com',
            'phone': '1234567890',
            'password': 'password123',
            'confirm_password': 'password123',
            'role': 'elderly',
            'location': 'Test Location'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        user = User.query.filter_by(email='elderly@test.com').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.role, 'elderly')
        self.assertEqual(user.age, 70)
        
    def test_user_registration_volunteer(self):
        """Test volunteer user registration"""
        response = self.client.post('/auth/register', data={
            'name': 'Test Volunteer',
            'age': 25,
            'email': 'volunteer@test.com',
            'phone': '9876543210',
            'password': 'password123',
            'confirm_password': 'password123',
            'role': 'volunteer',
            'location': 'Test Location'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        user = User.query.filter_by(email='volunteer@test.com').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.role, 'volunteer')
        
    def test_user_login(self):
        """Test user login"""
        # Create test user
        user = User(
            name='Test User',
            age=30,
            email='test@test.com',
            phone='1234567890',
            role='volunteer',
            verified=True
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        # Test login
        response = self.client.post('/auth/login', data={
            'email': 'test@test.com',
            'password': 'password123'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        
    def test_password_hashing(self):
        """Test password hashing"""
        user = User(
            name='Test User',
            age=30,
            email='test@test.com',
            phone='1234567890',
            role='volunteer'
        )
        user.set_password('password123')
        
        self.assertTrue(user.check_password('password123'))
        self.assertFalse(user.check_password('wrongpassword'))
        
    def test_duplicate_email_registration(self):
        """Test that duplicate email registration fails"""
        # Create first user
        user1 = User(
            name='User One',
            age=30,
            email='duplicate@test.com',
            phone='1234567890',
            role='volunteer'
        )
        user1.set_password('password123')
        db.session.add(user1)
        db.session.commit()
        
        # Try to register with same email
        response = self.client.post('/auth/register', data={
            'name': 'User Two',
            'age': 25,
            'email': 'duplicate@test.com',
            'phone': '9876543210',
            'password': 'password123',
            'confirm_password': 'password123',
            'role': 'elderly',
            'location': 'Test Location'
        }, follow_redirects=True)
        
        # Should show error or redirect
        users = User.query.filter_by(email='duplicate@test.com').all()
        self.assertEqual(len(users), 1)

if __name__ == '__main__':
    unittest.main()
