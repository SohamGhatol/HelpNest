#!/bin/bash

echo "========================================"
echo "   HelpNest - Starting Application"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found!"
    echo "Please run: python3 setup.py"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ".env file not found!"
    echo "Please run: python3 setup.py"
    exit 1
fi

# Run the application
echo "Starting HelpNest..."
echo ""
echo "Access the application at: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""
python app.py
