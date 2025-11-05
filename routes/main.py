from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page"""
    if current_user.is_authenticated:
        # Redirect to appropriate dashboard based on role
        if current_user.role == 'elderly':
            return redirect(url_for('elderly.dashboard'))
        elif current_user.role == 'volunteer':
            return redirect(url_for('volunteer.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
    
    return render_template('index.html')

@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@main_bp.route('/how-it-works')
def how_it_works():
    """How it works page"""
    return render_template('how_it_works.html')

@main_bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')
