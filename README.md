# 🕊️ HelpNest – Connecting Generations with Care

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Project Overview

**HelpNest** is a Flask-based web platform that bridges the gap between elderly individuals who need assistance with daily tasks and young volunteers (17+ years) who are willing to help. The platform promotes intergenerational support and community bonding while rewarding volunteers with redeemable points.

**Developer:** Soham Ghatol  
**Institution:** Government Polytechnic, Arvi  
**Technology Stack:** Python, Flask, SQLAlchemy, Bootstrap, Socket.IO

---

## ✨ Key Features

### 👵 For Elderly Users
- ✅ Register and verify account
- ✅ Post help requests with location and time
- ✅ Set preferred distance range for volunteers
- ✅ View and select volunteer profiles
- ✅ Real-time chat with volunteers
- ✅ Emergency SOS button
- ✅ Rate and review volunteers

### 🧑‍🤝‍🧑 For Volunteers (17+ years)
- ✅ ID verification and age check
- ✅ Browse nearby help requests
- ✅ Location-based task matching
- ✅ Accept and complete tasks
- ✅ Earn reward points
- ✅ Redeem points for cash/certificates
- ✅ Leaderboard and badges
- ✅ Real-time chat with elderly

### 🛠️ For Administrators
- ✅ User management and verification
- ✅ Task monitoring
- ✅ Complaint handling
- ✅ Reward redemption approval
- ✅ Platform statistics and analytics

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Installation Steps

1. **Clone or Download the Project**
   ```bash
   cd HelpNest_ver2
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   ```

3. **Activate Virtual Environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure Environment Variables**
   - Copy `.env.example` to `.env`
   - Update the configuration values:
     ```bash
     copy .env.example .env
     ```
   - Edit `.env` file with your settings

6. **Initialize Database**
   ```bash
   python
   >>> from app import create_app, db
   >>> app = create_app()
   >>> with app.app_context():
   ...     db.create_all()
   >>> exit()
   ```

7. **Run the Application**
   ```bash
   python app.py
   ```

8. **Access the Application**
   - Open browser: `http://localhost:5000`
   - Default admin credentials:
     - Email: `admin@helpnest.com`
     - Password: `admin123`

---

## 📁 Project Structure

```
HelpNest_ver2/
│
├── app.py                 # Main application file
├── config.py              # Configuration settings
├── models.py              # Database models
├── utils.py               # Utility functions
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore file
│
├── routes/               # Application routes
│   ├── __init__.py
│   ├── main.py          # Main routes
│   ├── auth.py          # Authentication routes
│   ├── elderly.py       # Elderly user routes
│   ├── volunteer.py     # Volunteer routes
│   ├── admin.py         # Admin routes
│   └── chat.py          # Chat/messaging routes
│
├── templates/            # HTML templates
│   ├── base.html        # Base template
│   ├── index.html       # Home page
│   ├── about.html       # About page
│   ├── how_it_works.html
│   ├── contact.html
│   │
│   ├── auth/            # Authentication templates
│   │   ├── login.html
│   │   ├── register.html
│   │   └── profile.html
│   │
│   ├── elderly/         # Elderly user templates
│   ├── volunteer/       # Volunteer templates
│   ├── admin/           # Admin templates
│   └── chat/            # Chat templates
│
├── uploads/             # User uploaded files
│   ├── id_documents/
│   └── profile_images/
│
└── docs/                # Documentation
    ├── DATABASE_SCHEMA.md
    ├── API_DOCUMENTATION.md
    └── USER_GUIDE.md
```

---

## 🗄️ Database Schema

### Main Tables
1. **users** - User accounts (elderly, volunteers, admins)
2. **help_requests** - Help requests posted by elderly
3. **reviews** - Ratings and feedback
4. **rewards** - Points earned and redeemed
5. **complaints** - User complaints
6. **messages** - Chat messages
7. **notifications** - User notifications
8. **badges** - Achievement badges
9. **user_badges** - User-badge associations

