"""
Unit tests for URL dataset verification, Zero-Fetch feature compatibility, and quality auditing.
"""
import pytest
import pandas as pd
from link.src.data.verifier import UrlDatasetVerifier, CANONICAL_URL_COLUMNS


def test_url_schema_validation_success():
    df = pd.DataFrame({
        "url_id": ["U1", "U2"],
        "url": ["http://phish.com", "https://google.com"],
        "label": ["phishing", "legitimate"],
        "source_dataset": ["PhiUSIIL", "Tranco"]
    })
    is_valid, errors = UrlDatasetVerifier.validate_schema(df)
    assert is_valid is True
    assert len(errors) == 0


def test_phiusiil_label_normalization():
    # Strict PhiUSIIL verification: 1 = legitimate, 0 = phishing
    label_1, amb_1 = UrlDatasetVerifier.normalize_label("1", dataset_source="PhiUSIIL")
    assert label_1 == "legitimate"
    assert amb_1 is False

    label_0, amb_0 = UrlDatasetVerifier.normalize_label("0", dataset_source="PhiUSIIL")
    assert label_0 == "phishing"
    assert amb_0 is False


def test_zero_fetch_feature_classification():
    # URL_ONLY features (Category A: Production Compatible)
    assert UrlDatasetVerifier.classify_feature("URLLength") == "URL_ONLY"
    assert UrlDatasetVerifier.classify_feature("DomainLength") == "URL_ONLY"
    assert UrlDatasetVerifier.classify_feature("IsDomainIP") == "URL_ONLY"
    assert UrlDatasetVerifier.classify_feature("NoOfSubDomain") == "URL_ONLY"
    assert UrlDatasetVerifier.classify_feature("IsHTTPS") == "URL_ONLY"
    assert UrlDatasetVerifier.classify_feature("CharContinuationRate") == "URL_ONLY"

    # WEBPAGE_REQUIRED features (Category B: Production Incompatible)
    assert UrlDatasetVerifier.classify_feature("HasTitle") == "WEBPAGE_REQUIRED"
    assert UrlDatasetVerifier.classify_feature("NoOfImage") == "WEBPAGE_REQUIRED"
    assert UrlDatasetVerifier.classify_feature("HasPasswordField") == "WEBPAGE_REQUIRED"
    assert UrlDatasetVerifier.classify_feature("LineOfCode") == "WEBPAGE_REQUIRED"

    # DNS_REQUIRED features (Category B: Production Incompatible)
    assert UrlDatasetVerifier.classify_feature("DomainAge") == "DNS_REQUIRED"


def test_audit_features_compatibility():
    features = [
        "URLLength", "DomainLength", "IsDomainIP",
        "HasTitle", "NoOfImage", "DomainAge"
    ]
    audit = UrlDatasetVerifier.audit_features_compatibility(features)
    assert audit["total_features"] == 6
    assert audit["production_compatible_count"] == 3
    assert audit["production_incompatible_count"] == 3


def test_url_cross_dataset_overlap():
    df_phiusiil = pd.DataFrame({
        "url": ["https://google.com", "http://malicious-unique.com"]
    })
    df_tranco = pd.DataFrame({
        "url": ["https://google.com", "https://github.com"]
    })

    overlap = UrlDatasetVerifier.find_cross_dataset_overlap(
        df_phiusiil, df_tranco, name_a="PhiUSIIL", name_b="Tranco"
    )

    assert overlap["overlapping_samples"] == 1
    assert overlap["dataset_a_count"] == 2
    assert overlap["dataset_b_count"] == 2
