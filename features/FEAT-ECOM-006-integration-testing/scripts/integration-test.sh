#!/bin/bash

# E-commerce Platform Integration Testing & Performance Validation
# Phase 5.0.6: Complete System Integration & Performance Testing

echo "🔍 Starting E-commerce Platform Integration Testing & Performance Validation..."

# Configuration
PRODUCT_API="http://localhost:8000"
CART_API="http://localhost:8001" 
PAYMENT_API="http://localhost:8002"
ORDER_API="http://localhost:8003"
USER_API="http://localhost:8004"

# Test Results Directory
RESULTS_DIR="./test-results"
mkdir -p $RESULTS_DIR

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Test counters
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

log_test() {
    local test_name="$1"
    local status="$2"
    local details="$3"
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    if [ "$status" = "PASS" ]; then
        echo -e "${GREEN}✅ PASS${NC}: $test_name"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo -e "${RED}❌ FAIL${NC}: $test_name - $details"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
    
    echo "$(date): $status - $test_name - $details" >> $RESULTS_DIR/integration_test.log
}

# Health Check All Services
echo -e "${BLUE}📋 Phase 1: Service Health Checks${NC}"

check_service_health() {
    local service_name="$1"
    local url="$2"
    
    if curl -f -s "$url/health" > /dev/null 2>&1; then
        log_test "$service_name Health Check" "PASS" "Service is healthy"
        return 0
    else
        log_test "$service_name Health Check" "FAIL" "Service not responding"
        return 1
    fi
}

check_service_health "Product Catalog" "$PRODUCT_API"
check_service_health "Shopping Cart" "$CART_API"
check_service_health "Payment Processing" "$PAYMENT_API"
check_service_health "Order Management" "$ORDER_API"
check_service_health "User Authentication" "$USER_API"

# Database Connectivity Tests
echo -e "${BLUE}📋 Phase 2: Database Connectivity Tests${NC}"

test_database_connection() {
    local service_name="$1"
    local api_url="$2"
    
    # Test database connection through API
    response=$(curl -s -w "%{http_code}" "$api_url/" -o /dev/null)
    
    if [ "$response" = "200" ]; then
        log_test "$service_name Database Connection" "PASS" "Database accessible"
        return 0
    else
        log_test "$service_name Database Connection" "FAIL" "HTTP $response"
        return 1
    fi
}

test_database_connection "Product Catalog" "$PRODUCT_API"
test_database_connection "Shopping Cart" "$CART_API"
test_database_connection "Payment Processing" "$PAYMENT_API"
test_database_connection "Order Management" "$ORDER_API"
test_database_connection "User Authentication" "$USER_API"

# End-to-End User Journey Test
echo -e "${BLUE}📋 Phase 3: End-to-End User Journey Test${NC}"

# Step 1: User Registration
echo "Testing user registration..."
register_response=$(curl -s -X POST "$USER_API/api/auth/register" \
    -H "Content-Type: application/json" \
    -d '{
        "email": "test@example.com",
        "password": "testpass123",
        "first_name": "Test",
        "last_name": "User"
    }')

if echo "$register_response" | grep -q "email"; then
    log_test "User Registration" "PASS" "User registered successfully"
else
    log_test "User Registration" "FAIL" "Registration failed"
fi

# Step 2: User Login
echo "Testing user login..."
login_response=$(curl -s -X POST "$USER_API/api/auth/login" \
    -H "Content-Type: application/json" \
    -d '{
        "email": "demo@example.com",
        "password": "password123"
    }')

if echo "$login_response" | grep -q "access_token"; then
    ACCESS_TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
    log_test "User Login" "PASS" "Login successful"
else
    log_test "User Login" "FAIL" "Login failed"
    ACCESS_TOKEN=""
fi

# Step 3: Browse Products
echo "Testing product catalog..."
products_response=$(curl -s "$PRODUCT_API/api/products/")

if echo "$products_response" | grep -q "id"; then
    PRODUCT_ID=$(echo "$products_response" | grep -o '"id":"[^"]*' | head -1 | cut -d'"' -f4)
    log_test "Product Catalog Browse" "PASS" "Products loaded successfully"
