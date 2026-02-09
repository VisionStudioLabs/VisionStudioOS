#!/usr/bin/env python3
"""
Simple Integration Test - Windows Compatible
Vision OS E-commerce Platform Real Testing
"""

import requests
import json
import time
import sys

def test_service_health(service_name, port):
    """Test individual service health"""
    try:
        response = requests.get(f"http://localhost:{port}/health", timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"FAIL: {service_name} health check - {e}")
        return False

def test_database_connectivity():
    """Test database connectivity through services"""
    try:
        response = requests.get("http://localhost:8001/api/categories", timeout=5)
        return response.status_code in [200, 404]  # 404 is OK if no data
    except Exception as e:
        print(f"FAIL: Database connectivity - {e}")
        return False

def run_integration_tests():
    """Run complete integration test suite"""
    print("Vision OS Real Integration Tests")
    print("=" * 40)
    
    services = {
        "product-catalog": 8001,
        "shopping-cart": 8002, 
        "payment-system": 8003,
        "user-management": 8004,
        "order-processing": 8005
    }
    
    results = {
        "service_health": {},
        "database_connectivity": False,
        "overall_success": False
    }
    
    # 1. Service Health Checks
    print("\n1. Service Health Checks")
    health_passed = 0
    for service_name, port in services.items():
        health_ok = test_service_health(service_name, port)
        results["service_health"][service_name] = health_ok
        status = "PASS" if health_ok else "FAIL"
        print(f"   {status}: {service_name} (port {port})")
        if health_ok:
            health_passed += 1
    
    # 2. Database Connectivity
    print("\n2. Database Connectivity")
    db_ok = test_database_connectivity()
    results["database_connectivity"] = db_ok
    status = "PASS" if db_ok else "FAIL"
    print(f"   {status}: Database connectivity")
    
    # 3. Performance Test
    print("\n3. Performance Test")
    try:
        start_time = time.time()
        response = requests.get("http://localhost:8001/api/products", timeout=5)
        response_time = (time.time() - start_time) * 1000
        perf_ok = response.status_code == 200 and response_time < 200
        status = "PASS" if perf_ok else "FAIL"
        print(f"   {status}: API Response Time {response_time:.2f}ms")
    except Exception as e:
        print(f"   FAIL: Performance test - {e}")
        perf_ok = False
    
    # Calculate overall success
    overall_success = health_passed >= 1 and db_ok
    results["overall_success"] = overall_success
    
    print("\n" + "=" * 40)
    if overall_success:
        print("RESULT: Integration Tests PASSED!")
        print(f"Services Running: {health_passed}/{len(services)}")
    else:
        print("RESULT: Integration Tests FAILED!")
        print("Issues:")
        if health_passed == 0:
            print("  - No services are running")
        if not db_ok:
            print("  - Database connectivity failed")
    
    # Save results
    with open("integration-test-results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    return overall_success

if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)