"""
Comprehensive edge cases, input validation, and security payload tests.
Verifies Phase 4 requirements:
- Missing fields, empty inputs, wrong types, oversized payloads.
- Malformed URLs and script/HTML injection safety.
- Repeated requests stability.
- Fail-closed behavior when service is not ready.
"""
from fastapi.testclient import TestClient
from ml_service.app.main import app
from ml_service.app.services.model_loader import registry

client = TestClient(app)


def test_valid_legitimate_email():
    """Legitimate business email scoring."""
    payload = {
        "subject": "Weekly team standup notes",
        "body": "Hi everyone, here are the meeting minutes from today's discussion on architecture improvements.",
        "sender": "colleague@company.internal"
    }
    response = client.post("/predict/email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "legitimate"
    assert data["score"] < 0.50
    assert data["level"] == "low"
    assert "model_version" in data


def test_valid_phishing_email():
    """Phishing email scoring."""
    payload = {
        "subject": "URGENT: Your account has been suspended",
        "body": "Dear valued customer, your access is terminated. Update billing credentials immediately: http://192.168.0.1/verify",
        "sender": "alert@banking-security-update.xyz"
    }
    response = client.post("/predict/email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "phishing"
    assert data["score"] >= 0.50
    assert data["level"] in ("medium", "high")


def test_valid_legitimate_url():
    """Legitimate URL lexical evaluation."""
    response = client.post("/predict/url", json={"url": "https://www.google.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "legitimate"
    assert data["score"] < 0.50
    assert data["level"] == "low"


def test_valid_phishing_url():
    """Phishing URL lexical evaluation."""
    response = client.post("/predict/url", json={"url": "http://192.168.1.100/account-verification/login.php?user=admin&token=123"})
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "phishing"
    assert data["score"] >= 0.50


def test_empty_payload():
    """Empty JSON request fails with 422 Unprocessable Entity."""
    response = client.post("/predict/email", json={})
    assert response.status_code == 422

    response = client.post("/predict/url", json={})
    assert response.status_code == 422


def test_missing_required_field():
    """Missing required 'body' in email or 'url' in link fails with 422."""
    response = client.post("/predict/email", json={"subject": "Only subject"})
    assert response.status_code == 422

    response = client.post("/predict/url", json={"not_a_url": "test"})
    assert response.status_code == 422


def test_wrong_field_type():
    """Invalid data types (e.g. integer for body) rejected with 422."""
    response = client.post("/predict/email", json={"body": 123456})
    assert response.status_code == 422

    response = client.post("/predict/url", json={"url": ["http://list.com"]})
    assert response.status_code == 422


def test_oversized_payloads():
    """Oversized payloads rejected by Pydantic schema validation."""
    huge_body = "A" * 100001
    response = client.post("/predict/email", json={"body": huge_body})
    assert response.status_code == 422

    huge_url = "http://example.com/" + ("x" * 4100)
    response = client.post("/predict/url", json={"url": huge_url})
    assert response.status_code == 422


def test_malformed_urls_safe_handling():
    """Malformed and extreme URL strings are handled safely without 500 crashes."""
    malformed_cases = [
        "https://",
        "://invalid-uri",
        "http://[::1]/ipv6-test",
        "https://username:password@domain.com/path",
        "http://...///???###",
        "http://domain.com/path?param=" + "%20" * 50,
        "https://xn--e1afmkfd.xn--p1ai/",  # Cyrillic punycode
    ]
    for url in malformed_cases:
        response = client.post("/predict/url", json={"url": url})
        assert response.status_code == 200, f"Failed on malformed URL: {url}"
        data = response.json()
        assert "label" in data
        assert "score" in data


def test_script_and_html_injection_resilience():
    """HTML and script tags in email are safely stripped to plain text without execution."""
    script_payload = {
        "subject": "<script>alert('XSS-SUBJECT')</script>",
        "body": "<html><body><h1>Security Notice</h1><script>document.cookie='steal';</script><p>Click <a href='http://phish.com'>here</a></p></body></html>",
        "sender": "<script>evil()</script>@domain.com"
    }
    response = client.post("/predict/email", json=script_payload)
    assert response.status_code == 200
    data = response.json()
    assert "label" in data
    # Extracted URL should be parsed from the anchor tag safely
    assert "http://phish.com" in data["extracted_urls"]


def test_sql_injection_payload_resilience():
    """SQL injection strings do not crash the lexical feature extractors or inference."""
    sqli_body = "SELECT * FROM users WHERE email = 'admin' OR '1'='1'; DROP TABLE scans; --"
    response = client.post("/predict/email", json={"body": sqli_body})
    assert response.status_code == 200

    sqli_url = "http://target.com/index.php?id=1%27%20OR%201=1--&cat=test"
    response = client.post("/predict/url", json={"url": sqli_url})
    assert response.status_code == 200


def test_repeated_requests_consistency():
    """Multiple repeated requests produce identical, deterministic results."""
    url = "https://verified-financial-portal.org/secure/login"
    scores = []
    for _ in range(5):
        resp = client.post("/predict/url", json={"url": url})
        assert resp.status_code == 200
        scores.append(resp.json()["score"])
    assert all(s == scores[0] for s in scores)


def test_service_unready_fail_closed(monkeypatch):
    """When a model is not ready, inference returns HTTP 503 instead of false negative."""
    orig_mail = registry.mail_loaded
    orig_link = registry.link_loaded
    try:
        registry.mail_loaded = False
        resp = client.post("/predict/email", json={"body": "Test message"})
        assert resp.status_code == 503
        assert "not ready" in resp.json()["detail"].lower()

        registry.link_loaded = False
        resp_url = client.post("/predict/url", json={"url": "http://example.com"})
        assert resp_url.status_code == 503
        assert "not ready" in resp_url.json()["detail"].lower()
    finally:
        registry.mail_loaded = orig_mail
        registry.link_loaded = orig_link
