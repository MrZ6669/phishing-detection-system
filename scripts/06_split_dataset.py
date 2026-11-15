"""
==============================================================
 SCRIPT 06 - Train / Validation / Test Split (70 / 15 / 15)
==============================================================
 Colab:   Paste into a cell and run (after scripts 02 & 05).
          Set NAME and CSV_IN to the dataset you want to split.
 Local:   python scripts/06_split_dataset.py <csv_path> <name>

 Output
 ------
   data/splits/<name>_train.csv   (70%)
   data/splits/<name>_val.csv     (15%)
   data/splits/<name>_test.csv    (15%)

 Example
 -------
   python scripts/06_split_dataset.py data/url_features.csv url
   python scripts/06_split_dataset.py data/email_dataset_clean.csv email
==============================================================
"""
import sys, os

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from scripts.colab_setup import setup_colab, PROJECT_ROOT, data_path

setup_colab(download_url_dataset=False)

import pandas as pd
from sklearn.model_selection import train_test_split

# ── Colab / default settings  (edit if running as a notebook cell) ─────────────
# Change these if you are running this as a Colab cell directly:
COLAB_CSV_IN = data_path("url_features.csv")  # path to cleaned / feature CSV
COLAB_NAME   = "url"                           # prefix for output files
# ──────────────────────────────────────────────────────────────────────────────

SPLITS_DIR   = data_path("splits")
TRAIN_RATIO  = 0.70
VAL_RATIO    = 0.15
TEST_RATIO   = 0.15
RANDOM_SEED  = 42


def separator(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def split_dataset(csv_path, name, label_col="label"):
    separator("1. Loading Dataset")
    if not os.path.exists(csv_path):
        print(f"[ERROR] Not found: {csv_path}")
        print("  Run the corresponding inspect/clean script first.")
        sys.exit(1)

    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower() for c in df.columns]
    label_col  = next((c for c in df.columns if c == "label"), label_col)
    print(f"  Rows         : {len(df):,}")
    print(f"  Label column : '{label_col}'")

    separator("2. Applying 70 / 15 / 15 Stratified Split")
    # Step 1: train (70%) vs temp (30%)
    train_df, temp_df = train_test_split(
        df,
        test_size=(VAL_RATIO + TEST_RATIO),
        random_state=RANDOM_SEED,
        stratify=df[label_col]
    )
    # Step 2: val (15%) vs test (15%)
    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.5,
        random_state=RANDOM_SEED,
        stratify=temp_df[label_col]
    )
    total = len(df)
    print(f"  Train : {len(train_df):>8,}  ({len(train_df)/total*100:.1f}%)")
    print(f"  Val   : {len(val_df):>8,}  ({len(val_df)/total*100:.1f}%)")
    print(f"  Test  : {len(test_df):>8,}  ({len(test_df)/total*100:.1f}%)")

    separator("3. Verifying Class Balance")
    for split_name, split_df in [("Train", train_df), ("Val", val_df), ("Test", test_df)]:
        counts = split_df[label_col].astype(int).value_counts().sort_index()
        parts  = [f"{v}={c:,}" for v, c in counts.items()]
        print(f"  {split_name:6s}: {', '.join(parts)}")

    separator("4. Saving Splits")
    os.makedirs(SPLITS_DIR, exist_ok=True)
    for split_name, split_df in [("train", train_df), ("val", val_df), ("test", test_df)]:
        out_path = os.path.join(SPLITS_DIR, f"{name}_{split_name}.csv")
        split_df.reset_index(drop=True).to_csv(out_path, index=False)
        print(f"  Saved: {out_path}")

    separator("Split Complete")


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        split_dataset(csv_path=sys.argv[1], name=sys.argv[2])
    else:
        # Running as Colab cell or without args — use defaults above
        split_dataset(csv_path=COLAB_CSV_IN, name=COLAB_NAME)
