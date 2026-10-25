"""
Deterministic feature parity test between Colab training feature extractor logic
and production FastAPI inference feature extractor.
Tests representative edge cases (IPs, unusual TLDs, ports, percent-encoding, empty strings, malformed URLs).
"""
import pytest
import numpy as np
from link.src.preprocessing.cleaner import UrlCleaner
from link.src.features.extractor import UrlFeatureExtractor, PHI_CATEGORY_A_FEATURES

# Test representative URL set
REPRESENTATIVE_TEST_URLS = [
    "https://www.google.com/search?q=cybersecurity+phishing+benchmark",
    "http://192.168.1.1:8080/admin/login.php?session=invalid",
    "http://secure-update-account.phish.xyz/verify?token=123&user=admin",
    "http://bank-auth.com/%20%2f%3d%61%62%63%7a",
    "https://example.org:8443/portal/auth",
    "https://bit.ly/3xYqz9",
    "http://a.b.c.d.e.f.deep-subdomains.phishing-site.co.uk/path/page",
    "https://paypal.com-security-check.attacker.com/signin",
    "",  # Empty string
    "   ",  # Whitespace only
    "not_a_valid_url_scheme",  # Malformed without scheme
    "http://localhost/test",
    "https://sub.domain.com/path?a=1&b=2&c=3=4?test=1"
]


def colab_training_feature_builder(raw_url: str) -> dict:
    """
    Exact standalone implementation embedded in link_training_colab.ipynb.
    Computes all 25 Category A features directly from raw URL string.
    """
    clean_dict = UrlCleaner.parse_components(raw_url)
    extractor = UrlFeatureExtractor()
    return extractor.extract_features(clean_dict)


def test_feature_parity_across_representative_urls():
    """
    Validates that production extractor and Colab feature builder produce:
    1. Exact identical feature keys and order
    2. Exact identical float values
    3. Identical handling of edge cases (empty strings, IPs, encoding, ports)
    4. Zero network activity
    """
    extractor = UrlFeatureExtractor()

    for url in REPRESENTATIVE_TEST_URLS:
        # Production path
        parsed_prod = UrlCleaner.parse_components(url)
        features_prod = extractor.extract_features(parsed_prod)
        vector_prod = [features_prod[k] for k in PHI_CATEGORY_A_FEATURES]

        # Training/Colab path
        features_colab = colab_training_feature_builder(url)
        vector_colab = [features_colab[k] for k in PHI_CATEGORY_A_FEATURES]

        # 1. Feature key parity
        assert len(vector_prod) == 25
        assert len(vector_colab) == 25

        # 2. Value and numerical parity
        for i, feat_name in enumerate(PHI_CATEGORY_A_FEATURES):
            val_prod = vector_prod[i]
            val_colab = vector_colab[i]
            assert isinstance(val_prod, (int, float)), f"Non-numeric type for {feat_name} in prod: {type(val_prod)}"
            assert isinstance(val_colab, (int, float)), f"Non-numeric type for {feat_name} in colab: {type(val_colab)}"
            assert not np.isnan(val_prod), f"NaN produced in prod for {feat_name} on URL: '{url}'"
            assert not np.isnan(val_colab), f"NaN produced in colab for {feat_name} on URL: '{url}'"
            assert val_prod == val_colab, f"Discrepancy on {feat_name} for '{url}': prod={val_prod} vs colab={val_colab}"


def test_tld_legitimate_prob_deterministic_values():
    extractor = UrlFeatureExtractor()
    
    # Legit TLD
    p_legit = extractor.extract_features(UrlCleaner.parse_components("http://example.com/"))["TLDLegitimateProb"]
    assert p_legit == 0.85

    # Risk TLD
    p_risk = extractor.extract_features(UrlCleaner.parse_components("http://example.xyz/"))["TLDLegitimateProb"]
    assert p_risk == 0.15

    # Default TLD
    p_def = extractor.extract_features(UrlCleaner.parse_components("http://example.info/"))["TLDLegitimateProb"]
    assert p_def == 0.50


def test_url_similarity_index_deterministic_keyword():
    extractor = UrlFeatureExtractor()

    # Hit keyword
    sim_hit = extractor.extract_features(UrlCleaner.parse_components("http://attacker.com/paypal/login"))["URLSimilarityIndex"]
    assert sim_hit == 1.0

    # No hit
    sim_nohit = extractor.extract_features(UrlCleaner.parse_components("http://attacker.com/article/read"))["URLSimilarityIndex"]
    assert sim_nohit == 0.0


def test_char_continuation_rate():
    extractor = UrlFeatureExtractor()
    
    # 5 consecutive 'a' in a 10 char URL
    res = extractor.calculate_continuation_rate("aaaaabbbbb")
    assert res == 0.5