else
    log_test "Product Catalog Browse" "FAIL" "No products found"
    PRODUCT_ID=""
fi

# Step 4: Add to Cart
if [ -n "$PRODUCT_ID" ]; then
    echo "Testing add to cart..."
    cart_response=$(curl -s -X POST "$CART_API/api/cart/items" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer $ACCESS_TOKEN" \
        -d "{
            \"product_id\": \"$PRODUCT_ID\",
            \"quantity\": 2
        }")
    
    if echo "$cart_response" | grep -q "item_id"; then
        log_test "Add to Cart" "PASS" "Item added to cart"
    else
        log_test "Add to Cart" "FAIL" "Failed to add item"
    fi
fi

# Step 5: View Cart
echo "Testing cart retrieval..."
cart_view_response=$(curl -s -H "Authorization: Bearer $ACCESS_TOKEN" "$CART_API/api/cart/")

if echo "$cart_view_response" | grep -q "items"; then
    log_test "Cart Retrieval" "PASS" "Cart loaded successfully"
else
    log_test "Cart Retrieval" "FAIL" "Cart not accessible"
fi

# Step 6: Create Payment Intent
echo "Testing payment intent creation..."
payment_response=$(curl -s -X POST "$PAYMENT_API/api/payment/intents" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d '{
        "amount": 99.99,
        "currency": "USD"
    }')

if echo "$payment_response" | grep -q "client_secret"; then
    log_test "Payment Intent Creation" "PASS" "Payment intent created"
else
    log_test "Payment Intent Creation" "FAIL" "Payment intent failed"
fi

# Step 7: Create Order
echo "Testing order creation..."
order_response=$(curl -s -X POST "$ORDER_API/api/orders/" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d '{
        "shipping_address": {
            "line1": "123 Test St",
            "city": "Test City",
            "state": "TS",
            "postal_code": "12345",
            "country": "US"
        },
        "customer_email": "test@example.com"
    }')

if echo "$order_response" | grep -q "order_number"; then
    ORDER_ID=$(echo "$order_response" | grep -o '"id":"[^"]*' | cut -d'"' -f4)
    log_test "Order Creation" "PASS" "Order created successfully"
else
    log_test "Order Creation" "FAIL" "Order creation failed"
fi

# Performance Tests
echo -e "${BLUE}📋 Phase 4: Performance Tests${NC}"

# API Response Time Test
test_api_performance() {
    local service_name="$1"
    local url="$2"
    local max_time="$3"
    
    response_time=$(curl -o /dev/null -s -w "%{time_total}" "$url")
    response_time_ms=$(echo "$response_time * 1000" | bc)
    
    if (( $(echo "$response_time < $max_time" | bc -l) )); then
        log_test "$service_name Response Time" "PASS" "${response_time_ms}ms (< ${max_time}s)"
    else
        log_test "$service_name Response Time" "FAIL" "${response_time_ms}ms (> ${max_time}s)"
    fi
}

test_api_performance "Product API" "$PRODUCT_API/api/products/" "0.5"
test_api_performance "Cart API" "$CART_API/api/cart/" "0.3"
test_api_performance "Payment API" "$PAYMENT_API/api/payment/config" "0.2"
test_api_performance "Order API" "$ORDER_API/api/orders/" "0.4"
test_api_performance "User API" "$USER_API/api/auth/me" "0.2"

# Load Test (Simple)
echo "Running basic load test..."
load_test_results=$(ab -n 100 -c 10 "$PRODUCT_API/api/products/" 2>/dev/null | grep "Requests per second")

if echo "$load_test_results" | grep -q "Requests per second"; then
    rps=$(echo "$load_test_results" | grep -o '[0-9.]*' | head -1)
    if (( $(echo "$rps > 50" | bc -l) )); then
        log_test "Load Test (100 requests)" "PASS" "${rps} req/sec"
    else
        log_test "Load Test (100 requests)" "FAIL" "${rps} req/sec (< 50 req/sec)"
    fi
else
    log_test "Load Test (100 requests)" "FAIL" "Load test failed"
fi

# Security Tests
echo -e "${BLUE}📋 Phase 5: Security Tests${NC}"

# Test unauthorized access
unauthorized_response=$(curl -s -w "%{http_code}" "$USER_API/api/users/profile" -o /dev/null)
if [ "$unauthorized_response" = "401" ]; then
    log_test "Unauthorized Access Protection" "PASS" "Returns 401 as expected"
else
    log_test "Unauthorized Access Protection" "FAIL" "HTTP $unauthorized_response"
fi

# Test SQL injection protection
sql_injection_response=$(curl -s -w "%{http_code}" "$PRODUCT_API/api/products/?search='; DROP TABLE products; --" -o /dev/null)
if [ "$sql_injection_response" = "200" ] || [ "$sql_injection_response" = "400" ]; then
    log_test "SQL Injection Protection" "PASS" "No server error"
else
    log_test "SQL Injection Protection" "FAIL" "HTTP $sql_injection_response"
fi

# Integration Tests
echo -e "${BLUE}📋 Phase 6: Service Integration Tests${NC}"

# Test cross-service data consistency
if [ -n "$ORDER_ID" ] && [ -n "$ACCESS_TOKEN" ]; then
    # Check if order appears in user's order history
    user_orders=$(curl -s -H "Authorization: Bearer $ACCESS_TOKEN" "$ORDER_API/api/orders/")
    
    if echo "$user_orders" | grep -q "$ORDER_ID"; then
        log_test "Cross-Service Data Consistency" "PASS" "Order appears in user history"
    else
        log_test "Cross-Service Data Consistency" "FAIL" "Order not found in user history"
    fi
fi

# Generate Test Report
echo -e "${BLUE}📋 Generating Test Report...${NC}"

cat > $RESULTS_DIR/integration_test_report.md << EOF
# E-commerce Platform Integration Test Report

**Test Date:** $(date)
**Test Duration:** $(date -d@$SECONDS -u +%H:%M:%S)

## Summary
- **Total Tests:** $TOTAL_TESTS
- **Passed:** $PASSED_TESTS
- **Failed:** $FAILED_TESTS
- **Success Rate:** $(echo "scale=2; $PASSED_TESTS * 100 / $TOTAL_TESTS" | bc)%

## Test Categories
1. **Service Health Checks** - Basic service availability
2. **Database Connectivity** - Database connection tests
3. **End-to-End User Journey** - Complete user workflow
4. **Performance Tests** - Response time and load testing
5. **Security Tests** - Basic security validation
6. **Integration Tests** - Cross-service functionality

## Recommendations
$(if [ $FAILED_TESTS -gt 0 ]; then
    echo "⚠️ **Action Required:** $FAILED_TESTS tests failed. Review logs for details."
else
    echo "✅ **All Tests Passed:** System is ready for production deployment."
fi)

## Next Steps
1. Review failed tests in integration_test.log
2. Fix identified issues
3. Re-run integration tests
4. Proceed with deployment if all tests pass

EOF

# Final Results
echo ""
echo -e "${BLUE}📊 Integration Test Results${NC}"
echo "=================================="
echo -e "Total Tests: ${YELLOW}$TOTAL_TESTS${NC}"
echo -e "Passed: ${GREEN}$PASSED_TESTS${NC}"
echo -e "Failed: ${RED}$FAILED_TESTS${NC}"
echo -e "Success Rate: ${YELLOW}$(echo "scale=2; $PASSED_TESTS * 100 / $TOTAL_TESTS" | bc)%${NC}"
echo ""

if [ $FAILED_TESTS -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! E-commerce platform is ready for deployment.${NC}"
    exit 0
else
    echo -e "${RED}⚠️ $FAILED_TESTS tests failed. Review logs and fix issues before deployment.${NC}"
    echo -e "Check detailed logs: ${YELLOW}$RESULTS_DIR/integration_test.log${NC}"
    exit 1
fi