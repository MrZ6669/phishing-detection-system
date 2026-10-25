"""
Health check schema.
Separates service liveness from model readiness.
"""
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class ModelDetail(BaseModel):
    ready: bool = Field(..., description="True if real model artifact is loaded and validated")
    algorithm: Optional[str] = Field(None, description="Algorithm name without exposing filesystem paths")
    features_count: Optional[int] = Field(None, description="Validated number of input features")
    dataset: Optional[str] = Field(None, description="Training dataset benchmark reference")
    is_mock: bool = Field(False, description="True if running mock fallback")
    error: Optional[str] = Field(None, description="Loading or validation error message if failed")


class HealthResponse(BaseModel):
    status: str = Field(..., description="'healthy' or 'degraded'")
    ready: bool = Field(..., description="True if all models are loaded and ready for inference")
    version: str = Field(..., description="Service version")
    environment: str = Field("production", description="Runtime environment")
    models: Dict[str, ModelDetail] = Field(default_factory=dict, description="Detailed readiness per model")
    models_loaded: Dict[str, bool] = Field(default_factory=dict, description="Backwards-compatible readiness dict")


class LivenessResponse(BaseModel):
    status: str = Field("alive", description="Process liveness indicator")


class ReadinessResponse(BaseModel):
    ready: bool = Field(..., description="True if service is ready to accept inference requests")
    status: str = Field(..., description="'ready' or 'unready'")
    models: Dict[str, ModelDetail] = Field(default_factory=dict)
