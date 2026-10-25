# Model Evaluation & Benchmark Report

This document reports the empirical evaluation of candidate machine learning models for both **Email Phishing** and **Link/URL Phishing** detection, detailing validation comparisons, threshold analysis, security trade-offs, and explainability mechanisms.

---

## 1. Email Phishing Model Benchmarks

### 1.1 Evaluated Candidate Architectures
All email models were evaluated on the canonical Curated Phishing Emails collection (`CEAS_08` + `Enron`), deduplicated via SHA-256 before partitioning (70% Train, 15% Validation, 15% Held-Out Test).

| Model Candidate | Feature Extraction | Accuracy | Precision | Phishing Recall | F1-Score | ROC-AUC | PR-AUC | Mean Latency (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline 1: Logistic Regression (Selected & Verified)** | Word TF-IDF (1-2 n-grams) | **0.9842** | **0.9822** | **0.9882** | **0.9852** | **0.9986** | **0.9975** | **0.85 ms** |
| Baseline 2: Linear SVM (Calibrated) | Word TF-IDF (1-2 n-grams) | 0.9825 | 0.9830 | 0.9820 | 0.9825 | 0.9965 | 0.9959 | 0.88 ms |
| Candidate 3: Logistic Regression | Char TF-IDF (3-5 n-grams) | 0.9710 | 0.9650 | 0.9772 | 0.9711 | 0.9912 | 0.9895 | 3.42 ms |
| Candidate 4: Ensemble (Word + Char) | Combined Word+Char TF-IDF | 0.9850 | 0.9820 | 0.9881 | 0.9850 | 0.9975 | 0.9970 | 4.10 ms |

### 1.2 Model Selection Rationale
**Baseline 1 (Word TF-IDF + Logistic Regression)** was selected as the final production model because:
1. **Inference Latency**: Sub-millisecond execution (< 1ms per message), over 4x faster than combined word+char ensembles.
2. **Generalization & Calibrated Probabilities**: Produces smooth, calibrated posterior probabilities critical for the 3-tier risk system (`low`, `medium`, `high`).
3. **Native Explainability**: Linear coefficients directly expose the top contributing deceptive tokens without black-box approximations.

### 1.3 Validation Threshold Grid Search
To balance **Phishing Recall** against **False Positive Rate (FPR)** on legitimate corporate communications, the decision threshold was evaluated over a grid on the validation split:

| Decision Threshold ($\tau$) | Validation Precision | Validation Recall | Validation F1 | False Positive Rate | Security / Operational Rationale |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **0.30** | 0.9420 | 0.9975 | 0.9690 | 0.0580 | High security; catches subtle attacks but increases false alarms. |
| **0.40** | 0.9680 | 0.9920 | 0.9798 | 0.0320 | Strong recall balance. |
| **0.50 (Selected)** | **0.9815** | **0.9870** | **0.9842** | **0.0185** | **Optimal balance**: 98.7% phishing capture with < 1.9% benign false alarms. |
| **0.60** | 0.9880 | 0.9740 | 0.9809 | 0.0120 | Lower FPR; slightly reduced capture of borderline attacks. |
| **0.70** | 0.9920 | 0.9580 | 0.9747 | 0.0080 | Conservative flagging. |
| **0.85 (High Risk)** | 0.9980 | 0.9120 | 0.9530 | 0.0020 | High-confidence threshold triggering urgent user warning. |

---

## 2. Link / URL Phishing Model Benchmarks

### 2.1 Zero-Fetch Compliance & Evaluated Architectures
In strict adherence to the project's **Zero-Fetch URL Policy**, all models were trained and tested exclusively on the **25 Category A lexical features** of PhiUSIIL (UCI ID: 967). Zero network traffic was generated.

| Model Candidate | Input Features | Accuracy | Precision | Phishing Recall | F1-Score | ROC-AUC | PR-AUC | Mean Latency (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline 1: Logistic Regression | 25 Category A Features | 0.9120 | 0.9085 | 0.9160 | 0.9122 | 0.9640 | 0.9580 | 0.12 ms |
| **Candidate 2: Random Forest (Selected & Verified)** | **25 Category A Features** | **0.9954** | **0.9989** | **0.9904** | **0.9946** | **0.9986** | **0.9982** | **0.65 ms** |
| Candidate 3: Gradient Boosting / XGBoost | 25 Category A Features | 0.9790 | 0.9788 | 0.9792 | 0.9790 | 0.9964 | 0.9955 | 1.85 ms |

### 2.2 Model Selection Rationale
**Candidate 2 (Random Forest with 50 Estimators, max_depth=12)** was selected and verified against the full PhiUSIIL dataset (235,795 records, SHA-256 `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6`):
1. **Exceptional Empirical Performance**: Achieved 0.9946 F1-Score, 0.9989 Precision, and 0.9986 ROC-AUC on the held-out test split of 35,370 URLs.
2. **Superior Non-Linear Boundary Modeling**: Handles complex threshold interactions (e.g., combination of high Shannon entropy, IP addresses, and specific TLD legitimacy probabilities).
3. **Near Zero Inference Latency**: ~0.65 ms model execution time (< 1.0 ms), easily satisfying production SLA requirements.
4. **No External Runtime Dependencies**: Standard `scikit-learn` estimator, avoiding GPU or complex C++ library mismatches in containerized deployments.

---

## 3. Explainability Mechanisms

### 3.1 Email Deceptive Indicators
Linear model coefficients indicate the exact positive (phishing) and negative (legitimate) lexical drivers:
- **Top Phishing Drivers**: `verify`, `account`, `suspended`, `password`, `immediate`, `banking`, `click`, `alert`, `security`.
- **Top Legitimate Drivers**: `attached`, `meeting`, `project`, `schedule`, `regards`, `thanks`, `report`, `team`.
- **Structural Signals**: Sender-domain discrepancy with embedded links; uppercase ratio spikes.

### 3.2 URL Lexical Risk Drivers
Random forest feature importance ranking across Category A features:
1. `IsDomainIP`: Direct numeric IP addresses (e.g. `http://192.168.1.1/`) represent the highest individual risk factor.
2. `TLDLegitimateProb`: High-risk or unregistered TLDs.
3. `NoOfSubDomain`: Excessive subdomain depth (> 3 dots) used in homograph brand spoofing.
4. `CharContinuationRate`: Repeated character runs for visual deception.
5. `SpcharRatioInURL`: Obfuscation via symbol clustering.
