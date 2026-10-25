# System Architecture

## Overview
The Phishing Email & Link Detection System is an end-to-end cybersecurity threat detection platform consisting of dual machine learning pipelines (Email classification and URL lexical classification), coordinated through an isolated microservice architecture.

```text
                     +----------------------------+
                     |    React + Vite Client     |
                     |  (User Web Interface Only) |
                     +--------------+-------------+
                                    | HTTP / JSON (Port 8000)
                                    v
                     +----------------------------+       +-------------------+
                     |   Laravel API Gateway      | ----> |   MySQL Database  |
                     | (Rate Limiting, Auditing)  |       | (Scan hashes only)|
                     +--------------+-------------+       +-------------------+
                                    | Internal Docker Network (HTTP / Port 8001)
                                    v
                     +----------------------------+
                     |  FastAPI ML Microservice   |
                     |   (Loaded Model Memory)    |
                     +--------------+-------------+
                                   / \
                                  /   \
                                 v     v
                  +----------------+ +----------------+
                  |  Mail Pipeline | |  Link Pipeline |
                  | (NLP / TF-IDF) | | (Lexical / URL)|
                  +----------------+ +----------------+
```

## Component Boundaries & Responsibilities

### 1. User Interface (React + Vite)
- User-facing scanning consoles for Email and URLs.
- Never directly contacts the Python ML service.
- Renders sanitized plain text; strictly forbids raw HTML DOM execution.

### 2. Public API Gateway (PHP Laravel)
- Enforces request validation, rate limiting (60 req/min), and input length caps.
- Dispatches HTTP inference requests to the internal FastAPI service via `MlInferenceClient`.
- Strictly prohibited from executing Python processes via `exec()`, `shell_exec()`, or `system()`.
- Persists audit metadata and SHA-256 payload hashes into MySQL.

### 3. Machine Learning Inference Service (Python FastAPI)
- Isolated microservice running on the internal Docker network.
- Loads trained models once at application startup into memory.
- Exposes `/health`, `/predict/email`, and `/predict/url`.
- In Phase 0, falls back to explicitly identified mocks when trained model artifacts are absent.

### 4. Mail Phishing Pipeline (`mail/`)
- Preprocessing: HTML entity stripping, whitespace normalization, URL extraction.
- Feature Extraction: TF-IDF n-grams combined with handcrafted security signals (urgency keywords, sender-domain mismatch, uppercase ratios).
- Training takes place exclusively on Google Colab (`mail/notebooks/mail_training_colab.ipynb`).

### 5. Link/URL Phishing Pipeline (`link/`)
- Preprocessing: Pure lexical RFC 3986 parsing.
- Zero-Network Policy: URLs are strictly never resolved, crawled, or fetched to prevent SSRF and drive-by malware infections.
- Feature Extraction: Domain Shannon entropy, IP address indicators, suspicious credential keywords, shortener detection, character counts.
- Training takes place exclusively on Google Colab (`link/notebooks/link_training_colab.ipynb`).

### 6. Audit Database (MySQL)
- Minimal schema storing timestamp, SHA-256 input hash, prediction label, probability score, and risk level.
- Complete email bodies are never stored to guarantee privacy and confidentiality.
