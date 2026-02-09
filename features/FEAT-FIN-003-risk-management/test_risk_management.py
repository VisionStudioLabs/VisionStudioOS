#!/usr/bin/env python3
"""
Risk Management System Test Suite
Validates risk checks and limits
"""

import requests
import json

BASE_URL = "http://localhost:8004"

def test_health():
    """Test API health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    print("✅ Health check passed")

def test_set_risk_limit():
    """Test setting risk limits"""
    print("\nTesting set risk limit...")
    response = requests.post(
        f"{BASE_URL}/api/risk/limits",
        params={
            "user_id": "user-001",
            "symbol": "BTCUSD",
            "max_position_size": 10.0,
            "max_order_size": 5.0,
            "max_daily_loss": 10000.0
        }
    )
    assert response.status_code == 200
    print("✅ Risk limit set")

def test_risk_check():
    """Test pre-trade risk check"""
    print("\nTesting risk check...")
    check = {
        "user_id": "user-001",
        "symbol": "BTCUSD",
        "side": "BUY",
        "quantity": 1.0,
        "price": 45000.0
    }
    response = requests.post(f"{BASE_URL}/api/risk/check", json=check)
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Risk check: {'APPROVED' if data['approved'] else 'REJECTED'}")

def test_get_violations():
    """Test getting risk violations"""
    print("\nTesting get violations...")
    response = requests.get(f"{BASE_URL}/api/risk/violations/user-001")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Found {data['count']} violations")

def test_circuit_breaker():
    """Test circuit breaker"""
    print("\nTesting circuit breaker...")
    response = requests.post(
        f"{BASE_URL}/api/risk/circuit-breaker",
        params={
            "symbol": "BTCUSD",
            "trigger_type": "VOLATILITY",
            "threshold_value": 5.0,
            "duration_seconds": 300
        }
    )
    assert response.status_code == 200
    print("✅ Circuit breaker triggered")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("RISK MANAGEMENT TEST SUITE")
    print("=" * 60)
    
    try:
        test_health()
        test_set_risk_limit()
        test_risk_check()
        test_get_violations()
        test_circuit_breaker()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    run_all_tests()
