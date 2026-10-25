"""
Email Phishing Model interface and Phase 0 Mock / Loader implementation.
"""
from pathlib import Path
from typing import Dict, Any, List, Optional
import joblib


class EmailClassifierPipeline:
    """
    Standard interface for email phishing classification pipelines.
    Encapsulates artifact loading, feature extraction, and probability scoring.
    """

    def __init__(self, model=None, vectorizer=None, metadata: Optional[Dict[str, Any]] = None):
        self.model = model
        self.vectorizer = vectorizer
        self.metadata = metadata or {}
        self.is_loaded = model is not None

    @classmethod
    def load(cls, model_path: Path, vectorizer_path: Optional[Path] = None, metadata_path: Optional[Path] = None):
        """Loads serialized model and vectorizer artifacts."""
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model artifact not found at {model_path}")

        loaded_model = joblib.load(model_path)
        loaded_vec = joblib.load(vectorizer_path) if vectorizer_path and Path(vectorizer_path).exists() else None
        meta = {}
        if metadata_path and Path(metadata_path).exists():
            import json
            with open(metadata_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

        return cls(model=loaded_model, vectorizer=loaded_vec, metadata=meta)

    def predict(self, cleaned_data: dict, handcrafted_features: dict) -> Dict[str, Any]:
        """
        Executes inference.
        Returns label, probability score, risk level, and explanations.
        """
        if not self.is_loaded:
            # PHASE 0 MOCK: Explicitly identified as un-trained mock
            return {
                "label": "legitimate",
                "score": 0.15,
                "level": "low",
                "reasons": ["PHASE 0 MOCK: Real ML model not yet trained or loaded."],
                "is_mock": True,
            }

        # Inference logic for loaded trained model
        text = cleaned_data.get("combined_text", "")
        # Vectorize text if vectorizer available
        if self.vectorizer is not None:
            X_text = self.vectorizer.transform([text])
            # Assuming model outputs binary probabilities [p_legit, p_phish]
            proba = float(self.model.predict_proba(X_text)[0][1])
        else:
            proba = 0.5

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
        if proba >= threshold_low:
            reasons.append("Email text patterns correlate with known phishing heuristics.")
        if handcrafted_features.get("urgency_matches", 0) > 0:
            reasons.append("Suspicious urgency keywords detected in email body.")
        if handcrafted_features.get("sender_domain_mismatch", 0) > 0:
            reasons.append("Discrepancy detected between sender address domain and embedded URLs.")

        return {
            "label": label,
            "score": round(proba, 4),
            "level": level,
            "reasons": reasons or ["No significant phishing indicators detected."],
            "is_mock": False,
        }
