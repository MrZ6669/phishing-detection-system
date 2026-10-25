"""
Test strict Zero-Fetch URL Policy during inference.
Ensures that URL feature extraction and model scoring NEVER make network connections
(no HTTP, no DNS, no WHOIS, no socket connections to remote hosts).
"""
import socket
import urllib.request
import http.client
from fastapi.testclient import TestClient
from ml_service.app.main import app

client = TestClient(app)


def _is_loopback(address):
    if isinstance(address, tuple) and len(address) > 0:
        host = str(address[0])
    elif isinstance(address, str):
        host = address
    else:
        return False
    return host in ("127.0.0.1", "localhost", "::1")


def test_zero_fetch_pure_offline_inference(monkeypatch):
    """
    Blocks all outbound socket, DNS, and HTTP connections to external targets,
    and verifies URL inference succeeds with zero network calls.
    """
    orig_connect = socket.socket.connect
    orig_getaddrinfo = socket.getaddrinfo

    def safe_connect(self, address, *args, **kwargs):
        if _is_loopback(address):
            return orig_connect(self, address, *args, **kwargs)
        raise AssertionError(f"VIOLATION OF ZERO-FETCH: Outbound connection to {address} attempted!")

    def safe_getaddrinfo(host, port, *args, **kwargs):
        if _is_loopback(host):
            return orig_getaddrinfo(host, port, *args, **kwargs)
        raise AssertionError(f"VIOLATION OF ZERO-FETCH: DNS resolution for '{host}' attempted!")

    def blocked_urlopen(*args, **kwargs):
        raise AssertionError("VIOLATION OF ZERO-FETCH: urllib.request.urlopen attempted!")

    monkeypatch.setattr(socket.socket, "connect", safe_connect)
    monkeypatch.setattr(socket, "getaddrinfo", safe_getaddrinfo)
    monkeypatch.setattr(urllib.request, "urlopen", blocked_urlopen)

    test_urls = [
        "http://192.168.1.1/admin/login.php",
        "https://www.google.com/search?q=cybersecurity",
        "http://bit.ly/3xSuspiciousLink",
        "http://169.254.169.254/latest/meta-data/",
        "https://secure-login.chase.com.account-update.xyz/auth",
        "ftp://malicious-payload.server.net/trojan.exe",
        "https://sub.sub2.sub3.domain.co.uk:8443/path/to/resource?param1=test&param2=auth#token",
    ]

    for url in test_urls:
        response = client.post("/predict/url", json={"url": url})
        assert response.status_code == 200, f"Inference failed for {url}: {response.text}"
        data = response.json()
        assert "label" in data
        assert "score" in data
        assert "level" in data
        assert "reasons" in data
        assert 0.0 <= data["score"] <= 1.0
        assert data["model_version"] is not None


def test_zero_fetch_in_email_extracted_links(monkeypatch):
    """
    Ensures URLs extracted from email bodies are NEVER fetched during email analysis.
    """
    orig_connect = socket.socket.connect
    orig_getaddrinfo = socket.getaddrinfo

    def safe_connect(self, address, *args, **kwargs):
        if _is_loopback(address):
            return orig_connect(self, address, *args, **kwargs)
        raise AssertionError(f"VIOLATION OF ZERO-FETCH: Outbound connection to {address} attempted!")

    def safe_getaddrinfo(host, port, *args, **kwargs):
        if _is_loopback(host):
            return orig_getaddrinfo(host, port, *args, **kwargs)
        raise AssertionError(f"VIOLATION OF ZERO-FETCH: DNS resolution for '{host}' attempted!")

    def blocked_urlopen(*args, **kwargs):
        raise AssertionError("VIOLATION OF ZERO-FETCH: urllib.request.urlopen attempted during email scan!")

    monkeypatch.setattr(socket.socket, "connect", safe_connect)
    monkeypatch.setattr(socket, "getaddrinfo", safe_getaddrinfo)
    monkeypatch.setattr(urllib.request, "urlopen", blocked_urlopen)

    payload = {
        "subject": "Urgent: Security Update Required",
        "body": "Dear customer, click http://malicious-phish-site.org/verify to protect your account.",
        "sender": "no-reply@secure-service.com"
    }

    response = client.post("/predict/email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "http://malicious-phish-site.org/verify" in data["extracted_urls"]
    assert data["label"] in ("legitimate", "phishing")
