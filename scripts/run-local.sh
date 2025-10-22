#!/bin/bash
# Run the VMSS Monitoring API locally for development

set -e

echo "========================================="
echo "Azure VMSS Monitoring - Local Development"
echo "========================================="

# Check if .env exists
if [ ! -f "../backend/.env" ]; then
    echo "Creating .env file from template..."
    cp ../backend/.env.example ../backend/.env
    echo ""
    echo "Please edit backend/.env and add your Azure credentials:"
    echo "  - AZURE_SUBSCRIPTION_ID"
    echo "  - APPLICATIONINSIGHTS_CONNECTION_STRING (optional)"
    echo ""
    read -p "Press Enter after editing the .env file..."
fi

# Check if virtual environment exists
if [ ! -d "../backend/venv" ]; then
    echo "Creating virtual environment..."
    cd ../backend
    python3 -m venv venv
    cd ../scripts
fi

# Activate virtual environment
echo "Activating virtual environment..."
source ../backend/venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
cd ../backend
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Run the application
echo ""
echo "========================================="
echo "Starting VMSS Monitoring API..."
echo "========================================="
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo "Press Ctrl+C to stop"
echo ""

python app.py
