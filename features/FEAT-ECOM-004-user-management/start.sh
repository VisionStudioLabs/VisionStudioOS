#!/bin/bash

# User Authentication & Profiles System
# Phase 5.0.5 Implementation Script

echo "👤 Starting User Authentication & Profiles System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Build and start services
echo "📦 Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🔍 Checking service health..."

# Check PostgreSQL
if docker-compose exec postgres pg_isready -U postgres > /dev/null 2>&1; then
    echo "✅ PostgreSQL is ready"
else
    echo "❌ PostgreSQL is not ready"
fi

# Check User API
if curl -f http://localhost:8003/health > /dev/null 2>&1; then
    echo "✅ User Management API is ready"
else
    echo "❌ User Management API is not ready"
fi

# Check Frontend
if curl -f http://localhost:3003 > /dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend is not ready"
fi

echo ""
echo "👤 User Authentication System is running!"
echo ""
echo "📍 Access Points:"
echo "   • Frontend: http://localhost:3003"
echo "   • User API: http://localhost:8003"
echo "   • API Docs: http://localhost:8003/docs"
echo "   • Database: localhost:5432 (postgres/password)"
echo ""
echo "🎯 Features Available:"
echo "   • User registration and login"
echo "   • JWT-based authentication"
echo "   • User profile management"
echo "   • Address management"
echo "   • Password reset functionality"
echo "   • Email verification"
echo ""
echo "🧪 Demo Login:"
echo "   Email: demo@example.com"
echo "   Password: password123"
echo ""
echo "🧪 Run tests:"
echo "   docker-compose exec user-api python -m pytest test_user_auth.py -v"
echo ""
echo "🛑 Stop services:"
echo "   docker-compose down"
echo ""
echo "📊 View logs:"
echo "   docker-compose logs -f [service-name]"