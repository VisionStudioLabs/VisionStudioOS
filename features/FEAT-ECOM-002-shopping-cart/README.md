# Shopping Cart & Session Management System

**Phase 5.0.2: E-commerce Shopping Cart Implementation**

## 🎯 Overview

완전한 Shopping Cart 및 Session Management 시스템으로, 다음 기능을 제공합니다:

- ✅ **Shopping Cart Operations**: Add, Update, Remove, Clear
- ✅ **Session Management**: Guest sessions, User sessions, Session persistence
- ✅ **Cart Persistence**: 30일 자동 만료, 세션 간 유지
- ✅ **Cart Merging**: Guest cart → User cart 자동 병합
- ✅ **Real-time Updates**: 즉시 반영되는 장바구니 상태
- ✅ **Stock Validation**: 재고 확인 및 검증
- ✅ **Price Calculation**: 세금, 배송비 자동 계산

## 🏗️ Architecture

### Database Schema
```sql
-- Core Tables
carts (id, user_id, session_id, created_at, updated_at, expires_at)
cart_items (id, cart_id, product_id, variant_id, quantity, price_snapshot)
user_sessions (id, session_id, user_id, cart_id, ip_address, expires_at)
```

### Backend Stack
- **FastAPI**: REST API with automatic OpenAPI docs
- **PostgreSQL**: Primary database with ACID compliance
- **Redis**: Session storage and caching
- **SQLAlchemy**: ORM with relationship management
- **Pydantic**: Data validation and serialization

### Frontend Stack
- **React**: Modern UI with hooks
- **Axios**: HTTP client with interceptors
- **CSS3**: Responsive design with grid/flexbox

## 🚀 Quick Start

### 1. Prerequisites
```bash
# Required
- Docker & Docker Compose
- Git

# Optional (for development)
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
```

### 2. Start System
```bash
# Clone and navigate
cd features/FEAT-ECOM-002-shopping-cart

# Start all services
bash start.sh

# Or manually
docker-compose up --build -d
```

### 3. Access Points
- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Database**: localhost:5432 (postgres/password)

## 📊 API Endpoints

### Cart Management
```http
GET    /api/cart/                    # Get current cart
POST   /api/cart/items               # Add item to cart
PUT    /api/cart/items/{item_id}     # Update item quantity
DELETE /api/cart/items/{item_id}     # Remove item
DELETE /api/cart/                    # Clear cart
POST   /api/cart/merge               # Merge guest cart with user cart
```

### Session Management
```http
POST   /api/session/                 # Create new session
GET    /api/session/current          # Get current session
DELETE /api/session/current          # Invalidate session
```

### Example Requests
```bash
# Add item to cart
curl -X POST "http://localhost:8000/api/cart/items" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "550e8400-e29b-41d4-a716-446655440010",
    "quantity": 2
  }'

# Get cart
curl "http://localhost:8000/api/cart/"

# Update quantity
curl -X PUT "http://localhost:8000/api/cart/items/{item_id}" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 3}'
```

## 🧪 Testing

### Run All Tests
```bash
# Backend tests
docker-compose exec cart-api python -m pytest test_shopping_cart.py -v

# Or locally
cd backend
python -m pytest test_shopping_cart.py -v
```

### Test Coverage
- ✅ Cart Service (Create, Add, Update, Remove, Clear, Merge)
- ✅ Session Service (Create, Get, Update, Invalidate)
- ✅ API Endpoints (All CRUD operations)
- ✅ Database Models (Constraints, Relationships)
- ✅ Error Handling (Validation, Not Found, Stock)

## 🔧 Development

### Local Development Setup
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm start

# Database
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15
```

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Add shopping cart tables"

# Apply migration
alembic upgrade head
```

## 📈 Performance Features

### Optimizations
- **Database Indexes**: Optimized queries for cart operations
- **Connection Pooling**: Efficient database connections
- **Session Caching**: Redis for fast session lookups
- **Lazy Loading**: Efficient data fetching
- **Batch Operations**: Bulk cart operations

### Monitoring
```bash
# View logs
docker-compose logs -f cart-api
docker-compose logs -f postgres
docker-compose logs -f redis

# Database performance
docker-compose exec postgres psql -U postgres -d ecommerce_db -c "
  SELECT schemaname,tablename,attname,n_distinct,correlation 
  FROM pg_stats WHERE tablename IN ('carts', 'cart_items');
"
```

## 🔒 Security Features

### Data Protection
- **SQL Injection Prevention**: Parameterized queries
- **Input Validation**: Pydantic models with constraints
- **Session Security**: HttpOnly cookies, CSRF protection
- **Price Integrity**: Server-side price snapshots
- **Stock Validation**: Real-time inventory checks

### Session Management
- **Secure Cookies**: HttpOnly, Secure, SameSite
- **Session Expiration**: Automatic cleanup
- **IP Tracking**: Session validation
- **User Agent Validation**: Additional security layer

## 🌐 Production Deployment

### Environment Variables
```bash
# Required
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0

# Optional
SESSION_SECRET_KEY=your-secret-key
CORS_ORIGINS=https://yourdomain.com
DEBUG=false
```

### Docker Production
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose -f docker-compose.prod.yml up -d --scale cart-api=3
```

### Health Checks
```bash
# API Health
curl http://localhost:8000/health

# Database Health
docker-compose exec postgres pg_isready -U postgres

# Redis Health
docker-compose exec redis redis-cli ping
```

## 📋 Feature Checklist

### ✅ Completed Features
- [x] Database schema with proper constraints
- [x] Cart CRUD operations (Create, Read, Update, Delete)
- [x] Session management with expiration
- [x] Guest cart to user cart merging
- [x] Real-time price calculations
- [x] Stock validation integration points
- [x] RESTful API with OpenAPI documentation
- [x] React frontend with responsive design
- [x] Comprehensive test suite
- [x] Docker containerization
- [x] Error handling and validation
- [x] Performance optimizations

### 🔄 Integration Points
- [ ] Product Catalog Service integration
- [ ] User Authentication Service integration
- [ ] Inventory Service integration
- [ ] Payment Service integration
- [ ] Notification Service integration

## 🚨 Troubleshooting

### Common Issues

**Database Connection Error**
```bash
# Check PostgreSQL status
docker-compose exec postgres pg_isready -U postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

**Session Issues**
```bash
# Clear Redis cache
docker-compose exec redis redis-cli FLUSHALL

# Check session data
docker-compose exec redis redis-cli KEYS "*"
```

**API Not Responding**
```bash
# Check API logs
docker-compose logs cart-api

# Restart API service
docker-compose restart cart-api
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM Guide](https://docs.sqlalchemy.org/en/20/)
- [PostgreSQL Best Practices](https://wiki.postgresql.org/wiki/Performance_Optimization)
- [React Hooks Guide](https://reactjs.org/docs/hooks-intro.html)

---

**Phase 5.0.2 Complete** ✅  
**Next**: Phase 5.0.3 Payment Processing (Stripe Integration)