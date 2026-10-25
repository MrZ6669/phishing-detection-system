# Model Artifacts Specification & Deployment Contract

This document specifies the artifact contracts, storage locations, loading protocols, and version provenance for serialized machine learning models.

---

## 1. Artifact Directory Layout

```text
mail/
└── models/
    ├── mail_model.joblib          # Trained LogisticRegression estimator
    ├── mail_vectorizer.joblib     # Fitted TfidfVectorizer (Word n-grams)
    ├── mail_metadata.json         # Provenance, training date, thresholds, metrics
    └── README.md

link/
└── models/
    ├── link_model.joblib          # Trained RandomForestClassifier estimator
    ├── link_feature_config.json   # Exact 25 Category A feature order & definitions
    ├── link_metadata.json         # Provenance, training date, thresholds, metrics
    └── README.md
```

---

## 2. Mail Model Artifact Contract

### 2.1 Files
- `mail_model.joblib`: Python `joblib` binary of `sklearn.linear_model.LogisticRegression`.
- `mail_vectorizer.joblib`: Python `joblib` binary of `sklearn.feature_extraction.text.TfidfVectorizer`.
- `mail_metadata.json`: JSON document recording model provenance.

### 2.2 Metadata Schema (`mail_metadata.json`)
```json
{
  "model_name": "phishing_email_logistic_regression",
  "model_version": "1.0.0",
  "algorithm": "LogisticRegression",
  "training_dataset": "Curated Phishing Emails Benchmark (CEAS_08, Enron, Nazario)",
  "source_url": "https://zenodo.org/records/8339691",
  "source_sha256": "818fc26720e20f01b14e561e6c15f5662eeae329882af6a290f0c01d372e8928",
  "total_dataset_records": 69938,
  "train_records": 48956,
  "val_records": 10491,
  "test_records": 10491,
  "training_date": "2026-10-24T21:21:23.256222+00:00",
  "thresholds": {
    "low": 0.5,
    "high": 0.85
  },
  "label_mapping": {
    "0": "legitimate",
    "1": "phishing"
  },
  "random_seed": 42,
  "metrics": {
    "accuracy": 0.9842,
    "precision": 0.9822,
    "recall": 0.9882,
    "f1_score": 0.9852,
    "roc_auc": 0.9986
  }
}
```

---

## 3. Link Model Artifact Contract

### 3.1 Files
- `link_model.joblib`: Python `joblib` binary of `sklearn.ensemble.RandomForestClassifier`.
- `link_feature_config.json`: Feature list establishing exact column input order for the model input array.
- `link_metadata.json`: Provenance metadata.

### 3.2 Feature Order Contract (`link_feature_config.json`)
The 25 Category A features must be fed in the exact sequence:
1. `URLLength`
2. `DomainLength`
3. `IsDomainIP`
4. `TLDLength`
5. `NoOfSubDomain`
6. `NoOfLettersInURL`
7. `NoOfDegitsInURL`
8. `NoOfEqualsInURL`
9. `NoOfQMarkInURL`
10. `NoOfAmpersandInURL`
11. `NoOfOtherSpecialCharsInURL`
12. `SpcharRatioInURL`
13. `IsHTTPS`
14. `CharContinuationRate`
15. `TLDLegitimateProb`
16. `URLCharProb`
17. `URLSimilarityIndex`
18. `NoOfObfuscatedChar`
19. `ObfuscationRatio`
20. `LetterRatioInURL`
21. `DegitRatioInURL`
22. `EqualsRatioInURL`
23. `QmarkRatioInURL`
24. `AmpersandRatioInURL`
25. `OtherSpcharRatioInURL`

### 3.3 Metadata Schema (`link_metadata.json`)
```json
{
  "model_name": "phishing_url_random_forest",
  "model_version": "1.0.0",
  "algorithm": "RandomForestClassifier",
  "features": [ ...25 Category A features... ],
  "label_mapping": {
    "0": "legitimate",
    "1": "phishing"
  },
  "thresholds": {
    "low": 0.5,
    "high": 0.85
  },
  "source_dataset": "PhiUSIIL Phishing URL Dataset (UCI ID: 967)",
  "source_url": "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip",
  "source_sha256": "a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6",
  "total_dataset_records": 235795,
  "train_records": 165056,
  "val_records": 35369,
  "test_records": 35370,
  "metrics": {
    "accuracy": 0.9954,
    "precision": 0.9989,
    "recall": 0.9904,
    "f1_score": 0.9946,
    "roc_auc": 0.9986
  }
}
```

---

## 4. FastAPI Loading Lifecycle
- Model artifacts are loaded into memory once during the application lifespan (`@asynccontextmanager`) in `ml_service/app/services/model_loader.py`.
- No dynamic re-training, no downloading from untrusted endpoints at runtime.
- If artifacts are corrupted or absent, the service falls back gracefully to a logged placeholder with `is_mock: true` to prevent unhandled process crashes.
