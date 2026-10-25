"""
FastAPI Machine Learning Inference Microservice.
Private internal inference service providing email and link phishing scoring.
Enforces strict Zero-Fetch URL analysis and privacy-safe email processing.
"""
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

# Ensure root workspace is in sys.path so mail/link packages are importable
root_path = Path(__file__).resolve().parent.parent.parent
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from ml_service.app.config import settings
from ml_service.app.schemas import (
    HealthResponse,
    LivenessResponse,
    ReadinessResponse,
    EmailPredictRequest,
    EmailPredictResponse,
    UrlPredictRequest,
    UrlPredictResponse
)
from ml_service.app.services import registry, MailInferenceService, LinkInferenceService
from ml_service.app.utils.logger import setup_logger

logger = setup_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Loads and validates trained ML models once when application starts."""
    logger.info("Starting up Phishing ML Inference Service...")
    registry.load_all()
    yield
    logger.info("Shutting down Phishing ML Inference Service.")


from fastapi.responses import HTMLResponse

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Internal ML inference microservice for Phishing Email & Link detection.",
    lifespan=lifespan
)

# Internal CORS policy (allow all for local microservice communication, configurable)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
@app.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
async def serve_dashboard():
    """Serves the modern, user-friendly interactive threat scanner console."""
    static_file = Path(__file__).resolve().parent / "static" / "dashboard.html"
    if static_file.exists():
        return HTMLResponse(content=static_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>PhishShield AI Active</h1><p>Visit <a href='/docs'>/docs</a></p>")


@app.get("/docs/neural_architecture_report.html", response_class=HTMLResponse, include_in_schema=False)
async def serve_neural_report():
    """Serves the interactive academic model & folder architecture report."""
    report_file = root_path / "docs" / "neural_architecture_report.html"
    if report_file.exists():
        return HTMLResponse(content=report_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Report not found</h1>")


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Consolidated health check endpoint returning service status, readiness,
    and sanitized model metadata.
    """
    is_ready = registry.is_ready
    return HealthResponse(
        status="healthy" if is_ready else "degraded",
        ready=is_ready,
        version=settings.version,
        environment="development" if settings.debug else "production",
        models=registry.get_detailed_status(),
        models_loaded=registry.get_status()
    )


@app.get("/health/live", response_model=LivenessResponse, tags=["Health"])
async def liveness_check():
    """
    Liveness probe: verifies process is alive and responsive.
    """
    return LivenessResponse(status="alive")


@app.get("/health/ready", response_model=ReadinessResponse, tags=["Health"])
async def readiness_check():
    """
    Readiness probe: verifies both genuine models are loaded and validated.
    Returns HTTP 503 if models are not ready.
    """
    if not registry.is_ready:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "ready": False,
                "status": "unready",
                "models": registry.get_detailed_status()
            }
        )
    return ReadinessResponse(
        ready=True,
        status="ready",
        models=registry.get_detailed_status()
    )


@app.post("/predict/email", response_model=EmailPredictResponse, tags=["Inference"])
async def predict_email(payload: EmailPredictRequest):
    """
    Email phishing prediction endpoint.
    Processes sender, subject, and body; extracts security heuristics; scores phishing probability.
    Does NOT log raw email content.
    """
    if not registry.mail_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email inference model is not ready or failed to load."
        )

    try:
        response = MailInferenceService.predict(payload)
        return response
    except Exception as e:
        logger.error(f"Inference error during email prediction: {type(e).__name__}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Inference error processing email payload."
        )


@app.post("/predict/url", response_model=UrlPredictResponse, tags=["Inference"])
async def predict_url(payload: UrlPredictRequest):
    """
    URL phishing prediction endpoint.
    Performs pure lexical analysis of the URL string. NEVER issues HTTP requests to target URL.
    """
    if not registry.link_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="URL inference model is not ready or failed to load."
        )

    try:
        response = LinkInferenceService.predict(payload)
        return response
    except Exception as e:
        logger.error(f"Inference error during URL prediction: {type(e).__name__}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Inference error processing URL string."
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=settings.debug)
