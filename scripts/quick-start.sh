#!/bin/bash
# Quick start script for E-commerce API Core Edition

echo "🚀 E-commerce API Core Edition - Quick Start"
echo "============================================"
echo "📋 17 Core Interfaces | 🎯 Lightweight Deployment"
echo ""

# Function to check if Docker is available
check_docker() {
    if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
        return 0
    else
        return 1
    fi
}

# Function to check if Python and pip are available
check_python() {
    if command -v python3 &> /dev/null && command -v pip &> /dev/null; then
        return 0
    else
        return 1
    fi
}

echo "🔍 Checking available deployment options..."

if check_docker; then
    echo "✅ Docker detected - Using containerized deployment"
    echo ""
    echo "🐳 Starting with Docker Compose..."
    docker compose up -d
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "🎉 Successfully started!"
        sleep 3
        echo ""
        echo "🏥 Checking health..."
        ./scripts/health-check.sh
    else
        echo "❌ Failed to start with Docker"
        exit 1
    fi
    
elif check_python; then
    echo "✅ Python detected - Using local deployment"
    echo ""
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    
    echo ""
    echo "🚀 Starting server..."
    echo "📡 API will be available at: http://localhost:9099"
    echo ""
    python -m uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
    
else
    echo "❌ Neither Docker nor Python3 found"
    echo "💡 Please install one of the following:"
    echo "   - Docker & Docker Compose"
    echo "   - Python 3.11+ & pip"
    exit 1
fi