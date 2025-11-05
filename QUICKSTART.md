# 🚀 HelpNest Quick Start Guide

Get HelpNest up and running in 5 minutes!

## Prerequisites

- Python 3.8 or higher installed
- pip package manager
- Command line/terminal access

## Installation Steps

### 1. Navigate to Project Directory
```bash
cd HelpNest_ver2
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy the example environment file
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac

# Edit .env file with your settings (optional for quick start)
```

### 5. Initialize Database
```bash
python
```
```python
>>> from app import create_app, db
>>> app = create_app()
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

### 6. Run the Application
```bash
python app.py
```

### 7. Access the Application
Open your browser and go to: **http://localhost:5000**

## Default Admin Credentials

- **Email:** admin@helpnest.com
- **Password:** admin123

⚠️ **Important:** Change the admin password after first login!

## Quick Test

### Test as Elderly User
1. Click "Register"
2. Fill form with role "Elderly"
3. Wait for admin verification (login as admin to verify)
4. Create a help request
5. View nearby volunteers

### Test as Volunteer
1. Click "Register"
2. Fill form with role "Volunteer" (age 17+)
3. Wait for admin verification
4. Browse available tasks
5. Accept and complete tasks

### Test as Admin
1. Login with admin credentials
2. Verify new users
3. Monitor platform activity
4. Approve reward redemptions

## Common Issues

### Issue: Port 5000 already in use
**Solution:** Change port in app.py:
```python
socketio.run(app, debug=True, host='0.0.0.0', port=5001)
```

### Issue: Database not found
**Solution:** Run database initialization again (Step 5)

### Issue: Import errors
**Solution:** Ensure virtual environment is activated and dependencies installed

### Issue: Location features not working
**Solution:** Add Google Maps API key in .env file:
```
GOOGLE_MAPS_API_KEY=your-api-key-here
```

## Next Steps

1. **Read Documentation:** Check README.md for detailed information
2. **Configure Email:** Set up email notifications in .env
3. **Customize Settings:** Modify config.py for your needs
4. **Add Users:** Create test accounts for different roles
5. **Explore Features:** Test all modules and features

## Project Structure Overview

```
HelpNest_ver2/
├── app.py              # Main application
├── config.py           # Configuration
├── models.py           # Database models
├── utils.py            # Utility functions
├── routes/             # Application routes
├── templates/          # HTML templates
└── uploads/            # User uploads
```

## Key Features to Test

- ✅ User registration and login
- ✅ Help request creation (elderly)
- ✅ Task browsing and acceptance (volunteer)
- ✅ Location-based matching
- ✅ Real-time chat
- ✅ Reward system
- ✅ Emergency SOS button
- ✅ Admin dashboard
- ✅ Review and rating system
- ✅ Leaderboard and badges

## Support

- **Documentation:** See README.md and PROJECT_REPORT.md
- **Issues:** Check common issues above
- **Email:** support@helpnest.com

## Development Tips

### Run in Debug Mode
```bash
# Already enabled by default
python app.py
```

### View Database
```bash
# Using Python
python
>>> from app import create_app, db
>>> from models import User, HelpRequest
>>> app = create_app()
>>> with app.app_context():
...     users = User.query.all()
...     print(users)
```

### Clear Database
```bash
# Delete helpnest.db file and reinitialize
rm helpnest.db  # Linux/Mac
del helpnest.db # Windows
# Then run Step 5 again
```

## Production Deployment

For production deployment, see README.md section on deployment.

Key changes needed:
1. Set `FLASK_ENV=production` in .env
2. Use strong SECRET_KEY
3. Use MySQL/PostgreSQL instead of SQLite
4. Set up Gunicorn and Nginx
5. Enable HTTPS with SSL certificate

---

**Happy Coding! 🕊️**

For detailed information, see:
- README.md - Complete documentation
- PROJECT_REPORT.md - Detailed project report
- DATABASE_SCHEMA.sql - Database structure
