#!/bin/bash

# E-commerce Platform Integrated Deployment
# Phase 5.0.6: Production-Ready Deployment

echo "🚀 Starting E-commerce Platform Integrated Deployment..."

# Configuration
COMPOSE_PROJECT_NAME="ecommerce-platform"
NETWORK_NAME="ecommerce-network"
POSTGRES_PASSWORD="$(openssl rand -base64 32)"
JWT_SECRET="$(openssl rand -base64 32)"
STRIPE_SECRET_KEY="${STRIPE_SECRET_KEY:-sk_test_default}"

# Create deployment directory
DEPLOY_DIR="./deployment"
mkdir -p $DEPLOY_DIR

# Generate integrated docker-compose.yml
cat > $DEPLOY_DIR/docker-compose.yml << 'EOF'
version: '3.8'

networks:
  ecommerce-network:
    driver: bridge

volumes:
  postgres_data:
  redis_data:

services:
  # PostgreSQL Database (Shared)
  postgres:
    image: postgres:15
    container_name: ecommerce-postgres
    environment:
      POSTGRES_DB: ecommerce_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ../features/FEAT-ECOM-001-product-catalog/database/schema.sql:/docker-entrypoint-initdb.d/01-products.sql
      - ../features/FEAT-ECOM-002-shopping-cart/database/schema.sql:/docker-entrypoint-initdb.d/02-cart.sql
      - ../features/FEAT-ECOM-003-payment-system/database/schema.sql:/docker-entrypoint-initdb.d/03-payment.sql
      - ../features/FEAT-ECOM-005-order-processing/database/schema.sql:/docker-entrypoint-initdb.d/04-orders.sql
      - ../features/FEAT-ECOM-004-user-management/database/schema.sql:/docker-entrypoint-initdb.d/05-users.sql
    networks:
      - ecommerce-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis (Shared)
  redis:
    image: redis:7-alpine
    container_name: ecommerce-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - ecommerce-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Product Catalog API
  product-api:
    build:
      context: ../features/FEAT-ECOM-001-product-catalog/backend
    container_name: ecommerce-product-api
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD}@postgres:5432/ecommerce_db
      REDIS_URL: redis://redis:6379/0
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Shopping Cart API
  cart-api:
    build:
      context: ../features/FEAT-ECOM-002-shopping-cart/backend
    container_name: ecommerce-cart-api
    ports:
      - "8001:8001"
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD}@postgres:5432/ecommerce_db
      REDIS_URL: redis://redis:6379/1
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Payment API
  payment-api:
    build:
      context: ../features/FEAT-ECOM-003-payment-system/backend
    container_name: ecommerce-payment-api
    ports:
      - "8002:8002"
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD}@postgres:5432/ecommerce_db
      STRIPE_SECRET_KEY: ${STRIPE_SECRET_KEY}
      STRIPE_PUBLISHABLE_KEY: ${STRIPE_PUBLISHABLE_KEY:-pk_test_default}
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Order Management API
  order-api:
    build:
      context: ../features/FEAT-ECOM-005-order-processing/backend
    container_name: ecommerce-order-api
    ports:
      - "8003:8003"
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD}@postgres:5432/ecommerce_db
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - ecommerce-network
    restart: unless-stopped

  # User Management API
  user-api:
    build:
      context: ../features/FEAT-ECOM-004-user-management/backend
    container_name: ecommerce-user-api
    ports:
      - "8004:8004"
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD}@postgres:5432/ecommerce_db
      JWT_SECRET_KEY: ${JWT_SECRET}
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Frontend (Integrated)
  frontend:
    build:
      context: ./frontend
    container_name: ecommerce-frontend
    ports:
      - "3000:3000"
    environment:
      REACT_APP_PRODUCT_API_URL: http://localhost:8000
      REACT_APP_CART_API_URL: http://localhost:8001
      REACT_APP_PAYMENT_API_URL: http://localhost:8002
      REACT_APP_ORDER_API_URL: http://localhost:8003
      REACT_APP_USER_API_URL: http://localhost:8004
      REACT_APP_STRIPE_PUBLISHABLE_KEY: ${STRIPE_PUBLISHABLE_KEY:-pk_test_default}
    depends_on:
      - product-api
      - cart-api
      - payment-api
      - order-api
      - user-api
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Nginx Reverse Proxy
  nginx:
    image: nginx:alpine
    container_name: ecommerce-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - frontend
      - product-api
      - cart-api
      - payment-api
      - order-api
      - user-api
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Monitoring - Prometheus
  prometheus:
    image: prom/prometheus:latest
    container_name: ecommerce-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml:ro
    networks:
      - ecommerce-network
    restart: unless-stopped

  # Monitoring - Grafana
  grafana:
    image: grafana/grafana:latest
    container_name: ecommerce-grafana
    ports:
      - "3001:3000"
    environment:
      GF_SECURITY_ADMIN_PASSWORD: admin123
    volumes:
      - ./monitoring/grafana:/var/lib/grafana
    networks:
      - ecommerce-network
    restart: unless-stopped
EOF

