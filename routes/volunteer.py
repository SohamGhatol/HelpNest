from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from models import db, HelpRequest, User, Review, Reward
from utils import (role_required, calculate_distance, send_notification, 
                   award_points, check_and_award_badges, points_to_rupees)
from datetime import datetime

volunteer_bp = Blueprint('volunteer', __name__)

@volunteer_bp.route('/dashboard')
@login_required
@role_required('volunteer')
def dashboard():
    """Volunteer dashboard"""
    # Get assigned tasks
    assigned_tasks = HelpRequest.query.filter_by(
        assigned_to=current_user.user_id,
        status='assigned'
    ).order_by(HelpRequest.posted_on.desc()).all()
    
    in_progress_tasks = HelpRequest.query.filter_by(
        assigned_to=current_user.user_id,
        status='in_progress'
    ).order_by(HelpRequest.posted_on.desc()).all()
    
    completed_tasks = HelpRequest.query.filter_by(
        assigned_to=current_user.user_id,
        status='completed'
    ).order_by(HelpRequest.completed_on.desc()).limit(5).all()
    
    # Get statistics
    total_completed = current_user.get_completed_tasks_count()
    average_rating = current_user.get_average_rating()
    total_points = current_user.points
    
    # Get nearby open tasks
    nearby_tasks = get_nearby_tasks(limit=5)
    
    return render_template('volunteer/dashboard.html',
                         assigned_tasks=assigned_tasks,
                         in_progress_tasks=in_progress_tasks,
                         completed_tasks=completed_tasks,
                         nearby_tasks=nearby_tasks,
                         total_completed=total_completed,
                         average_rating=average_rating,
                         total_points=total_points)

