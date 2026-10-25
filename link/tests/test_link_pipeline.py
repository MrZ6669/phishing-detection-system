"""
Unit tests for the Link/URL Phishing ML Pipeline foundation.
"""
import pytest
from link.src.utils.config import default_link_config
from link.src.preprocessing.cleaner import UrlCleaner
from link.src.features.extractor import UrlFeatureExtractor
from link.src.models.classifier import UrlClassifierPipeline
from link.src.data.loader import UrlDataLoader
import pandas as pd


def test_link_config():
    assert default_link_config.random_seed == 42
    assert "bit.ly" in default_link_config.shortener_domains
    assert "login" in default_link_config.suspicious_keywords



def test_url_cleaner_parsing():
    raw = "  HTTP://login.bank-secure.example.com:8080/auth/index.php?user=1#top  "
    parsed = UrlCleaner.parse_components(raw)
    assert parsed["scheme"] == "http"
    assert parsed["host"] == "login.bank-secure.example.com"
    assert parsed["path"] == "/auth/index.php"


def test_url_feature_extractor_ip():
    assert UrlFeatureExtractor.is_ip_address("192.168.1.1") is True
    assert UrlFeatureExtractor.is_ip_address("example.com") is False


def test_url_feature_extractor_entropy():
    # Low entropy: repetitive characters
    low = UrlFeatureExtractor.calculate_shannon_entropy("aaaaaaa")
    # Higher entropy: random high-variety characters
    high = UrlFeatureExtractor.calculate_shannon_entropy("a8f9z1x0q4")
    assert high > low


def test_url_feature_extractor():
    extractor = UrlFeatureExtractor()
    components = UrlCleaner.parse_components("http://192.168.0.1/secure/login/account")
    feats = extractor.extract_features(components)

    assert feats["is_ip_address"] == 1.0
    assert feats["suspicious_keyword_count"] >= 2
    assert feats["is_https"] == 0.0


def test_url_dataloader_deduplication():
    df = pd.DataFrame({
        "url": ["http://test.com", "http://test.com", "http://another.com"],
        "label": [1, 1, 0]
    })
    deduped = UrlDataLoader.deduplicate(df)
    assert len(deduped) == 2


def test_link_classifier_phase0_mock():
    pipeline = UrlClassifierPipeline()
    assert not pipeline.is_loaded
    result = pipeline.predict({"is_ip_address": 1.0})
    assert result["is_mock"] is True
    assert "PHASE 0 MOCK" in result["reasons"][0]
