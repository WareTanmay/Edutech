#!/bin/bash

echo "========================================"
echo "  EduCheck AI - Starting Application"
echo "========================================"
echo

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo

# Install dependencies
echo "Installing dependencies..."
pip install -r backend/requirements.txt
echo

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file with your configuration!"
    echo
fi

# Start the application
echo "Starting EduCheck AI..."
echo "Application will be available at: http://localhost:5000"
echo
python run.py
