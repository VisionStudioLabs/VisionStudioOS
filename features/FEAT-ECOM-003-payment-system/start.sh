#!/bin/bash

# Payment Processing System
# Phase 5.0.3 Implementation Script

echo "💳 Starting Payment Processing System with Stripe Integration..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check for Stripe keys
if [ -z "$STRIPE_SECRET_KEY" ] && [ -z "$STRIPE_PUBLISHABLE_KEY" ]; then
    echo "⚠️  Warning: Stripe keys not set. Using test keys."
    echo "   Set STRIPE_SECRET_KEY and STRIPE_PUBLISHABLE_KEY environment variables for production."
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

# Check Payment API
if curl -f http://localhost:8001/health > /dev/null 2>&1; then
    echo "✅ Payment API is ready"
else
    echo "❌ Payment API is not ready"
fi

# Check Frontend
if curl -f http://localhost:3001 > /dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend is not ready"
fi

echo ""
echo "💳 Payment Processing System is running!"
echo ""
echo "📍 Access Points:"
echo "   • Frontend: http://localhost:3001"
echo "   • Payment API: http://localhost:8001"
echo "   • API Docs: http://localhost:8001/docs"
echo "   • Database: localhost:5432 (postgres/password)"
echo ""
echo "🧪 Test with Stripe Test Cards:"
echo "   • 4242 4242 4242 4242 (Visa - Success)"
echo "   • 4000 0000 0000 0002 (Visa - Declined)"
echo "   • 4000 0000 0000 9995 (Visa - Insufficient funds)"
echo "   • 5555 5555 5555 4444 (Mastercard - Success)"
echo ""
echo "🔧 Run tests:"
echo "   docker-compose exec payment-api python -m pytest test_payment_system.py -v"
echo ""
echo "🛑 Stop services:"
echo "   docker-compose down"
echo ""
echo "📊 View logs:"
echo "   docker-compose logs -f [service-name]"
echo ""
echo "🔗 Stripe Integration:"
echo "   • Webhook endpoint: http://localhost:8001/api/payment/webhooks/stripe"
echo "   • Test mode: Enabled (safe for development)"