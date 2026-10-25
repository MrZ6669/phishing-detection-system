"""
Dataset loading, deduplication, fail-closed validation, and train/test splitting utilities for URL data.
"""
import os
import hashlib
import zipfile
import requests
import pandas as pd
from typing import Tuple, Dict, Any, Optional
from sklearn.model_selection import train_test_split
from ..utils.config import default_link_config

UCI_PHIUSIIL_PRIMARY_URL = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"


class UrlDataLoader:
    """
    Handles URL dataset loading, integrity hashing, fail-closed verification, and split creation.
    """

    @staticmethod
    def compute_hash(url_string: str) -> str:
        """Computes SHA-256 hash for exact URL deduplication."""
        return hashlib.sha256(url_string.strip().lower().encode("utf-8")).hexdigest()

    @staticmethod
    def compute_file_sha256(filepath: str) -> str:
        """Computes SHA-256 hash of a file on disk."""
        h = hashlib.sha256()
        with open(filepath, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    @classmethod
    def validate_downloaded_zip(cls, zip_path: str, min_size_bytes: int = 10_000_000) -> None:
        """
        Validates that a downloaded file is a genuine, non-corrupted ZIP archive
        and exceeds the expected minimum size threshold (fails closed on tiny HTML/404 payloads).
        """
        if not os.path.exists(zip_path):
            raise RuntimeError(f"Downloaded archive does not exist at {zip_path}")

        file_size = os.path.getsize(zip_path)
        if file_size < min_size_bytes:
            raise RuntimeError(
                f"Downloaded archive is suspiciously small ({file_size} bytes < {min_size_bytes} required). "
                f"This indicates an HTTP error page, 404, or network truncation. SHA-256: {cls.compute_file_sha256(zip_path)}"
            )

        if not zipfile.is_zipfile(zip_path):
            raise RuntimeError(f"File at {zip_path} is not a valid ZIP archive.")

    @classmethod
    def validate_extracted_dataset(
        cls,
        csv_path: str,
        min_rows: int = 100_000,
        expected_url_col: str = "URL",
        expected_label_col: str = "label"
    ) -> pd.DataFrame:
        """
        Validates the extracted CSV for expected schema, minimum row count, and label presence.
        Strictly fails closed rather than allowing small sample or synthetic fallbacks.
        """
        if not os.path.exists(csv_path):
            raise RuntimeError(f"Expected dataset CSV not found at {csv_path}")

        df = pd.read_csv(csv_path)
        actual_rows = len(df)

        if actual_rows < min_rows:
            raise ValueError(
                f"Dataset row count ({actual_rows}) is below the required minimum ({min_rows}). "
                f"A sample or synthetic dataset was provided where the production dataset is required."
            )

        # Case-insensitive column matching
        col_map = {c.lower(): c for c in df.columns}
        has_url = "url" in col_map
        has_label = "label" in col_map

        if not (has_url and has_label):
            raise ValueError(
                f"Dataset missing required URL or label columns. Found columns: {list(df.columns)}"
            )

        actual_label_col = col_map["label"]
        unique_labels = set(df[actual_label_col].unique())
        if len(unique_labels) < 2:
            raise ValueError(f"Dataset must contain at least 2 distinct classes. Found: {unique_labels}")

        return df

    @classmethod
    def acquire_and_validate_phiusiil(
        cls,
        download_url: str = UCI_PHIUSIIL_PRIMARY_URL,
        target_dir: str = ".",
        min_rows: int = 100_000
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Downloads, verifies, extracts, and validates the official UCI PhiUSIIL dataset.
        Fails closed on any error without using synthetic fallbacks.
        """
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        local_zip = os.path.join(target_dir, "phiusiil_dataset.zip")
        expected_csv_name = "PhiUSIIL_Phishing_URL_Dataset.csv"
        extracted_csv = os.path.join(target_dir, expected_csv_name)

        # 1. Download if CSV not already present and verified
        if not os.path.exists(extracted_csv):
            resp = requests.get(download_url, headers=headers, stream=True, timeout=120)
            if resp.status_code != 200:
                raise RuntimeError(
                    f"UCI download failed with HTTP status {resp.status_code} from {download_url}."
                )

            with open(local_zip, "wb") as f:
                for chunk in resp.iter_content(chunk_size=65536):
                    if chunk:
                        f.write(chunk)

            # Validate ZIP
            cls.validate_downloaded_zip(local_zip, min_size_bytes=10_000_000)

            # Extract
            with zipfile.ZipFile(local_zip, "r") as zf:
                zf.extractall(target_dir)

        # 2. Validate CSV integrity
        df = cls.validate_extracted_dataset(extracted_csv, min_rows=min_rows)
        file_hash = cls.compute_file_sha256(extracted_csv)

        metadata = {
            "source_url": download_url,
            "filepath": extracted_csv,
            "file_size_bytes": os.path.getsize(extracted_csv),
            "sha256": file_hash,
            "row_count": len(df),
            "columns": list(df.columns)
        }
        return df, metadata

    @classmethod
    def deduplicate(cls, df: pd.DataFrame, url_column: str = "url") -> pd.DataFrame:
        """
        Deduplicates URL rows strictly BEFORE train/test split.
        """
        if df.empty or url_column not in df.columns:
            return df

        df = df.copy()
        df["_url_hash"] = df[url_column].astype(str).apply(cls.compute_hash)
        df_clean = df.drop_duplicates(subset=["_url_hash"]).drop(columns=["_url_hash"])
        return df_clean

    @classmethod
    def split_data(
        cls,
        df: pd.DataFrame,
        target_column: str = "label",
        test_size: float = None,
        random_state: int = None
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Stratified split ensuring class balance.
        """
        test_size = test_size or default_link_config.test_size
        random_state = random_state or default_link_config.random_seed

        train_df, test_df = train_test_split(
            df,
            test_size=test_size,
            random_state=random_state,
            stratify=df[target_column] if target_column in df.columns else None
        )
        return train_df.reset_index(drop=True), test_df.reset_index(drop=True)
