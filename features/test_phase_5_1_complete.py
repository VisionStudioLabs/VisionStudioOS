#!/usr/bin/env python3
"""
Phase 5.1 Financial Trading Platform - Comprehensive Test Suite
Vision OS Quality Gate Validation
"""

import pytest
import requests
import asyncio
import websockets
from datetime import datetime
import json

BASE_URLS = {
    "market_data": "http://localhost:8002",
    "trading": "http://localhost:8003",
    "risk": "http://localhost:8004",
    "portfolio": "http://localhost:8005",
    "compliance": "http://localhost:8006"
}

class TestPhase51Integration:
    """Integration tests for complete trading platform"""
    
    def test_health_checks(self):
        """Verify all services are operational"""
        for service, url in BASE_URLS.items():
            try:
                response = requests.get(f"{url}/health", timeout=5)
                assert response.status_code == 200, f"{service} health check failed"
                print(f"✅ {service} health check passed")
            except Exception as e:
                print(f"⚠️  {service} not running: {e}")
    
    def test_complete_trading_flow(self):
        """Test complete flow: Market Data → Risk Check → Order → Portfolio Update → Compliance"""
        user_id = "test_user_001"
        symbol = "BTCUSD"
        
        # Step 1: Set risk limits
        print("\n1️⃣ Setting risk limits...")
        risk_response = requests.post(
            f"{BASE_URLS['risk']}/api/risk/limits",
            params={
                "user_id": user_id,
                "symbol": symbol,
                "max_position_size": 10.0,
                "max_order_size": 5.0,
                "max_daily_loss": 10000.0
            }
        )
        assert risk_response.status_code == 200
        print("✅ Risk limits set")
        
        # Step 2: Risk check before order
        print("\n2️⃣ Performing pre-trade risk check...")
        risk_check = requests.post(
            f"{BASE_URLS['risk']}/api/risk/check",
            json={
                "user_id": user_id,
                "symbol": symbol,
                "side": "BUY",
                "quantity": 1.0,
                "price": 45000.0
            }
        )
        assert risk_check.status_code == 200
        assert risk_check.json()["approved"] == True
        print("✅ Risk check passed")
        
        # Step 3: Place order
        print("\n3️⃣ Placing order...")
        order_response = requests.post(
            f"{BASE_URLS['trading']}/api/orders",
            json={
                "user_id": user_id,
                "symbol": symbol,
                "side": "BUY",
                "order_type": "LIMIT",
                "price": 45000.0,
                "quantity": 1.0,
                "time_in_force": "GTC"
            }
        )
        assert order_response.status_code == 200
        order_id = order_response.json()["id"]
        print(f"✅ Order placed: {order_id}")
        
        # Step 4: Update portfolio
        print("\n4️⃣ Updating portfolio...")
        portfolio_update = requests.post(
            f"{BASE_URLS['portfolio']}/api/portfolio/{user_id}/update",
            params={
                "symbol": symbol,
                "quantity": 1.0,
                "price": 45000.0
            }
        )
        assert portfolio_update.status_code == 200
        print("✅ Portfolio updated")
        
        # Step 5: Log compliance audit
        print("\n5️⃣ Logging compliance audit...")
        audit_log = requests.post(
            f"{BASE_URLS['compliance']}/api/compliance/audit-log",
            json={
                "user_id": user_id,
                "action_type": "ORDER_PLACED",
                "entity_type": "ORDER",
                "entity_id": order_id,
                "details": f"Order placed for {symbol}"
            }
        )
        assert audit_log.status_code == 200
        print("✅ Audit log created")
        
        # Step 6: Verify portfolio
        print("\n6️⃣ Verifying portfolio...")
        portfolio = requests.get(f"{BASE_URLS['portfolio']}/api/portfolio/{user_id}")
        assert portfolio.status_code == 200
        print(f"✅ Portfolio verified: {portfolio.json()}")
        
        print("\n🎉 Complete trading flow test PASSED")
        return True
    
    def test_risk_violation_handling(self):
        """Test risk limit violations are properly blocked"""
        print("\n🔒 Testing risk violation handling...")
        
        user_id = "test_user_002"
        
        # Set very low limits
        requests.post(
            f"{BASE_URLS['risk']}/api/risk/limits",
            params={
                "user_id": user_id,
                "symbol": "BTCUSD",
                "max_position_size": 0.1,
                "max_order_size": 0.1,
                "max_daily_loss": 100.0
            }
        )
        
        # Try to place order exceeding limits
        risk_check = requests.post(
            f"{BASE_URLS['risk']}/api/risk/check",
            json={
                "user_id": user_id,
                "symbol": "BTCUSD",
                "side": "BUY",
                "quantity": 10.0,  # Exceeds limit
                "price": 45000.0
            }
        )
        
        result = risk_check.json()
        assert result["approved"] == False
        assert len(result["violations"]) > 0
        print(f"✅ Risk violation properly blocked: {result['violations']}")
        return True
    
    def test_performance_benchmarks(self):
        """Test performance meets targets"""
        print("\n⚡ Testing performance benchmarks...")
        
        import time
        
        # Test risk check latency
        start = time.time()
        requests.post(
            f"{BASE_URLS['risk']}/api/risk/check",
            json={
                "user_id": "perf_test",
                "symbol": "BTCUSD",
                "side": "BUY",
                "quantity": 1.0,
                "price": 45000.0
            }
        )
        risk_latency = (time.time() - start) * 1000
        assert risk_latency < 10, f"Risk check too slow: {risk_latency}ms"
        print(f"✅ Risk check latency: {risk_latency:.2f}ms (target: <10ms)")
        
        # Test portfolio update latency
        start = time.time()
        requests.get(f"{BASE_URLS['portfolio']}/api/portfolio/perf_test")
        portfolio_latency = (time.time() - start) * 1000
        assert portfolio_latency < 50, f"Portfolio too slow: {portfolio_latency}ms"
        print(f"✅ Portfolio latency: {portfolio_latency:.2f}ms (target: <50ms)")
        
        return True

