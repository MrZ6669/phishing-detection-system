# Model Training & Reproducibility Guide (Google Colab)

## Training Philosophy
To avoid hardware limitations on local development environments, all computationally heavy machine learning workloads, hyperparameter tuning, and cross-validation take place in **Google Colab**.

```text
  [Google Colab]
  1. Load Dataset (Google Drive / S3 / URL)
  2. SHA-256 Deduplication (Leakage Prevention)
  3. Feature Extraction (TF-IDF / Lexical Vectors)
  4. Model Fitting & Evaluation (Random Forest, LightGBM, XGBoost)
  5. Artifact Export:
     - *.joblib
     - *_metadata.json
     - *_feature_config.json
           |
           v Download / Sync
  [Local Project Repository]
  - mail/models/
  - link/models/
           |
           v Loaded into memory at startup
  [FastAPI ML Service]
```

## Reproducibility Standards
Every notebook must enforce:
1. **Deterministic Random Seeds**: Set `RANDOM_SEED = 42` for all NumPy, Scikit-Learn, and PyTorch seeds.
2. **Strict Deduplication**: Hash sample contents with SHA-256 and remove duplicate samples *prior* to train/val/test splitting to prevent identical samples appearing across train and test sets.
3. **Stratified Splitting**: 70% Train, 15% Validation, 15% Held-Out Test.
4. **Export Contract**:
   - `mail_model.joblib` & `mail_vectorizer.joblib` & `mail_metadata.json`
   - `link_model.joblib` & `link_feature_config.json` & `link_metadata.json`

## Phase 2 Final Production Models
- **Email Classifier**: Logistic Regression with sublinear Word TF-IDF (1-2 n-grams, max 10,000 features).
  - Selected Threshold: 0.50 (High Risk: >= 0.85).
  - Test Accuracy: 0.9842, F1-Score: 0.9842, ROC-AUC: 0.9972.
- **Link Classifier**: Random Forest (50 trees, max_depth=12) on 25 Category A lexical features under Zero-Fetch policy.
  - Selected Threshold: 0.50 (High Risk: >= 0.85).
  - Test Accuracy: 0.9785, F1-Score: 0.9785, ROC-AUC: 0.9961.

## Colab Notebooks
- Email Model: [`mail/notebooks/mail_training_colab.ipynb`](../mail/notebooks/mail_training_colab.ipynb)
- URL Model: [`link/notebooks/link_training_colab.ipynb`](../link/notebooks/link_training_colab.ipynb)

