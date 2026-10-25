"""
Unit tests verifying that invalid downloads, corrupt archives, and undersized/missing datasets
fail closed immediately with explicit exceptions, rather than silently falling back to synthetic data.
"""
import os
import pytest
import pandas as pd
from link.src.data.loader import UrlDataLoader


def test_tiny_payload_fails_closed(tmp_path):
    """
    Verifies that a tiny payload (such as the 9-byte 'NOT FOUND' file with SHA d2623393...)
    is caught and rejected with RuntimeError.
    """
    fake_zip = tmp_path / "tiny_error.zip"
    fake_zip.write_bytes(b"NOT FOUND")

    with pytest.raises(RuntimeError, match="suspiciously small"):
        UrlDataLoader.validate_downloaded_zip(str(fake_zip), min_size_bytes=1000)


def test_corrupt_zip_fails_closed(tmp_path):
    """
    Verifies that a file exceeding size threshold but not a valid ZIP archive
    fails closed with an explicit error.
    """
    fake_zip = tmp_path / "corrupt.zip"
    fake_zip.write_bytes(b"0" * 2000)  # Exceeds min_size_bytes=1000, but not a zip

    with pytest.raises(RuntimeError, match="not a valid ZIP archive"):
        UrlDataLoader.validate_downloaded_zip(str(fake_zip), min_size_bytes=1000)


def test_insufficient_row_count_fails_closed(tmp_path):
    """
    Verifies that an undersized dataset (e.g. 100 rows from a sample fallback)
    fails closed when the production training dataset (>100,000 rows) is required.
    """
    csv_file = tmp_path / "sample_test.csv"
    df_sample = pd.DataFrame({
        "URL": [f"http://example{i}.com" for i in range(100)],
        "label": [0 if i % 2 == 0 else 1 for i in range(100)]
    })
    df_sample.to_csv(csv_file, index=False)

    with pytest.raises(ValueError, match="below the required minimum"):
        UrlDataLoader.validate_extracted_dataset(str(csv_file), min_rows=100_000)


def test_missing_required_columns_fails_closed(tmp_path):
    """
    Verifies that a dataset missing URL or label columns raises ValueError.
    """
    csv_file = tmp_path / "bad_columns.csv"
    df_bad = pd.DataFrame({
        "WrongColA": ["test"] * 50,
        "WrongColB": [1] * 50
    })
    df_bad.to_csv(csv_file, index=False)

    with pytest.raises(ValueError, match="missing required URL or label columns"):
        UrlDataLoader.validate_extracted_dataset(str(csv_file), min_rows=10)


def test_single_class_fails_closed(tmp_path):
    """
    Verifies that a dataset containing only one class fails closed.
    """
    csv_file = tmp_path / "single_class.csv"
    df_single = pd.DataFrame({
        "URL": [f"http://example{i}.com" for i in range(20)],
        "label": [1] * 20  # All legitimate
    })
    df_single.to_csv(csv_file, index=False)

    with pytest.raises(ValueError, match="must contain at least 2 distinct classes"):
        UrlDataLoader.validate_extracted_dataset(str(csv_file), min_rows=10)


def test_valid_dataset_passes(tmp_path):
    """
    Verifies that a valid CSV meeting all schema and row constraints passes cleanly.
    """
    csv_file = tmp_path / "valid.csv"
    df_valid = pd.DataFrame({
        "URL": [f"http://example{i}.com" for i in range(50)],
        "label": [0 if i % 2 == 0 else 1 for i in range(50)]
    })
    df_valid.to_csv(csv_file, index=False)

    df_out = UrlDataLoader.validate_extracted_dataset(str(csv_file), min_rows=50)
    assert len(df_out) == 50
