# Phishing Email & Link Detection System

An enterprise-grade, academic cybersecurity threat detection system featuring dual machine learning inference pipelines for **Email Phishing** and **Lexical Link/URL Phishing** classification.

**Authors (ESPRIM — Machine Learning Avancé):** Zrafi Abdessalem · Skhiri Mohamed · Islem Benamor · Ahmed Ismail

> **CRITICAL ENVIRONMENT NOTICE:**  
> **Models are trained in Google Colab.**  
> **The local environment is used strictly for inference, integration, testing and deployment.**  
> No computationally expensive model training or fine-tuning is performed locally.

---

## 1. System Architecture Overview

```text
                     +----------------------------+
                     |    React + Vite Client     |  <-- Port 3000
                     |  (User Web Interface Only) |
                     +--------------+-------------+
                                    | HTTP / JSON (Port 8000)
                                    v
                     +----------------------------+       +-------------------+
                     |   Laravel API Gateway      | ----> |   MySQL Database  |
                     | (Validation & Rate Limiting|       | (Hashes & Audits) |
                     +--------------+-------------+       +-------------------+
                                    | Internal Docker Network (HTTP / Port 8001)
                                    v
                     +----------------------------+
                     |  FastAPI ML Microservice   |  <-- Isolated / Non-public
                     |   (Startup Model Memory)   |
                     +--------------+-------------+
                                   / \
                                  /   \
                                 v     v
                  +----------------+ +----------------+
                  |  Mail Pipeline | |  Link Pipeline |
                  | (NLP / TF-IDF) | | (Lexical / URL)|
                  +----------------+ +----------------+
```

---

## 2. Core Modules & Pipelines

### 📧 Mail Phishing Detection Pipeline (`mail/`)
- **Preprocessing**: HTML stripping, entity decoding, whitespace normalization, URL extraction.
- **Features**: TF-IDF n-grams + handcrafted cybersecurity indicators (urgency heuristics, sender-domain mismatch, uppercase ratio).
- **Training**: Executed exclusively in [Google Colab Notebook](mail/notebooks/mail_training_colab.ipynb).
- **Artifacts**: Serialized into `mail/models/mail_model.joblib` and `mail/models/mail_metadata.json`.

### 🔗 Link / URL Phishing Detection Pipeline (`link/`)
- **Lexical Analysis**: RFC 3986 component parsing with zero network requests.
- **Zero-Fetch Rule**: The system strictly does NOT fetch, crawl, or resolve URLs (preventing SSRF and malware exploits).
- **Features**: Domain Shannon entropy, IP address indicators, URL shortening detection, credential keywords.
- **Training**: Executed exclusively in [Google Colab Notebook](link/notebooks/link_training_colab.ipynb).
- **Artifacts**: Serialized into `link/models/link_model.joblib`, `link/models/link_feature_config.json`, and `link/models/link_metadata.json`.

### ⚡ FastAPI ML Inference Service (`ml_service/`)
- Internal asynchronous HTTP microservice.
- Models loaded once at application startup into memory.
- Exposes `GET /health`, `POST /predict/email`, and `POST /predict/url`.
- Built-in Phase 0 mock fallback when models are not yet trained.

### 🛡️ Laravel Backend API (`backend/`)
- Public API gateway applying request validation, length limits, and IP rate limiting (60 req/min).
- Dispatches HTTP requests to FastAPI.
- PHP `exec()`, `shell_exec()`, and `system()` calls are strictly forbidden.
- Minimal audit database: Stores only SHA-256 payload hashes and scores; NEVER stores raw email bodies.

### 💻 React + Vite Frontend (`frontend/`)
- Responsive dark-mode interface with glassmorphism design.
- Tabbed Email and URL scanning consoles.
- Plain-text email rendering prevents XSS and malicious HTML execution.

---

## 3. Repository Structure

