"""
Tests for inference consistency between exported pipelines and FastAPI endpoints,
plus local inference latency benchmarking.
"""
import time
import numpy as np
import pytest
from fastapi.testclient import TestClient
from ml_service.app.main import app
from ml_service.app.services import registry, MailInferenceService, LinkInferenceService
from ml_service.app.schemas import EmailPredictRequest, UrlPredictRequest

client = TestClient(app)


def test_email_inference_consistency():
    """
    Validates that FastAPI endpoint produces identical score and label to underlying pipeline.
    """
    req_data = {
        "subject": "Urgent security update required",
        "body": "Your bank account has been locked. Verify immediately at http://192.168.1.1/login.",
        "sender": "security@alert.com"
    }

    # 1. Direct service call
    direct_res = MailInferenceService.predict(EmailPredictRequest(**req_data))

    # 2. FastAPI HTTP endpoint call
    api_res = client.post("/predict/email", json=req_data)
    assert api_res.status_code == 200
    api_data = api_res.json()

    assert api_data["label"] == direct_res.label
    assert abs(api_data["score"] - direct_res.score) < 1e-4
    assert api_data["level"] == direct_res.level
    assert api_data["is_mock"] is False


def test_url_inference_consistency():
    """
    Validates that FastAPI endpoint produces identical score and label to underlying pipeline.
    """
    url_data = {"url": "http://secure-update.phish-account.com/login"}

    direct_res = LinkInferenceService.predict(UrlPredictRequest(**url_data))

    api_res = client.post("/predict/url", json=url_data)
    assert api_res.status_code == 200
    api_data = api_res.json()

    assert api_data["label"] == direct_res.label
    assert abs(api_data["score"] - direct_res.score) < 1e-4
    assert api_data["level"] == direct_res.level
    assert api_data["is_mock"] is False


def test_local_inference_latency_benchmark():
    """
    Measures latency across 10 email and 10 URL prediction requests.
    """
    email_samples = [
        {"subject": f"Notice {i}", "body": f"Sample message body content number {i} for latency test.", "sender": f"user{i}@test.com"}
        for i in range(10)
    ]
    url_samples = [
        {"url": f"https://example{i}.org/page/subpath?token={i*100}"}
        for i in range(10)
    ]

    # Warmup runs to avoid JIT/import cold-start skew
    client.post("/predict/email", json=email_samples[0])
    client.post("/predict/url", json=url_samples[0])

    # Benchmark Email Latencies
    email_latencies = []
    for sample in email_samples:
        t0 = time.perf_counter()
        resp = client.post("/predict/email", json=sample)
        t1 = time.perf_counter()
        assert resp.status_code == 200
        email_latencies.append((t1 - t0) * 1000)  # ms

    # Benchmark URL Latencies
    url_latencies = []
    for sample in url_samples:
        t0 = time.perf_counter()
        resp = client.post("/predict/url", json=sample)
        t1 = time.perf_counter()
        assert resp.status_code == 200
        url_latencies.append((t1 - t0) * 1000)  # ms

    avg_email = np.mean(email_latencies)
    med_email = np.median(email_latencies)
    p95_email = np.percentile(email_latencies, 95)

    avg_url = np.mean(url_latencies)
    med_url = np.median(url_latencies)
    p95_url = np.percentile(url_latencies, 95)

    print(f"\n[LATENCY BENCHMARK] Email Inference (10 reqs): Avg={avg_email:.2f}ms, Med={med_email:.2f}ms, P95={p95_email:.2f}ms")
    print(f"[LATENCY BENCHMARK] URL Inference (10 reqs): Avg={avg_url:.2f}ms, Med={med_url:.2f}ms, P95={p95_url:.2f}ms")

    # Real-time API responsiveness threshold: should easily be under 100ms per request SLA
    assert avg_email < 100.0
    assert avg_url < 100.0
