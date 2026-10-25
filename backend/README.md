# Laravel Backend API Service

Public API gateway, input sanitizer, rate limiter, and audit logger for the Phishing Detection System.

## Architecture Guidelines
- **HTTP Gateway**: Communicates with the internal FastAPI microservice exclusively via HTTP (`MlInferenceClient`).
- **PHP Process Execution Rule**: `exec()`, `shell_exec()`, and `system()` are strictly forbidden.
- **Privacy & Security**: Raw email bodies are NEVER stored in MySQL. Only SHA-256 hashes, timestamps, and model scores are persisted in `scan_records`.
- **Lexical URL Policy**: URL strings are validated and passed without fetching or crawling.

## Endpoints
- `GET /api/health`
- `POST /api/predict/email`
- `POST /api/predict/url`
