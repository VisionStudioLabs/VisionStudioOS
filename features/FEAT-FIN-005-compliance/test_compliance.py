#!/usr/bin/env python3
"""
Compliance System Test Suite
Validates audit logs and regulatory reporting
"""

import requests
from datetime import datetime

BASE_URL = "http://localhost:8006"

def test_health():
    """Test API health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    print("✅ Health check passed")

def test_create_audit_log():
    """Test creating audit log"""
    print("\nTesting create audit log...")
    log = {
        "user_id": "user-001",
        "action_type": "ORDER_PLACED",
        "entity_type": "ORDER",
        "entity_id": "order-123",
        "details": "Placed buy order for BTCUSD"
    }
    response = requests.post(f"{BASE_URL}/api/compliance/audit-log", json=log)
    assert response.status_code == 200
    print("✅ Audit log created")

def test_get_audit_logs():
    """Test getting audit logs"""
    print("\nTesting get audit logs...")
    response = requests.get(f"{BASE_URL}/api/compliance/audit-logs/user-001?days=30")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Found {data['count']} audit logs")

def test_compliance_check():
    """Test compliance check"""
    print("\nTesting compliance check...")
    check = {
        "check_type": "KYC",
        "entity_type": "USER",
        "entity_id": "user-001"
    }
    response = requests.post(f"{BASE_URL}/api/compliance/check", json=check)
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Compliance check: {'PASSED' if data['passed'] else 'FAILED'}")

def test_create_trade_report():
    """Test creating trade report"""
    print("\nTesting create trade report...")
    response = requests.post(
        f"{BASE_URL}/api/compliance/trade-report",
        params={
            "trade_id": "trade-123",
            "report_type": "EMIR",
            "regulatory_body": "ESMA"
        }
    )
    assert response.status_code == 200
    print("✅ Trade report created")

def test_get_filings():
    """Test getting regulatory filings"""
    print("\nTesting get filings...")
    response = requests.get(f"{BASE_URL}/api/compliance/filings")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ Found {data['count']} filings")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("COMPLIANCE SYSTEM TEST SUITE")
    print("=" * 60)
    
    try:
        test_health()
        test_create_audit_log()
        test_get_audit_logs()
        test_compliance_check()
        test_create_trade_report()
        test_get_filings()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    run_all_tests()
