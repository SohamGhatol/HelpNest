# 📦 HelpNest Installation Guide

Complete step-by-step installation guide for HelpNest platform.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation Methods](#installation-methods)
3. [Configuration](#configuration)
4. [Database Setup](#database-setup)
5. [Running the Application](#running-the-application)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Requirements
- **Operating System:** Windows 10/11, Linux, macOS
- **Python:** 3.8 or higher
- **RAM:** 2GB minimum, 4GB recommended
- **Storage:** 500MB free space
- **Browser:** Chrome, Firefox, Safari, or Edge (latest versions)

### Optional Requirements
- **MySQL/PostgreSQL:** For production database
- **Google Maps API Key:** For enhanced location features
- **Twilio Account:** For SMS notifications
- **Email Account:** For email notifications

---

## Installation Methods

### Method 1: Automated Setup (Recommended)

1. **Download/Clone Project**
   ```bash
   cd HelpNest_ver2
   ```

2. **Run Setup Script**
   ```bash
   python setup.py
   ```
   
   The setup script will:
   - Create necessary directories
   - Generate .env configuration file
   - Install dependencies
   - Initialize database
   - Create default admin account

3. **Follow Prompts**
   - Enter configuration details when prompted
   - Press Enter to use default values

### Method 2: Manual Setup

#### Step 1: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 3: Create Directories
```bash
# Windows
mkdir uploads uploads\id_documents uploads\profile_images instance

# Linux/Mac
mkdir -p uploads/id_documents uploads/profile_images instance
```

#### Step 4: Configure Environment
```bash
# Copy template
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac
```

Edit `.env` file with your settings:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URI=sqlite:///helpnest.db
ADMIN_EMAIL=admin@helpnest.com
ADMIN_PASSWORD=admin123
```

#### Step 5: Initialize Database
```bash
python
```
```python
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
exit()
```

---

## Configuration

### Basic Configuration (.env)

```env
# Flask Settings
SECRET_KEY=your-random-secret-key
FLASK_ENV=development
FLASK_DEBUG=True

# Database
DATABASE_URI=sqlite:///helpnest.db

# Admin Account
ADMIN_EMAIL=admin@helpnest.com
ADMIN_PASSWORD=admin123
```

### Advanced Configuration

#### Email Setup (Gmail Example)
```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-specific-password
```

**Note:** For Gmail, use App Password, not regular password.
1. Enable 2-Factor Authentication
2. Generate App Password: https://myaccount.google.com/apppasswords

#### Google Maps API
```env
GOOGLE_MAPS_API_KEY=your-google-maps-api-key
```

Get API key: https://developers.google.com/maps/documentation/javascript/get-api-key

#### Twilio SMS (Optional)
```env
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=your-twilio-number
```

Sign up: https://www.twilio.com/

#### Reward System
```env
POINTS_PER_TASK=100
POINTS_TO_RUPEES_RATIO=0.01
# 1000 points = ₹10
```

---

## Database Setup

### SQLite (Development)
Default configuration - no additional setup needed.

```env
DATABASE_URI=sqlite:///helpnest.db
```

### MySQL (Production)

1. **Install MySQL**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install mysql-server
   
   # Windows: Download from mysql.com
   ```

2. **Create Database**
   ```sql
   CREATE DATABASE helpnest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'helpnest_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON helpnest.* TO 'helpnest_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. **Update Configuration**
   ```env
   DATABASE_URI=mysql+pymysql://helpnest_user:your_password@localhost/helpnest
   ```

4. **Install MySQL Driver**
   ```bash
   pip install PyMySQL
   ```

### PostgreSQL (Production)

1. **Install PostgreSQL**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib
   ```

2. **Create Database**
   ```bash
   sudo -u postgres psql
   ```
   ```sql
   CREATE DATABASE helpnest;
   CREATE USER helpnest_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE helpnest TO helpnest_user;
   ```

3. **Update Configuration**
   ```env
   DATABASE_URI=postgresql://helpnest_user:your_password@localhost/helpnest
   ```

4. **Install PostgreSQL Driver**
   ```bash
   pip install psycopg2-binary
   ```

---

## Running the Application

### Development Mode

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run application
python app.py
```

Access at: http://localhost:5000

### Production Mode

1. **Update Configuration**
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=False
   SECRET_KEY=strong-random-secret-key
   ```

2. **Use Production Server**
   ```bash
   # Install Gunicorn
   pip install gunicorn
   
   # Run with Gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Set Up Nginx (Optional)**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

---

## Troubleshooting

### Common Issues

#### 1. ModuleNotFoundError
**Problem:** Python can't find required modules

**Solution:**
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

#### 2. Database Connection Error
**Problem:** Can't connect to database

**Solution:**
- Check DATABASE_URI in .env
- Ensure database exists
- Verify credentials
- For MySQL/PostgreSQL, ensure service is running

#### 3. Port Already in Use
**Problem:** Port 5000 is occupied

**Solution:**
```python
# In app.py, change port
socketio.run(app, debug=True, host='0.0.0.0', port=5001)
```

Or kill existing process:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

#### 4. Permission Denied (uploads folder)
**Problem:** Can't write to uploads directory

**Solution:**
```bash
# Windows
icacls uploads /grant Users:F /T

# Linux/Mac
chmod -R 755 uploads
```

#### 5. Email Not Sending
**Problem:** Email notifications not working

**Solution:**
- Verify MAIL_* settings in .env
- For Gmail, use App Password
- Check firewall/antivirus settings
- Test with simple script first

#### 6. Location Features Not Working
**Problem:** Geocoding fails

**Solution:**
- Add GOOGLE_MAPS_API_KEY to .env
- Enable required APIs in Google Cloud Console
- Check API quota limits
- Fallback to GeoPy (no API key needed)

### Debug Mode

Enable detailed error messages:
```env
FLASK_DEBUG=True
```

View logs:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Getting Help

1. Check error messages carefully
2. Review configuration files
3. Consult documentation
4. Search for similar issues
5. Contact support: support@helpnest.com

---

## Verification Steps

After installation, verify everything works:

### 1. Access Application
- Open http://localhost:5000
- Homepage should load

### 2. Admin Login
- Login with admin credentials
- Dashboard should display

### 3. Create Test Users
- Register as elderly user
- Register as volunteer
- Admin verifies both

### 4. Test Core Features
- Elderly creates help request
- Volunteer browses and accepts
- Test chat functionality
- Complete task and review

### 5. Check Database
```python
python
from app import create_app, db
from models import User, HelpRequest
app = create_app()
with app.app_context():
    print(f"Users: {User.query.count()}")
    print(f"Requests: {HelpRequest.query.count()}")
```

---

## Performance Optimization

### For Production

1. **Use Production Database**
   - MySQL or PostgreSQL instead of SQLite

2. **Enable Caching**
   - Install Flask-Caching
   - Cache frequently accessed data

3. **Optimize Database**
   - Add indexes on frequently queried columns
   - Use connection pooling

4. **Use CDN**
   - Serve static files from CDN
   - Reduce server load

5. **Enable Compression**
   - Gzip compression for responses
   - Minify CSS/JS files

---

## Security Checklist

Before going to production:

- [ ] Change default admin password
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Set FLASK_DEBUG=False
- [ ] Use environment variables for secrets
- [ ] Enable CSRF protection
- [ ] Implement rate limiting
- [ ] Regular security updates
- [ ] Backup database regularly
- [ ] Monitor logs for suspicious activity

---

## Backup and Restore

### Backup Database

**SQLite:**
```bash
cp helpnest.db helpnest_backup_$(date +%Y%m%d).db
```

**MySQL:**
```bash
mysqldump -u helpnest_user -p helpnest > backup.sql
```

### Restore Database

**SQLite:**
```bash
cp helpnest_backup.db helpnest.db
```

**MySQL:**
```bash
mysql -u helpnest_user -p helpnest < backup.sql
```

---

## Updating HelpNest

1. **Backup Current Installation**
2. **Pull Latest Changes**
3. **Update Dependencies**
   ```bash
   pip install -r requirements.txt --upgrade
   ```
4. **Run Database Migrations** (if any)
5. **Test in Development**
6. **Deploy to Production**

---

## Additional Resources

- **README.md** - Project overview
- **PROJECT_REPORT.md** - Detailed documentation
- **QUICKSTART.md** - Quick setup guide
- **DATABASE_SCHEMA.sql** - Database structure
- **Flask Documentation** - https://flask.palletsprojects.com/

---

**Installation Complete! 🎉**

Your HelpNest platform is now ready to connect generations with care.

For support: support@helpnest.com
