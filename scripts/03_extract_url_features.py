"""
==============================================================
 SCRIPT 03 - URL Feature Extraction (25 Lexical Features)
==============================================================
 Colab:   Paste into a cell and run — setup is automatic.
 Local:   python scripts/03_extract_url_features.py

 Input    : data/url_dataset_clean.csv  (run script 02 first)
 Output   : data/url_features.csv

 Extracts the 25 Category-A PhiUSIIL lexical features.
 Zero network requests — pure string analysis.
==============================================================
"""
import sys, os

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, PROJECT_ROOT, data_path

setup_colab(download_url_dataset=False)  # dataset not needed here, just repo

import pandas as pd
from link.src.preprocessing.cleaner import UrlCleaner
from link.src.features.extractor import UrlFeatureExtractor

CSV_IN  = data_path("url_dataset_clean.csv")
CSV_OUT = data_path("url_features.csv")

FEATURE_NAMES = [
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


def extract_url_features(csv_in, csv_out):
    separator("1. Loading Cleaned Dataset")
    if not os.path.exists(csv_in):
        print(f"[ERROR] Not found: {csv_in}")
        print("  Run 02_clean_url_dataset.py first.")
        sys.exit(1)

    df = pd.read_csv(csv_in)
    url_col = next((c for c in df.columns if c.lower() == "url"), None)
    if not url_col:
        print("[ERROR] No 'url' column found.")
        sys.exit(1)
    print(f"  Loaded {len(df):,} rows")

    separator("2. Extracting Lexical Features")
    extractor = UrlFeatureExtractor()
    cleaner   = UrlCleaner()

    records = []
    for i, row in df.iterrows():
        raw_url = str(row[url_col])
        try:
            parsed   = cleaner.parse_components(raw_url)
            features = extractor.extract_features(parsed)
        except Exception:
            features = {f: 0.0 for f in FEATURE_NAMES}
        records.append(features)

        if (i + 1) % 50_000 == 0:
            print(f"  Processed {i+1:,} / {len(df):,} URLs ...")

    features_df = pd.DataFrame(records)

    separator("3. Attaching Labels and URLs")
    label_col = next((c for c in df.columns if c.lower() == "label"), None)
    if label_col:
        features_df["label"] = df[label_col].values
    features_df["url"] = df[url_col].values

    separator("4. Feature Summary")
    print(f"  Feature columns : {len(FEATURE_NAMES)}")
    print(f"  Total rows      : {len(features_df):,}")
    print(features_df[FEATURE_NAMES].describe().round(4).to_string())

    separator("5. Saving Feature Matrix")
    os.makedirs(os.path.dirname(csv_out), exist_ok=True)
    features_df.to_csv(csv_out, index=False)
    print(f"  Saved to : {csv_out}")

    separator("Feature Extraction Complete")


if __name__ == "__main__":
    extract_url_features(CSV_IN, CSV_OUT)
