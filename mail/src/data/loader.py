"""
Dataset loading, deduplication, and train/test splitting utilities for email data.
Prevents data leakage across splits.
"""
import hashlib
import pandas as pd
from typing import Tuple
from sklearn.model_selection import train_test_split
from ..utils.config import default_config


class EmailDataLoader:
    """
    Handles dataset ingest, validation, and leak-free splitting.
    """

    @staticmethod
    def compute_hash(text: str) -> str:
        """Computes SHA-256 fingerprint for deduplication."""
        return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()

    @classmethod
    def deduplicate(cls, df: pd.DataFrame, text_column: str = "text") -> pd.DataFrame:
        """
        Deduplicates records based on content hash BEFORE train/test split
        to strictly prevent cross-split data leakage.
        """
        if df.empty or text_column not in df.columns:
            return df

        df = df.copy()
        df["_content_hash"] = df[text_column].astype(str).apply(cls.compute_hash)
        initial_count = len(df)
        df_clean = df.drop_duplicates(subset=["_content_hash"]).drop(columns=["_content_hash"])
        dropped = initial_count - len(df_clean)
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
        Stratified split ensuring balanced phishing/legitimate distribution.
        """
        test_size = test_size or default_config.test_size
        random_state = random_state or default_config.random_seed

        train_df, test_df = train_test_split(
            df,
            test_size=test_size,
            random_state=random_state,
            stratify=df[target_column] if target_column in df.columns else None
        )
        return train_df.reset_index(drop=True), test_df.reset_index(drop=True)
