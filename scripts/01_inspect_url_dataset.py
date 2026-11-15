"""
==============================================================
 SCRIPT 01 - URL Dataset Inspection
==============================================================
 Colab:   Paste into a cell and run — setup is automatic.
 Local:   python scripts/01_inspect_url_dataset.py

 What it prints
 --------------
 - Shape and column names
 - Per-column: type, sample values, unique count, null count
 - Label distribution (phishing vs legitimate)
 - Missing values and duplicates
 - Descriptive statistics for numeric columns
 - Sample rows (head + tail)
==============================================================
"""
import sys, os

# ── Force UTF-8 output on Windows terminals (fixes cp1252 UnicodeEncodeError) ─
import io
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, get_url_csv, COLAB

setup_colab(download_url_dataset=True)

import pandas as pd

CSV_PATH = get_url_csv()


def separator(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_column_overview(df):
    """Print one row per column: dtype, nulls, unique count, sample values."""
    separator("Column Overview  (type | nulls | unique | sample values)")

    # Header
    print(f"\n  {'#':>3}  {'Column':<35}  {'Type':<12}  {'Nulls':>6}  {'Unique':>8}  Sample Values")
    print(f"  {'-'*3}  {'-'*35}  {'-'*12}  {'-'*6}  {'-'*8}  {'-'*40}")

    for i, col in enumerate(df.columns, 1):
        col_data    = df[col]
        dtype       = str(col_data.dtype)
        null_count  = int(col_data.isnull().sum())
        unique_count = int(col_data.nunique())

        # Pick up to 3 sample values (non-null, unique)
        samples = col_data.dropna().unique()[:3]
        sample_str = ", ".join(
            f'"{str(v)[:20]}"' if isinstance(v, str) else str(round(v, 4)) if isinstance(v, float) else str(v)
            for v in samples
        )
        if len(sample_str) > 45:
            sample_str = sample_str[:42] + "..."

        print(f"  {i:>3}  {col:<35}  {dtype:<12}  {null_count:>6}  {unique_count:>8}  {sample_str}")


def inspect_url_dataset(csv_path):
    separator("1. Loading Dataset")
    if not os.path.exists(csv_path):
        print(f"[ERROR] Dataset CSV not found at:\n  {csv_path}")
        if not COLAB:
            print("Download from: https://archive.ics.uci.edu/dataset/967")
        sys.exit(1)

    df = pd.read_csv(csv_path)
    print(f"  File   : {csv_path}")
    print(f"  Rows   : {len(df):,}")
    print(f"  Cols   : {df.shape[1]}")

    # ── Per-column overview ────────────────────────────────────────────────────
    print_column_overview(df)

    # ── Label distribution ─────────────────────────────────────────────────────
    separator("Label Distribution")
    label_col = next((c for c in df.columns if c.lower() == "label"), None)
    if label_col:
        counts = df[label_col].value_counts().sort_index()
        total  = len(df)
        print(f"\n  {'Label Value':<15}  {'Class':<20}  {'Count':>10}  {'%':>7}")
        print(f"  {'-'*15}  {'-'*20}  {'-'*10}  {'-'*7}")
        for val, cnt in counts.items():
            tag = "Phishing" if int(val) == 1 else "Legitimate"
            print(f"  {str(val):<15}  {tag:<20}  {cnt:>10,}  {cnt/total*100:>6.2f}%")
    else:
        print("  [WARN] No 'label' column found.")

    # ── Missing values ─────────────────────────────────────────────────────────
    separator("Missing Values")
    missing = df.isnull().sum()
    mc = missing[missing > 0]
    if mc.empty:
        print("  No missing values found in any column. OK")
    else:
        print(f"\n  {'Column':<35}  {'Missing':>8}  {'%':>7}")
        print(f"  {'-'*35}  {'-'*8}  {'-'*7}")
        for col, cnt in mc.items():
            print(f"  {col:<35}  {cnt:>8,}  {cnt/len(df)*100:>6.2f}%")

    # ── Duplicate URLs ─────────────────────────────────────────────────────────
    separator("Duplicate URLs")
    url_col = next((c for c in df.columns if c.lower() == "url"), None)
    if url_col:
        dupes = df[url_col].duplicated().sum()
        print(f"  Duplicate URLs : {dupes:,}  ({dupes/len(df)*100:.2f}%)")
        print(f"  Unique URLs    : {df[url_col].nunique():,}")
    else:
        print("  [WARN] No 'URL' column found.")

    # ── Numeric statistics ─────────────────────────────────────────────────────
    separator("Numeric Column Statistics")
    num_df = df.select_dtypes(include="number")
    if not num_df.empty:
        print(f"\n  Numeric columns : {list(num_df.columns)}\n")
        print(num_df.describe().round(4).to_string())
    else:
        print("  No numeric columns found.")

    # ── Sample rows ────────────────────────────────────────────────────────────
    separator("Sample Rows — Head (5)")
    pd.set_option("display.max_colwidth", 50)
    pd.set_option("display.width", 140)
    # Sanitize: replace unencodable chars so Windows terminal doesn't crash
    head_str = df.head(5).to_string(index=False).encode('utf-8', errors='replace').decode('utf-8')
    print(head_str)

    separator("Sample Rows — Tail (5)")
    tail_str = df.tail(5).to_string(index=False).encode('utf-8', errors='replace').decode('utf-8')
    print(tail_str)

    separator("Inspection Complete")


if __name__ == "__main__":
    inspect_url_dataset(CSV_PATH)
