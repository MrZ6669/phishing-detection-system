"""
Pydantic Schemas export.
"""
from .health import HealthResponse, LivenessResponse, ReadinessResponse, ModelDetail
from .email import EmailPredictRequest, EmailPredictResponse
from .url import UrlPredictRequest, UrlPredictResponse

__all__ = [
    "HealthResponse",
    "LivenessResponse",
    "ReadinessResponse",
    "ModelDetail",
    "EmailPredictRequest",
    "EmailPredictResponse",
    "UrlPredictRequest",
    "UrlPredictResponse",
]
