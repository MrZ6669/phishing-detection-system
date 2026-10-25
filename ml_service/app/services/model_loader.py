"""
Model artifact loader and registry service.
Loads artifacts into memory once at application startup.
Validates feature counts, vocabulary schemas, and class mapping.
"""
import logging
from typing import Dict, Any, Optional
from ..config import settings
from mail.src.models.classifier import EmailClassifierPipeline
from link.src.models.classifier import UrlClassifierPipeline

logger = logging.getLogger("ml_service.loader")


class ModelRegistry:
    """
    Singleton registry managing model lifecycles and readiness.
    """
    def __init__(self):
        self.mail_pipeline: Optional[EmailClassifierPipeline] = None
        self.link_pipeline: Optional[UrlClassifierPipeline] = None
        
        self.mail_loaded: bool = False
        self.link_loaded: bool = False
        self.mail_error: Optional[str] = None
        self.link_error: Optional[str] = None
        
        self.mail_features_count: Optional[int] = None
        self.link_features_count: Optional[int] = None
        
        self.load_all()

    @property
    def is_ready(self) -> bool:
        """Service is ready only if both genuine production models are verified."""
        return self.mail_loaded and self.link_loaded

    def load_all(self):
        """Loads both email and link models with strict schema validation."""
        logger.info("Initializing ML Model Registry with fail-safe validation...")
        self.mail_loaded = False
        self.link_loaded = False
        self.mail_error = None
        self.link_error = None

        # 1. Load and Validate Mail Model
        if settings.mail_model_path.exists():
            try:
                pipeline = EmailClassifierPipeline.load(
                    model_path=settings.mail_model_path,
                    vectorizer_path=settings.mail_vectorizer_path,
                    metadata_path=settings.mail_metadata_path
                )
                
                # Startup Validation: Check vectorizer and model shapes
                if pipeline.vectorizer is None or not hasattr(pipeline.vectorizer, "vocabulary_"):
                    raise ValueError("Trained TF-IDF vectorizer vocabulary is missing or invalid.")
                
                vocab_len = len(pipeline.vectorizer.vocabulary_)
                if vocab_len == 0:
                    raise ValueError("TF-IDF vocabulary is empty.")
                
                if hasattr(pipeline.model, "n_features_in_") and pipeline.model.n_features_in_ != vocab_len:
                    raise ValueError(
                        f"Feature mismatch: model expects {pipeline.model.n_features_in_} features "
                        f"but vectorizer has {vocab_len}."
                    )
                
                # Check binary classification classes
                if hasattr(pipeline.model, "classes_"):
                    classes = list(pipeline.model.classes_)
                    if classes != [0, 1]:
                        logger.warning(f"Unexpected classes in mail model: {classes}")

                self.mail_pipeline = pipeline
                self.mail_loaded = True
                self.mail_features_count = vocab_len
                logger.info(f"Production Mail model validated successfully ({vocab_len} TF-IDF features).")
            except Exception as e:
                err_msg = f"Failed to load/validate production mail model: {str(e)}"
                logger.error(err_msg)
                self.mail_error = str(e)
                self.mail_pipeline = EmailClassifierPipeline()
                self.mail_loaded = False
        else:
            self.mail_error = "Model artifact file mail_model.joblib not found"
            logger.warning(self.mail_error)
            self.mail_pipeline = EmailClassifierPipeline()
            self.mail_loaded = False

        # 2. Load and Validate Link Model
        if settings.link_model_path.exists():
            try:
                pipeline = UrlClassifierPipeline.load(
                    model_path=settings.link_model_path,
                    feature_config_path=settings.link_config_path,
                    metadata_path=settings.link_metadata_path
                )

                # Startup Validation: Check feature schema
                expected_features = pipeline.feature_config.get("feature_order", [])
                expected_count = len(expected_features)
                if expected_count != 25:
                    logger.warning(f"Expected 25 Category A features, found {expected_count}")

                if hasattr(pipeline.model, "n_features_in_") and pipeline.model.n_features_in_ != expected_count:
                    raise ValueError(
                        f"Feature mismatch: model expects {pipeline.model.n_features_in_} features "
                        f"but feature config specifies {expected_count}."
                    )

                # Check binary classification classes
                if hasattr(pipeline.model, "classes_"):
                    classes = list(pipeline.model.classes_)
                    if classes != [0, 1]:
                        logger.warning(f"Unexpected classes in link model: {classes}")

                self.link_pipeline = pipeline
                self.link_loaded = True
                self.link_features_count = expected_count
                logger.info(f"Production Link model validated successfully ({expected_count} features).")
            except Exception as e:
                err_msg = f"Failed to load/validate production link model: {str(e)}"
                logger.error(err_msg)
                self.link_error = str(e)
                self.link_pipeline = UrlClassifierPipeline()
                self.link_loaded = False
        else:
            self.link_error = "Model artifact file link_model.joblib not found"
            logger.warning(self.link_error)
            self.link_pipeline = UrlClassifierPipeline()
            self.link_loaded = False

    def get_status(self) -> Dict[str, bool]:
        """Backwards compatible status dict."""
        return {
            "mail_model": self.mail_loaded,
            "link_model": self.link_loaded,
        }

    def get_detailed_status(self) -> Dict[str, Any]:
        """Provides sanitized status details without exposing local paths."""
        mail_meta = self.mail_pipeline.metadata if self.mail_pipeline else {}
        link_meta = self.link_pipeline.metadata if self.link_pipeline else {}

        return {
            "mail_model": {
                "ready": self.mail_loaded,
                "algorithm": mail_meta.get("algorithm", "LogisticRegression"),
                "features_count": self.mail_features_count,
                "dataset": mail_meta.get("dataset", "Zenodo Curated Phishing Emails"),
                "is_mock": not self.mail_loaded,
                "error": self.mail_error,
            },
            "link_model": {
                "ready": self.link_loaded,
                "algorithm": link_meta.get("algorithm", "RandomForestClassifier"),
                "features_count": self.link_features_count,
                "dataset": link_meta.get("dataset", "PhiUSIIL Phishing URL Dataset"),
                "is_mock": not self.link_loaded,
                "error": self.link_error,
            }
        }


registry = ModelRegistry()
