"""
Model Tests for HelpNest
"""
import unittest
from app import create_app, db
from models import User, HelpRequest, Review, Reward
from datetime import datetime

class ModelTestCase(unittest.TestCase):
    """Test database models"""
    
    def setUp(self):
        """Set up test database"""
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        
    def test_user_creation(self):
        """Test user model creation"""
        user = User(
            name='Test User',
            age=30,
            email='test@test.com',
            phone='1234567890',
            role='volunteer',
            location='Test Location'
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        self.assertIsNotNone(user.user_id)
        self.assertEqual(user.name, 'Test User')
        self.assertTrue(user.check_password('password123'))
        
    def test_help_request_creation(self):
        """Test help request creation"""
        # Create elderly user
        elderly = User(
            name='Elderly User',
            age=70,
            email='elderly@test.com',
            phone='1234567890',
            role='elderly'
        )
        elderly.set_password('password123')
        db.session.add(elderly)
        db.session.commit()
        
        # Create help request
        request = HelpRequest(
            elderly_id=elderly.user_id,
            title='Need Help',
            description='Test description',
            category='grocery',
            location='Test Location',
            status='open'
        )
        db.session.add(request)
        db.session.commit()
        
        self.assertIsNotNone(request.request_id)
        self.assertEqual(request.title, 'Need Help')
        self.assertEqual(request.status, 'open')
        self.assertEqual(request.elderly_id, elderly.user_id)
        
    def test_review_creation(self):
        """Test review creation"""
        # Create users
        elderly = User(name='Elderly', age=70, email='e@test.com', 
                      phone='1234567890', role='elderly')
        elderly.set_password('pass')
        
        volunteer = User(name='Volunteer', age=25, email='v@test.com',
                        phone='9876543210', role='volunteer')
        volunteer.set_password('pass')
        
        db.session.add_all([elderly, volunteer])
        db.session.commit()
        
        # Create a help request first (required for review)
        request = HelpRequest(
            elderly_id=elderly.user_id,
            title='Test Task',
            description='Test',
            category='grocery',
            location='Test Location',
            status='completed',
            assigned_to=volunteer.user_id
        )
        db.session.add(request)
        db.session.commit()
        
        # Create review
        review = Review(
            request_id=request.request_id,
            volunteer_id=volunteer.user_id,
            reviewer_id=elderly.user_id,
            rating=5,
            feedback='Excellent service!'
        )
        db.session.add(review)
        db.session.commit()
        
        self.assertEqual(review.rating, 5)
        self.assertEqual(review.feedback, 'Excellent service!')
        
    def test_user_average_rating(self):
        """Test average rating calculation"""
        volunteer = User(name='Volunteer', age=25, email='v@test.com',
                        phone='9876543210', role='volunteer')
        volunteer.set_password('pass')
        db.session.add(volunteer)
        db.session.commit()
        
        # Create multiple reviews
        elderly1 = User(name='E1', age=70, email='e1@test.com',
                       phone='1111111111', role='elderly')
        elderly2 = User(name='E2', age=75, email='e2@test.com',
                       phone='2222222222', role='elderly')
        elderly1.set_password('pass')
        elderly2.set_password('pass')
        db.session.add_all([elderly1, elderly2])
        db.session.commit()
        
        # Create help requests for reviews
        request1 = HelpRequest(
            elderly_id=elderly1.user_id,
            title='Task 1',
            description='Test',
            category='grocery',
            location='Test Location',
            status='completed',
            assigned_to=volunteer.user_id
        )
        request2 = HelpRequest(
            elderly_id=elderly2.user_id,
            title='Task 2',
            description='Test',
            category='medical',
            location='Test Location',
            status='completed',
            assigned_to=volunteer.user_id
        )
        db.session.add_all([request1, request2])
        db.session.commit()
        
        review1 = Review(
            request_id=request1.request_id,
            volunteer_id=volunteer.user_id,
            reviewer_id=elderly1.user_id,
            rating=5
        )
        review2 = Review(
            request_id=request2.request_id,
            volunteer_id=volunteer.user_id,
            reviewer_id=elderly2.user_id,
            rating=4
        )
        db.session.add_all([review1, review2])
        db.session.commit()
        
        avg_rating = volunteer.get_average_rating()
        self.assertEqual(avg_rating, 4.5)
        
    def test_reward_points(self):
        """Test reward points system"""
        volunteer = User(name='Volunteer', age=25, email='v@test.com',
                        phone='9876543210', role='volunteer', points=0)
        volunteer.set_password('pass')
        db.session.add(volunteer)
        db.session.commit()
        
        # Award points
        reward = Reward(
            volunteer_id=volunteer.user_id,
            points=100,
            transaction_type='earned',
            description='Task completed'
        )
        db.session.add(reward)
        volunteer.points += 100
        db.session.commit()
        
        self.assertEqual(volunteer.points, 100)

if __name__ == '__main__':
    unittest.main()
