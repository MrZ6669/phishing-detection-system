"""
==============================================================
 SCRIPT 05 - Email Dataset Cleaning
==============================================================
 Colab:   Paste into a cell and run.
          Set DRIVE_EMAIL_CSV to your Google Drive CSV path,
          or the script will prompt a file upload dialog.
 Local:   python scripts/05_clean_email_dataset.py [path/to/emails.csv]

 Steps
 -----
 1. Load raw email CSV
 2. Normalise column names
 3. Drop nulls (text + label)
 4. Strip whitespace
 5. Remove very short texts (< 10 chars)
 6. Deduplicate by SHA-256 content hash (before split)
 7. Validate binary label set {0, 1}
 8. Save clean CSV to data/email_dataset_clean.csv
==============================================================
"""
import sys, os, hashlib

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, PROJECT_ROOT, get_email_csv, data_path, COLAB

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

CSV_OUT      = data_path("email_dataset_clean.csv")
MIN_TEXT_LEN = 10


def separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def sha256_text(text):
    return hashlib.sha256(str(text).strip().lower().encode("utf-8", errors="ignore")).hexdigest()


def resolve_email_csv():
    if COLAB:
        if DRIVE_EMAIL_CSV and os.path.exists(DRIVE_EMAIL_CSV):
            return DRIVE_EMAIL_CSV
        if os.path.exists(UPLOAD_PATH):
            return UPLOAD_PATH
        print("[COLAB] No email CSV found. Launching upload dialog ...")
        try:
            from google.colab import files
            uploaded = files.upload()
            for fname in uploaded:
                dest = f"/content/{fname}"
                with open(dest, "wb") as f:
                    f.write(uploaded[fname])
                return dest
        except Exception:
            return None
    else:
        if len(sys.argv) > 1:
            return sys.argv[1]
        return get_email_csv()


def clean_email_dataset(csv_in, csv_out):
    separator("1. Loading Raw Dataset")
    if not csv_in or not os.path.exists(csv_in):
        print("[ERROR] Email CSV not found.")
        sys.exit(1)
    df = pd.read_csv(csv_in)
    print(f"  Rows loaded : {len(df):,}")

    separator("2. Normalising Column Names")
    df.columns = [c.strip().lower() for c in df.columns]
    print(f"  Columns : {list(df.columns)}")

    text_col = next(
        (c for c in df.columns if c in ["text", "body", "email", "message", "content"]), None
    )
    label_col = next((c for c in df.columns if c == "label"), None)

    if not text_col:
        print("[WARN] No standard text column found. Using first non-label column.")
        text_col = next((c for c in df.columns if c != "label"), None)
    if not label_col:
        print("[ERROR] No 'label' column found.")
        sys.exit(1)

    print(f"  Text column  : '{text_col}'")
    print(f"  Label column : '{label_col}'")

    separator("3. Dropping Null Rows")
    before = len(df)
    df = df.dropna(subset=[text_col, label_col])
    print(f"  Dropped (null)  : {before - len(df):,}")
    print(f"  Remaining       : {len(df):,}")

    separator("4. Stripping Whitespace")
    df[text_col] = df[text_col].astype(str).str.strip()

    separator(f"5. Removing Very Short Texts (< {MIN_TEXT_LEN} chars)")
    before = len(df)
    df = df[df[text_col].str.len() >= MIN_TEXT_LEN]
    print(f"  Removed (too short) : {before - len(df):,}")
    print(f"  Remaining           : {len(df):,}")

    separator("6. Deduplicating by SHA-256 Content Hash")
    before = len(df)
    df["_hash"] = df[text_col].apply(sha256_text)
    df = df.drop_duplicates(subset=["_hash"]).drop(columns=["_hash"])
    print(f"  Duplicates removed : {before - len(df):,}")
    print(f"  Unique records     : {len(df):,}")

    separator("7. Validating Label Set")
    unique_labels = set(df[label_col].astype(int).unique())
    print(f"  Unique labels : {unique_labels}")
    if not unique_labels.issubset({0, 1}):
        print(f"[ERROR] Unexpected labels: {unique_labels - {0, 1}}")
        sys.exit(1)
    print("  Label set is valid {0, 1}. OK")

    separator("8. Final Class Distribution")
    counts = df[label_col].astype(int).value_counts().sort_index()
    total  = len(df)
    for val, cnt in counts.items():
        tag = "Phishing/Spam" if val == 1 else "Ham/Legitimate"
        print(f"  {tag:>15} ({val}): {cnt:>8,}  ({cnt/total*100:.2f}%)")

    separator("9. Saving Clean Dataset")
    os.makedirs(os.path.dirname(csv_out), exist_ok=True)
    df = df.rename(columns={text_col: "text", label_col: "label"})
    df[["text", "label"]].to_csv(csv_out, index=False)
    print(f"  Saved to   : {csv_out}")
    print(f"  Final rows : {len(df):,}")

    separator("Cleaning Complete")


if __name__ == "__main__":
    csv_in = resolve_email_csv()
    clean_email_dataset(csv_in, CSV_OUT)
