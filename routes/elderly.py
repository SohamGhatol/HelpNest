from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from models import db, HelpRequest, User, Review, Notification
from utils import role_required, get_coordinates_google, send_notification, calculate_distance
from datetime import datetime

elderly_bp = Blueprint('elderly', __name__)

@elderly_bp.route('/dashboard')
@login_required
@role_required('elderly')
def dashboard():
    """Elderly dashboard"""
    # Get user's help requests
    open_requests = HelpRequest.query.filter_by(
        elderly_id=current_user.user_id,
        status='open'
    ).order_by(HelpRequest.posted_on.desc()).all()
    
    assigned_requests = HelpRequest.query.filter_by(
        elderly_id=current_user.user_id,
        status='assigned'
    ).order_by(HelpRequest.posted_on.desc()).all()
    
    in_progress_requests = HelpRequest.query.filter_by(
        elderly_id=current_user.user_id,
        status='in_progress'
    ).order_by(HelpRequest.posted_on.desc()).all()
    
    completed_requests = HelpRequest.query.filter_by(
        elderly_id=current_user.user_id,
        status='completed'
    ).order_by(HelpRequest.completed_on.desc()).limit(5).all()
    
    # Get unread notifications
    unread_notifications = Notification.query.filter_by(
        user_id=current_user.user_id,
        is_read=False
    ).order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('elderly/dashboard.html',
                         open_requests=open_requests,
                         assigned_requests=assigned_requests,
                         in_progress_requests=in_progress_requests,
                         completed_requests=completed_requests,
                         notifications=unread_notifications)

