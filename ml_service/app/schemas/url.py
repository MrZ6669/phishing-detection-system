"""
URL prediction schemas.
"""
from typing import List
from pydantic import BaseModel, Field


class UrlPredictRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=4096, description="URL string to classify")


class UrlPredictResponse(BaseModel):
    label: str = Field(..., description="'legitimate' or 'phishing'")
    score: float = Field(..., ge=0.0, le=1.0, description="Phishing probability between 0 and 1")
    level: str = Field(..., description="'low', 'medium', or 'high'")
    reasons: List[str] = Field(..., description="Explainable lexical heuristics")
    model_version: str = Field(default="1.0.0", description="Model semantic version or release tag")
    is_mock: bool = Field(default=False, description="Flag indicating Phase 0 mock vs production model")
