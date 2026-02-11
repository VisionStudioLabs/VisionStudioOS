#!/usr/bin/env python3
"""
Mandatory Unit Test Generator
Zero Tolerance: Must Pass or Pipeline Fails
"""

import sys
import json
from pathlib import Path

class MandatoryUnitTestGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.context_file = self.feature_dir / "context.analysis.json"
        self.backend_dir = self.feature_dir / "code" / "backend"
        self.tests_dir = self.feature_dir / "tests"
        
    def generate_and_run(self):
        """Generate context-aware unit tests and run them"""
        self.tests_dir.mkdir(exist_ok=True)
        
        # Load context
        context = self._load_context()
        
        # Generate domain-specific tests
        if context["domain"] == "ai_ml":
            self._generate_ml_tests()
        elif context["domain"] == "fintech":
            self._generate_fintech_tests()
        else:
            self._generate_generic_tests()
        
        # Run tests - MUST PASS
        return self._run_tests()
    
    def _load_context(self):
        if self.context_file.exists():
            return json.loads(self.context_file.read_text())
        return {"domain": "generic"}
    
    def _generate_ml_tests(self):
        """Generate ML-specific unit tests"""
        test_code = '''
import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "code" / "backend"))

def test_ml_endpoints_exist():
    """Test ML endpoints are defined"""
    from main import app
    routes = [route.path for route in app.routes]
    assert "/data/ingest" in routes
    assert "/models/train" in routes
    assert "/models/predict" in routes

def test_ml_models_structure():
    """Test ML request models are properly defined"""
    from main import DataIngestionRequest, ModelTrainingRequest, PredictionRequest
    
    # Test DataIngestionRequest
    request = DataIngestionRequest(
        data_source="test", 
        format="csv", 
        schema={"col1": "int"}
    )
    assert request.data_source == "test"
    
    # Test ModelTrainingRequest
    train_req = ModelTrainingRequest(
        dataset_id="ds_123",
        model_type="regression",
        hyperparameters={"lr": 0.01}
    )
    assert train_req.dataset_id == "ds_123"

def test_ml_dependencies():
    """Test ML dependencies are importable"""
    try:
        import mlflow
        import pandas as pd
        import numpy as np
        assert True
    except ImportError as e:
        pytest.fail(f"ML dependency missing: {e}")

def test_prediction_response_format():
    """Test prediction response has required fields"""
    from main import app
    from fastapi.testclient import TestClient
    
    client = TestClient(app)
    response = client.post("/models/predict", json={
        "model_id": "test_model",
        "features": [1.0, 2.0, 3.0]
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "confidence" in data
'''
        (self.tests_dir / "test_ml_unit.py").write_text(test_code)
    
    def _generate_fintech_tests(self):
        """Generate Fintech-specific unit tests"""
        test_code = '''
import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "code" / "backend"))

def test_trading_endpoints_exist():
    """Test trading endpoints are defined"""
    from main import app
    routes = [route.path for route in app.routes]
    assert "/orders" in routes
    assert "/portfolio/{user_id}" in routes

def test_order_model_validation():
    """Test order model validates correctly"""
    from main import OrderRequest
    from decimal import Decimal
    
    order = OrderRequest(
        symbol="AAPL",
        side="buy",
        quantity=Decimal("100"),
        price=Decimal("150.00"),
        order_type="limit"
    )
    assert order.symbol == "AAPL"
    assert order.quantity == Decimal("100")

def test_financial_dependencies():
    """Test financial dependencies are available"""
    try:
        import redis
        from decimal import Decimal
        assert True
    except ImportError as e:
        pytest.fail(f"Financial dependency missing: {e}")
'''
        (self.tests_dir / "test_fintech_unit.py").write_text(test_code)
    
    def _generate_generic_tests(self):
        """Generate generic unit tests"""
        test_code = '''
import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "code" / "backend"))

def test_health_endpoint():
    """Test health endpoint works"""
    from main import app
    from fastapi.testclient import TestClient
    
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_cors_middleware():
    """Test CORS is configured"""
    from main import app
    middleware_types = [type(m) for m in app.user_middleware]
    from fastapi.middleware.cors import CORSMiddleware
    assert CORSMiddleware in middleware_types
'''
        (self.tests_dir / "test_generic_unit.py").write_text(test_code)
    
    def _run_tests(self):
        """Run tests and return result"""
        import subprocess
        
        try:
            result = subprocess.run([
                sys.executable, "-m", "pytest", 
                str(self.tests_dir), "-v", "--tb=short"
            ], capture_output=True, text=True, cwd=self.feature_dir)
            
            if result.returncode == 0:
                print("✅ All unit tests passed")
                return True
            else:
                print("Unit tests failed:")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"Test execution failed: {e}")
            return False

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = MandatoryUnitTestGenerator(feature_dir)
    
    success = generator.generate_and_run()
    print(f"Unit Test Status: {'PASSED' if success else 'FAILED'}")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())