@volunteer_bp.route('/tasks/browse')
@login_required
@role_required('volunteer')
def browse_tasks():
    """Browse available help requests"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', 'all')
    distance = request.args.get('distance', 10, type=float)
    
    # Get all open requests
    query = HelpRequest.query.filter_by(status='open')
    
    if category != 'all':
        query = query.filter_by(category=category)
    
    all_requests = query.order_by(HelpRequest.posted_on.desc()).all()
    
    # Filter by distance if user has location
    filtered_tasks = []
    if current_user.latitude and current_user.longitude:
        for task in all_requests:
            if task.latitude and task.longitude:
                dist = calculate_distance(
                    current_user.latitude, current_user.longitude,
                    task.latitude, task.longitude
                )
                if dist and dist <= distance:
                    filtered_tasks.append({
                        'task': task,
                        'distance': round(dist, 2),
                        'requester': task.requester
                    })
        
        # Sort by distance
        filtered_tasks.sort(key=lambda x: x['distance'])
    else:
        # If no location, show all tasks
        filtered_tasks = [{'task': task, 'distance': None, 'requester': task.requester} 
                         for task in all_requests]
    
    # Paginate
    per_page = current_app.config['TASKS_PER_PAGE']
    start = (page - 1) * per_page
    end = start + per_page
    paginated_tasks = filtered_tasks[start:end]
    total_pages = (len(filtered_tasks) + per_page - 1) // per_page
    
    return render_template('volunteer/browse_tasks.html',
                         tasks=paginated_tasks,
                         page=page,
                         total_pages=total_pages,
                         category=category,
                         distance=distance)

@volunteer_bp.route('/task/<int:request_id>')
@login_required
@role_required('volunteer')
def view_task(request_id):
    """View task details"""
    task = HelpRequest.query.get_or_404(request_id)
    
    # Calculate distance if both have coordinates
    distance = None
    if (current_user.latitude and current_user.longitude and 
        task.latitude and task.longitude):
        distance = calculate_distance(
            current_user.latitude, current_user.longitude,
            task.latitude, task.longitude
        )
        distance = round(distance, 2) if distance else None
    
    # Check if volunteer can accept this task
    can_accept = (task.status == 'open' and 
                 (distance is None or distance <= task.distance_limit))
    
    return render_template('volunteer/view_task.html',
                         task=task,
                         distance=distance,
                         can_accept=can_accept)

@volunteer_bp.route('/task/<int:request_id>/accept', methods=['POST'])
@login_required
@role_required('volunteer')
def accept_task(request_id):
    """Accept a help request"""
    task = HelpRequest.query.get_or_404(request_id)
    
    # Check if task is still open
    if task.status != 'open':
        flash('This task is no longer available.', 'warning')
        return redirect(url_for('volunteer.browse_tasks'))
    
    # Check distance limit
    if current_user.latitude and current_user.longitude and task.latitude and task.longitude:
        distance = calculate_distance(
            current_user.latitude, current_user.longitude,
            task.latitude, task.longitude
        )
        if distance and distance > task.distance_limit:
            flash('You are too far from this task location.', 'danger')
            return redirect(url_for('volunteer.view_task', request_id=request_id))
    
    # Assign task to volunteer
    task.assigned_to = current_user.user_id
    task.status = 'assigned'
    
    # Send notification to elderly
    send_notification(
        task.elderly_id,
        'Volunteer Accepted Your Request',
        f'{current_user.name} has accepted your help request: {task.title}',
        'task_accepted'
    )
    
    db.session.commit()
    
    flash('Task accepted successfully! Please contact the requester.', 'success')
    return redirect(url_for('volunteer.view_task', request_id=request_id))

@volunteer_bp.route('/task/<int:request_id>/start', methods=['POST'])
@login_required
@role_required('volunteer')
def start_task(request_id):
    """Mark task as in progress"""
    task = HelpRequest.query.get_or_404(request_id)
    
    # Check if volunteer is assigned to this task
    if task.assigned_to != current_user.user_id:
        flash('You are not assigned to this task.', 'danger')
        return redirect(url_for('volunteer.dashboard'))
    
    # Check if task is in assigned status
    if task.status != 'assigned':
        flash('Task cannot be started.', 'warning')
        return redirect(url_for('volunteer.view_task', request_id=request_id))
    
    task.status = 'in_progress'
    
    # Send notification to elderly
    send_notification(
        task.elderly_id,
        'Task Started',
        f'{current_user.name} has started working on: {task.title}',
        'task_started'
    )
    
    db.session.commit()
    
    flash('Task marked as in progress!', 'success')
    return redirect(url_for('volunteer.view_task', request_id=request_id))

@volunteer_bp.route('/task/<int:request_id>/complete', methods=['POST'])
@login_required
@role_required('volunteer')
def complete_task(request_id):
    """Mark task as completed"""
    task = HelpRequest.query.get_or_404(request_id)
    
    # Check if volunteer is assigned to this task
    if task.assigned_to != current_user.user_id:
        flash('You are not assigned to this task.', 'danger')
        return redirect(url_for('volunteer.dashboard'))
    
    # Check if task is in progress
    if task.status != 'in_progress':
        flash('Task must be in progress to complete.', 'warning')
        return redirect(url_for('volunteer.view_task', request_id=request_id))
    
    task.status = 'completed'
    task.completed_on = datetime.utcnow()
    
    # Award points to volunteer
    points = task.points_awarded or current_app.config['POINTS_PER_TASK']
    award_points(current_user.user_id, points, f'Completed task: {task.title}')
    
    # Check and award badges
    new_badges = check_and_award_badges(current_user.user_id)
    
    # Send notification to elderly
    send_notification(
        task.elderly_id,
        'Task Completed',
        f'{current_user.name} has completed: {task.title}. Please review their work!',
        'task_completed'
    )
    
    db.session.commit()
    
    flash(f'Task completed! You earned {points} points!', 'success')
    
    if new_badges:
        badge_names = ', '.join([b.name for b in new_badges])
        flash(f'🎉 Congratulations! You earned new badge(s): {badge_names}', 'success')
    
    return redirect(url_for('volunteer.view_task', request_id=request_id))

@volunteer_bp.route('/task/<int:request_id>/cancel', methods=['POST'])
@login_required
@role_required('volunteer')
def cancel_task(request_id):
    """Cancel accepted task"""
    task = HelpRequest.query.get_or_404(request_id)
    
    # Check if volunteer is assigned to this task
    if task.assigned_to != current_user.user_id:
        flash('You are not assigned to this task.', 'danger')
        return redirect(url_for('volunteer.dashboard'))
    
    # Check if task can be cancelled
    if task.status not in ['assigned', 'in_progress']:
        flash('Task cannot be cancelled.', 'warning')
        return redirect(url_for('volunteer.view_task', request_id=request_id))
    
    # Unassign volunteer
    task.assigned_to = None
    task.status = 'open'
    
    # Send notification to elderly
    send_notification(
        task.elderly_id,
        'Volunteer Cancelled Task',
        f'{current_user.name} has cancelled the task: {task.title}',
        'task_cancelled'
    )
    
    db.session.commit()
    
    flash('Task cancelled. It is now available for other volunteers.', 'info')
    return redirect(url_for('volunteer.dashboard'))

@volunteer_bp.route('/rewards')
@login_required
@role_required('volunteer')
def rewards():
    """View rewards and points"""
    # Get reward history
    reward_history = Reward.query.filter_by(
        volunteer_id=current_user.user_id
    ).order_by(Reward.created_at.desc()).all()
    
    # Calculate statistics
    total_earned = sum(r.points for r in reward_history if r.transaction_type == 'earned')
    total_redeemed = sum(r.points for r in reward_history if r.transaction_type == 'redeemed')
    available_points = current_user.points
    
    # Calculate rupee value
    rupee_value = points_to_rupees(available_points)
    
    return render_template('volunteer/rewards.html',
                         reward_history=reward_history,
                         total_earned=total_earned,
                         total_redeemed=total_redeemed,
                         available_points=available_points,
                         rupee_value=rupee_value)

@volunteer_bp.route('/rewards/redeem', methods=['GET', 'POST'])
@login_required
@role_required('volunteer')
def redeem_rewards():
    """Redeem reward points"""
    if request.method == 'POST':
        points_to_redeem = request.form.get('points', type=int)
        redemption_method = request.form.get('method')
        
        if not points_to_redeem or not redemption_method:
            flash('Please provide all required information.', 'danger')
            return render_template('volunteer/redeem.html')
        
        # Check if user has enough points
        if points_to_redeem > current_user.points:
            flash('Insufficient points.', 'danger')
            return render_template('volunteer/redeem.html')
        
        # Minimum redemption check
        if points_to_redeem < 1000:
            flash('Minimum redemption is 1000 points.', 'warning')
            return render_template('volunteer/redeem.html')
        
        # Calculate rupee amount
        rupee_amount = points_to_rupees(points_to_redeem)
        
        # Create redemption request
        reward = Reward(
            volunteer_id=current_user.user_id,
            points=points_to_redeem,
            transaction_type='redeemed',
            description=f'Redemption request via {redemption_method}',
            redemption_amount=rupee_amount,
            redemption_method=redemption_method,
            status='pending'
        )
        
        db.session.add(reward)
        
        # Deduct points from user
        current_user.points -= points_to_redeem
        
        db.session.commit()
        
        flash(f'Redemption request submitted! ₹{rupee_amount:.2f} will be processed by admin.', 'success')
        return redirect(url_for('volunteer.rewards'))
    
    return render_template('volunteer/redeem.html',
                         available_points=current_user.points,
                         rupee_value=points_to_rupees(current_user.points))

@volunteer_bp.route('/leaderboard')
@login_required
@role_required('volunteer')
def leaderboard():
    """View volunteer leaderboard"""
    # Get top volunteers by points
    top_by_points = User.query.filter_by(
        role='volunteer',
        verified=True
    ).order_by(User.points.desc()).limit(20).all()
    
    # Get top volunteers by rating
    volunteers = User.query.filter_by(role='volunteer', verified=True).all()
    volunteers_with_ratings = []
    
    for vol in volunteers:
        rating = vol.get_average_rating()
        completed = vol.get_completed_tasks_count()
        if completed >= 5:  # Only include volunteers with at least 5 completed tasks
            volunteers_with_ratings.append({
                'volunteer': vol,
                'rating': rating,
                'completed': completed
            })
    
    top_by_rating = sorted(volunteers_with_ratings, 
                          key=lambda x: (-x['rating'], -x['completed']))[:20]
    
    # Get current user's rank
    all_volunteers = User.query.filter_by(role='volunteer', verified=True)\
        .order_by(User.points.desc()).all()
    user_rank = next((i+1 for i, v in enumerate(all_volunteers) 
                     if v.user_id == current_user.user_id), None)
    
    return render_template('volunteer/leaderboard.html',
                         top_by_points=top_by_points,
                         top_by_rating=top_by_rating,
                         user_rank=user_rank)

@volunteer_bp.route('/badges')
@login_required
@role_required('volunteer')
def badges():
    """View earned badges"""
    from models import UserBadge
    
    user_badges = UserBadge.query.filter_by(user_id=current_user.user_id)\
        .order_by(UserBadge.earned_at.desc()).all()
    
    return render_template('volunteer/badges.html', user_badges=user_badges)

@volunteer_bp.route('/history')
@login_required
@role_required('volunteer')
def history():
    """View task history"""
    page = request.args.get('page', 1, type=int)
    
    tasks = HelpRequest.query.filter_by(assigned_to=current_user.user_id)\
        .order_by(HelpRequest.posted_on.desc())\
        .paginate(page=page, per_page=current_app.config['TASKS_PER_PAGE'], error_out=False)
    
    return render_template('volunteer/history.html', tasks=tasks)

def get_nearby_tasks(limit=10):
    """Get nearby open tasks for volunteer"""
    if not current_user.latitude or not current_user.longitude:
        return []
    
    open_tasks = HelpRequest.query.filter_by(status='open').all()
    nearby = []
    
    for task in open_tasks:
        if task.latitude and task.longitude:
            distance = calculate_distance(
                current_user.latitude, current_user.longitude,
                task.latitude, task.longitude
            )
            if distance and distance <= task.distance_limit:
                nearby.append({
                    'task': task,
                    'distance': round(distance, 2)
                })
    
    # Sort by distance and limit
    nearby.sort(key=lambda x: x['distance'])
    return nearby[:limit]
