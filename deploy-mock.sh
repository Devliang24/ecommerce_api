#!/bin/bash
# Quick deployment script for Mock mode

echo "🚀 E-commerce API Mock Mode Deployment"
echo "======================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Build the container
echo "📦 Building container..."
docker compose -f docker-compose.mock.yml build

# Start the container
echo "🏃 Starting container..."
docker compose -f docker-compose.mock.yml up -d

# Wait for the service to be ready
echo "⏳ Waiting for service to be ready..."
sleep 5

# Check health
echo "🏥 Checking service health..."
curl -f http://localhost:9099/health || echo "⚠️  Service may still be starting up..."

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📍 Access points:"
echo "   - API Documentation: http://localhost:9099/docs"
echo "   - Health Check: http://localhost:9099/health"
echo "   - API Base URL: http://localhost:9099/api/v1"
echo ""
echo "🔍 View logs: docker compose -f docker-compose.mock.yml logs -f"
echo "🛑 Stop service: docker compose -f docker-compose.mock.yml down"