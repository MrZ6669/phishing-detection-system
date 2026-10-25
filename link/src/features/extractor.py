"""
Lexical feature extractor for URL Phishing classification.
Extracts purely lexical features conforming strictly to the Zero-Fetch policy
and the 25 Category A features from PhiUSIIL.
"""
import re
import math
import ipaddress
from typing import Dict, Any, List
from ..utils.config import default_link_config

PHI_CATEGORY_A_FEATURES = [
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
]

HIGH_LEGIT_TLDS = {"com", "org", "edu", "gov", "net", "mil", "de", "uk", "jp", "ca", "au", "fr"}
HIGH_RISK_TLDS = {"xyz", "top", "work", "click", "loan", "fit", "gq", "cf", "ml", "ga", "tk"}


class UrlFeatureExtractor:
    """
    Extracts purely lexical features from URLs without making any network requests.
    """

    def __init__(
        self,
        suspicious_keywords: List[str] = None,
        shorteners: List[str] = None
    ):
        self.suspicious_keywords = suspicious_keywords or default_link_config.suspicious_keywords
        self.shorteners = shorteners or default_link_config.shortener_domains

    @staticmethod
    def calculate_shannon_entropy(text: str) -> float:
        """Calculates Shannon entropy of a string (measures randomness/obfuscation)."""
        if not text:
            return 0.0
        entropy = 0.0
        length = len(text)
        counts = {}
        for char in text:
            counts[char] = counts.get(char, 0) + 1
        for count in counts.values():
            p = count / length
            entropy -= p * math.log2(p)
        return round(entropy, 4)

    @staticmethod
    def is_ip_address(host: str) -> bool:
        """Checks if host is an IPv4 or IPv6 address."""
        if not host:
            return False
        try:
            ipaddress.ip_address(host)
            return True
        except ValueError:
            return False

    @staticmethod
    def get_tld(host: str) -> str:
        """Extracts TLD portion of domain."""
        parts = host.split(".")
        return parts[-1] if len(parts) > 1 and not parts[-1].isdigit() else ""

    @staticmethod
    def calculate_continuation_rate(text: str) -> float:
        """Measures maximum run length of consecutive character repetitions."""
        if not text:
            return 0.0
        max_run = 1
        current_run = 1
        for i in range(1, len(text)):
            if text[i] == text[i - 1]:
                current_run += 1
                max_run = max(max_run, current_run)
            else:
                current_run = 1
        return round(max_run / len(text), 4)

    def extract_features(self, parsed_components: dict) -> Dict[str, float]:
        """
        Extracts lexical features dictionary aligned with model feature contract.
        Contains the 25 Category A features and security heuristics.
        """
        url = parsed_components.get("normalized_url", "")
        host = parsed_components.get("host", "")
        scheme = parsed_components.get("scheme", "")
        path = parsed_components.get("path", "")

        url_len = max(len(url), 1)
        domain_len = len(host)
        tld = self.get_tld(host)
        tld_len = len(tld)

        # Subdomains
        subdomain_parts = host.split(".")
        subdomain_count = max(0, len(subdomain_parts) - 2)

        # Character counts
        letters = sum(1 for c in url if c.isalpha())
        digits = sum(1 for c in url if c.isdigit())
        equals = url.count("=")
        qmarks = url.count("?")
        ampersands = url.count("&")
        dots = url.count(".")
        hyphens = url.count("-")
        other_spchars = sum(1 for c in url if not c.isalnum() and c not in [":", "/", "=", "?", "&"])
        all_spchars = sum(1 for c in url if not c.isalnum() and c not in [":", "/"])

        # Obfuscation
        obfuscated_matches = re.findall(r'%[0-9a-fA-F]{2}', url)
        no_obfuscated = len(obfuscated_matches)

        # Indicators
        is_ip = 1.0 if self.is_ip_address(host) else 0.0
        is_https = 1.0 if scheme == "https" else 0.0
        is_shortener = 1.0 if any(s in host for s in self.shorteners) else 0.0

        # TLD legitimacy prior
        if tld in HIGH_LEGIT_TLDS:
            tld_prob = 0.85
        elif tld in HIGH_RISK_TLDS:
            tld_prob = 0.15
        else:
            tld_prob = 0.50

        # Ratios
        continuation_rate = self.calculate_continuation_rate(url)
        spchar_ratio = round(all_spchars / url_len, 4)
        letter_ratio = round(letters / url_len, 4)
        digit_ratio = round(digits / url_len, 4)
        equals_ratio = round(equals / url_len, 4)
        qmark_ratio = round(qmarks / url_len, 4)
        amp_ratio = round(ampersands / url_len, 4)
        other_spchar_ratio = round(other_spchars / url_len, 4)
        obfuscation_ratio = round((no_obfuscated * 3) / url_len, 4)

        # Entropy & Keywords
        entropy = self.calculate_shannon_entropy(host)
        lower_url = url.lower()
        keyword_hits = sum(1 for kw in self.suspicious_keywords if kw in lower_url)

        return {
            # 25 Category A Features (Exact PhiUSIIL schema)
            "URLLength": float(len(url)),
            "DomainLength": float(domain_len),
            "IsDomainIP": is_ip,
            "TLDLength": float(tld_len),
            "NoOfSubDomain": float(subdomain_count),
            "NoOfLettersInURL": float(letters),
            "NoOfDegitsInURL": float(digits),
            "NoOfEqualsInURL": float(equals),
            "NoOfQMarkInURL": float(qmarks),
            "NoOfAmpersandInURL": float(ampersands),
            "NoOfOtherSpecialCharsInURL": float(other_spchars),
            "SpcharRatioInURL": spchar_ratio,
            "IsHTTPS": is_https,
            "CharContinuationRate": continuation_rate,
            "TLDLegitimateProb": tld_prob,
            "URLCharProb": round(letters / url_len, 4),
            "URLSimilarityIndex": 1.0 if keyword_hits > 0 else 0.0,
            "NoOfObfuscatedChar": float(no_obfuscated),
            "ObfuscationRatio": obfuscation_ratio,
            "LetterRatioInURL": letter_ratio,
            "DegitRatioInURL": digit_ratio,
            "EqualsRatioInURL": equals_ratio,
            "QmarkRatioInURL": qmark_ratio,
            "AmpersandRatioInURL": amp_ratio,
            "OtherSpcharRatioInURL": other_spchar_ratio,

            # General explainability aliases
            "url_length": float(len(url)),
            "domain_length": float(domain_len),
            "dot_count": float(dots),
            "hyphen_count": float(hyphens),
            "digit_count": float(digits),
            "special_char_count": float(all_spchars),
            "subdomain_count": float(subdomain_count),
            "is_ip_address": is_ip,
            "is_https": is_https,
            "is_shortener": is_shortener,
            "suspicious_keyword_count": float(keyword_hits),
            "domain_entropy": float(entropy)
        }
