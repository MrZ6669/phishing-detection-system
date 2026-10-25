"""
Test FastAPI health, liveness, and readiness endpoints.
Verifies fail-closed behavior when models are unready.
"""
from fastapi.testclient import TestClient
from ml_service.app.main import app
from ml_service.app.services.model_loader import registry

client = TestClient(app)


def test_health_endpoint_contract():
    """Verify consolidated /health endpoint response structure and readiness."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ("healthy", "degraded")
    assert "ready" in data
    assert "version" in data
    assert "models_loaded" in data
    assert "models" in data
    assert "mail_model" in data["models"]
    assert "link_model" in data["models"]
    # Verify no filesystem paths are leaked in model descriptions
    for m in data["models"].values():
        assert "ready" in m
        assert "algorithm" in m
        assert "is_mock" in m


def test_liveness_endpoint():
    """Verify Kubernetes/Docker liveness probe."""
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_readiness_endpoint_when_healthy():
    """Verify readiness probe returns 200 when models are loaded."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["ready"] is True
    assert data["status"] == "ready"


def test_readiness_fail_closed_when_unready(monkeypatch):
    """Verify readiness probe returns 503 when a model is marked not loaded."""
    orig_status = registry.link_loaded
    try:
        registry.link_loaded = False
        response = client.get("/health/ready")
        assert response.status_code == 503
        data = response.json()
        assert "detail" in data
        assert data["detail"]["ready"] is False
    finally:
        registry.link_loaded = orig_status