```text
phishing-detection/
├── mail/                         # Email ML pipeline & Colab notebook
│   ├── data/                     # Raw and processed datasets (Phase 1)
│   ├── notebooks/                # Google Colab training notebook
│   ├── src/                      # Cleaner, extractor, loader, classifier
│   ├── models/                   # Exported model artifacts & metadata
│   ├── tests/                    # Pipeline unit tests
│   ├── requirements.txt
│   └── README.md
│
├── link/                         # URL ML pipeline & Colab notebook
│   ├── data/                     # Raw and processed datasets (Phase 1)
│   ├── notebooks/                # Google Colab training notebook
│   ├── src/                      # Lexical cleaner, entropy extractor, classifier
│   ├── models/                   # Exported model artifacts & metadata
│   ├── tests/                    # Pipeline unit tests
│   ├── requirements.txt
│   └── README.md
│
├── ml_service/                   # FastAPI internal inference microservice
│   ├── app/                      # App, config, schemas, services, utils
│   ├── models/                   # Mount point for trained model artifacts
│   ├── tests/                    # Health & prediction tests
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
│
├── backend/                      # Laravel API gateway
│   ├── app/                      # Controllers, services, models
│   ├── database/                 # Migrations for minimal audit records
│   ├── routes/                   # Rate-limited API routes
│   ├── Dockerfile
│   └── README.md
│
├── frontend/                     # React + Vite user interface
│   ├── src/                      # Components, services, styles
│   ├── Dockerfile
│   └── README.md
│
├── docs/                         # Architecture, API contract, and ADRs
│   ├── architecture.md
│   ├── api-contract.md
│   ├── development.md
│   ├── training.md
│   ├── deployment.md
│   └── decisions.md
│
├── docker-compose.yml            # Multi-container orchestration
├── .env.example                  # Environment configuration template
├── .gitignore                    # Comprehensive exclusions
└── README.md
```

---

## 4. Quickstart: Running Tests & Services Locally

### Running Full Quality Gate Test Suite (63 Tests)
```bash
python -m pytest mail/tests link/tests ml_service/tests -v
```

### Running Targeted Security Tests (Zero-Fetch & Payload Hardening)
```bash
python -m pytest ml_service/tests/test_security_zero_fetch.py ml_service/tests/test_edge_cases_and_payloads.py -v
```

### Starting FastAPI ML Service & Web Console Locally
```bash
python scripts/run_app.py
# Or directly via Uvicorn:
python -m uvicorn ml_service.app.main:app --host 127.0.0.1 --port 8001
```
Access the ML Web Console at `http://127.0.0.1:8001/` and Swagger API Docs at `http://127.0.0.1:8001/docs`.

### Full Deployment via Docker Compose
```bash
docker compose up -d --build
```
Access the application at `http://localhost:3000`.

---

## 5. Comprehensive Documentation & Technical Reports

- [CRISP-DM Academic & Technical Report — French (PDF)](docs/report/rapport_phishing_detection.pdf)
- [CRISP-DM Academic & Technical Report — French (Editable DOCX)](docs/report/rapport_phishing_detection.docx)
- [CRISP-DM Technical Report — English (Interactive HTML)](docs/report/phishing_detection_report.html)
- [Academic Methodology & Supervisor Defense Guide (Data, Cleaning, Model Rationale)](docs/academic_methodology_guide.md)
- [System Architecture](docs/architecture.md)
- [Zero-Fetch & Email Privacy Security Architecture](docs/security.md)
- [Automated Quality Gates & Test Suite (63 Tests)](docs/testing.md)
- [Production Deployment Guide](docs/deployment.md)
- [REST API Contract](docs/api-contract.md)
- [Trained Model Artifacts Provenance & Verification](docs/model-artifacts.md)
- [Model Evaluation & Held-Out Test Benchmarks](docs/model-evaluation.md)
- [Interactive Neural Architecture Report](docs/neural_architecture_report.html)
- [Phase 3 to 12 Execution Tracker](docs/phase3-progress.md)

---

## 6. Project Roadmap & Verified Phases

- **[x] Phase 0**: Foundation, Architecture & Development Environment
- **[x] Phase 1**: Data Collection, Exploration & Dataset Documentation
- **[x] Phase 2**: Model Development & Colab Training (Random Forest + Logistic Regression)
- **[x] Phase 3**: Model Artifact Promotion, Verification & Startup Validation
- **[x] Phase 4**: FastAPI Inference Service Hardening & Readiness Separation
- **[x] Phase 5**: Laravel API Gateway Integration, HTTP Client & Rate Limiting
- **[x] Phase 6**: React User Interface & Safe Plain-Text Link Display
- **[x] Phase 7**: Database Scan Auditing with Privacy-Preserving SHA-256 Hashing
- **[x] Phase 8**: Security Testing (Zero-Fetch Outbound Blocking, XSS/SQLi Fuzzing)
- **[x] Phase 9**: Automated Quality Gates (63 / 63 Passing Tests)
- **[x] Phase 10**: Docker Multi-Container Compose Configuration & Internal Network Isolation
- **[x] Phase 11**: Documentation, Provenance Checksums & Reproducibility Guides
- **[x] Phase 12**: Final Acceptance, Delivery Checklist & Verification Report