@elderly_bp.route('/request/new', methods=['GET', 'POST'])
@login_required
@role_required('elderly')
def new_request():
    """Create new help request"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        location = request.form.get('location', current_user.location)
        distance_limit = request.form.get('distance_limit', 10)
        scheduled_date = request.form.get('scheduled_date')
        scheduled_time = request.form.get('scheduled_time')
        is_emergency = request.form.get('is_emergency') == 'on'
        
        # Validation
        if not all([title, description, category]):
            flash('Please fill in all required fields.', 'danger')
            return render_template('elderly/new_request.html')
        
        # Get coordinates for location
        lat, lon = get_coordinates_google(location)
        
        # Parse date and time
        scheduled_date_obj = None
        scheduled_time_obj = None
        
        if scheduled_date:
            try:
                scheduled_date_obj = datetime.strptime(scheduled_date, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'danger')
                return render_template('elderly/new_request.html')
        
        if scheduled_time:
            try:
                scheduled_time_obj = datetime.strptime(scheduled_time, '%H:%M').time()
            except ValueError:
                flash('Invalid time format.', 'danger')
                return render_template('elderly/new_request.html')
        
        # Create help request
        help_request = HelpRequest(
            elderly_id=current_user.user_id,
            title=title,
            description=description,
            category=category,
            location=location,
            latitude=lat,
            longitude=lon,
            distance_limit=float(distance_limit),
            scheduled_date=scheduled_date_obj,
            scheduled_time=scheduled_time_obj,
            is_emergency=is_emergency,
            status='open'
        )
        
        db.session.add(help_request)
        db.session.commit()
        
        # If emergency, notify nearby volunteers
        if is_emergency:
            notify_nearby_volunteers(help_request)
        
        flash('Help request created successfully!', 'success')
        return redirect(url_for('elderly.dashboard'))
    
    return render_template('elderly/new_request.html')

@elderly_bp.route('/request/<int:request_id>')
@login_required
@role_required('elderly')
def view_request(request_id):
    """View help request details"""
    help_request = HelpRequest.query.get_or_404(request_id)
    
    # Check if user owns this request
    if help_request.elderly_id != current_user.user_id:
        flash('You do not have permission to view this request.', 'danger')
        return redirect(url_for('elderly.dashboard'))
    
    # Get volunteer if assigned
    volunteer = None
    if help_request.assigned_to:
        volunteer = User.query.get(help_request.assigned_to)
    
    # Get interested volunteers (within distance limit)
    interested_volunteers = []
    if help_request.status == 'open' and help_request.latitude and help_request.longitude:
        volunteers = User.query.filter_by(role='volunteer', verified=True, is_active=True).all()
        
        for vol in volunteers:
            if vol.latitude and vol.longitude:
                distance = calculate_distance(
                    help_request.latitude, help_request.longitude,
                    vol.latitude, vol.longitude
                )
                if distance and distance <= help_request.distance_limit:
                    interested_volunteers.append({
                        'volunteer': vol,
                        'distance': round(distance, 2),
                        'rating': vol.get_average_rating(),
                        'completed_tasks': vol.get_completed_tasks_count()
                    })
        
        # Sort by rating and distance
        interested_volunteers.sort(key=lambda x: (-x['rating'], x['distance']))
    
    return render_template('elderly/view_request.html',
                         request=help_request,
                         volunteer=volunteer,
                         interested_volunteers=interested_volunteers)

@elderly_bp.route('/request/<int:request_id>/assign/<int:volunteer_id>', methods=['POST'])
@login_required
@role_required('elderly')
def assign_volunteer(request_id, volunteer_id):
    """Assign a volunteer to help request"""
    help_request = HelpRequest.query.get_or_404(request_id)
    
    # Check ownership
    if help_request.elderly_id != current_user.user_id:
        flash('You do not have permission to modify this request.', 'danger')
        return redirect(url_for('elderly.dashboard'))
    
    # Check if request is still open
    if help_request.status != 'open':
        flash('This request is no longer open.', 'warning')
        return redirect(url_for('elderly.view_request', request_id=request_id))
    
    # Verify volunteer
    volunteer = User.query.get_or_404(volunteer_id)
    if volunteer.role != 'volunteer' or not volunteer.verified:
        flash('Invalid volunteer selection.', 'danger')
        return redirect(url_for('elderly.view_request', request_id=request_id))
    
    # Assign volunteer
    help_request.assigned_to = volunteer_id
    help_request.status = 'assigned'
    
    # Send notification to volunteer
    send_notification(
        volunteer_id,
        'New Task Assigned',
        f'You have been assigned to help with: {help_request.title}',
        'task_assigned'
    )
    
    db.session.commit()
    
    flash(f'Volunteer {volunteer.name} has been assigned to your request!', 'success')
    return redirect(url_for('elderly.view_request', request_id=request_id))

@elderly_bp.route('/request/<int:request_id>/cancel', methods=['POST'])
@login_required
@role_required('elderly')
def cancel_request(request_id):
    """Cancel help request"""
    help_request = HelpRequest.query.get_or_404(request_id)
    
    # Check ownership
    if help_request.elderly_id != current_user.user_id:
        flash('You do not have permission to modify this request.', 'danger')
        return redirect(url_for('elderly.dashboard'))
    
    # Check if can be cancelled
    if help_request.status in ['completed', 'cancelled']:
        flash('This request cannot be cancelled.', 'warning')
        return redirect(url_for('elderly.view_request', request_id=request_id))
    
    # Notify volunteer if assigned
    if help_request.assigned_to:
        send_notification(
            help_request.assigned_to,
            'Task Cancelled',
            f'The task "{help_request.title}" has been cancelled by the requester.',
            'task_cancelled'
        )
    
    help_request.status = 'cancelled'
    db.session.commit()
    
    flash('Help request cancelled successfully.', 'success')
    return redirect(url_for('elderly.dashboard'))

@elderly_bp.route('/request/<int:request_id>/review', methods=['GET', 'POST'])
@login_required
@role_required('elderly')
def review_volunteer(request_id):
    """Review volunteer after task completion"""
    help_request = HelpRequest.query.get_or_404(request_id)
    
    # Check ownership
    if help_request.elderly_id != current_user.user_id:
        flash('You do not have permission to review this task.', 'danger')
        return redirect(url_for('elderly.dashboard'))
    
    # Check if task is completed
    if help_request.status != 'completed':
        flash('You can only review completed tasks.', 'warning')
        return redirect(url_for('elderly.view_request', request_id=request_id))
    
    # Check if already reviewed
    existing_review = Review.query.filter_by(
        request_id=request_id,
        reviewer_id=current_user.user_id
    ).first()
    
    if existing_review:
        flash('You have already reviewed this task.', 'info')
        return redirect(url_for('elderly.view_request', request_id=request_id))
    
    if request.method == 'POST':
        rating = request.form.get('rating')
        feedback = request.form.get('feedback', '')
        
        if not rating:
            flash('Please provide a rating.', 'danger')
            return render_template('elderly/review.html', request=help_request)
        
        # Create review
        review = Review(
            request_id=request_id,
            volunteer_id=help_request.assigned_to,
            reviewer_id=current_user.user_id,
            rating=int(rating),
            feedback=feedback
        )
        
        db.session.add(review)
        
        # Send notification to volunteer
        send_notification(
            help_request.assigned_to,
            'New Review Received',
            f'You received a {rating}-star review for: {help_request.title}',
            'review_received'
        )
        
        db.session.commit()
        
        flash('Thank you for your review!', 'success')
        return redirect(url_for('elderly.view_request', request_id=request_id))
    
    return render_template('elderly/review.html', request=help_request)

@elderly_bp.route('/requests/history')
@login_required
@role_required('elderly')
def request_history():
    """View all help requests history"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = HelpRequest.query.filter_by(elderly_id=current_user.user_id)
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    requests = query.order_by(HelpRequest.posted_on.desc()).paginate(
        page=page,
        per_page=current_app.config['TASKS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('elderly/history.html',
                         requests=requests,
                         status_filter=status_filter)

@elderly_bp.route('/emergency', methods=['POST'])
@login_required
@role_required('elderly')
def emergency():
    """Create emergency help request"""
    # Create emergency request with default values
    help_request = HelpRequest(
        elderly_id=current_user.user_id,
        title='EMERGENCY: Immediate Assistance Needed',
        description='Emergency assistance required. Please respond immediately.',
        category='emergency',
        location=current_user.location,
        latitude=current_user.latitude,
        longitude=current_user.longitude,
        distance_limit=5.0,  # Smaller radius for emergencies
        is_emergency=True,
        status='open'
    )
    
    db.session.add(help_request)
    db.session.commit()
    
    # Notify all nearby verified volunteers
    notify_nearby_volunteers(help_request)
    
    flash('Emergency alert sent to nearby volunteers!', 'warning')
    return redirect(url_for('elderly.view_request', request_id=help_request.request_id))

def notify_nearby_volunteers(help_request):
    """Send notifications to nearby volunteers for emergency requests"""
    if not help_request.latitude or not help_request.longitude:
        return
    
    volunteers = User.query.filter_by(
        role='volunteer',
        verified=True,
        is_active=True
    ).all()
    
    for volunteer in volunteers:
        if volunteer.latitude and volunteer.longitude:
            distance = calculate_distance(
                help_request.latitude, help_request.longitude,
                volunteer.latitude, volunteer.longitude
            )
            
            if distance and distance <= help_request.distance_limit:
                send_notification(
                    volunteer.user_id,
                    '🚨 EMERGENCY ALERT',
                    f'Emergency help needed nearby: {help_request.title}',
                    'emergency'
                )
