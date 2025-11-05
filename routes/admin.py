from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from models import db, User, HelpRequest, Complaint, Reward, Review
from utils import role_required
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    """Admin dashboard with statistics"""
    # User statistics
    total_users = User.query.count()
    total_elderly = User.query.filter_by(role='elderly').count()
    total_volunteers = User.query.filter_by(role='volunteer').count()
    pending_verifications = User.query.filter_by(verified=False).count()
    
    # Task statistics
    total_tasks = HelpRequest.query.count()
    open_tasks = HelpRequest.query.filter_by(status='open').count()
    completed_tasks = HelpRequest.query.filter_by(status='completed').count()
    emergency_tasks = HelpRequest.query.filter_by(is_emergency=True, status='open').count()
    
    # Complaint statistics
    open_complaints = Complaint.query.filter_by(status='open').count()
    
    # Reward statistics
    pending_redemptions = Reward.query.filter_by(
        transaction_type='redeemed',
        status='pending'
    ).count()
    
    # Recent activity
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_tasks = HelpRequest.query.order_by(HelpRequest.posted_on.desc()).limit(5).all()
    recent_complaints = Complaint.query.order_by(Complaint.created_at.desc()).limit(5).all()
    
    # Weekly statistics
    week_ago = datetime.utcnow() - timedelta(days=7)
    new_users_this_week = User.query.filter(User.created_at >= week_ago).count()
    tasks_completed_this_week = HelpRequest.query.filter(
        HelpRequest.completed_on >= week_ago
    ).count()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_elderly=total_elderly,
                         total_volunteers=total_volunteers,
                         pending_verifications=pending_verifications,
                         total_tasks=total_tasks,
                         open_tasks=open_tasks,
                         completed_tasks=completed_tasks,
                         emergency_tasks=emergency_tasks,
                         open_complaints=open_complaints,
                         pending_redemptions=pending_redemptions,
                         recent_users=recent_users,
                         recent_tasks=recent_tasks,
                         recent_complaints=recent_complaints,
                         new_users_this_week=new_users_this_week,
                         tasks_completed_this_week=tasks_completed_this_week)

@admin_bp.route('/users')
@login_required
@role_required('admin')
def users():
    """Manage users"""
    page = request.args.get('page', 1, type=int)
    role_filter = request.args.get('role', 'all')
    status_filter = request.args.get('status', 'all')
    search = request.args.get('search', '')
    
    query = User.query
    
    if role_filter != 'all':
        query = query.filter_by(role=role_filter)
    
    if status_filter == 'verified':
        query = query.filter_by(verified=True)
    elif status_filter == 'unverified':
        query = query.filter_by(verified=False)
    elif status_filter == 'active':
        query = query.filter_by(is_active=True)
    elif status_filter == 'inactive':
        query = query.filter_by(is_active=False)
    
    if search:
        query = query.filter(
            db.or_(
                User.name.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                User.phone.ilike(f'%{search}%')
            )
        )
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page,
        per_page=current_app.config['USERS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('admin/users.html',
                         users=users,
                         role_filter=role_filter,
                         status_filter=status_filter,
                         search=search)

@admin_bp.route('/user/<int:user_id>')
@login_required
@role_required('admin')
def view_user(user_id):
    """View user details"""
    user = User.query.get_or_404(user_id)
    
    # Get user statistics
    if user.role == 'elderly':
        total_requests = user.help_requests.count()
        completed_requests = user.help_requests.filter_by(status='completed').count()
        stats = {
            'total_requests': total_requests,
            'completed_requests': completed_requests
        }
    elif user.role == 'volunteer':
        total_tasks = user.assigned_tasks.count()
        completed_tasks = user.assigned_tasks.filter_by(status='completed').count()
        avg_rating = user.get_average_rating()
        stats = {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'average_rating': avg_rating,
            'total_points': user.points
        }
    else:
        stats = {}
    
    # Get recent activity
    if user.role == 'elderly':
        recent_activity = user.help_requests.order_by(
            HelpRequest.posted_on.desc()
        ).limit(10).all()
    else:
        recent_activity = user.assigned_tasks.order_by(
            HelpRequest.posted_on.desc()
        ).limit(10).all()
    
    return render_template('admin/view_user.html',
                         user=user,
                         stats=stats,
                         recent_activity=recent_activity)

