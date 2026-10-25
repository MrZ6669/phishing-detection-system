"""
Email prediction schemas.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class EmailPredictRequest(BaseModel):
    subject: Optional[str] = Field(default="", max_length=5000, description="Email subject line")
    body: str = Field(..., min_length=1, max_length=100000, description="Email body content (text or HTML)")
    sender: Optional[str] = Field(default="", max_length=320, description="Email sender address")


class EmailPredictResponse(BaseModel):
    label: str = Field(..., description="'legitimate' or 'phishing'")
    score: float = Field(..., ge=0.0, le=1.0, description="Phishing probability between 0 and 1")
    level: str = Field(..., description="'low', 'medium', or 'high'")
    reasons: List[str] = Field(..., description="Explainable heuristics and signals")
    extracted_urls: List[str] = Field(default_factory=list, description="URLs extracted from the email body")
    model_version: str = Field(default="1.0.0", description="Model semantic version or release tag")
    is_mock: bool = Field(default=False, description="Flag indicating Phase 0 mock vs production model")
