#!/bin/bash
# Health check script for E-commerce API Core Edition

echo "🏥 E-commerce API Health Check"
echo "=============================="

API_URL="http://localhost:9099"

# Check health endpoint
echo "🔍 Checking API health..."
response=$(curl -s -w "%{http_code}" "$API_URL/health" -o /dev/null)

if [ "$response" = "200" ]; then
    echo "✅ API is healthy and running"
    
    # Get health details
    health_data=$(curl -s "$API_URL/health")
    echo "📊 Health details:"
    echo "$health_data" | python -m json.tool 2>/dev/null || echo "$health_data"
    
    echo ""
    echo "🌐 Available endpoints:"
    echo "   - API Docs: $API_URL/docs"
    echo "   - ReDoc: $API_URL/redoc"
    echo "   - Health Check: $API_URL/health"
    
    echo ""
    echo "👤 Test accounts:"
    echo "   - Admin: admin / admin123"
    echo "   - Demo User: demo / demo123"
    
else
    echo "❌ API is not responding (HTTP $response)"
    echo "💡 Try starting the API:"
    echo "   docker compose up -d"
    echo "   or"
    echo "   uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload"
    exit 1
fi