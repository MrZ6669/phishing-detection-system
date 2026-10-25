"""
Feature extraction pipeline for Email Phishing classification.
Extracts handcrafted cybersecurity indicators and integrates with text vectorizers.
"""
import re
from typing import Dict, Any, List
from ..utils.config import default_config


class EmailFeatureExtractor:
    """
    Extracts structured domain-specific security and stylistic features
    from raw and cleaned email contents.
    """

    def __init__(self, urgency_keywords: List[str] = None):
        self.urgency_keywords = urgency_keywords or default_config.urgency_keywords

    def extract_handcrafted(self, raw_subject: str, raw_body: str, sender: str, cleaned_data: dict) -> Dict[str, float]:
        """Extracts numerical handcrafted security and structural features."""
        combined_raw = f"{raw_subject or ''} {raw_body or ''}"
        cleaned_text = cleaned_data.get("combined_text", "")
        urls = cleaned_data.get("urls", [])

        total_raw_len = max(len(combined_raw), 1)
        total_clean_len = max(len(cleaned_text), 1)

        # 1. Length features
        subject_len = len(raw_subject or "")
        body_len = len(raw_body or "")

        # 2. Uppercase ratio
        upper_chars = sum(1 for c in combined_raw if c.isupper())
        uppercase_ratio = upper_chars / total_raw_len

        # 3. Special character ratio
        special_chars = sum(1 for c in combined_raw if not c.isalnum() and not c.isspace())
        special_char_ratio = special_chars / total_raw_len

        # 4. HTML to text ratio
        html_markup_len = max(0, total_raw_len - total_clean_len)
        html_to_text_ratio = html_markup_len / total_clean_len

        # 5. Urgency keyword matches
        lower_text = cleaned_text.lower()
        urgency_matches = sum(1 for kw in self.urgency_keywords if kw in lower_text)

        # 6. URL count and domain extraction
        url_count = len(urls)
        unique_domains = set()
        for u in urls:
            domain_match = re.search(r'https?://([^/]+)', u.lower())
            if domain_match:
                unique_domains.add(domain_match.group(1))
        domain_count = len(unique_domains)

        # 7. Sender domain mismatch indicator
        sender_domain_mismatch = 0.0
        sender_domain = ""
        if "@" in sender:
            sender_domain = sender.split("@")[-1].strip().lower()
            if sender_domain and unique_domains:
                # If URLs in body don't match sender domain
                if not any(sender_domain in d for d in unique_domains):
                    sender_domain_mismatch = 1.0

        return {
            "subject_length": float(subject_len),
            "body_length": float(body_len),
            "total_raw_length": float(total_raw_len),
            "uppercase_ratio": round(uppercase_ratio, 4),
            "special_char_ratio": round(special_char_ratio, 4),
            "html_to_text_ratio": round(html_to_text_ratio, 4),
            "urgency_matches": float(urgency_matches),
            "url_count": float(url_count),
            "domain_count": float(domain_count),
            "sender_domain_mismatch": sender_domain_mismatch,
        }
