# FastAPI ML Inference Service

High-performance internal asynchronous inference microservice for phishing detection.

## Endpoints
- `GET /health`: Health check and status of loaded model artifacts.
- `POST /predict/email`: Performs feature extraction and email phishing inference.
- `POST /predict/url`: Performs pure lexical feature extraction and URL phishing inference.

## Local Execution
```bash
uvicorn ml_service.app.main:app --host 127.0.0.1 --port 8001 --reload
```

## Running Tests
```bash
pytest ml_service/tests
```