@admin_bp.route('/user/<int:user_id>/verify', methods=['POST'])
@login_required
@role_required('admin')
def verify_user(user_id):
    """Verify user account"""
    user = User.query.get_or_404(user_id)
    
    if user.verified:
        flash('User is already verified.', 'info')
    else:
        user.verified = True
        db.session.commit()
        
        from utils import send_notification
        send_notification(
            user_id,
            'Account Verified',
            'Your account has been verified by admin. You can now use all features!',
            'account_verified'
        )
        
        flash(f'User {user.name} has been verified successfully.', 'success')
    
    return redirect(url_for('admin.view_user', user_id=user_id))

@admin_bp.route('/user/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@role_required('admin')
def toggle_user_status(user_id):
    """Activate or deactivate user account"""
    user = User.query.get_or_404(user_id)
    
    if user.role == 'admin':
        flash('Cannot modify admin accounts.', 'danger')
        return redirect(url_for('admin.view_user', user_id=user_id))
    
    user.is_active = not user.is_active
    status = 'activated' if user.is_active else 'deactivated'
    
    db.session.commit()
    
    flash(f'User {user.name} has been {status}.', 'success')
    return redirect(url_for('admin.view_user', user_id=user_id))

@admin_bp.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_user(user_id):
    """Delete user account"""
    user = User.query.get_or_404(user_id)
    
    if user.role == 'admin':
        flash('Cannot delete admin accounts.', 'danger')
        return redirect(url_for('admin.users'))
    
    # Check if user has active tasks
    if user.role == 'volunteer':
        active_tasks = user.assigned_tasks.filter(
            HelpRequest.status.in_(['assigned', 'in_progress'])
        ).count()
        if active_tasks > 0:
            flash('Cannot delete user with active tasks.', 'danger')
            return redirect(url_for('admin.view_user', user_id=user_id))
    
    name = user.name
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User {name} has been deleted.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/tasks')
@login_required
@role_required('admin')
def tasks():
    """Manage help requests"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    category_filter = request.args.get('category', 'all')
    
    query = HelpRequest.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    if category_filter != 'all':
        query = query.filter_by(category=category_filter)
    
    tasks = query.order_by(HelpRequest.posted_on.desc()).paginate(
        page=page,
        per_page=current_app.config['TASKS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('admin/tasks.html',
                         tasks=tasks,
                         status_filter=status_filter,
                         category_filter=category_filter)

@admin_bp.route('/task/<int:request_id>')
@login_required
@role_required('admin')
def view_task(request_id):
    """View task details"""
    task = HelpRequest.query.get_or_404(request_id)
    
    # Get reviews for this task
    reviews = Review.query.filter_by(request_id=request_id).all()
    
    return render_template('admin/view_task.html', task=task, reviews=reviews)

@admin_bp.route('/task/<int:request_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_task(request_id):
    """Delete help request"""
    task = HelpRequest.query.get_or_404(request_id)
    
    if task.status in ['assigned', 'in_progress']:
        flash('Cannot delete active tasks.', 'danger')
        return redirect(url_for('admin.view_task', request_id=request_id))
    
    db.session.delete(task)
    db.session.commit()
    
    flash('Task has been deleted.', 'success')
    return redirect(url_for('admin.tasks'))

@admin_bp.route('/complaints')
@login_required
@role_required('admin')
def complaints():
    """Manage complaints"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = Complaint.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    complaints = query.order_by(Complaint.created_at.desc()).paginate(
        page=page,
        per_page=current_app.config['TASKS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('admin/complaints.html',
                         complaints=complaints,
                         status_filter=status_filter)

@admin_bp.route('/complaint/<int:complaint_id>')
@login_required
@role_required('admin')
def view_complaint(complaint_id):
    """View complaint details"""
    complaint = Complaint.query.get_or_404(complaint_id)
    return render_template('admin/view_complaint.html', complaint=complaint)

@admin_bp.route('/complaint/<int:complaint_id>/update', methods=['POST'])
@login_required
@role_required('admin')
def update_complaint(complaint_id):
    """Update complaint status"""
    complaint = Complaint.query.get_or_404(complaint_id)
    
    status = request.form.get('status')
    admin_notes = request.form.get('admin_notes')
    
    if status:
        complaint.status = status
        if status in ['resolved', 'closed']:
            complaint.resolved_at = datetime.utcnow()
    
    if admin_notes:
        complaint.admin_notes = admin_notes
    
    db.session.commit()
    
    # Notify complainant
    from utils import send_notification
    send_notification(
        complaint.raised_by,
        'Complaint Updated',
        f'Your complaint has been updated. Status: {status}',
        'complaint_updated'
    )
    
    flash('Complaint updated successfully.', 'success')
    return redirect(url_for('admin.view_complaint', complaint_id=complaint_id))

@admin_bp.route('/rewards')
@login_required
@role_required('admin')
def rewards():
    """Manage reward redemptions"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = Reward.query.filter_by(transaction_type='redeemed')
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    rewards = query.order_by(Reward.created_at.desc()).paginate(
        page=page,
        per_page=current_app.config['TASKS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('admin/rewards.html',
                         rewards=rewards,
                         status_filter=status_filter)

@admin_bp.route('/reward/<int:reward_id>/approve', methods=['POST'])
@login_required
@role_required('admin')
def approve_reward(reward_id):
    """Approve reward redemption"""
    reward = Reward.query.get_or_404(reward_id)
    
    if reward.status != 'pending':
        flash('Reward has already been processed.', 'info')
        return redirect(url_for('admin.rewards'))
    
    reward.status = 'approved'
    reward.redeemed = True
    reward.redeemed_on = datetime.utcnow()
    
    db.session.commit()
    
    # Notify volunteer
    from utils import send_notification
    send_notification(
        reward.volunteer_id,
        'Reward Approved',
        f'Your redemption request for ₹{reward.redemption_amount:.2f} has been approved!',
        'reward_approved'
    )
    
    flash('Reward redemption approved.', 'success')
    return redirect(url_for('admin.rewards'))

@admin_bp.route('/reward/<int:reward_id>/reject', methods=['POST'])
@login_required
@role_required('admin')
def reject_reward(reward_id):
    """Reject reward redemption"""
    reward = Reward.query.get_or_404(reward_id)
    
    if reward.status != 'pending':
        flash('Reward has already been processed.', 'info')
        return redirect(url_for('admin.rewards'))
    
    reward.status = 'rejected'
    
    # Refund points to volunteer
    volunteer = User.query.get(reward.volunteer_id)
    if volunteer:
        volunteer.points += reward.points
    
    db.session.commit()
    
    # Notify volunteer
    from utils import send_notification
    send_notification(
        reward.volunteer_id,
        'Reward Rejected',
        f'Your redemption request has been rejected. Points have been refunded.',
        'reward_rejected'
    )
    
    flash('Reward redemption rejected and points refunded.', 'success')
    return redirect(url_for('admin.rewards'))

@admin_bp.route('/statistics')
@login_required
@role_required('admin')
def statistics():
    """View detailed statistics"""
    # User statistics by month
    users_by_month = db.session.query(
        func.strftime('%Y-%m', User.created_at).label('month'),
        func.count(User.user_id).label('count')
    ).group_by('month').order_by('month').all()
    
    # Tasks by category
    tasks_by_category = db.session.query(
        HelpRequest.category,
        func.count(HelpRequest.request_id).label('count')
    ).group_by(HelpRequest.category).all()
    
    # Tasks by status
    tasks_by_status = db.session.query(
        HelpRequest.status,
        func.count(HelpRequest.request_id).label('count')
    ).group_by(HelpRequest.status).all()
    
    # Top volunteers
    top_volunteers = User.query.filter_by(role='volunteer', verified=True)\
        .order_by(User.points.desc()).limit(10).all()
    
    # Average ratings
    avg_ratings = db.session.query(
        func.avg(Review.rating).label('avg_rating')
    ).scalar()
    
    return render_template('admin/statistics.html',
                         users_by_month=users_by_month,
                         tasks_by_category=tasks_by_category,
                         tasks_by_status=tasks_by_status,
                         top_volunteers=top_volunteers,
                         avg_ratings=avg_ratings)
