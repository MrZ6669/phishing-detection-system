# Automated Test Suite & Quality Gates

**Status**: 63 / 63 Tests Passing (100% Pass Rate)  
**Execution Runtime**: Python 3.14 / pytest 9.1  

---

## 1. Test Suite Architecture

The test suite provides comprehensive quality gates across all system layers:

| Test Module | Test Count | Focus Area |
| :--- | :--- | :--- |
| `mail/tests/test_mail_dataset_verification.py` | 4 | Zenodo dataset provenance, SHA-256 hashes, minimum row counts. |
| `mail/tests/test_mail_model_loading.py` | 3 | Real Logistic Regression artifact loading, vectorizer vocabulary, prediction parity. |
| `mail/tests/test_mail_pipeline.py` | 6 | HTML sanitizer, script tag stripping, URL extractor, deduplication logic. |
| `link/tests/test_dataset_acquisition_fail_closed.py` | 6 | PhiUSIIL dataset fail-closed download checks, integrity assertions. |
| `link/tests/test_feature_parity.py` | 4 | Feature mathematical parity between Colab training and local production inference. |
| `link/tests/test_link_dataset_verification.py` | 5 | PhiUSIIL 235k dataset checksums, label distribution, missing value verification. |
| `link/tests/test_link_model_loading.py` | 3 | Random Forest estimator loading, 25 Category A features, empty URL safety. |
| `link/tests/test_link_pipeline.py` | 7 | Pure lexical cleaner, domain entropy, Shannon entropy, shortener detection. |
| `ml_service/tests/test_health.py` | 1 | Consolidated `/health` endpoint response contract. |
| `ml_service/tests/test_health_readiness.py` | 4 | Service liveness (`/health/live`), model readiness (`/health/ready`), fail-closed 503 behavior. |
| `ml_service/tests/test_inference_consistency.py` | 3 | Latency benchmarks (< 100ms SLA), deterministic scoring consistency. |
| `ml_service/tests/test_predict.py` | 2 | FastAPI `/predict/email` and `/predict/url` contract validation. |
| `ml_service/tests/test_edge_cases_and_payloads.py` | 13 | Empty payloads, missing fields, wrong types, oversized input (>100k chars), malformed URLs, XSS script injection, SQLi strings. |
| `ml_service/tests/test_security_zero_fetch.py` | 2 | Offline inference verification (monkeypatched socket, DNS, HTTP connectors). |
| **Total** | **63** | **Full Quality Gate Suite** |

---

## 2. How to Run the Tests

### Local PowerShell Execution
Execute the entire test suite using Python:

```powershell
python -m pytest mail/tests link/tests ml_service/tests -v
```

### Running Targeted Security Quality Gates
To run Zero-Fetch and Edge Case security tests:

```powershell
python -m pytest ml_service/tests/test_security_zero_fetch.py ml_service/tests/test_edge_cases_and_payloads.py -v
```

---

## 3. Continuous Integration & Quality Standards

- **Zero-Fetch Enforcement**: Any attempted socket connection or DNS query during URL inference immediately fails the build.
- **Fail-Closed Readiness**: If either genuine model artifact fails to load, readiness probes return HTTP 503 rather than serving un-initialized mocks.
- **Payload Limits**: Payloads exceeding 100,000 characters for email bodies or 4,096 characters for URLs are cleanly rejected with HTTP 422.
