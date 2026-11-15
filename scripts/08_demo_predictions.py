"""
==============================================================
 SCRIPT 08 - Live Prediction Demo
==============================================================
 Colab:   Paste into a cell and run (after export_reference_models.py).
 Local:   python scripts/08_demo_predictions.py

 Tests the production models on sample URLs and emails without
 starting the API. Edit DEMO_URLS and DEMO_EMAILS below to test
 your own inputs.
==============================================================
"""
import sys, os

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, PROJECT_ROOT

setup_colab(download_url_dataset=False)

import joblib
from link.src.preprocessing.cleaner import UrlCleaner
from link.src.features.extractor import UrlFeatureExtractor

# Correct model locations
URL_MODEL       = os.path.join(PROJECT_ROOT, "link", "models", "link_model.joblib")
MAIL_MODEL      = os.path.join(PROJECT_ROOT, "mail", "models", "mail_model.joblib")
MAIL_VECTORIZER = os.path.join(PROJECT_ROOT, "mail", "models", "mail_vectorizer.joblib")

URL_FEATURES = [
    "URLLength", "DomainLength", "IsDomainIP", "TLDLength",
    "NoOfSubDomain", "NoOfLettersInURL", "NoOfDegitsInURL",
    "NoOfEqualsInURL", "NoOfQMarkInURL", "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL", "SpcharRatioInURL", "IsHTTPS",
    "CharContinuationRate", "TLDLegitimateProb", "URLCharProb",
    "URLSimilarityIndex", "NoOfObfuscatedChar", "ObfuscationRatio",
    "LetterRatioInURL", "DegitRatioInURL", "EqualsRatioInURL",
    "QmarkRatioInURL", "AmpersandRatioInURL", "OtherSpcharRatioInURL",
]

# ── Edit these to test your own samples ──────────────────────────────────────
DEMO_URLS = [
    "https://www.google.com",
    "https://www.paypal.com/signin",
    "http://paypal-secure-login.xyz/account/verify?token=abc123",
    "http://192.168.1.1/phish/login.html",
    "https://docs.python.org/3/library/os.html",
    "http://bit.ly/3xAm9Z",
    "http://secure-update-bankofamerica.gq/login?user=victim&redirect=steal",
]

DEMO_EMAILS = [
    "Dear customer, your account has been suspended. Click here to verify: http://fake-bank.xyz/verify",
    "Hi! Meeting is at 3pm tomorrow. See you there.",
    "URGENT: You have won $1,000,000! Send your bank details NOW to claim your prize!",
    "Please find attached the quarterly report as discussed.",
    "Your password will expire in 24 hours. Login immediately at http://paypal-reset.top/reset",
]
# ─────────────────────────────────────────────────────────────────────────────


def separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def predict_url(model, url):
    cleaner   = UrlCleaner()
    extractor = UrlFeatureExtractor()
    parsed    = cleaner.parse_components(url)
    features  = extractor.extract_features(parsed)
    row       = [features.get(f, 0.0) for f in URL_FEATURES]
    proba     = model.predict_proba([row])[0]
    label     = model.predict([row])[0]
    return label, proba[1]


def predict_email(classifier, vectorizer, text):
    """Predict phishing probability for a single email text."""
    if vectorizer is not None:
        X = vectorizer.transform([text])
    else:
        X = [text]
    proba = classifier.predict_proba(X)[0]
    label = classifier.predict(X)[0]
    return label, proba[1]


def run_demo():
    separator("Loading Models")
    url_loaded  = False
    mail_loaded = False

    if os.path.exists(URL_MODEL):
        url_model = joblib.load(URL_MODEL)
        url_loaded = True
        print(f"  URL model   : {URL_MODEL}")
    else:
        print(f"  [SKIP] URL model not found: {URL_MODEL}")
        print("  Run export_reference_models.py first.")

    if os.path.exists(MAIL_MODEL):
        mail_classifier = joblib.load(MAIL_MODEL)
        mail_vectorizer = joblib.load(MAIL_VECTORIZER) if os.path.exists(MAIL_VECTORIZER) else None
        mail_loaded = True
        print(f"  Email model      : {MAIL_MODEL}")
        if mail_vectorizer:
            print(f"  Email vectorizer : {MAIL_VECTORIZER}")
    else:
        print(f"  [SKIP] Email model not found: {MAIL_MODEL}")
        print("  Run export_reference_models.py first.")

    if url_loaded:
        separator("URL Predictions (Random Forest)")
        print(f"  {'URL':<60}  {'Verdict':>10}  {'Phishing%':>10}")
        print(f"  {'-'*60}  {'-'*10}  {'-'*10}")
        for url in DEMO_URLS:
            try:
                label, prob = predict_url(url_model, url)
                verdict = "PHISHING" if label == 1 else "Legitimate"
                display = url[:58] + ".." if len(url) > 60 else url
                print(f"  {display:<60}  {verdict:>10}  {prob*100:>9.1f}%")
            except Exception as exc:
                print(f"  [ERROR] {url[:40]}: {exc}")

    if mail_loaded:
        separator("Email Predictions (Logistic Regression + TF-IDF)")
        for i, text in enumerate(DEMO_EMAILS, 1):
            try:
                label, prob = predict_email(mail_classifier, mail_vectorizer, text)
                verdict = "PHISHING" if label == 1 else "Legitimate"
                snippet = text[:70] + "..." if len(text) > 70 else text
                print(f"\n  [{i}] {verdict}  ({prob*100:.1f}% phishing confidence)")
                print(f"      \"{snippet}\"")
            except Exception as exc:
                print(f"  [ERROR] Sample {i}: {exc}")

    separator("Demo Complete")


if __name__ == "__main__":
    run_demo()
