# Mail Training Notebooks (Google Colab Environment)

This directory hosts reproducible Google Colab training notebooks for the Mail Phishing detection model.

## Colab Workflow Instructions
1. Open [`mail_training_colab.ipynb`](./mail_training_colab.ipynb) in Google Colab.
2. Ensure GPU runtime is selected if fine-tuning transformers (Runtime -> Change runtime type -> T4 GPU or High-RAM CPU for scikit-learn).
3. The notebook guides through:
   - Setting random seeds (reproducibility)
   - Installing dependencies (`scikit-learn`, `xgboost`, `lightgbm`, etc.)
   - Dataset acquisition / upload (via Google Drive, Kaggle API, or direct download)
   - Strict deduplication to prevent test leakage
   - Feature engineering (TF-IDF word/char n-grams + handcrafted metadata features)
   - Model training and hyperparameter evaluation
   - Serialization to `mail_model.joblib`, `mail_vectorizer.joblib`, and `mail_metadata.json`
   - Direct download zip or Drive sync for transferring to the local `mail/models/` directory.
