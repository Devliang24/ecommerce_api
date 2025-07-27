#!/bin/bash
# Start script for E-commerce API Core Edition (Mock mode)

echo "🚀 Starting E-commerce API Core Edition..."
echo "📋 17 Core Interfaces | 🎯 Lightweight Deployment"
echo "================================================"

# Check if running in container
if [ -f /.dockerenv ]; then
    echo "🐳 Running in Docker container"
    echo "📡 API will be available at: http://localhost:9099"
else
    echo "💻 Running locally"
    echo "📡 API will be available at: http://localhost:9099"
fi

echo "📖 API Documentation:"
echo "   - Swagger UI: http://localhost:9099/docs"
echo "   - ReDoc: http://localhost:9099/redoc"
echo ""
echo "👤 Predefined accounts:"
echo "   - Admin: admin / admin123"
echo "   - Demo User: demo / demo123"
echo ""
echo "🔄 Starting server..."

# Start the application directly without database migrations
exec uvicorn app.main:app --host 0.0.0.0 --port 9099