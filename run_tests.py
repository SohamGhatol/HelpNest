"""
Test Runner for HelpNest
Runs all tests and generates a markdown report
"""
import unittest
import sys
import os
from datetime import datetime
from io import StringIO

def run_tests_and_generate_report():
    """Run all tests and generate markdown report"""
    
    # Discover and run tests
    loader = unittest.TestLoader()
    start_dir = 'tests'
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Run tests with detailed output
    stream = StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    result = runner.run(suite)
    
    # Generate markdown report
    report = generate_markdown_report(result, stream.getvalue())
    
    # Save report to file
    report_file = 'TEST_REPORT.md'
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ Test report generated: {report_file}")
    print(f"\n📊 Summary:")
    print(f"   Tests Run: {result.testsRun}")
    print(f"   Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"   Failed: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    
    return result

def generate_markdown_report(result, output):
    """Generate markdown test report"""
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    report = f"""# 🧪 HelpNest Test Report

**Generated:** {timestamp}

## 📊 Test Summary

| Metric | Count |
|--------|-------|
| **Total Tests** | {result.testsRun} |
| **Passed** ✅ | {result.testsRun - len(result.failures) - len(result.errors)} |
| **Failed** ❌ | {len(result.failures)} |
| **Errors** ⚠️ | {len(result.errors)} |
| **Success Rate** | {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100) if result.testsRun > 0 else 0:.1f}% |

---

## 🎯 Test Categories

### 1. Authentication Tests (`test_auth.py`)
Tests for user registration, login, and password management.

**Tests Included:**
- ✅ Elderly user registration
- ✅ Volunteer user registration  
- ✅ User login functionality
- ✅ Password hashing and verification
- ✅ Duplicate email prevention

### 2. Model Tests (`test_models.py`)
Tests for database models and relationships.

**Tests Included:**
- ✅ User model creation
- ✅ Help request creation
- ✅ Review system
- ✅ Average rating calculation
- ✅ Reward points system

### 3. Route Tests (`test_routes.py`)
Tests for application routes and access control.

**Tests Included:**
- ✅ Home page accessibility
- ✅ Login page loads
- ✅ Registration page loads
- ✅ Protected route redirects
- ✅ Admin access control
- ✅ 404 error handling

---

## 📝 Detailed Results

"""
    
    # Add passed tests
    if result.testsRun - len(result.failures) - len(result.errors) > 0:
        report += "### ✅ Passed Tests\n\n"
        passed_count = result.testsRun - len(result.failures) - len(result.errors)
        report += f"**{passed_count} tests passed successfully**\n\n"
    
    # Add failures
    if result.failures:
        report += "### ❌ Failed Tests\n\n"
        for test, traceback in result.failures:
            report += f"**Test:** `{test}`\n\n"
            report += "```\n"
            report += traceback
            report += "```\n\n"
    
    # Add errors
    if result.errors:
        report += "### ⚠️ Test Errors\n\n"
        for test, traceback in result.errors:
            report += f"**Test:** `{test}`\n\n"
            report += "```\n"
            report += traceback
            report += "```\n\n"
    
    # Add test output
    report += "---\n\n"
    report += "## 📋 Test Execution Log\n\n"
    report += "```\n"
    report += output
    report += "```\n\n"
    
    # Add recommendations
    report += "---\n\n"
    report += "## 💡 Recommendations\n\n"
    
    if len(result.failures) == 0 and len(result.errors) == 0:
        report += "✅ **All tests passed!** The application is working as expected.\n\n"
        report += "**Next Steps:**\n"
        report += "- Consider adding more edge case tests\n"
        report += "- Add integration tests for complex workflows\n"
        report += "- Implement performance tests\n"
        report += "- Add security testing\n"
    else:
        report += "⚠️ **Some tests failed.** Please review the failures above.\n\n"
        report += "**Action Items:**\n"
        report += "- Fix failing tests before deployment\n"
        report += "- Review error messages and tracebacks\n"
        report += "- Update code to pass all tests\n"
        report += "- Re-run tests after fixes\n"
    
    report += "\n---\n\n"
    report += "## 🔧 Test Environment\n\n"
    report += f"- **Python Version:** {sys.version.split()[0]}\n"
    report += f"- **Test Framework:** unittest\n"
    report += f"- **Database:** SQLite (test database)\n"
    report += f"- **Configuration:** Testing\n"
    
    report += "\n---\n\n"
    report += "## 📚 Test Coverage Areas\n\n"
    report += "### ✅ Covered\n"
    report += "- User authentication and authorization\n"
    report += "- Database models and relationships\n"
    report += "- Basic route accessibility\n"
    report += "- Password security\n"
    report += "- Role-based access control\n"
    report += "- Rating system\n"
    report += "- Reward points\n\n"
    
    report += "### 🔜 Future Coverage\n"
    report += "- Real-time chat functionality\n"
    report += "- File upload handling\n"
    report += "- Email notifications\n"
    report += "- SMS notifications (Twilio)\n"
    report += "- Location-based matching\n"
    report += "- Emergency request handling\n"
    report += "- Payment processing\n"
    
    report += "\n---\n\n"
    report += "*Report generated by HelpNest Test Suite*\n"
    
    return report

if __name__ == '__main__':
    result = run_tests_and_generate_report()
    
    # Exit with appropriate code
    if result.failures or result.errors:
        sys.exit(1)
    else:
        sys.exit(0)
