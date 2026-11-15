# Scripts Reference

This folder contains **standalone, runnable scripts** covering every step of the
phishing detection ML pipeline — from raw data inspection to live predictions.

> Run all scripts from the **project root** directory.
> Python 3.9+ required. Install dependencies: `pip install -r ml_service/requirements.txt`

---

## Google Colab Usage

Every script supports **Google Colab** out of the box.  
Simply paste the script content into a Colab cell and run it.

Each script automatically:
1. Detects it is running in Colab
2. Installs required packages (`scikit-learn`, `pandas`, `joblib`, etc.)
3. Clones the GitHub repo to `/content/phishing-detection-system`
4. Downloads the PhiUSIIL URL dataset from UCI (scripts 01, 02, 03)

### Email dataset on Colab

The email dataset is not publicly hosted, so you have two options:

**Option A — Google Drive (recommended)**
```python
# At the top of scripts 04 / 05, set:
DRIVE_EMAIL_CSV = "/content/drive/MyDrive/your_emails.csv"
```
The script will mount your Drive and use the file automatically.

**Option B — Upload directly**
Leave `DRIVE_EMAIL_CSV = None`. When the script runs, a file upload
dialog will appear in the Colab output. Select your CSV file there.

---

## Pipeline Overview

```
Raw Data
   |
   v
01_inspect_url_dataset.py      ← inspect PhiUSIIL URL CSV
   |
   v
02_clean_url_dataset.py        ← clean + deduplicate URLs  → data/url_dataset_clean.csv
   |
   v
03_extract_url_features.py     ← compute 25 lexical features → data/url_features.csv
   |
   v
04_inspect_email_dataset.py    ← inspect email CSV
   |
   v
05_clean_email_dataset.py      ← clean + deduplicate emails → data/email_dataset_clean.csv
   |
   v
06_split_dataset.py            ← 70/15/15 stratified split  → data/splits/
   |
   v
export_reference_models.py     ← train + export .joblib models
   |
   v
07_evaluate_models.py          ← accuracy / F1 / confusion matrix
   |
   v
08_demo_predictions.py         ← live predictions (no API needed)
   |
   v
run_app.py                     ← start the FastAPI dashboard
```

---

## Script Details

### Data Acquisition & Inspection

| Script | What it does | Dataset auto-downloaded on Colab? |
|---|---|---|
| `01_inspect_url_dataset.py` | Shape, label balance, missing values, duplicates, descriptive stats for URL CSV | Yes (UCI PhiUSIIL) |
| `04_inspect_email_dataset.py` | Same for email dataset; prompts upload or Drive mount | No — see email options above |

**Run:**
```bash
python scripts/01_inspect_url_dataset.py
python scripts/04_inspect_email_dataset.py
python scripts/04_inspect_email_dataset.py path/to/custom_emails.csv
```

---

### Data Cleaning

| Script | What it does | Output |
|---|---|---|
| `02_clean_url_dataset.py` | Normalise columns, drop nulls, strip whitespace, SHA-256 deduplicate | `data/url_dataset_clean.csv` |
| `05_clean_email_dataset.py` | Same for emails + remove texts < 10 chars | `data/email_dataset_clean.csv` |

```bash
python scripts/02_clean_url_dataset.py
python scripts/05_clean_email_dataset.py
```

> **Why SHA-256 deduplication?** It happens *before* the train/test split so the same record cannot appear in both train and test, which would artificially inflate accuracy.

---

### Feature Engineering

| Script | What it does | Output |
|---|---|---|
| `03_extract_url_features.py` | Applies `UrlCleaner` + `UrlFeatureExtractor` to produce the 25 Category-A lexical features | `data/url_features.csv` |

```bash
python scripts/03_extract_url_features.py
```

The 25 features are **pure lexical/structural** — no DNS, no HTTP, no network activity.

---

### Train / Validation / Test Split

| Script | What it does | Output |
|---|---|---|
| `06_split_dataset.py` | Stratified 70/15/15 split | `data/splits/<name>_{train,val,test}.csv` |

```bash
python scripts/06_split_dataset.py data/url_features.csv url
python scripts/06_split_dataset.py data/email_dataset_clean.csv email
```

> Stratified splitting ensures each split has the same phishing/legitimate ratio as the original dataset.

---

### Model Training & Export

| Script | What it does |
|---|---|
| `export_reference_models.py` | Trains Random Forest (URL) and Logistic Regression+TF-IDF (Email), exports to `ml_service/models/` |

```bash
python scripts/export_reference_models.py
```

---

### Evaluation

| Script | What it does |
|---|---|
| `07_evaluate_models.py` | Loads `.joblib` models, evaluates on test CSVs, prints accuracy / precision / recall / F1 / confusion matrix |

```bash
python scripts/07_evaluate_models.py
```

---

### Live Demo & App

| Script | What it does |
|---|---|
| `08_demo_predictions.py` | Runs hardcoded demo URLs and emails through models, prints verdicts with probability |
| `run_app.py` | Starts the FastAPI server and opens the threat dashboard |

```bash
python scripts/08_demo_predictions.py
python scripts/run_app.py
```

---

## File Output Map

```
data/
  url_dataset_clean.csv       ← script 02
  url_features.csv            ← script 03
  email_dataset_clean.csv     ← script 05
  splits/
    url_train.csv             ← script 06
    url_val.csv               ← script 06
    url_test.csv              ← script 06
    email_train.csv           ← script 06
    email_val.csv             ← script 06
    email_test.csv            ← script 06
ml_service/models/
  link_model.joblib           ← export_reference_models.py
  mail_model.joblib           ← export_reference_models.py
```

---

## Shared Colab Setup Module

[`colab_setup.py`](colab_setup.py) is imported by every script.  
It handles environment detection, package installation, repo cloning,
and dataset downloading so each script works identically on both Colab and local machines.

| Function | Returns |
|---|---|
| `setup_colab(...)` | Runs full Colab bootstrap (no-op locally) |
| `get_url_csv()` | Path to raw PhiUSIIL CSV |
| `get_email_csv()` | Path to email CSV (local auto-discover) |
| `data_path(*parts)` | `PROJECT_ROOT/data/<parts>` |
| `models_path(*parts)` | `PROJECT_ROOT/ml_service/models/<parts>` |
