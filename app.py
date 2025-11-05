from flask import Flask, render_template, redirect, url_for, flash, request, send_from_directory
from flask_login import LoginManager, current_user
from flask_mail import Mail
from flask_socketio import SocketIO
from config import config
from models import db, User
import os

# Initialize extensions
login_manager = LoginManager()
mail = Mail()
socketio = SocketIO()

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create upload folders if they don't exist
    upload_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(os.path.join(upload_folder, 'id_documents'), exist_ok=True)
    os.makedirs(os.path.join(upload_folder, 'profile_images'), exist_ok=True)
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.elderly import elderly_bp
    from routes.volunteer import volunteer_bp
    from routes.admin import admin_bp
    from routes.chat import chat_bp
    from routes.main import main_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(elderly_bp, url_prefix='/elderly')
    app.register_blueprint(volunteer_bp, url_prefix='/volunteer')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(chat_bp, url_prefix='/chat')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403
    
    # Context processor for global template variables
    @app.context_processor
    def inject_user():
        return dict(current_user=current_user)
    
    # Route to serve uploaded files
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        """Serve uploaded files"""
        upload_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
        return send_from_directory(upload_folder, filename)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        # Create default admin if not exists
        create_default_admin(app)
    
    return app

def create_default_admin(app):
    """Create default admin user if not exists"""
    admin_email = app.config.get('ADMIN_EMAIL', 'admin@helpnest.com')
    admin = User.query.filter_by(email=admin_email).first()
    
    if not admin:
        admin = User(
            name='Admin',
            age=30,
            email=admin_email,
            phone='0000000000',
            role='admin',
            verified=True,
            is_active=True
        )
        admin.set_password(app.config.get('ADMIN_PASSWORD', 'admin123'))
        db.session.add(admin)
        db.session.commit()
        print(f"Default admin created: {admin_email}")

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
