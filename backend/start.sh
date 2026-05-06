#!/bin/bash

echo "🚀 Starting Ransomware Pre-Detection Backend..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "✅ Backend starting on http://localhost:8000"
echo "📊 API docs available at http://localhost:8000/docs"
echo ""

# Run the server
python main.py
