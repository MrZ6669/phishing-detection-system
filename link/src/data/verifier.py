"""
URL Dataset Verification, Normalization, and Feature Compatibility Classifier.
Enforces Zero-Fetch policy and audits dataset quality.
"""
import hashlib
from urllib.parse import urlparse
from typing import Dict, Any, List, Tuple, Set
import pandas as pd


CANONICAL_URL_COLUMNS = [
    "url_id",
    "url",
    "label",
    "source_dataset"
]

CANONICAL_URL_LABELS = {"phishing", "legitimate"}

# Feature classification mappings for PhiUSIIL and general URL detection
URL_ONLY_FEATURES: Set[str] = {
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "NoOfLettersInURL",
    "NoOfDegitsInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpcharRatioInURL",
    "IsHTTPS",
    "CharContinuationRate",
    "TLDLegitimateProb",
    "URLCharProb",
    "URLSimilarityIndex",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "LetterRatioInURL",
    "DegitRatioInURL",
    "EqualsRatioInURL",
    "QmarkRatioInURL",
    "AmpersandRatioInURL",
    "OtherSpcharRatioInURL"
}

WEBPAGE_REQUIRED_FEATURES: Set[str] = {
    "HasTitle",
    "Title",
    "DomainTitleMatchScore",
    "URLTitleMatchScore",
    "HasFavicon",
    "Robots",
    "IsResponsive",
    "NoOfURLRedirect",
    "NoOfSelfRedirect",
    "HasDescription",
    "NoOfPopup",
    "NoOfiFrame",
    "HasExternalFormSubmit",
    "HasSocialNet",
    "HasSubmitButton",
    "HasHiddenFields",
    "HasPasswordField",
    "Bank",
    "Pay",
    "Crypto",
    "NoOfImage",
    "NoOfCSS",
    "NoOfJS",
    "NoOfSelfRef",
    "NoOfEmptyRef",
    "NoOfExternalRef",
    "LineOfCode",
    "LargestLineLength"
}

DNS_REQUIRED_FEATURES: Set[str] = {
    "DomainRegistrationLength",
    "DomainAge",
    "DNSRecord",
    "GoogleIndex",
    "PageRank"
}


class UrlDatasetVerifier:
    """
    Validates URL dataset integrity, enforces Zero-Fetch policy, and verifies canonical schemas.
    """

    @staticmethod
    def compute_sha256(url_string: str) -> str:
        """Calculates SHA-256 hash of normalized URL string."""
        clean = (url_string or "").strip().lower()
        return hashlib.sha256(clean.encode("utf-8")).hexdigest()

    @staticmethod
    def normalize_label(raw_label: Any, dataset_source: str = "") -> Tuple[str, bool]:
        """
        Normalizes dataset labels to canonical ('phishing', 'legitimate').
        NOTE ON PHIUSIIL: In official UCI PhiUSIIL dataset, 1 = legitimate, 0 = phishing.
        """
        raw_str = str(raw_label).strip().lower()

        # Handle PhiUSIIL specific mapping
        if "phiusiil" in dataset_source.lower():
            if raw_str in ("1", "1.0", "legitimate"):
                return "legitimate", False
            elif raw_str in ("0", "0.0", "phishing"):
                return "phishing", False

        # Generic mapping
        if raw_str in ("phishing", "phish", "bad", "malicious"):
            return "phishing", False
        elif raw_str in ("legitimate", "legit", "good", "benign"):
            return "legitimate", False

        # If 1/0 without explicit dataset context, flag for manual review
        if raw_str in ("1", "1.0"):
            return "phishing", True  # Many non-PhiUSIIL datasets use 1 for phishing
        elif raw_str in ("0", "0.0"):
            return "legitimate", True

        return "unknown", True

    @classmethod
    def validate_schema(cls, df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """Validates if DataFrame adheres to canonical URL schema."""
        errors = []
        missing = [col for col in CANONICAL_URL_COLUMNS if col not in df.columns]
        if missing:
            errors.append(f"Missing required canonical columns: {missing}")

        if "label" in df.columns:
            invalid_labels = set(df["label"].unique()) - CANONICAL_URL_LABELS
            if invalid_labels:
                errors.append(f"Non-canonical labels present: {invalid_labels}")

        return (len(errors) == 0, errors)

    @classmethod
    def classify_feature(cls, feature_name: str) -> str:
        """
        Categorizes a feature for Zero-Fetch architectural compatibility.
        Returns: 'URL_ONLY', 'WEBPAGE_REQUIRED', 'DNS_REQUIRED', or 'UNKNOWN'
        """
        name_clean = feature_name.strip()
        if name_clean in URL_ONLY_FEATURES:
            return "URL_ONLY"
        elif name_clean in WEBPAGE_REQUIRED_FEATURES:
            return "WEBPAGE_REQUIRED"
        elif name_clean in DNS_REQUIRED_FEATURES:
            return "DNS_REQUIRED"
        return "UNKNOWN"

    @classmethod
    def audit_features_compatibility(cls, feature_list: List[str]) -> Dict[str, Any]:
        """
        Audits a list of features against Zero-Fetch production constraints.
        """
        category_counts = {
            "URL_ONLY": [],
            "WEBPAGE_REQUIRED": [],
            "DNS_REQUIRED": [],
            "UNKNOWN": []
        }

        for f in feature_list:
            cat = cls.classify_feature(f)
            category_counts[cat].append(f)

        return {
            "total_features": len(feature_list),
            "production_compatible_count": len(category_counts["URL_ONLY"]),
            "production_incompatible_count": len(category_counts["WEBPAGE_REQUIRED"]) + len(category_counts["DNS_REQUIRED"]),
            "categories": category_counts
        }

    @classmethod
    def find_cross_dataset_overlap(
        cls,
        df_a: pd.DataFrame,
        df_b: pd.DataFrame,
        name_a: str = "Dataset_A",
        name_b: str = "Dataset_B",
        url_column: str = "url"
    ) -> Dict[str, Any]:
        """
        Identifies exact URL overlaps between two datasets to prevent test leakage.
        """
        hashes_a = set(df_a[url_column].fillna("").astype(str).apply(cls.compute_sha256))
        hashes_b = set(df_b[url_column].fillna("").astype(str).apply(cls.compute_sha256))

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
