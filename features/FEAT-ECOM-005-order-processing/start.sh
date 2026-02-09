#!/bin/bash

# Order Management & Fulfillment System
# Phase 5.0.4 Implementation Script

echo "📦 Starting Order Management & Fulfillment System..."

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

# Check Order API
if curl -f http://localhost:8002/health > /dev/null 2>&1; then
    echo "✅ Order Management API is ready"
else
    echo "❌ Order Management API is not ready"
fi

# Check Frontend
if curl -f http://localhost:3002 > /dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend is not ready"
fi

echo ""
echo "📦 Order Management System is running!"
echo ""
echo "📍 Access Points:"
echo "   • Frontend: http://localhost:3002"
echo "   • Order API: http://localhost:8002"
echo "   • API Docs: http://localhost:8002/docs"
echo "   • Database: localhost:5432 (postgres/password)"
echo ""
echo "🎯 Features Available:"
echo "   • Create and manage orders"
echo "   • Track order status changes"
echo "   • Handle order fulfillment"
echo "   • Shipment management"
echo "   • Order analytics"
echo ""
echo "🧪 Run tests:"
echo "   docker-compose exec order-api python -m pytest test_order_management.py -v"
echo ""
echo "🛑 Stop services:"
echo "   docker-compose down"
echo ""
echo "📊 View logs:"
echo "   docker-compose logs -f [service-name]"