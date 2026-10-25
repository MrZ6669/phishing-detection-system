"""
Email Dataset Verification, Normalization, and Quality Analysis Utility.
Provides canonical schema enforcement, label normalization, and cross-dataset duplicate auditing.
"""
import hashlib
from typing import Dict, Any, List, Tuple, Optional
import pandas as pd


CANONICAL_EMAIL_COLUMNS = [
    "email_id",
    "sender",
    "subject",
    "body",
    "label",
    "source_dataset"
]

CANONICAL_EMAIL_LABELS = {"phishing", "legitimate"}


class EmailDatasetVerifier:
    """
    Verifies dataset integrity, standardizes schemas, and audits data leakage.
    """

    @staticmethod
    def compute_sha256(content: str) -> str:
        """Calculates SHA-256 hash of a string."""
        if not content:
            return hashlib.sha256(b"").hexdigest()
        return hashlib.sha256(content.encode("utf-8", errors="ignore")).hexdigest()

    @staticmethod
    def normalize_label(raw_label: Any, dataset_source: str = "") -> Tuple[str, bool]:
        """
        Normalizes arbitrary dataset labels to canonical ('phishing', 'legitimate').
        Returns tuple of (canonical_label, is_ambiguous).

        IMPORTANT: Distinguishes between generic commercial spam and actual phishing.
        """
        raw_str = str(raw_label).strip().lower()

        # Definite phishing indicators
        if raw_str in ("1", "phishing", "phish", "fraud", "scam"):
            return "phishing", False

        # Definite legitimate / ham indicators
        if raw_str in ("0", "legitimate", "ham", "legit", "clean", "normal"):
            return "legitimate", False

        # Ambiguous spam indicators: Spam is NOT inherently phishing
        if raw_str in ("spam", "unsolicited"):
            # Flagged as ambiguous because general spam != credential/social engineering phishing
            return "phishing", True

        return "unknown", True

    @classmethod
    def validate_schema(cls, df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validates if DataFrame adheres to canonical schema.
        """
        errors = []
        missing = [col for col in CANONICAL_EMAIL_COLUMNS if col not in df.columns]
        if missing:
            errors.append(f"Missing required canonical columns: {missing}")

        if "label" in df.columns:
            invalid_labels = set(df["label"].unique()) - CANONICAL_EMAIL_LABELS
            if invalid_labels:
                errors.append(f"Non-canonical labels present: {invalid_labels}")

        return (len(errors) == 0, errors)

    @classmethod
    def audit_quality(cls, df: pd.DataFrame, text_column: str = "body") -> Dict[str, Any]:
        """
        Audits missing values, duplicates, and label distribution.
        """
        total = len(df)
        if total == 0:
            return {"total_records": 0, "status": "empty"}

        missing_counts = df.isnull().sum().to_dict()

        # Compute content hash duplicates
        hashes = df[text_column].fillna("").astype(str).apply(cls.compute_sha256)
        duplicate_count = hashes.duplicated().sum()

        label_dist = df["label"].value_counts().to_dict() if "label" in df.columns else {}

        return {
            "total_records": total,
            "missing_values": missing_counts,
            "duplicate_bodies": int(duplicate_count),
            "duplicate_ratio": round(duplicate_count / total, 4) if total > 0 else 0.0,
            "label_distribution": label_dist,
        }

    @classmethod
    def find_cross_dataset_overlap(
        cls,
        df_a: pd.DataFrame,
        df_b: pd.DataFrame,
        name_a: str = "Dataset_A",
        name_b: str = "Dataset_B",
        text_column: str = "body"
    ) -> Dict[str, Any]:
        """
        Identifies identical samples existing across two datasets to prevent cross-dataset leakage.
        """
        hashes_a = set(df_a[text_column].fillna("").astype(str).apply(cls.compute_sha256))
        hashes_b = set(df_b[text_column].fillna("").astype(str).apply(cls.compute_sha256))

        intersection = hashes_a.intersection(hashes_b)

        return {
            "dataset_a": name_a,
            "dataset_b": name_b,
            "dataset_a_count": len(hashes_a),
            "dataset_b_count": len(hashes_b),
            "overlapping_samples": len(intersection),
            "overlap_ratio_a": round(len(intersection) / len(hashes_a), 4) if len(hashes_a) > 0 else 0.0,
            "overlap_ratio_b": round(len(intersection) / len(hashes_b), 4) if len(hashes_b) > 0 else 0.0,
        }
