"""
Unit tests for Email dataset verification and quality analysis.
"""
import pytest
import pandas as pd
from mail.src.data.verifier import EmailDatasetVerifier, CANONICAL_EMAIL_COLUMNS


def test_email_schema_validation_success():
    df = pd.DataFrame({
        "email_id": ["E1", "E2"],
        "sender": ["a@test.com", "b@test.com"],
        "subject": ["Hello", "Alert"],
        "body": ["Normal email body", "Urgent phishing body"],
        "label": ["legitimate", "phishing"],
        "source_dataset": ["Enron", "Nazario"]
    })
    is_valid, errors = EmailDatasetVerifier.validate_schema(df)
    assert is_valid is True
    assert len(errors) == 0


def test_email_schema_validation_failure():
    df_missing = pd.DataFrame({
        "body": ["Email without schema"],
        "label": ["invalid_label"]
    })
    is_valid, errors = EmailDatasetVerifier.validate_schema(df_missing)
    assert is_valid is False
    assert len(errors) >= 2


def test_email_label_normalization():
    # Phishing
    label, amb = EmailDatasetVerifier.normalize_label("1")
    assert label == "phishing" and amb is False

    label, amb = EmailDatasetVerifier.normalize_label("phish")
    assert label == "phishing" and amb is False

    # Legitimate
    label, amb = EmailDatasetVerifier.normalize_label("0")
    assert label == "legitimate" and amb is False

    label, amb = EmailDatasetVerifier.normalize_label("ham")
    assert label == "legitimate" and amb is False

    # Spam != Phishing distinction
    label, amb = EmailDatasetVerifier.normalize_label("spam")
    assert label == "phishing" and amb is True  # Ambiguity flag raised


def test_email_cross_dataset_overlap():
    df_ceas = pd.DataFrame({
        "body": ["Identical campaign text", "Unique CEAS text"]
    })
    df_nazario = pd.DataFrame({
        "body": ["Identical campaign text", "Unique Nazario text"]
    })

    overlap = EmailDatasetVerifier.find_cross_dataset_overlap(
        df_ceas, df_nazario, name_a="CEAS", name_b="Nazario"
    )

    assert overlap["overlapping_samples"] == 1
    assert overlap["dataset_a_count"] == 2
    assert overlap["dataset_b_count"] == 2
