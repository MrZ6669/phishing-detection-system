"""
Unit tests for the Mail Phishing ML Pipeline foundation.
"""
import pytest
from mail.src.utils.config import default_config
from mail.src.preprocessing.cleaner import EmailCleaner
from mail.src.features.extractor import EmailFeatureExtractor
from mail.src.models.classifier import EmailClassifierPipeline
from mail.src.data.loader import EmailDataLoader
import pandas as pd


def test_mail_config():
    assert default_config.random_seed == 42
    assert default_config.threshold_low == 0.50
    assert default_config.threshold_high == 0.85
    assert len(default_config.urgency_keywords) > 0


def test_email_cleaner_html():
    raw_html = "<p>Dear user, <b>verify</b> your account at <a href='http://fake.com'>click</a></p>"
    clean_text = EmailCleaner.clean_html(raw_html)
    assert "<p>" not in clean_text
    assert "verify your account at click" in clean_text


def test_email_cleaner_url_extraction():
    sample = "Visit https://secure-bank.example.com/login and http://update.com now!"
    urls = EmailCleaner.extract_urls(sample)
    assert len(urls) == 2
    assert "https://secure-bank.example.com/login" in urls
    assert "http://update.com" in urls


def test_feature_extractor():
    extractor = EmailFeatureExtractor()
    cleaned = EmailCleaner.clean_email(
        subject="URGENT: Security Alert",
        body="Action required immediately. Visit http://phish-site.com/verify to prevent suspension.",
        sender="attacker@spoofed.com"
    )
    features = extractor.extract_handcrafted(
        raw_subject="URGENT: Security Alert",
        raw_body="Action required immediately. Visit http://phish-site.com/verify to prevent suspension.",
        sender="attacker@spoofed.com",
        cleaned_data=cleaned
    )

    assert features["urgency_matches"] >= 1
    assert features["url_count"] == 1
    assert features["domain_count"] == 1
    assert features["sender_domain_mismatch"] == 1.0
    assert features["uppercase_ratio"] > 0


def test_dataloader_deduplication():
    df = pd.DataFrame({
        "text": ["Duplicate email content", "Duplicate email content", "Unique email content"],
        "label": [1, 1, 0]
    })
    deduped = EmailDataLoader.deduplicate(df, text_column="text")
    assert len(deduped) == 2


def test_mail_classifier_phase0_mock():
    pipeline = EmailClassifierPipeline()
    assert not pipeline.is_loaded
    result = pipeline.predict(
        cleaned_data={"combined_text": "Sample test"},
        handcrafted_features={}
    )
    assert result["is_mock"] is True
    assert "PHASE 0 MOCK" in result["reasons"][0]
