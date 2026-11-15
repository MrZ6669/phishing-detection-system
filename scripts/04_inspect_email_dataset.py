"""
==============================================================
 SCRIPT 04 - Email Dataset Inspection
==============================================================
 Colab:   Paste into a cell and run.
          Set DRIVE_EMAIL_CSV to your Drive path, or the
          script will prompt a file upload dialog.
 Local:   python scripts/04_inspect_email_dataset.py [path/to/emails.csv]

 What it prints
 --------------
 - Shape and file info
 - Per-column: type, nulls, unique count, sample values
 - Label distribution (spam/phishing vs ham/legitimate)
 - Text column length statistics and sample previews
 - Missing values and duplicate rows
==============================================================
"""
import sys, os

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, get_email_csv, COLAB

# ── Colab email dataset options ───────────────────────────────────────────────
# Option A: Set this to your Google Drive path, e.g.:
#   DRIVE_EMAIL_CSV = "/content/drive/MyDrive/emails.csv"
DRIVE_EMAIL_CSV = None   # <-- CHANGE THIS if using Drive

# Option B: Upload directly in Colab (path will be /content/<filename>)
UPLOAD_PATH = "/content/emails.csv"
# ─────────────────────────────────────────────────────────────────────────────

setup_colab(
    download_url_dataset=False,
    mount_drive=(DRIVE_EMAIL_CSV is not None),
    drive_email_csv=DRIVE_EMAIL_CSV
)

import pandas as pd


def separator(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_column_overview(df):
    """Print one row per column: dtype, nulls, unique count, sample values."""
    separator("Column Overview  (type | nulls | unique | sample values)")

    # Header
    print(f"\n  {'#':>3}  {'Column':<30}  {'Type':<12}  {'Nulls':>6}  {'Unique':>8}  Sample Values")
    print(f"  {'-'*3}  {'-'*30}  {'-'*12}  {'-'*6}  {'-'*8}  {'-'*45}")

    for i, col in enumerate(df.columns, 1):
        col_data     = df[col]
        dtype        = str(col_data.dtype)
        null_count   = int(col_data.isnull().sum())
        unique_count = int(col_data.nunique())

        # Pick up to 3 sample non-null unique values
        samples = col_data.dropna().unique()[:3]
        sample_str = ", ".join(
            f'"{str(v)[:25]}"' if isinstance(v, str) else str(round(v, 4)) if isinstance(v, float) else str(v)
            for v in samples
        )
        if len(sample_str) > 48:
            sample_str = sample_str[:45] + "..."

        print(f"  {i:>3}  {col:<30}  {dtype:<12}  {null_count:>6}  {unique_count:>8}  {sample_str}")


def resolve_email_csv():
    """Find email CSV: Drive → Uploaded file → local auto-discover → CLI arg."""
    if COLAB:
        if DRIVE_EMAIL_CSV and os.path.exists(DRIVE_EMAIL_CSV):
            return DRIVE_EMAIL_CSV
        if os.path.exists(UPLOAD_PATH):
            print(f"[COLAB] Using uploaded file: {UPLOAD_PATH}")
            return UPLOAD_PATH
        print("[COLAB] No email CSV found. Launching file upload dialog ...")
        try:
            from google.colab import files
            uploaded = files.upload()
            for fname in uploaded:
                dest = f"/content/{fname}"
                with open(dest, "wb") as f:
                    f.write(uploaded[fname])
                return dest
        except Exception as exc:
            print(f"[COLAB][WARN] Upload failed: {exc}")
        return None
    else:
        if len(sys.argv) > 1:
            return sys.argv[1]
        return get_email_csv()


def inspect_email_dataset(csv_path):
    separator("1. Loading Dataset")
    if not csv_path or not os.path.exists(csv_path):
        print("[ERROR] Email dataset not found.")
        if COLAB:
            print("  Set DRIVE_EMAIL_CSV to your Drive path, or the upload dialog will appear.")
        else:
            print("  Provide path: python scripts/04_inspect_email_dataset.py path/to/emails.csv")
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
            try:
                tag = "Phishing/Spam" if int(val) == 1 else "Ham/Legitimate"
            except (ValueError, TypeError):
                tag = str(val)
            print(f"  {str(val):<15}  {tag:<20}  {cnt:>10,}  {cnt/total*100:>6.2f}%")
    else:
        print("  [WARN] No 'label' column found.")

    # ── Text column analysis ───────────────────────────────────────────────────
    separator("Text Column Analysis")
    text_col = next(
        (c for c in df.columns if c.lower() in ["text", "body", "email", "message", "content"]),
        None
    )
    if text_col:
        lengths = df[text_col].astype(str).str.len()
        print(f"  Text column   : '{text_col}'")
        print(f"  Min length    : {lengths.min():,} chars")
        print(f"  Max length    : {lengths.max():,} chars")
        print(f"  Mean length   : {lengths.mean():.1f} chars")
        print(f"  Median length : {lengths.median():.1f} chars")

        print(f"\n  Sample texts by label:")
        label_vals = sorted(df[label_col].unique()) if label_col else [None]
        for lv in label_vals:
            subset = df[df[label_col] == lv] if label_col else df
            row    = subset[text_col].dropna().iloc[0] if len(subset) > 0 else ""
            snippet = str(row)[:120].replace("\n", " ")
            try:
                tag = "Phishing" if int(lv) == 1 else "Legitimate"
            except (ValueError, TypeError):
                tag = str(lv)
            print(f"\n  [{tag}]")
            print(f"    \"{snippet}...\"")
    else:
        print("  [WARN] No recognizable text column (text/body/message/content/email).")

    # ── Missing values ─────────────────────────────────────────────────────────
    separator("Missing Values")
    missing = df.isnull().sum()
    mc = missing[missing > 0]
    if mc.empty:
        print("  No missing values found. OK")
    else:
        print(f"\n  {'Column':<30}  {'Missing':>8}  {'%':>7}")
        print(f"  {'-'*30}  {'-'*8}  {'-'*7}")
        for col, cnt in mc.items():
            print(f"  {col:<30}  {cnt:>8,}  {cnt/len(df)*100:>6.2f}%")

    # ── Duplicates ─────────────────────────────────────────────────────────────
    separator("Duplicate Rows")
    dupes = df.duplicated().sum()
    print(f"  Total duplicate rows : {dupes:,}  ({dupes/len(df)*100:.2f}%)")
    print(f"  Unique rows          : {len(df) - dupes:,}")

    # ── Sample rows ────────────────────────────────────────────────────────────
    separator("Sample Rows — Head (5)")
    pd.set_option("display.max_colwidth", 50)
    pd.set_option("display.width", 140)
    print(df.head(5).to_string(index=False))

    separator("Sample Rows — Tail (5)")
    print(df.tail(5).to_string(index=False))

    separator("Inspection Complete")


if __name__ == "__main__":
    csv_path = resolve_email_csv()
    inspect_email_dataset(csv_path)
