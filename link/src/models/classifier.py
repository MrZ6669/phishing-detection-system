"""
URL Phishing Model interface and Phase 0 Mock / Loader implementation.
"""
from pathlib import Path
from typing import Dict, Any, List, Optional
import json
import joblib
import numpy as np
import pandas as pd


class UrlClassifierPipeline:
    """
    Standard interface for URL phishing classification pipelines.
    Encapsulates artifact loading, feature vector transformation, and scoring.
    """

    def __init__(
        self,
        model=None,
        feature_config: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.model = model
        self.feature_config = feature_config or {}
        self.metadata = metadata or {}
        self.is_loaded = model is not None

    @classmethod
    def load(
        cls,
        model_path: Path,
        feature_config_path: Optional[Path] = None,
        metadata_path: Optional[Path] = None
    ):
        """Loads serialized estimator, feature definitions, and metadata."""
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model artifact not found at {model_path}")

        loaded_model = joblib.load(model_path)

        feat_cfg = {}
        if feature_config_path and Path(feature_config_path).exists():
            with open(feature_config_path, "r", encoding="utf-8") as f:
                feat_cfg = json.load(f)

        meta = {}
        if metadata_path and Path(metadata_path).exists():
            with open(metadata_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

        return cls(model=loaded_model, feature_config=feat_cfg, metadata=meta)

    def predict(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """
        Executes inference on extracted lexical features.
        Returns label, score, level, and reasons.
        """
        if not self.is_loaded:
            # PHASE 0 MOCK: Explicitly identified as un-trained mock
            return {
                "label": "legitimate",
                "score": 0.12,
                "level": "low",
                "reasons": ["PHASE 0 MOCK: Real ML model not yet trained or loaded."],
                "is_mock": True,
            }

        # Align feature values according to feature_order config
        feature_order = self.feature_config.get("feature_order", list(feature_dict.keys()))
        vector = [feature_dict.get(k, 0.0) for k in feature_order]
        X = pd.DataFrame([vector], columns=feature_order)

        proba = float(self.model.predict_proba(X)[0][1])

        threshold_low = self.metadata.get("thresholds", {}).get("low", 0.50)
        threshold_high = self.metadata.get("thresholds", {}).get("high", 0.85)

        if proba >= threshold_high:
            level = "high"
            label = "phishing"
        elif proba >= threshold_low:
            level = "medium"
            label = "phishing"
        else:
            level = "low"
            label = "legitimate"

        reasons = []
        if feature_dict.get("is_ip_address", 0) > 0:
            reasons.append("URL uses an IP address instead of a recognized domain name.")
        if feature_dict.get("is_shortener", 0) > 0:
            reasons.append("URL utilizes a known URL shortening / masking service.")
        if feature_dict.get("suspicious_keyword_count", 0) > 0:
            reasons.append("URL contains high-risk credentials or security keywords.")
        if feature_dict.get("domain_entropy", 0) > 3.8:
            reasons.append("Domain exhibits high Shannon entropy indicative of algorithmic generation.")

        return {
            "label": label,
            "score": round(proba, 4),
            "level": level,
            "reasons": reasons or ["Standard benign lexical characteristics detected."],
            "is_mock": False,
        }
