import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "code" / "backend"))
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_get_data():
    response = client.get("/api/data")
    assert response.status_code == 200
    assert "message" in response.json()

def test_cors_headers():
    response = client.get("/health")
    assert "access-control-allow-origin" in response.headers
