"""
Configuration settings for FastAPI ML Inference Service.
"""
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Settings:
    app_name: str = "Phishing ML Inference Service"
    version: str = "1.0.0-phase2"
    debug: bool = os.getenv("ML_DEBUG", "false").lower() in ("true", "1")

    host: str = os.getenv("ML_HOST", "0.0.0.0")
    port: int = int(os.getenv("ML_PORT", "8001"))

    # Base paths for model artifacts
    base_dir: Path = Path(__file__).resolve().parent.parent
    mail_model_path: Path = base_dir.parent / "mail" / "models" / "mail_model.joblib"
    mail_vectorizer_path: Path = base_dir.parent / "mail" / "models" / "mail_vectorizer.joblib"
    mail_metadata_path: Path = base_dir.parent / "mail" / "models" / "mail_metadata.json"

    link_model_path: Path = base_dir.parent / "link" / "models" / "link_model.joblib"
    link_metadata_path: Path = base_dir.parent / "link" / "models" / "link_metadata.json"
    link_config_path: Path = base_dir.parent / "link" / "models" / "link_feature_config.json"

    # Internal API Secret for microservice communication (optional header validation)
    internal_api_key: str = os.getenv("ML_INTERNAL_API_KEY", "")


settings = Settings()

