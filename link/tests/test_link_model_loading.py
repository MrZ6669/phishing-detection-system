"""
Tests for loaded Link/URL Phishing production model artifact.
"""
import pytest
from pathlib import Path
from link.src.models.classifier import UrlClassifierPipeline
from link.src.preprocessing.cleaner import UrlCleaner
from link.src.features.extractor import UrlFeatureExtractor

base_dir = Path(__file__).resolve().parent.parent
model_path = base_dir / "models" / "link_model.joblib"
feature_config_path = base_dir / "models" / "link_feature_config.json"
metadata_path = base_dir / "models" / "link_metadata.json"


def test_link_model_artifact_loading():
    assert model_path.exists(), "link_model.joblib must exist in link/models"
    assert feature_config_path.exists(), "link_feature_config.json must exist in link/models"
    assert metadata_path.exists(), "link_metadata.json must exist in link/models"

    pipeline = UrlClassifierPipeline.load(
        model_path=model_path,
        feature_config_path=feature_config_path,
        metadata_path=metadata_path
    )
    assert pipeline.is_loaded is True
    assert pipeline.model is not None


def test_link_model_prediction_real_inference():
    pipeline = UrlClassifierPipeline.load(
        model_path=model_path,
        feature_config_path=feature_config_path,
        metadata_path=metadata_path
    )

    extractor = UrlFeatureExtractor()

    # 1. High risk URL
    parsed_phish = UrlCleaner.parse_components("http://192.168.1.50/banking/login.php?update=1")
    feats_phish = extractor.extract_features(parsed_phish)
    res_phish = pipeline.predict(feats_phish)

    assert res_phish["is_mock"] is False
    assert 0.0 <= res_phish["score"] <= 1.0
    assert len(res_phish["reasons"]) > 0

    # 2. Legitimate URL
    parsed_legit = UrlCleaner.parse_components("https://en.wikipedia.org/wiki/Computer_security")
    feats_legit = extractor.extract_features(parsed_legit)
    res_legit = pipeline.predict(feats_legit)

    assert res_legit["is_mock"] is False
    assert 0.0 <= res_legit["score"] <= 1.0


def test_link_model_empty_url():
    pipeline = UrlClassifierPipeline.load(
        model_path=model_path,
        feature_config_path=feature_config_path,
        metadata_path=metadata_path
    )
    extractor = UrlFeatureExtractor()
    parsed_empty = UrlCleaner.parse_components("")
    feats_empty = extractor.extract_features(parsed_empty)
    res = pipeline.predict(feats_empty)
    assert res["is_mock"] is False
    assert 0.0 <= res["score"] <= 1.0
