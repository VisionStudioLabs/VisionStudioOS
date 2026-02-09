#!/usr/bin/env python3
"""
Trading Engine Test Suite
Validates order matching and execution
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8003"

def test_health():
    """Test API health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("✅ Health check passed")

def test_place_limit_order():
    """Test placing limit order"""
    print("\nTesting place limit order...")
    order = {
        "user_id": "user-001",
        "symbol": "BTCUSD",
        "side": "BUY",
        "order_type": "LIMIT",
        "price": 45000.0,
        "quantity": 1.0,
        "time_in_force": "GTC"
    }
    response = requests.post(f"{BASE_URL}/api/orders", json=order)
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "BTCUSD"
    print(f"✅ Order placed: {data['id']}")
    return data["id"]

def test_place_market_order():
    """Test placing market order"""
    print("\nTesting place market order...")
    order = {
        "user_id": "user-002",
        "symbol": "BTCUSD",
        "side": "SELL",
        "order_type": "MARKET",
        "quantity": 0.5
    }
    response = requests.post(f"{BASE_URL}/api/orders", json=order)
    assert response.status_code == 200
    print("✅ Market order placed")

def test_get_order(order_id):
    """Test retrieving order"""
    print(f"\nTesting get order {order_id}...")
    response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == order_id
    print(f"✅ Order retrieved: {data['status']}")

def test_orderbook():
    """Test orderbook depth"""
    print("\nTesting orderbook...")
    response = requests.get(f"{BASE_URL}/api/orderbook/BTCUSD?levels=5")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Orderbook: {len(data.get('bids', []))} bids, {len(data.get('asks', []))} asks")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("TRADING ENGINE TEST SUITE")
    print("=" * 60)
    
    try:
        test_health()
        order_id = test_place_limit_order()
        test_place_market_order()
        test_get_order(order_id)
        test_orderbook()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    run_all_tests()
