"""
Configuration and constants for the Mail Phishing pipeline.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


@dataclass
class MailPipelineConfig:
    random_seed: int = 42
    test_size: float = 0.20
    val_size: float = 0.10

    # Threshold settings
    threshold_low: float = 0.50
    threshold_high: float = 0.85

    # Feature extraction settings
    max_features_word: int = 5000
    max_features_char: int = 5000
    ngram_range_word: tuple = (1, 2)
    ngram_range_char: tuple = (3, 5)

    # Keywords for handcrafted urgency features
    urgency_keywords: List[str] = field(default_factory=lambda: [
        "urgent", "immediately", "account suspended", "verify your account",
        "action required", "unauthorized access", "password expired",
        "billing issue", "wire transfer", "security alert", "click here",
        "update payment", "limited time", "suspended", "compromised"
    ])

    # Artifact paths (configurable via environment or paths)
    base_dir: Path = Path(__file__).resolve().parent.parent.parent
    data_raw_dir: Path = base_dir / "data" / "raw"
    data_processed_dir: Path = base_dir / "data" / "processed"
    models_dir: Path = base_dir / "models"


default_config = MailPipelineConfig()
