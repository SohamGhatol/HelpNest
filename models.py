from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for elderly, volunteers, and admins"""
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('elderly', 'volunteer', 'admin', name='user_roles'), nullable=False)
    location = db.Column(db.String(255))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    verified = db.Column(db.Boolean, default=False)
    points = db.Column(db.Integer, default=0)
    id_document_path = db.Column(db.String(255))
    profile_image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    help_requests = db.relationship('HelpRequest', foreign_keys='HelpRequest.elderly_id', backref='requester', lazy='dynamic')
    assigned_tasks = db.relationship('HelpRequest', foreign_keys='HelpRequest.assigned_to', backref='volunteer', lazy='dynamic')
    reviews_given = db.relationship('Review', foreign_keys='Review.reviewer_id', backref='reviewer', lazy='dynamic')
    reviews_received = db.relationship('Review', foreign_keys='Review.volunteer_id', backref='reviewed_volunteer', lazy='dynamic')
    rewards = db.relationship('Reward', backref='volunteer_user', lazy='dynamic')
    complaints_raised = db.relationship('Complaint', foreign_keys='Complaint.raised_by', backref='complainant', lazy='dynamic')
    complaints_against = db.relationship('Complaint', foreign_keys='Complaint.against_user', backref='accused', lazy='dynamic')
    messages_sent = db.relationship('Message', foreign_keys='Message.sender_id', backref='sender', lazy='dynamic')
    messages_received = db.relationship('Message', foreign_keys='Message.receiver_id', backref='receiver', lazy='dynamic')
    
    def get_id(self):
        return str(self.user_id)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_average_rating(self):
        reviews = self.reviews_received.all()
        if not reviews:
            return 0
        return sum(r.rating for r in reviews) / len(reviews)
    
    def get_completed_tasks_count(self):
        return self.assigned_tasks.filter_by(status='completed').count()
    
    def __repr__(self):
        return f'<User {self.name} ({self.role})>'


class HelpRequest(db.Model):
    """Help request model for tasks posted by elderly"""
    __tablename__ = 'help_requests'
    
    request_id = db.Column(db.Integer, primary_key=True)
    elderly_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50))  # grocery, medical, transport, companionship, etc.
    location = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    distance_limit = db.Column(db.Float, default=10.0)  # in kilometers
    status = db.Column(db.Enum('open', 'assigned', 'in_progress', 'completed', 'cancelled', name='request_status'), default='open')
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    posted_on = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    scheduled_date = db.Column(db.Date)
    scheduled_time = db.Column(db.Time)
    completed_on = db.Column(db.DateTime)
    is_emergency = db.Column(db.Boolean, default=False)
    points_awarded = db.Column(db.Integer, default=100)
    
    # Relationships
    reviews = db.relationship('Review', backref='task', lazy='dynamic')
    messages = db.relationship('Message', backref='related_task', lazy='dynamic')
    
    def __repr__(self):
        return f'<HelpRequest {self.title} - {self.status}>'


class Review(db.Model):
    """Review model for feedback on completed tasks"""
    __tablename__ = 'reviews'
    
    review_id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('help_requests.request_id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    feedback = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Review {self.rating} stars for task {self.request_id}>'


class Reward(db.Model):
    """Reward model for tracking points earned and redeemed"""
    __tablename__ = 'rewards'
    
    reward_id = db.Column(db.Integer, primary_key=True)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    points = db.Column(db.Integer, nullable=False)
    transaction_type = db.Column(db.Enum('earned', 'redeemed', 'bonus', name='transaction_types'), nullable=False)
    description = db.Column(db.String(255))
    redeemed = db.Column(db.Boolean, default=False)
    redemption_amount = db.Column(db.Float)  # in rupees
    redemption_method = db.Column(db.String(50))  # cash, certificate, etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    redeemed_on = db.Column(db.DateTime)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', 'completed', name='reward_status'), default='pending')
    
    def __repr__(self):
        return f'<Reward {self.points} points - {self.transaction_type}>'


class Complaint(db.Model):
    """Complaint model for reporting issues"""
    __tablename__ = 'complaints'
    
    complaint_id = db.Column(db.Integer, primary_key=True)
    raised_by = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    against_user = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    request_id = db.Column(db.Integer, db.ForeignKey('help_requests.request_id'))
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.Enum('open', 'under_review', 'resolved', 'closed', name='complaint_status'), default='open')
    admin_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Complaint {self.complaint_id} - {self.status}>'


class Message(db.Model):
    """Message model for in-app chat"""
    __tablename__ = 'messages'
    
    message_id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('help_requests.request_id'))
    message_text = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<Message from {self.sender_id} to {self.receiver_id}>'


class Notification(db.Model):
    """Notification model for user alerts"""
    __tablename__ = 'notifications'
    
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50))  # task_assigned, task_completed, new_message, etc.
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    user = db.relationship('User', backref='notifications')
    
    def __repr__(self):
        return f'<Notification {self.title} for user {self.user_id}>'


class Badge(db.Model):
    """Badge model for gamification"""
    __tablename__ = 'badges'
    
    badge_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(255))
    criteria = db.Column(db.String(255))  # e.g., "complete_10_tasks", "5_star_rating"
    
    def __repr__(self):
        return f'<Badge {self.name}>'


class UserBadge(db.Model):
    """Association table for users and badges"""
    __tablename__ = 'user_badges'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.badge_id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='user_badges')
    badge = db.relationship('Badge', backref='awarded_to')
    
    def __repr__(self):
        return f'<UserBadge user:{self.user_id} badge:{self.badge_id}>'
