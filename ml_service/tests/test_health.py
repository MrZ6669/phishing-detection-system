"""
Test FastAPI health endpoint.
"""
from fastapi.testclient import TestClient
from ml_service.app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "models_loaded" in data
    assert "version" in data
