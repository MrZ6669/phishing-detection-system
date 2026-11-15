"""
==============================================================
 colab_setup.py  -  Shared Colab / Local environment setup
==============================================================
 Import this at the top of any script in this folder:
   from scripts.colab_setup import PROJECT_ROOT, COLAB

 On Google Colab it will:
   - Install all required pip packages
   - Clone the GitHub repo
   - Download the PhiUSIIL URL dataset from UCI
   - Optionally mount Google Drive for the email dataset

 On a local machine it is a no-op - paths are resolved
 relative to the project root as usual.
==============================================================
"""
import sys
import os
import zipfile
import urllib.request


# ── 1. Detect environment ─────────────────────────────────────────────────────
def _is_colab():
    try:
        import google.colab  # noqa: F401
        return True
    except ImportError:
        return False


COLAB = _is_colab()

# ── 2. Resolve project root ───────────────────────────────────────────────────
_THIS_FILE   = os.path.abspath(__file__)
_SCRIPTS_DIR = os.path.dirname(_THIS_FILE)

if COLAB:
    REPO_URL    = "https://github.com/MrZ6669/phishing-detection-system.git"
    PROJECT_ROOT = "/content/phishing-detection-system"
else:
    PROJECT_ROOT = os.path.dirname(_SCRIPTS_DIR)  # one level up from scripts/

# Add project root to import path
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ── 3. Colab bootstrap (only runs on Colab) ───────────────────────────────────
def setup_colab(download_url_dataset=True, mount_drive=False, drive_email_csv=None):
    """
    Full Colab environment bootstrap.

    Parameters
    ----------
    download_url_dataset : bool
        If True, downloads the PhiUSIIL URL dataset from UCI (default: True).
    mount_drive : bool
        If True, mounts Google Drive so you can access your email dataset.
    drive_email_csv : str or None
        Path inside Google Drive to the email CSV, e.g.
        '/content/drive/MyDrive/emails.csv'
    """
    if not COLAB:
        return  # nothing to do locally

    print("[COLAB] Detected Google Colab environment.")

    # ── Install packages ──────────────────────────────────────────────────────
    print("[COLAB] Installing dependencies ...")
    os.system(
        "pip install -q "
        "scikit-learn pandas numpy joblib "
        "beautifulsoup4 requests"
    )

    # ── Clone / pull repo ─────────────────────────────────────────────────────
    if not os.path.isdir(PROJECT_ROOT):
        print(f"[COLAB] Cloning repo → {PROJECT_ROOT} ...")
        os.system(f"git clone --quiet {REPO_URL} {PROJECT_ROOT}")
    else:
        print(f"[COLAB] Repo already present at {PROJECT_ROOT}")

    os.chdir(PROJECT_ROOT)
    if PROJECT_ROOT not in sys.path:
        sys.path.insert(0, PROJECT_ROOT)

    # ── Download PhiUSIIL URL dataset ─────────────────────────────────────────
    if download_url_dataset:
        dataset_dir = os.path.join(PROJECT_ROOT, "phiusiil+phishing+url+dataset")
        csv_name    = "PhiUSIIL_Phishing_URL_Dataset.csv"
        csv_path    = os.path.join(dataset_dir, csv_name)

        if not os.path.exists(csv_path):
            print("[COLAB] Downloading PhiUSIIL dataset from UCI (~11 MB zip, ~50 MB CSV) ...")
            os.makedirs(dataset_dir, exist_ok=True)
            zip_url  = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"
            zip_path = os.path.join(dataset_dir, "phiusiil.zip")

            # Show a simple progress counter
            def _progress(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    pct = min(downloaded / total_size * 100, 100)
                    print(f"\r  {pct:5.1f}% ({downloaded//1024//1024} MB)", end="", flush=True)

            urllib.request.urlretrieve(zip_url, zip_path, reporthook=_progress)
            print()  # newline after progress

            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(dataset_dir)

            # Find actual CSV after extraction (handles nested folders)
            found = None
            for root, _, files in os.walk(dataset_dir):
                for f in files:
                    if f.endswith(".csv"):
                        found = os.path.join(root, f)
                        break
                if found:
                    break

            print(f"[COLAB] URL dataset ready: {found or csv_path}")
        else:
            print(f"[COLAB] URL dataset already present: {csv_path}")

    # ── Mount Google Drive (optional, for email dataset) ──────────────────────
    if mount_drive:
        print("[COLAB] Mounting Google Drive ...")
        from google.colab import drive  # noqa: F401
        drive.mount("/content/drive")
        if drive_email_csv and os.path.exists(drive_email_csv):
            print(f"[COLAB] Email dataset found: {drive_email_csv}")
        elif drive_email_csv:
            print(f"[COLAB][WARN] Email dataset not found at: {drive_email_csv}")
            print("  Make sure the file is in your Google Drive.")


# ── 4. Convenience path helpers ───────────────────────────────────────────────
def get_url_csv():
    """Returns the path to the PhiUSIIL raw CSV."""
    dataset_dir = os.path.join(PROJECT_ROOT, "phiusiil+phishing+url+dataset")
    # Walk to find any CSV inside
    for root, _, files in os.walk(dataset_dir):
        for f in files:
            if f.endswith(".csv"):
                return os.path.join(root, f)
    return os.path.join(dataset_dir, "PhiUSIIL_Phishing_URL_Dataset.csv")


def get_email_csv(drive_path=None):
    """Returns the path to the email dataset CSV (Drive or local)."""
    if COLAB and drive_path:
        return drive_path
    mail_data_dir = os.path.join(PROJECT_ROOT, "mail", "data")
    if os.path.isdir(mail_data_dir):
        for f in os.listdir(mail_data_dir):
            if f.endswith(".csv"):
                return os.path.join(mail_data_dir, f)
    return None


def data_path(*parts):
    """Constructs an absolute path inside PROJECT_ROOT/data/."""
    return os.path.join(PROJECT_ROOT, "data", *parts)


def url_model_path(*parts):
    """Path inside PROJECT_ROOT/link/models/ (Random Forest)."""
    return os.path.join(PROJECT_ROOT, "link", "models", *parts)


def mail_model_path(*parts):
    """Path inside PROJECT_ROOT/mail/models/ (Logistic Regression + TF-IDF)."""
    return os.path.join(PROJECT_ROOT, "mail", "models", *parts)


def models_path(*parts):
    """Legacy helper — kept for backward compat. Points to ml_service/models/.
    Prefer url_model_path() or mail_model_path() for new code.
    """
    return os.path.join(PROJECT_ROOT, "ml_service", "models", *parts)
