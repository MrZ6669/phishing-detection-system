"""
==============================================================
 SCRIPT 02 - URL Dataset Cleaning
==============================================================
 Colab:   Paste into a cell and run — setup is automatic.
 Local:   python scripts/02_clean_url_dataset.py

 Steps
 -----
 1. Load raw PhiUSIIL CSV
 2. Normalise column names to lowercase
 3. Drop rows where URL or label is null
 4. Strip whitespace from URL strings
 5. Deduplicate by SHA-256 URL hash (before any split)
 6. Validate label set is exactly {0, 1}
 7. Save cleaned dataset to data/url_dataset_clean.csv
==============================================================
"""
import sys, os, hashlib

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, PROJECT_ROOT, get_url_csv, data_path

setup_colab(download_url_dataset=True)

import pandas as pd

CSV_IN  = get_url_csv()
CSV_OUT = data_path("url_dataset_clean.csv")


def separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def sha256_url(url_str):
    return hashlib.sha256(url_str.strip().lower().encode("utf-8")).hexdigest()


def clean_url_dataset(csv_in, csv_out):
    separator("1. Loading Raw Dataset")
    if not os.path.exists(csv_in):
        print(f"[ERROR] Not found: {csv_in}")
        sys.exit(1)
    df = pd.read_csv(csv_in)
    print(f"  Rows loaded : {len(df):,}")

    separator("2. Normalising Column Names")
    df.columns = [c.strip().lower() for c in df.columns]
    print(f"  Columns : {list(df.columns)}")

    url_col   = next((c for c in df.columns if c == "url"), None)
    label_col = next((c for c in df.columns if c == "label"), None)
    if not url_col or not label_col:
        print("[ERROR] Missing 'url' or 'label' column after normalisation.")
        sys.exit(1)

    separator("3. Dropping Null URL / Label Rows")
    before = len(df)
    df = df.dropna(subset=[url_col, label_col])
    print(f"  Dropped (null)   : {before - len(df):,}")
    print(f"  Remaining        : {len(df):,}")

    separator("4. Stripping Whitespace from URLs")
    df[url_col] = df[url_col].astype(str).str.strip()

    separator("5. Deduplicating by SHA-256 URL Hash")
    before = len(df)
    df["_url_hash"] = df[url_col].apply(sha256_url)
    df = df.drop_duplicates(subset=["_url_hash"]).drop(columns=["_url_hash"])
    print(f"  Duplicates removed : {before - len(df):,}")
    print(f"  Unique URLs kept   : {len(df):,}")

    separator("6. Validating Label Set")
    unique_labels = set(df[label_col].astype(int).unique())
    print(f"  Unique labels found : {unique_labels}")
    if not unique_labels.issubset({0, 1}):
        print(f"[ERROR] Unexpected label values: {unique_labels - {0, 1}}")
        sys.exit(1)
    print("  Label set is valid {0, 1}. OK")

    separator("7. Final Class Distribution")
    counts = df[label_col].astype(int).value_counts().sort_index()
    total  = len(df)
    for val, cnt in counts.items():
        tag = "Phishing" if val == 1 else "Legitimate"
        print(f"  {tag:>12} ({val}): {cnt:>8,}  ({cnt/total*100:.2f}%)")

    separator("8. Saving Clean Dataset")
    os.makedirs(os.path.dirname(csv_out), exist_ok=True)
    df.to_csv(csv_out, index=False)
    print(f"  Saved to   : {csv_out}")
    print(f"  Final rows : {len(df):,}")

    separator("Cleaning Complete")


if __name__ == "__main__":
    clean_url_dataset(CSV_IN, CSV_OUT)
