#!/bin/bash

# Social Media Manager - Integration Test Runner
# This script runs all integration tests with coverage reporting

echo "🧪 Starting Integration Tests for Social Media Manager"
echo "=================================================="

# Activate virtual environment
echo "📦 Activating virtual environment..."
source ../venv/bin/activate

# Install test dependencies
echo "📥 Installing test dependencies..."
pip install -r test_requirements.txt

# Set environment variables for testing
export TESTING=true
export DB_NAME=test_socialcli
export API_BASE_URL=http://testserver

# Run tests with coverage
echo "🚀 Running integration tests..."
echo ""

# Run all tests with coverage
pytest tests/ \
    --cov=app \
    --cov-report=html:htmlcov \
    --cov-report=term-missing \
    --cov-report=xml \
    --cov-fail-under=80 \
    -v \
    --tb=short \
    --strict-markers

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ All tests passed!"
    echo "📊 Coverage report generated in htmlcov/index.html"
    echo "📈 Coverage summary:"
    coverage report --show-missing
else
    echo ""
    echo "❌ Some tests failed!"
    echo "📋 Check the output above for details"
    exit 1
fi

echo ""
echo "🎉 Integration testing complete!"
