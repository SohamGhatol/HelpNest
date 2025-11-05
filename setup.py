"""
HelpNest Setup Script
This script helps initialize the HelpNest application
"""

import os
import sys
from getpass import getpass

def create_env_file():
    """Create .env file from template"""
    if os.path.exists('.env'):
        overwrite = input('.env file already exists. Overwrite? (y/n): ')
        if overwrite.lower() != 'y':
            print('Skipping .env creation')
            return
    
    print('\n=== HelpNest Configuration ===\n')
    
    # Flask configuration
    secret_key = input('Enter SECRET_KEY (press Enter for random): ').strip()
    if not secret_key:
        import secrets
        secret_key = secrets.token_hex(32)
    
    # Database configuration
    print('\nDatabase Configuration:')
    print('1. SQLite (default, recommended for development)')
    print('2. MySQL')
    db_choice = input('Choose database (1/2): ').strip() or '1'
    
    if db_choice == '2':
        db_user = input('MySQL username: ')
        db_pass = getpass('MySQL password: ')
        db_host = input('MySQL host (default: localhost): ') or 'localhost'
        db_name = input('Database name (default: helpnest): ') or 'helpnest'
        database_uri = f'mysql+pymysql://{db_user}:{db_pass}@{db_host}/{db_name}'
    else:
        database_uri = 'sqlite:///helpnest.db'
    
    # Email configuration
    print('\nEmail Configuration (optional, press Enter to skip):')
    mail_username = input('Email address: ').strip()
    mail_password = ''
    if mail_username:
        mail_password = getpass('Email password/app password: ')
    
    # Admin configuration
    print('\nAdmin Account Configuration:')
    admin_email = input('Admin email (default: admin@helpnest.com): ') or 'admin@helpnest.com'
    admin_password = getpass('Admin password (default: admin123): ') or 'admin123'
    
    # Write .env file
    env_content = f"""# Flask Configuration
SECRET_KEY={secret_key}
FLASK_ENV=development
FLASK_DEBUG=True

# Database Configuration
DATABASE_URI={database_uri}

# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME={mail_username}
MAIL_PASSWORD={mail_password}
MAIL_DEFAULT_SENDER={mail_username}

# Twilio Configuration (optional)
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=

# Google Maps API (optional)
GOOGLE_MAPS_API_KEY=

# Reward System Configuration
POINTS_PER_TASK=100
POINTS_TO_RUPEES_RATIO=0.01

# Admin Configuration
ADMIN_EMAIL={admin_email}
ADMIN_PASSWORD={admin_password}
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print('\n✅ .env file created successfully!')

def create_directories():
    """Create necessary directories"""
    directories = [
        'uploads',
        'uploads/id_documents',
        'uploads/profile_images',
        'instance'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print('✅ Directories created successfully!')

def install_dependencies():
    """Install Python dependencies"""
    print('\n=== Installing Dependencies ===\n')
    
    choice = input('Install dependencies now? (y/n): ')
    if choice.lower() == 'y':
        os.system(f'{sys.executable} -m pip install -r requirements.txt')
        print('\n✅ Dependencies installed successfully!')
    else:
        print('⚠️  Remember to run: pip install -r requirements.txt')

def initialize_database():
    """Initialize database"""
    print('\n=== Initializing Database ===\n')
    
    choice = input('Initialize database now? (y/n): ')
    if choice.lower() == 'y':
        try:
            from app import create_app, db
            
            app = create_app()
            with app.app_context():
                db.create_all()
                print('✅ Database initialized successfully!')
        except Exception as e:
            print(f'❌ Error initializing database: {e}')
            print('You can initialize it later by running:')
            print('  python')
            print('  >>> from app import create_app, db')
            print('  >>> app = create_app()')
            print('  >>> with app.app_context():')
            print('  ...     db.create_all()')
    else:
        print('⚠️  Remember to initialize the database before running the app')

def main():
    """Main setup function"""
    print("""
╔═══════════════════════════════════════╗
║                                       ║
║     🕊️  HelpNest Setup Wizard 🕊️      ║
║                                       ║
║   Connecting Generations with Care   ║
║                                       ║
╚═══════════════════════════════════════╝
    """)
    
    print('This wizard will help you set up HelpNest.\n')
    
    # Step 1: Create directories
    print('Step 1: Creating directories...')
    create_directories()
    
    # Step 2: Create .env file
    print('\nStep 2: Configuration')
    create_env_file()
    
    # Step 3: Install dependencies
    print('\nStep 3: Dependencies')
    install_dependencies()
    
    # Step 4: Initialize database
    print('\nStep 4: Database')
    initialize_database()
    
    # Final instructions
    print("""
╔═══════════════════════════════════════╗
║                                       ║
║     ✅  Setup Complete! ✅             ║
║                                       ║
╚═══════════════════════════════════════╝

To start the application:

1. Activate virtual environment (if not already):
   Windows: venv\\Scripts\\activate
   Linux/Mac: source venv/bin/activate

2. Run the application:
   python app.py

3. Open your browser:
   http://localhost:5000

4. Login with admin credentials:
   Email: {admin_email}
   Password: {admin_password}

For more information, see README.md

Happy helping! 🕊️
    """)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n\n⚠️  Setup cancelled by user')
        sys.exit(1)
    except Exception as e:
        print(f'\n\n❌ Setup failed: {e}')
        sys.exit(1)
