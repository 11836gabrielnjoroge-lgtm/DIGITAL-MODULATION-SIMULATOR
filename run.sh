#!/bin/bash
# Startup script for Digital Modulation Simulator Web App

echo "========================================"
echo "Digital Modulation Simulator - Web App"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt -q

echo ""
echo "Starting Flask application..."
echo ""
echo "========================================" 
echo "Web app is running at: http://localhost:5000"
echo "========================================"
echo ""
echo "Open your browser and visit:"
echo "  http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the Flask app
python app.py
