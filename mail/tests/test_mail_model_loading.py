"""
Tests for loaded Email Phishing production model artifact.
"""
import pytest
from pathlib import Path
from mail.src.models.classifier import EmailClassifierPipeline
from mail.src.preprocessing.cleaner import EmailCleaner
from mail.src.features.extractor import EmailFeatureExtractor

base_dir = Path(__file__).resolve().parent.parent
model_path = base_dir / "models" / "mail_model.joblib"
vectorizer_path = base_dir / "models" / "mail_vectorizer.joblib"
metadata_path = base_dir / "models" / "mail_metadata.json"


def test_mail_model_artifact_loading():
    assert model_path.exists(), "mail_model.joblib must exist in mail/models"
    assert vectorizer_path.exists(), "mail_vectorizer.joblib must exist in mail/models"
    assert metadata_path.exists(), "mail_metadata.json must exist in mail/models"

    pipeline = EmailClassifierPipeline.load(
        model_path=model_path,
        vectorizer_path=vectorizer_path,
        metadata_path=metadata_path
    )
    assert pipeline.is_loaded is True
    assert pipeline.model is not None
    assert pipeline.vectorizer is not None


def test_mail_model_prediction_real_inference():
    pipeline = EmailClassifierPipeline.load(
        model_path=model_path,
        vectorizer_path=vectorizer_path,
        metadata_path=metadata_path
    )

    # 1. Phishing sample
    cleaned_phish = EmailCleaner.clean_email(
        subject="URGENT: Verify Account Access",
        body="Dear customer, your PayPal account is restricted. Verify immediately at http://secure-paypal-check.com.",
        sender="security@paypal-verification.com"
    )
    extractor = EmailFeatureExtractor()
    feats_phish = extractor.extract_handcrafted("", "", "", cleaned_phish)
    res_phish = pipeline.predict(cleaned_phish, feats_phish)

    assert res_phish["is_mock"] is False
    assert res_phish["label"] in ["phishing", "legitimate"]
    assert 0.0 <= res_phish["score"] <= 1.0
    assert len(res_phish["reasons"]) > 0

    # 2. Legitimate sample
    cleaned_legit = EmailCleaner.clean_email(
        subject="Meeting Minutes & Project Plan",
        body="Attached please find the schedule for tomorrow's design review. Best regards, Team.",
        sender="alex@company.com"
    )
    feats_legit = extractor.extract_handcrafted("", "", "", cleaned_legit)
    res_legit = pipeline.predict(cleaned_legit, feats_legit)

    assert res_legit["is_mock"] is False
    assert 0.0 <= res_legit["score"] <= 1.0


def test_mail_model_malformed_input_resilience():
    pipeline = EmailClassifierPipeline.load(
        model_path=model_path,
        vectorizer_path=vectorizer_path,
        metadata_path=metadata_path
    )
    cleaned_empty = EmailCleaner.clean_email(subject="", body="", sender="")
    res = pipeline.predict(cleaned_empty, {})
    assert res["is_mock"] is False
    assert 0.0 <= res["score"] <= 1.0
