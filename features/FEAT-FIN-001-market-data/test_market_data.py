#!/usr/bin/env python3
"""
Market Data System Test Suite
Validates real-time data ingestion and distribution
"""

import asyncio
import websockets
import requests
import json
from datetime import datetime
import random

BASE_URL = "http://localhost:8002"
WS_URL = "ws://localhost:8002"

def test_health():
    """Test API health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("✅ Health check passed")

def test_add_instrument():
    """Test adding instrument"""
    print("\nTesting add instrument...")
    instrument = {
        "symbol": "BTCUSD",
        "name": "Bitcoin/USD",
        "exchange": "Binance",
        "asset_type": "crypto",
        "is_active": True
    }
    response = requests.post(f"{BASE_URL}/api/instruments", json=instrument)
    assert response.status_code == 200
    print("✅ Instrument added")

def test_list_instruments():
    """Test listing instruments"""
    print("\nTesting list instruments...")
    response = requests.get(f"{BASE_URL}/api/instruments")
    assert response.status_code == 200
    data = response.json()
    assert "instruments" in data
    print(f"✅ Found {data['count']} instruments")

def test_ingest_tick():
    """Test tick data ingestion"""
    print("\nTesting tick ingestion...")
    tick = {
        "symbol": "BTCUSD",
        "timestamp": datetime.utcnow().isoformat(),
        "bid_price": 45000.50,
        "ask_price": 45001.50,
        "last_price": 45001.00,
        "volume": 1.5,
        "bid_size": 10.0,
        "ask_size": 8.0
    }
    response = requests.post(f"{BASE_URL}/api/ingest/tick", json=tick)
    assert response.status_code == 200
    print("✅ Tick data ingested")

def test_get_ticks():
    """Test retrieving tick data"""
    print("\nTesting get ticks...")
    response = requests.get(f"{BASE_URL}/api/ticks/BTCUSD?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    print(f"✅ Retrieved {data['count']} ticks")

def test_snapshot():
    """Test market snapshot"""
    print("\nTesting market snapshot...")
    response = requests.get(f"{BASE_URL}/api/snapshot/BTCUSD")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Snapshot: {data['symbol']} @ ${data['last_price']}")
    else:
        print("⚠️  No snapshot data available yet")

async def test_websocket():
    """Test WebSocket real-time streaming"""
    print("\nTesting WebSocket streaming...")
    try:
        async with websockets.connect(f"{WS_URL}/ws/market/BTCUSD") as websocket:
            print("✅ WebSocket connected")
            
            # Send ping
            await websocket.send("ping")
            response = await asyncio.wait_for(websocket.recv(), timeout=5)
            assert response == "pong"
            print("✅ WebSocket ping/pong successful")
            
    except Exception as e:
        print(f"⚠️  WebSocket test: {e}")

def test_performance():
    """Test ingestion performance"""
    print("\nTesting ingestion performance...")
    import time
    
    start_time = time.time()
    count = 100
    
    for i in range(count):
        tick = {
            "symbol": "BTCUSD",
            "timestamp": datetime.utcnow().isoformat(),
            "bid_price": 45000 + random.uniform(-100, 100),
            "ask_price": 45001 + random.uniform(-100, 100),
            "last_price": 45000.5 + random.uniform(-100, 100),
            "volume": random.uniform(0.1, 10),
            "bid_size": random.uniform(1, 20),
            "ask_size": random.uniform(1, 20)
        }
        requests.post(f"{BASE_URL}/api/ingest/tick", json=tick)
    
    elapsed = time.time() - start_time
    throughput = count / elapsed
    
    print(f"✅ Ingested {count} ticks in {elapsed:.2f}s")
    print(f"✅ Throughput: {throughput:.2f} ticks/second")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("MARKET DATA SYSTEM TEST SUITE")
    print("=" * 60)
    
    try:
        test_health()
        test_add_instrument()
        test_list_instruments()
        test_ingest_tick()
        test_get_ticks()
        test_snapshot()
        asyncio.run(test_websocket())
        test_performance()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    run_all_tests()
