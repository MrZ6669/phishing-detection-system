# Link/URL Phishing Detection Pipeline

Modular Python package and training pipeline for URL phishing detection.

## Directory Structure
- `data/`: Raw and processed dataset storage (collected in Phase 1).
- `notebooks/`: Google Colab training notebook (`link_training_colab.ipynb`) for training without consuming local compute.
- `src/`: Modular Python library containing:
  - `preprocessing/`: Safe lexical URL parsing (no HTTP requests/no DNS lookup).
  - `features/`: Shannon entropy, IP address detection, structural ratios, and keyword indicators.
  - `data/`: Dataset loaders, SHA-256 deduplication, stratified splits.
  - `models/`: Production inference pipeline interface and Phase 0 mock.
  - `evaluation/`: Classification metrics, confusion matrix, ROC-AUC calculator.
  - `utils/`: Configuration and threshold definitions.
- `models/`: Destination folder for exported model artifacts (`link_model.joblib`, `link_feature_config.json`, `link_metadata.json`).
- `tests/`: Automated unit tests.

## Running Tests
```bash
pytest link/tests
```