# Generate Nginx configuration
mkdir -p $DEPLOY_DIR
cat > $DEPLOY_DIR/nginx.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    upstream frontend {
        server frontend:3000;
    }
    
    upstream product-api {
        server product-api:8000;
    }
    
    upstream cart-api {
        server cart-api:8001;
    }
    
    upstream payment-api {
        server payment-api:8002;
    }
    
    upstream order-api {
        server order-api:8003;
    }
    
    upstream user-api {
        server user-api:8004;
    }

    server {
        listen 80;
        server_name localhost;

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # API Routes
        location /api/products/ {
            proxy_pass http://product-api/api/products/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location /api/cart/ {
            proxy_pass http://cart-api/api/cart/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location /api/payment/ {
            proxy_pass http://payment-api/api/payment/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location /api/orders/ {
            proxy_pass http://order-api/api/orders/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location /api/auth/ {
            proxy_pass http://user-api/api/auth/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location /api/users/ {
            proxy_pass http://user-api/api/users/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
EOF

# Generate monitoring configuration
mkdir -p $DEPLOY_DIR/monitoring
cat > $DEPLOY_DIR/monitoring/prometheus.yml << 'EOF'
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'ecommerce-apis'
    static_configs:
      - targets: 
        - 'product-api:8000'
        - 'cart-api:8001'
        - 'payment-api:8002'
        - 'order-api:8003'
        - 'user-api:8004'
EOF

# Generate integrated frontend
mkdir -p $DEPLOY_DIR/frontend/src
cat > $DEPLOY_DIR/frontend/package.json << 'EOF'
{
  "name": "ecommerce-platform-frontend",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "@stripe/react-stripe-js": "^2.4.0",
    "@stripe/stripe-js": "^2.4.0",
    "axios": "^1.6.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.8.0",
    "react-scripts": "5.0.1"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "browserslist": {
    "production": [">0.2%", "not dead", "not op_mini all"],
    "development": ["last 1 chrome version", "last 1 firefox version", "last 1 safari version"]
  }
}
EOF

cat > $DEPLOY_DIR/frontend/Dockerfile << 'EOF'
FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=0 /app/build /usr/share/nginx/html
EXPOSE 3000
CMD ["nginx", "-g", "daemon off;"]
EOF

# Generate environment file
cat > $DEPLOY_DIR/.env << EOF
COMPOSE_PROJECT_NAME=$COMPOSE_PROJECT_NAME
POSTGRES_PASSWORD=$POSTGRES_PASSWORD
JWT_SECRET=$JWT_SECRET
STRIPE_SECRET_KEY=$STRIPE_SECRET_KEY
STRIPE_PUBLISHABLE_KEY=${STRIPE_PUBLISHABLE_KEY:-pk_test_default}
EOF

# Generate deployment script
cat > $DEPLOY_DIR/deploy.sh << 'EOF'
#!/bin/bash

echo "🚀 Deploying E-commerce Platform..."

# Load environment variables
source .env

# Build and start services
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 60

# Health check
echo "🔍 Running health checks..."
services=("product-api:8000" "cart-api:8001" "payment-api:8002" "order-api:8003" "user-api:8004")

for service in "${services[@]}"; do
    if curl -f "http://localhost:${service#*:}/health" > /dev/null 2>&1; then
        echo "✅ $service is healthy"
    else
        echo "❌ $service is not responding"
    fi
done

echo ""
echo "🎉 E-commerce Platform Deployed!"
echo ""
echo "📍 Access Points:"
echo "   • Frontend: http://localhost"
echo "   • Product API: http://localhost:8000"
echo "   • Cart API: http://localhost:8001"
echo "   • Payment API: http://localhost:8002"
echo "   • Order API: http://localhost:8003"
echo "   • User API: http://localhost:8004"
echo "   • Monitoring: http://localhost:3001 (admin/admin123)"
echo ""
EOF

chmod +x $DEPLOY_DIR/deploy.sh

# Generate production checklist
cat > $DEPLOY_DIR/production-checklist.md << 'EOF'
# E-commerce Platform Production Checklist

## Security
- [ ] Change default passwords
- [ ] Configure SSL certificates
- [ ] Set up proper CORS origins
- [ ] Enable rate limiting
- [ ] Configure firewall rules
- [ ] Set up backup encryption

## Performance
- [ ] Configure database connection pooling
- [ ] Set up Redis clustering
- [ ] Configure CDN for static assets
- [ ] Enable gzip compression
- [ ] Set up database indexing
- [ ] Configure caching strategies

## Monitoring
- [ ] Set up log aggregation
- [ ] Configure alerting rules
- [ ] Set up uptime monitoring
- [ ] Configure performance monitoring
- [ ] Set up error tracking
- [ ] Configure backup monitoring

## Compliance
- [ ] GDPR compliance review
- [ ] PCI DSS compliance (for payments)
- [ ] Data retention policies
- [ ] Privacy policy implementation
- [ ] Terms of service
- [ ] Cookie consent

## Deployment
- [ ] Set up CI/CD pipeline
- [ ] Configure staging environment
- [ ] Set up blue-green deployment
- [ ] Configure rollback procedures
- [ ] Set up database migrations
- [ ] Configure environment variables
EOF

echo "✅ E-commerce Platform deployment configuration generated!"
echo ""
echo "📁 Generated files:"
echo "   • $DEPLOY_DIR/docker-compose.yml"
echo "   • $DEPLOY_DIR/nginx.conf"
echo "   • $DEPLOY_DIR/.env"
echo "   • $DEPLOY_DIR/deploy.sh"
echo "   • $DEPLOY_DIR/production-checklist.md"
echo ""
echo "🚀 To deploy:"
echo "   cd $DEPLOY_DIR"
echo "   ./deploy.sh"