#!/bin/bash
# Run tests for VMSS Monitoring solution

set -e

echo "========================================="
echo "Running VMSS Monitoring Tests"
echo "========================================="

# Activate virtual environment if it exists
if [ -d "../backend/venv" ]; then
    source ../backend/venv/bin/activate
fi

# Install test dependencies
cd ../backend
pip install -q pytest pytest-asyncio pytest-cov pytest-mock

# Run tests with coverage
echo "Running tests..."
pytest tests/ -v --cov=monitoring --cov-report=term --cov-report=html

echo ""
echo "========================================="
echo "Tests Complete!"
echo "========================================="
echo "Coverage report generated in: backend/htmlcov/index.html"
echo ""
