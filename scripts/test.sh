#!/bin/bash
# Test script for E-commerce API Core Edition

echo "🧪 Running E-commerce API Core Edition Tests"
echo "============================================="

# Check if API is running
echo "🔍 Checking if API is running..."
if curl -s http://localhost:9099/health > /dev/null 2>&1; then
    echo "✅ API is running at http://localhost:9099"
else
    echo "❌ API is not running. Please start the API first:"
    echo "   docker compose up -d"
    echo "   or"
    echo "   uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload"
    exit 1
fi

echo ""
echo "🧪 Running test suite..."
echo "📋 Testing 17 core interfaces with 20 test cases"
echo ""

# Run tests
python -m pytest tests/test_api.py -v --tb=short

echo ""
echo "🏁 Test execution completed!"
echo "📊 For detailed test coverage, check the output above"