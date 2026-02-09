#!/usr/bin/env python3
import asyncio
import aiohttp
import time
from typing import Dict, List

class EnhancedIntegrationTester:
    def __init__(self):
        self.services = {
            "product-catalog": 8001,
            "shopping-cart": 8002,
            "payment-system": 8003,
            "user-management": 8004,
            "order-processing": 8005
        }
        self.results = {}
    
    async def test_service_health_concurrent(self):
        """Test all services concurrently"""
        async with aiohttp.ClientSession() as session:
            tasks = []
            for service, port in self.services.items():
                task = self.test_single_service(session, service, port)
                tasks.append(task)
            
            results = await asyncio.gather(*tasks)
            return dict(zip(self.services.keys(), results))
    
    async def test_single_service(self, session, service, port):
        """Test individual service with performance metrics"""
        start_time = time.time()
        try:
            async with session.get(f"http://localhost:{port}/health", timeout=2) as response:
                response_time = (time.time() - start_time) * 1000
                if response.status == 200:
                    data = await response.json()
                    return {
                        "status": "HEALTHY",
                        "response_time": response_time,
                        "performance": "EXCELLENT" if response_time < 50 else "GOOD"
                    }
        except Exception as e:
            return {"status": "DOWN", "error": str(e)}
    
    async def test_service_integration_flow(self):
        """Test complete service integration flow"""
        async with aiohttp.ClientSession() as session:
            # Test product -> cart -> payment -> order flow
            flow_results = {}
            
            # 1. Get product
            try:
                async with session.get("http://localhost:8001/api/products") as resp:
                    flow_results["product_fetch"] = resp.status == 200
            except:
                flow_results["product_fetch"] = False
            
            # 2. Add to cart
            try:
                async with session.post("http://localhost:8002/api/cart", 
                                      json={"product_id": 1, "quantity": 1}) as resp:
                    flow_results["cart_add"] = resp.status in [200, 201]
            except:
                flow_results["cart_add"] = False
            
            # 3. Process payment
            try:
                async with session.post("http://localhost:8003/api/payment",
                                      json={"amount": 100, "method": "card"}) as resp:
                    flow_results["payment_process"] = resp.status in [200, 201]
            except:
                flow_results["payment_process"] = False
            
            return flow_results
    
    async def run_enhanced_integration_tests(self):
        """Run all enhanced integration tests"""
        print("Enhanced Integration Testing Started")
        
        # Concurrent health checks
        health_results = await self.test_service_health_concurrent()
        
        # Integration flow test
        flow_results = await self.test_service_integration_flow()
        
        # Calculate scores
        healthy_services = sum(1 for r in health_results.values() if r.get("status") == "HEALTHY")
        service_score = (healthy_services / len(self.services)) * 100
        
        flow_success = sum(1 for r in flow_results.values() if r)
        flow_score = (flow_success / len(flow_results)) * 100
        
        overall_score = (service_score + flow_score) / 2
        
        print(f"Service Health: {healthy_services}/{len(self.services)} ({service_score:.1f}%)")
        print(f"Integration Flow: {flow_success}/{len(flow_results)} ({flow_score:.1f}%)")
        print(f"Overall Integration Score: {overall_score:.1f}%")
        
        return overall_score >= 95

async def main():
    tester = EnhancedIntegrationTester()
    return await tester.run_enhanced_integration_tests()

if __name__ == "__main__":
    asyncio.run(main())
