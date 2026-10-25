"""
Configuration and constants for the Link/URL Phishing pipeline.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import List


@dataclass
class LinkPipelineConfig:
    random_seed: int = 42
    test_size: float = 0.20
    val_size: float = 0.10

    # Threshold settings
    threshold_low: float = 0.50
    threshold_high: float = 0.85

    # Known URL shortener domains
    shortener_domains: List[str] = field(default_factory=lambda: [
        "bit.ly", "goo.gl", "tinyurl.com", "t.co", "ow.ly", "is.gd",
        "buff.ly", "adf.ly", "bit.do", "mcaf.ee", "rebrand.ly"
    ])

    # Suspicious keywords in URL paths or domains
    suspicious_keywords: List[str] = field(default_factory=lambda: [
        "login", "signin", "verify", "update", "banking", "secure",
        "account", "password", "wallet", "support", "auth", "confirm",
        "billing", "paypal", "apple", "microsoft", "google", "recovery"
    ])

    # Base paths
    base_dir: Path = Path(__file__).resolve().parent.parent.parent
    data_raw_dir: Path = base_dir / "data" / "raw"
    data_processed_dir: Path = base_dir / "data" / "processed"
    models_dir: Path = base_dir / "models"


default_link_config = LinkPipelineConfig()
