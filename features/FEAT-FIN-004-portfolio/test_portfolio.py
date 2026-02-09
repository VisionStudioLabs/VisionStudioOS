#!/usr/bin/env python3
"""
Portfolio Management Test Suite
Validates portfolio tracking and P&L
"""

import requests

BASE_URL = "http://localhost:8005"

def test_health():
    """Test API health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    print("✅ Health check passed")

def test_get_portfolio():
    """Test getting portfolio summary"""
    print("\nTesting get portfolio...")
    response = requests.get(f"{BASE_URL}/api/portfolio/user-001")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Portfolio value: ${data['total_value']}")

def test_get_positions():
    """Test getting positions"""
    print("\nTesting get positions...")
    response = requests.get(f"{BASE_URL}/api/portfolio/user-001/positions")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Found {len(data)} positions")

def test_update_position():
    """Test updating position"""
    print("\nTesting update position...")
    response = requests.post(
        f"{BASE_URL}/api/portfolio/user-001/update",
        params={
            "symbol": "BTCUSD",
            "quantity": 1.0,
            "price": 45000.0
        }
    )
    assert response.status_code == 200
    print("✅ Position updated")

def test_get_pnl():
    """Test getting P&L"""
    print("\nTesting get P&L...")
    response = requests.get(f"{BASE_URL}/api/portfolio/user-001/pnl")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Total P&L: ${data['total_pnl']}")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("PORTFOLIO MANAGEMENT TEST SUITE")
    print("=" * 60)
    
    try:
        test_health()
        test_get_portfolio()
        test_update_position()
        test_get_positions()
        test_get_pnl()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    run_all_tests()
