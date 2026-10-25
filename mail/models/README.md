# Mail Model Artifacts Directory

This folder holds trained email phishing models exported from Google Colab.

## Artifact Contract
Every exported model bundle must provide:
1. `mail_model.joblib`: Trained estimator pipeline (or checkpoint directory for transformers).
2. `mail_vectorizer.joblib`: Fitted TF-IDF / text preprocessor (if decoupled from model).
3. `mail_metadata.json`: Full model provenance, metrics, thresholds, and training metadata.

## Required Metadata Fields
- `model_name`: Identifier and version
- `training_date`: ISO 8601 timestamp
- `dataset_version`: Version tag
- `dataset_sources`: List of upstream datasets (e.g. Nazario, Enron)
- `python_version`: Python runtime version used in Colab
- `library_versions`: Exact scikit-learn, joblib versions
- `features`: Feature list / extraction configuration
- `label_mapping`: Mapping dictionary (e.g., `{"legitimate": 0, "phishing": 1}`)
- `thresholds`: `{"low": 0.50, "high": 0.85}`
- `metrics`: Evaluation results (precision, recall, f1, roc_auc)
- `random_seed`: Seed used for reproducible splitting and model training
