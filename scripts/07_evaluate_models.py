"""
==============================================================
 SCRIPT 07 - Model Evaluation Report
==============================================================
 Colab:   Paste into a cell and run (after export_reference_models.py).
 Local:   python scripts/07_evaluate_models.py

 Prints full metrics for both models:
   - Accuracy, Precision, Recall, F1
   - Confusion matrix
   - Classification report

 Prerequisites
 -------------
   ml_service/models/link_model.joblib  (run export_reference_models.py)
   ml_service/models/mail_model.joblib  (run export_reference_models.py)
   data/splits/url_test.csv             (run 06_split_dataset.py)
   data/splits/email_test.csv           (run 06_split_dataset.py)
==============================================================
"""
import sys, os

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, PROJECT_ROOT, data_path

setup_colab(download_url_dataset=False)

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)

# Correct model locations
URL_MODEL        = os.path.join(PROJECT_ROOT, "link", "models", "link_model.joblib")
MAIL_MODEL       = os.path.join(PROJECT_ROOT, "mail", "models", "mail_model.joblib")
MAIL_VECTORIZER  = os.path.join(PROJECT_ROOT, "mail", "models", "mail_vectorizer.joblib")
URL_TEST   = data_path("splits", "url_test.csv")
MAIL_TEST  = data_path("splits", "email_test.csv")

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


def separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_metrics(y_true, y_pred, model_name):
    print(f"\n  Model     : {model_name}")
    print(f"  Accuracy  : {accuracy_score(y_true, y_pred)*100:.2f}%")
    print(f"  Precision : {precision_score(y_true, y_pred, zero_division=0)*100:.2f}%")
    print(f"  Recall    : {recall_score(y_true, y_pred, zero_division=0)*100:.2f}%")
    print(f"  F1 Score  : {f1_score(y_true, y_pred, zero_division=0)*100:.2f}%")
    print(f"\n  Classification Report:")
    print(classification_report(y_true, y_pred,
                                target_names=["Legitimate (0)", "Phishing (1)"],
                                zero_division=0))
    cm = confusion_matrix(y_true, y_pred)
    print(f"  Confusion Matrix (rows=actual, cols=predicted):")
    print(f"               Legit   Phishing")
    print(f"  Legit     {cm[0][0]:>8,}  {cm[0][1]:>8,}")
    print(f"  Phishing  {cm[1][0]:>8,}  {cm[1][1]:>8,}")


def evaluate_url_model():
    separator("URL Model (Random Forest)")
    if not os.path.exists(URL_MODEL):
        print(f"  [SKIP] Model not found: {URL_MODEL}")
        print("  Run export_reference_models.py first.")
        return
    if not os.path.exists(URL_TEST):
        print(f"  [SKIP] Test split not found: {URL_TEST}")
        print("  Run 06_split_dataset.py first.")
        return

    model = joblib.load(URL_MODEL)
    df    = pd.read_csv(URL_TEST)
    df.columns = [c.strip() for c in df.columns]

    available = [f for f in URL_FEATURES if f in df.columns]
    if len(available) < len(URL_FEATURES):
        print(f"  [WARN] {len(available)}/{len(URL_FEATURES)} features found in test CSV.")

    label_col = next((c for c in df.columns if c.lower() == "label"), None)
    if not label_col:
        print("  [ERROR] No label column in test CSV.")
        return

    X_test = df[available].values
    y_true = df[label_col].astype(int).values
    y_pred = model.predict(X_test)

    print_metrics(y_true, y_pred, "Random Forest (URL)")


def evaluate_mail_model():
    separator("Email Model (Logistic Regression + TF-IDF)")
    if not os.path.exists(MAIL_MODEL):
        print(f"  [SKIP] Model not found: {MAIL_MODEL}")
        print("  Run export_reference_models.py first.")
        return
    if not os.path.exists(MAIL_TEST):
        print(f"  [SKIP] Test split not found: {MAIL_TEST}")
        print("  Run 06_split_dataset.py first.")
        return

    classifier = joblib.load(MAIL_MODEL)
    vectorizer = joblib.load(MAIL_VECTORIZER) if os.path.exists(MAIL_VECTORIZER) else None

    df = pd.read_csv(MAIL_TEST)
    df.columns = [c.strip().lower() for c in df.columns]

    text_col  = next((c for c in df.columns if c in ["text", "body", "message", "content"]), None)
    label_col = next((c for c in df.columns if c == "label"), None)

    if not text_col or not label_col:
        print("  [ERROR] Missing text or label column.")
        return

    texts  = df[text_col].astype(str).fillna("").tolist()
    y_true = df[label_col].astype(int).values

    X_test = vectorizer.transform(texts) if vectorizer is not None else texts
    y_pred = classifier.predict(X_test)

    print_metrics(y_true, y_pred, "Logistic Regression (Email)")


if __name__ == "__main__":
    separator("Model Evaluation Report")
    evaluate_url_model()
    evaluate_mail_model()
    separator("Evaluation Complete")
