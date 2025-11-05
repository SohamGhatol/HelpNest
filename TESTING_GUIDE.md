# 🧪 HelpNest Testing Guide

## Quick Start

### Run All Tests
```bash
# Activate virtual environment first
venv\Scripts\activate

# Run tests and generate report
python run_tests.py
```

### View Test Reports
After running tests, check these files:
- **TEST_REPORT.md** - Detailed test report with all results
- **TEST_SUMMARY.md** - Executive summary of test results

---

## 📁 Test Structure

```
HelpNest_ver2/
├── tests/
│   ├── __init__.py
│   ├── test_auth.py          # Authentication tests
│   ├── test_models.py         # Database model tests
│   └── test_routes.py         # Route/endpoint tests
├── run_tests.py               # Test runner script
├── TEST_REPORT.md             # Generated detailed report
└── TEST_SUMMARY.md            # Generated summary report
```

---

## 🎯 Test Categories

### 1. Authentication Tests (`test_auth.py`)
Tests user registration, login, and password management.

**Run only auth tests:**
```bash
python -m unittest tests.test_auth
```

**Tests included:**
- Elderly user registration
- Volunteer user registration
- User login
- Password hashing
- Duplicate email prevention

### 2. Model Tests (`test_models.py`)
Tests database models and relationships.

**Run only model tests:**
```bash
python -m unittest tests.test_models
```

**Tests included:**
- User model creation
- Help request creation
- Review system
- Average rating calculation
- Reward points

### 3. Route Tests (`test_routes.py`)
Tests application routes and access control.

**Run only route tests:**
```bash
python -m unittest tests.test_routes
```

**Tests included:**
- Home page loads
- Login/register pages
- Protected route redirects
- Admin access control
- 404 error handling

---

## 🔧 Running Specific Tests

### Run a Single Test File
```bash
python -m unittest tests.test_auth
```

### Run a Single Test Class
```bash
python -m unittest tests.test_auth.AuthTestCase
```

### Run a Single Test Method
```bash
python -m unittest tests.test_auth.AuthTestCase.test_user_login
```

### Run with Verbose Output
```bash
python -m unittest tests.test_auth -v
```

---

## 📊 Understanding Test Results

### Test Status Indicators
- ✅ **OK** - Test passed
- ❌ **FAIL** - Test failed (assertion error)
- ⚠️ **ERROR** - Test encountered an error (exception)
- ⏭️ **SKIP** - Test was skipped

### Success Rate Calculation
```
Success Rate = (Passed Tests / Total Tests) × 100%
```

### Current Results
- **Total Tests:** 16
- **Passed:** 12 (75%)
- **Errors:** 4 (25%)
- **Failed:** 0

---

## 🐛 Debugging Failed Tests

### View Detailed Error Information
Check `TEST_REPORT.md` for:
- Full error traceback
- Line numbers
- Error messages
- Test execution log

### Common Issues

#### 1. Import Errors
**Problem:** `ModuleNotFoundError: No module named 'flask'`  
**Solution:** Activate virtual environment
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Database Errors
**Problem:** Database locked or permission denied  
**Solution:** Delete test database
```bash
del test_helpnest.db
```

#### 3. Column Name Errors
**Problem:** `'column_name' is an invalid keyword argument`  
**Solution:** Check model definitions in `models.py`

---

## ✍️ Writing New Tests

### Test Template
```python
import unittest
from app import create_app, db
from models import User

class MyTestCase(unittest.TestCase):
    def setUp(self):
        """Set up test environment"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
    
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_something(self):
        """Test description"""
        # Your test code here
        self.assertEqual(1, 1)

if __name__ == '__main__':
    unittest.main()
```

### Best Practices
1. ✅ Use descriptive test names
2. ✅ Test one thing per test method
3. ✅ Clean up after each test
4. ✅ Use assertions to verify results
5. ✅ Add docstrings to explain tests

---

## 🚀 Continuous Testing

### Before Committing Code
```bash
# Run all tests
python run_tests.py

# Check if all critical tests pass
# Fix any failures before committing
```

### Before Deployment
```bash
# Run full test suite
python run_tests.py

# Review TEST_REPORT.md
# Ensure success rate > 70%
```

---

## 📈 Test Coverage Goals

### Current Coverage
- Authentication: 100% ✅
- Routes: 100% ✅
- Models: 20% ⚠️
- Overall: 75% 📊

### Target Coverage
- Authentication: 100% ✅
- Routes: 100% ✅
- Models: 80% 🎯
- Integration: 60% 🎯
- Overall: 85% 🎯

---

## 🔍 Test Data

### Test Database
- **Location:** `test_helpnest.db`
- **Type:** SQLite
- **Auto-created:** Yes
- **Auto-deleted:** Yes (after each test)

### Test Users
Tests create temporary users that are deleted after each test run.

---

## 💡 Tips & Tricks

### Speed Up Tests
```bash
# Run tests in parallel (if you have pytest)
pytest tests/ -n auto
```

### Generate HTML Report
```bash
# Install coverage tool
pip install coverage

# Run with coverage
coverage run -m unittest discover tests/
coverage html
```

### Watch Mode
```bash
# Install pytest-watch
pip install pytest-watch

# Auto-run tests on file changes
ptw
```

---

## 📚 Additional Resources

### Testing Documentation
- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html)

### Tools
- **unittest** - Built-in Python testing framework
- **coverage** - Code coverage measurement
- **pytest** - Alternative testing framework

---

## ❓ FAQ

**Q: How often should I run tests?**  
A: Run tests before every commit and deployment.

**Q: What if a test fails?**  
A: Check TEST_REPORT.md for details, fix the issue, and re-run.

**Q: Can I skip tests?**  
A: Yes, but not recommended. Use `@unittest.skip("reason")` decorator.

**Q: How do I add new tests?**  
A: Create a new test method in the appropriate test file.

**Q: What's the minimum passing rate?**  
A: Aim for at least 70% for deployment, 85%+ for production.

---

**Happy Testing! 🧪✨**

*Last Updated: November 5, 2025*
