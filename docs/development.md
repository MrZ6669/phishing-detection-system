# Local Development Guide

## Environment Philosophy
- **Local Machine**: Dedicated to development, unit testing, model loading, FastAPI inference, and integration.
- **NO LOCAL ML TRAINING**: Computationally intensive model training and deep learning are strictly offloaded to Google Colab.

## Prerequisites
- Python 3.11+
- Node.js 18+ (or Docker)
- PHP 8.2+ and Composer (or Docker)
- Docker & Docker Compose (v2+)

## Setting Up Locally

### 1. Python Environment
Install core dependencies for inference and pipeline tests:
```powershell
pip install -r ml_service/requirements.txt
pip install -r mail/requirements.txt
pip install -r link/requirements.txt
```

### 2. Running Unit Tests
Validate modular pipeline logic and FastAPI endpoints:
```powershell
pytest mail/tests link/tests ml_service/tests -v
```

### 3. Running FastAPI ML Inference Service
```powershell
python -m uvicorn ml_service.app.main:app --host 127.0.0.1 --port 8001 --reload
```
Test health endpoint:
```powershell
curl http://127.0.0.1:8001/health
```

### 4. Running Backend (Laravel)
```bash
cd backend
composer install
cp .env.example .env
php artisan key:generate
php artisan serve --port 8000
```

### 5. Running Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Navigate to `http://localhost:3000`.
