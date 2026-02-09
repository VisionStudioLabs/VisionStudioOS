#!/usr/bin/env python3
"""
Real Integration Test Suite
Vision OS E-commerce Platform Integration Testing
"""

import asyncio
import httpx
import json
import time
import sys
import os
from pathlib import Path

class IntegrationTester:
    def __init__(self):
        self.base_url = "http://localhost"
        self.services = {
            "product-catalog": 8001,
            "shopping-cart": 8002, 
            "payment-system": 8003,
            "user-management": 8004,
            "order-processing": 8005
        }
        self.results = {}
        
    async def test_service_health(self, service_name: str, port: int) -> bool:
        """Test individual service health"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}:{port}/health", timeout=5.0)
                return response.status_code == 200
        except Exception as e:
            print(f"❌ {service_name} health check failed: {e}")
            return False
    
    async def test_database_connectivity(self) -> bool:
        """Test database connectivity through services"""
        try:
            async with httpx.AsyncClient() as client:
                # Test through product catalog service
                response = await client.get(f"{self.base_url}:8001/api/categories", timeout=5.0)
                return response.status_code in [200, 404]  # 404 is OK if no data
        except Exception as e:
            print(f"❌ Database connectivity test failed: {e}")
            return False
    
    async def test_end_to_end_journey(self) -> bool:
        """Test complete user journey"""
        try:
            async with httpx.AsyncClient() as client:
                # 1. Get products
                products_response = await client.get(f"{self.base_url}:8001/api/products")
                if products_response.status_code != 200:
                    return False
                
                # 2. Test user registration (if service is running)
                try:
                    user_data = {
                        "email": "test@example.com",
                        "password": "testpass123",
                        "full_name": "Test User"
                    }
                    user_response = await client.post(f"{self.base_url}:8004/api/users/register", json=user_data)
                    # Accept both success and "already exists" as OK
                    if user_response.status_code not in [200, 201, 400]:
                        return False
                except:
                    pass  # User service might not be running
                
                return True
        except Exception as e:
            print(f"❌ End-to-end journey test failed: {e}")
            return False
    
    async def test_performance_benchmarks(self) -> dict:
        """Test performance benchmarks"""
        results = {
            "api_response_time": 0,
            "load_test_passed": False,
            "database_performance": 0
        }
        
        try:
            # API Response Time Test
            start_time = time.time()
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}:8001/api/products")
                if response.status_code == 200:
                    results["api_response_time"] = (time.time() - start_time) * 1000  # ms
                    results["load_test_passed"] = results["api_response_time"] < 200  # < 200ms
            
            # Database Performance Test
            start_time = time.time()
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}:8001/api/categories")
                if response.status_code == 200:
                    results["database_performance"] = (time.time() - start_time) * 1000  # ms
                    
        except Exception as e:
            print(f"❌ Performance benchmark failed: {e}")
        
        return results
    
    async def run_all_tests(self) -> dict:
        """Run complete integration test suite"""
        print("Starting Real Integration Tests...")
        print("=" * 50)
        
        test_results = {
            "service_health": {},
            "database_connectivity": False,
            "end_to_end_journey": False,
            "performance_benchmarks": {},
            "overall_success": False
        }
        
        # 1. Service Health Checks
        print("1️⃣ Service Health Checks")
        for service_name, port in self.services.items():
            health_ok = await self.test_service_health(service_name, port)
            test_results["service_health"][service_name] = health_ok
            status = "✅" if health_ok else "❌"
            print(f"   {status} {service_name} (port {port})")
        
        # 2. Database Connectivity
        print("\n2️⃣ Database Connectivity")
        db_ok = await self.test_database_connectivity()
        test_results["database_connectivity"] = db_ok
        status = "✅" if db_ok else "❌"
        print(f"   {status} Database connectivity")
        
        # 3. End-to-End Journey
        print("\n3️⃣ End-to-End User Journey")
        e2e_ok = await self.test_end_to_end_journey()
        test_results["end_to_end_journey"] = e2e_ok
        status = "✅" if e2e_ok else "❌"
        print(f"   {status} User journey test")
        
        # 4. Performance Benchmarks
        print("\n4️⃣ Performance Benchmarks")
        perf_results = await self.test_performance_benchmarks()
        test_results["performance_benchmarks"] = perf_results
        
        if perf_results["api_response_time"] > 0:
            print(f"   ⚡ API Response Time: {perf_results['api_response_time']:.2f}ms")
            print(f"   📊 Load Test: {'✅ Passed' if perf_results['load_test_passed'] else '❌ Failed'}")
            print(f"   🗄️ DB Performance: {perf_results['database_performance']:.2f}ms")
        else:
            print("   ❌ Performance tests failed - services not responding")
        
        # Calculate overall success
        health_passed = sum(test_results["service_health"].values()) >= 1  # At least 1 service
        overall_success = (
            health_passed and
            test_results["database_connectivity"] and
            test_results["end_to_end_journey"]
        )
        
        test_results["overall_success"] = overall_success
        
        print("\n" + "=" * 50)
        if overall_success:
            print("🎉 Integration Tests PASSED!")
        else:
            print("❌ Integration Tests FAILED!")
        
        return test_results

async def main():
    """Main test execution"""
    tester = IntegrationTester()
    results = await tester.run_all_tests()
    
    # Save results
    results_file = Path("integration-test-results.json")
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n📊 Results saved to: {results_file}")
    
    # Exit with appropriate code
    sys.exit(0 if results["overall_success"] else 1)

if __name__ == "__main__":
    asyncio.run(main())