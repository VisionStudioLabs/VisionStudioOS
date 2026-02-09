import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["hipaa_compliant"] == True

def test_create_patient():
    patient_data = {
        "name": "John Doe",
        "ssn": "123-45-6789",
        "date_of_birth": "1980-01-15",
        "gender": "M",
        "blood_type": "O+"
    }
    response = client.post("/api/v1/patients", json=patient_data)
    assert response.status_code == 200
    assert response.json()["name"] == "John Doe"

def test_get_patient():
    # Create patient first
    patient_data = {
        "name": "Jane Smith",
        "ssn": "987-65-4321",
        "date_of_birth": "1990-05-20",
        "gender": "F",
        "blood_type": "A+"
    }
    create_response = client.post("/api/v1/patients", json=patient_data)
    patient_id = create_response.json()["id"]
    
    # Get patient
    response = client.get(f"/api/v1/patients/{patient_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Jane Smith"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