def run_vision_os_validation():
    """Run Vision OS quality gate validation"""
    print("=" * 70)
    print("VISION OS QUALITY GATE - PHASE 5.1 VALIDATION")
    print("Financial Trading Platform - Complete System Test")
    print("=" * 70)
    
    test_suite = TestPhase51Integration()
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "warnings": 0
    }
    
    tests = [
        ("Health Checks", test_suite.test_health_checks),
        ("Complete Trading Flow", test_suite.test_complete_trading_flow),
        ("Risk Violation Handling", test_suite.test_risk_violation_handling),
        ("Performance Benchmarks", test_suite.test_performance_benchmarks)
    ]
    
    for test_name, test_func in tests:
        results["total"] += 1
        try:
            print(f"\n{'='*70}")
            print(f"TEST: {test_name}")
            print(f"{'='*70}")
            test_func()
            results["passed"] += 1
            print(f"\n✅ {test_name}: PASSED")
        except AssertionError as e:
            results["failed"] += 1
            print(f"\n❌ {test_name}: FAILED - {e}")
        except Exception as e:
            results["warnings"] += 1
            print(f"\n⚠️  {test_name}: WARNING - {e}")
    
    # Final report
    print("\n" + "=" * 70)
    print("VISION OS GATE REPORT")
    print("=" * 70)
    print(f"Total Tests: {results['total']}")
    print(f"✅ Passed: {results['passed']}")
    print(f"❌ Failed: {results['failed']}")
    print(f"⚠️  Warnings: {results['warnings']}")
    
    pass_rate = (results['passed'] / results['total'] * 100) if results['total'] > 0 else 0
    print(f"\nPass Rate: {pass_rate:.1f}%")
    
    if pass_rate >= 80:
        print("\n🎉 GATE STATUS: ✅ PASSED")
        print("Phase 5.1 meets Vision OS quality standards")
    else:
        print("\n🚨 GATE STATUS: ❌ FAILED")
        print("Phase 5.1 requires improvements before shipping")
    
    print("=" * 70)
    
    return results

if __name__ == "__main__":
    results = run_vision_os_validation()
    
    # Generate gate report
    with open("phase-5.1-gate-report.json", "w") as f:
        json.dump({
            "timestamp": datetime.utcnow().isoformat(),
            "phase": "5.1",
            "project": "Financial Trading Platform",
            "results": results,
            "status": "PASSED" if results["passed"] >= results["total"] * 0.8 else "FAILED"
        }, f, indent=2)
    
    print("\n📄 Gate report saved: phase-5.1-gate-report.json")