See `docs/DATABASE_SCHEMA.md` for detailed schema.

---

## 🔧 Configuration

### Environment Variables (.env)

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
FLASK_DEBUG=True

# Database
DATABASE_URI=sqlite:///helpnest.db

# Email (Gmail example)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Twilio (SMS)
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
TWILIO_PHONE_NUMBER=your-number

# Google Maps API
GOOGLE_MAPS_API_KEY=your-api-key

# Reward System
POINTS_PER_TASK=100
POINTS_TO_RUPEES_RATIO=0.01
```

---

## 🎯 Key Modules

### 1. Authentication System
- User registration with role selection
- Email/phone verification
- Password hashing (Werkzeug)
- Session management (Flask-Login)

### 2. Location-Based Matching
- GeoPy for geocoding
- Google Maps API integration
- Distance calculation
- Radius-based filtering

### 3. Reward System
- Points for task completion
- Dynamic point conversion
- Redemption requests
- Admin approval workflow

### 4. Real-Time Chat
- Flask-SocketIO implementation
- One-on-one messaging
- Typing indicators
- Read receipts

### 5. Emergency System
- SOS button for elderly
- Nearby volunteer notification
- Priority task marking

---

## 🔐 Security Features

- ✅ Password hashing with Werkzeug
- ✅ ID document verification
- ✅ Admin approval for new users
- ✅ Role-based access control
- ✅ CSRF protection (Flask-WTF)
- ✅ Secure file uploads
- ✅ Session management

---

## 📱 Accessibility Features

- Large text options
- High contrast mode
- Voice input support (planned)
- Simple navigation
- Emergency SOS button
- Mobile-responsive design

---

## 🧪 Testing

```bash
# Run tests (when implemented)
python -m pytest tests/

# Test coverage
python -m pytest --cov=. tests/
```

---

## 📊 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout

### Elderly Routes
- `GET /elderly/dashboard` - Elderly dashboard
- `POST /elderly/request/new` - Create help request
- `GET /elderly/request/<id>` - View request details
- `POST /elderly/request/<id>/assign/<volunteer_id>` - Assign volunteer

### Volunteer Routes
- `GET /volunteer/dashboard` - Volunteer dashboard
- `GET /volunteer/tasks/browse` - Browse available tasks
- `POST /volunteer/task/<id>/accept` - Accept task
- `POST /volunteer/task/<id>/complete` - Complete task

### Admin Routes
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/users` - Manage users
- `POST /admin/user/<id>/verify` - Verify user
- `GET /admin/rewards` - Manage redemptions

See `docs/API_DOCUMENTATION.md` for complete API reference.

---

## 🚀 Deployment

### Production Deployment

1. **Set Environment to Production**
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=False
   ```

2. **Use Production Database**
   ```env
   DATABASE_URI=mysql+pymysql://user:pass@host/dbname
   ```

3. **Use Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

4. **Configure Nginx** (optional)
   - Set up reverse proxy
   - Enable HTTPS with SSL certificate

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📝 License

This project is licensed under the MIT License.

---

## 👨‍💻 Developer

**Soham Ghatol**  
Government Polytechnic, Arvi

For questions or support:
- Email: support@helpnest.com
- GitHub: [Your GitHub Profile]

---

## 🙏 Acknowledgments

- Government Polytechnic, Arvi
- Flask and Python community
- Bootstrap framework
- All contributors and testers

---

## 📈 Future Enhancements

- 🤖 AI-based volunteer recommendation
- 📱 Mobile app (Flutter/React Native)
- 🌐 Multi-language support
- 🔔 Push notifications
- 📊 Advanced analytics dashboard
- 🏢 NGO/Government integration
- 🎥 Video call support
- 🗺️ Advanced mapping features

---

## 📞 Support

For technical support or queries:
- Email: support@helpnest.com
- Documentation: See `docs/` folder
- Issues: GitHub Issues (if applicable)

---

**Made with ❤️ for building stronger communities**
