"""
Test FastAPI prediction endpoints.
"""
from fastapi.testclient import TestClient
from ml_service.app.main import app

client = TestClient(app)


def test_predict_email_endpoint():
    payload = {
        "subject": "Action Required: Account Verification",
        "body": "Please click http://example.com/login to verify your credentials immediately.",
        "sender": "security@alert-bank.com"
    }
    response = client.post("/predict/email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "label" in data
    assert "score" in data
    assert "level" in data
    assert "reasons" in data
    assert "extracted_urls" in data
    assert "http://example.com/login" in data["extracted_urls"]
    assert data["is_mock"] is False  # In Phase 2, models are loaded and real inference runs


def test_predict_url_endpoint():
    payload = {
        "url": "http://192.168.1.1/banking/login/verify"
    }
    response = client.post("/predict/url", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "label" in data
    assert "score" in data
    assert "level" in data
    assert "reasons" in data
    assert data["is_mock"] is False  # In Phase 2, models are loaded and real inference runs

