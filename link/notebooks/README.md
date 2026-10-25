# Link Training Notebooks (Google Colab Environment)

This directory hosts reproducible Google Colab training notebooks for the Link/URL Phishing detection model.

## Colab Workflow Instructions
1. Open [`link_training_colab.ipynb`](./link_training_colab.ipynb) in Google Colab.
2. Select runtime (Standard CPU or GPU if using Deep Learning).
3. The notebook guides through:
   - Setting global seeds (`RANDOM_SEED = 42`)
   - Installing requirements (`scikit-learn`, `xgboost`, `lightgbm`, etc.)
   - Safe dataset ingestion without visiting URLs
   - SHA-256 deduplication of URLs before train/test split
   - Lexical feature extraction (domain length, entropy, IP indicator, keyword counts)
   - Model training (LightGBM, XGBoost, Random Forest)
   - Performance evaluation across F1, ROC-AUC, precision, recall
   - Exporting `link_model.joblib`, `link_feature_config.json`, and `link_metadata.json`
   - Downloading package for local deployment in `link/models/`.
