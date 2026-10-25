# Mail Phishing Detection Pipeline

Modular Python package and training pipeline for email phishing detection.

## Directory Structure
- `data/`: Raw and processed dataset storage (collected in Phase 1).
- `notebooks/`: Google Colab training notebook (`mail_training_colab.ipynb`) for training without consuming local compute.
- `src/`: Modular Python library containing:
  - `preprocessing/`: HTML cleaning, entity unescaping, text normalization, URL extraction.
  - `features/`: Handcrafted security indicators, structural ratios, and urgency metrics.
  - `data/`: Dataset loaders, SHA-256 deduplication, stratified splits.
  - `models/`: Production inference pipeline interface and Phase 0 mock.
  - `evaluation/`: Classification metrics, confusion matrix, ROC-AUC calculator.
  - `utils/`: Configuration and threshold definitions.
- `models/`: Destination folder for exported model artifacts (`mail_model.joblib`, `mail_metadata.json`).
- `tests/`: Automated unit tests.

## Running Tests
```bash
pytest mail/tests
```
