import os
from functools import wraps
from flask import flash, redirect, url_for, current_app
from flask_login import current_user
from werkzeug.utils import secure_filename
from geopy.distance import geodesic
from geopy.geocoders import Nominatim
import googlemaps
from datetime import datetime

def role_required(*roles):
    """Decorator to check if user has required role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            
            if current_user.role not in roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('main.index'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def save_file(file, folder='uploads'):
    """Save uploaded file and return the path"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to filename to make it unique
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], folder, filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        
        return os.path.join(folder, filename)
    return None

def get_coordinates(address):
    """Get latitude and longitude from address using Nominatim"""
    try:
        geolocator = Nominatim(user_agent="helpnest")
        location = geolocator.geocode(address)
        if location:
            return location.latitude, location.longitude
    except Exception as e:
        print(f"Geocoding error: {e}")
    return None, None

def get_coordinates_google(address):
    """Get latitude and longitude from address using Google Maps API"""
    try:
        api_key = current_app.config.get('GOOGLE_MAPS_API_KEY')
        if not api_key:
            return get_coordinates(address)
        
        gmaps = googlemaps.Client(key=api_key)
        result = gmaps.geocode(address)
        
        if result:
            location = result[0]['geometry']['location']
            return location['lat'], location['lng']
    except Exception as e:
        print(f"Google Maps geocoding error: {e}")
        return get_coordinates(address)
    
    return None, None

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in kilometers"""
    if None in (lat1, lon1, lat2, lon2):
        return None
    
    try:
        coords_1 = (lat1, lon1)
        coords_2 = (lat2, lon2)
        return geodesic(coords_1, coords_2).kilometers
    except Exception as e:
        print(f"Distance calculation error: {e}")
        return None

def format_datetime(dt):
    """Format datetime for display"""
    if not dt:
        return ''
    return dt.strftime('%B %d, %Y at %I:%M %p')

def format_date(date):
    """Format date for display"""
    if not date:
        return ''
    return date.strftime('%B %d, %Y')

def format_time(time):
    """Format time for display"""
    if not time:
        return ''
    return time.strftime('%I:%M %p')

def time_ago(dt):
    """Convert datetime to 'time ago' format"""
    if not dt:
        return ''
    
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return 'just now'
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f'{minutes} minute{"s" if minutes != 1 else ""} ago'
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f'{hours} hour{"s" if hours != 1 else ""} ago'
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f'{days} day{"s" if days != 1 else ""} ago'
    else:
        return format_datetime(dt)

def send_notification(user_id, title, message, notification_type='general'):
    """Create a notification for a user"""
    from models import Notification, db
    
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type
    )
    db.session.add(notification)
    db.session.commit()
    
    return notification

def award_points(volunteer_id, points, description='Task completion'):
    """Award points to a volunteer"""
    from models import Reward, User, db
    
    reward = Reward(
        volunteer_id=volunteer_id,
        points=points,
        transaction_type='earned',
        description=description
    )
    db.session.add(reward)
    
    # Update user's total points
    volunteer = User.query.get(volunteer_id)
    if volunteer:
        volunteer.points += points
    
    db.session.commit()
    return reward

def check_and_award_badges(volunteer_id):
    """Check if volunteer qualifies for any badges"""
    from models import User, Badge, UserBadge, db
    
    volunteer = User.query.get(volunteer_id)
    if not volunteer or volunteer.role != 'volunteer':
        return []
    
    new_badges = []
    completed_tasks = volunteer.get_completed_tasks_count()
    avg_rating = volunteer.get_average_rating()
    
    # Define badge criteria
    badge_criteria = [
        ('First Task', 'Complete your first task', 'complete_1_task', completed_tasks >= 1),
        ('Helper Hero', 'Complete 10 tasks', 'complete_10_tasks', completed_tasks >= 10),
        ('Super Volunteer', 'Complete 50 tasks', 'complete_50_tasks', completed_tasks >= 50),
        ('Five Star Helper', 'Maintain 5-star average rating', '5_star_rating', avg_rating >= 4.8 and completed_tasks >= 5),
        ('Community Champion', 'Complete 100 tasks', 'complete_100_tasks', completed_tasks >= 100),
    ]
    
    for badge_name, description, criteria, condition in badge_criteria:
        if condition:
            # Check if badge exists
            badge = Badge.query.filter_by(criteria=criteria).first()
            if not badge:
                badge = Badge(name=badge_name, description=description, criteria=criteria)
                db.session.add(badge)
                db.session.commit()
            
            # Check if user already has this badge
            user_badge = UserBadge.query.filter_by(user_id=volunteer_id, badge_id=badge.badge_id).first()
            if not user_badge:
                user_badge = UserBadge(user_id=volunteer_id, badge_id=badge.badge_id)
                db.session.add(user_badge)
                new_badges.append(badge)
    
    db.session.commit()
    return new_badges

def points_to_rupees(points):
    """Convert points to rupees"""
    ratio = current_app.config.get('POINTS_TO_RUPEES_RATIO', 0.01)
    return points * ratio

def rupees_to_points(rupees):
    """Convert rupees to points"""
    ratio = current_app.config.get('POINTS_TO_RUPEES_RATIO', 0.01)
    return int(rupees / ratio)
