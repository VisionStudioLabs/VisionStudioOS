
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
