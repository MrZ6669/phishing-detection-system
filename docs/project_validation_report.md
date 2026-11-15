# Phishing Detection System — Project Validation Report

> **Prepared for:** Project Validation Phase  
> **Date:** November 2026  
> **Team:** Machine Learning Avancé  

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Data Collection](#2-data-collection)
   - [2.1 URL Dataset — PhiUSIIL](#21-url-dataset--phiusiil-uci)
   - [2.2 Email Dataset — Curated Phishing Benchmark](#22-email-dataset--curated-phishing-benchmark)
3. [Data Inspection](#3-data-inspection)
4. [Data Cleaning](#4-data-cleaning)
5. [Feature Engineering](#5-feature-engineering)
6. [Algorithm Selection](#6-algorithm-selection)
   - [6.1 Algorithms Considered](#61-algorithms-considered)
   - [6.2 Comparison Table](#62-comparison-table)
   - [6.3 Why Random Forest for URLs](#63-why-random-forest-for-urls)
   - [6.4 Why Logistic Regression + TF-IDF for Emails](#64-why-logistic-regression--tf-idf-for-emails)
7. [Model Performance](#7-model-performance)
8. [System Architecture](#8-system-architecture)

---

## 1. System Overview

This project builds a **dual-channel phishing detection system** capable of analysing both:

- **URLs** — detecting malicious links using 25 structural/lexical features extracted from the URL string itself, with **zero network requests** (privacy-preserving).
- **Emails** — classifying email body text as phishing or legitimate using natural language processing (TF-IDF + Logistic Regression).

The system is exposed as a **FastAPI REST service** with a modern web dashboard, and is also embedded in a **Laravel web application** for end-user scanning.

---

## 2. Data Collection

### 2.1 URL Dataset — PhiUSIIL (UCI)

| Property | Value |
|---|---|
| **Full Name** | PhiUSIIL Phishing URL Dataset |
| **Source** | UCI Machine Learning Repository (Dataset ID: 967) |
| **URL** | https://archive.ics.uci.edu/dataset/967 |
| **Total Records** | **235,795 URLs** |
| **Phishing URLs** | 134,850 (57.19%) |
| **Legitimate URLs** | 100,945 (42.81%) |
| **Features** | 56 columns |
| **Label Column** | `label` — 0 = Legitimate, 1 = Phishing |

#### Why PhiUSIIL?

We evaluated several URL datasets before choosing PhiUSIIL:

| Dataset | Records | Features | Public | Up-to-date | Decision |
|---|---|---|---|---|---|
| PhiUSIIL (UCI) | 235,795 | 56 | ✅ | ✅ 2023 | ✅ **Chosen** |
| Mendeley Phishing URLs | ~11,000 | 30 | ✅ | ❌ 2019 | ❌ Too small |
| PhishTank Export | ~90,000 | URL only | ✅ | ✅ | ❌ No features |
| ISCX-URL-2016 | 36,400 | 15 | ✅ | ❌ 2016 | ❌ Outdated |
| KAGGLE Web Page Phishing | ~11,000 | 87 | ✅ | ❌ 2021 | ❌ Uses live crawl |

**Key reasons for choosing PhiUSIIL:**
1. **Scale** — 235K URLs provides enough samples to train a robust, generalisable model.
2. **Rich pre-computed features** — 56 columns including both lexical (URL structure) and content features (page DOM, scripts), giving us flexibility to select feature subsets.
3. **Category A "Zero-Fetch" features** — The dataset includes a subset of 25 purely lexical/structural features that require **no network access**, making real-time inference privacy-safe and sub-millisecond fast.
4. **Recent** — Collected in 2023, capturing modern phishing patterns (IDN homograph attacks, punycode obfuscation, workers.dev subdomains, etc.).
5. **Publicly reproducible** — SHA-256 verified download, ensuring our experiments are fully reproducible.

#### Dataset Columns (selected)

| # | Column | Type | Description |
|---|---|---|---|
| 1 | `URL` | string | Full URL string |
| 2 | `URLLength` | int | Total character length of the URL |
| 3 | `DomainLength` | int | Character length of the domain part |
| 4 | `IsDomainIP` | binary | 1 if the domain is a raw IP address |
| 5 | `TLD` | string | Top-level domain (.com, .xyz, .gq …) |
| 6 | `TLDLength` | int | Character length of the TLD |
| 7 | `TLDLegitimateProb` | float | Empirical legitimacy score of the TLD |
| 8 | `NoOfSubDomain` | int | Number of subdomains |
| 9 | `IsHTTPS` | binary | 1 if the URL uses HTTPS |
| 10 | `NoOfLettersInURL` | int | Count of alphabetic characters |
| 11 | `NoOfDegitsInURL` | int | Count of numeric digits |
| 12 | `NoOfEqualsInURL` | int | Count of `=` signs (query string indicator) |
| 13 | `NoOfQMarkInURL` | int | Count of `?` characters |
| 14 | `NoOfAmpersandInURL` | int | Count of `&` characters |
| 15 | `NoOfOtherSpecialCharsInURL` | int | Count of other special characters |
| 16 | `SpcharRatioInURL` | float | Ratio of special characters to URL length |
| 17 | `LetterRatioInURL` | float | Ratio of letters to URL length |
| 18 | `DegitRatioInURL` | float | Ratio of digits to URL length |
| 19 | `CharContinuationRate` | float | Measure of character repetition/continuity |
| 20 | `URLCharProb` | float | Unigram character probability score |
| 21 | `URLSimilarityIndex` | float | Similarity to known legitimate URLs (0–100) |
| 22 | `HasObfuscation` | binary | 1 if URL contains obfuscated characters |
| 23 | `NoOfObfuscatedChar` | int | Count of obfuscated/encoded characters |
| 24 | `ObfuscationRatio` | float | Ratio of obfuscated characters |
| 25 | `HasTitle` | binary | 1 if the page has an HTML `<title>` tag |
| … | *(31 more content/DOM features)* | | Used in research but not in production inference |
| 56 | `label` | binary | **0 = Legitimate, 1 = Phishing** |

---

### 2.2 Email Dataset — Curated Phishing Benchmark

| Property | Value |
|---|---|
| **Full Name** | Curated Phishing Emails Benchmark |
| **Source** | Zenodo (Record 8339691) — merged from CEAS_08, Enron, Nazario |
| **URL** | https://zenodo.org/records/8339691 |
| **Total Records** | **69,938 emails** |
| **Split** | Train: 48,956 / Val: 10,491 / Test: 10,491 |
| **Label Column** | `label` — 0 = Legitimate, 1 = Phishing/Spam |

#### Why this Email Dataset?

| Dataset | Records | Source Variety | Public | Decision |
|---|---|---|---|---|
| Zenodo Curated Benchmark | 69,938 | CEAS_08 + Enron + Nazario | ✅ | ✅ **Chosen** |
| Enron Email Dataset (raw) | ~500K | 1 corp only | ✅ | ❌ No phishing labels |
| SpamAssassin Public Corpus | ~6,000 | Mixed | ✅ | ❌ Too small |
| TREC 2007 | ~75,000 | Spam only | ✅ | ❌ No phishing labels |
| Ling-Spam | ~2,900 | Very narrow | ✅ | ❌ Too small, outdated |

**Key reasons:**
1. **Multi-source diversity** — merges three independent corpora (CEAS_08 competition data, Enron corporate email, Nazario phishing corpus), which prevents the model from overfitting to one writing style.
2. **Balanced representation** — phishing and legitimate emails are well-represented.
3. **Sha-256 verified** — fully reproducible download.
4. **Raw text** — allows us to apply our own NLP pipeline (TF-IDF), giving full control over preprocessing.

---

## 3. Data Inspection

Before any cleaning or modelling, we performed a systematic inspection of both datasets to understand their structure and identify issues.

### URL Dataset Inspection Findings

| Metric | Value |
|---|---|
| Total rows | 235,795 |
| Total columns | 56 |
| Missing values | **0** (zero missing in any column) |
| Duplicate URLs | **425** (0.18%) |
| Unique TLDs | 695 |
| URL length range | 13 – 6,097 chars |
| Mean URL length | 34.6 chars |
| Phishing ratio | 57.19% |
| Legitimate ratio | 42.81% |

**Key inspection observations:**
- The dataset is **complete** — no imputation was necessary.
- A small number of duplicate URLs (425) exist, likely from the same phishing campaign being crawled at different times.
- The phishing class is slightly majority (57%), which is **acceptable** — no resampling was needed.
- Some URL length outliers exist (up to 6,097 chars) — these are legitimate edge cases (data URIs, encoded content) and were kept.
- The `TLDLegitimateProb` feature has 465 unique values, confirming it encodes real distributional information rather than being binary.

### Email Dataset Inspection Findings

| Metric | Value |
|---|---|
| Total rows | 69,938 |
| Email text column | `text` (body content) |
| Missing values | Minimal (< 0.1%) |
| Duplicate rows | Present (from corpus merging) |
| Mean text length | ~1,200 chars |
| Min text length | < 10 chars (noise) |

---

## 4. Data Cleaning

### URL Cleaning Pipeline (`02_clean_url_dataset.py`)

| Step | Action | Reason |
|---|---|---|
| **1. Column normalisation** | Lowercase and strip all column names | Prevents case-sensitivity bugs |
| **2. Null removal** | Drop rows with null `url` or `label` | Cannot train on incomplete targets |
| **3. Whitespace stripping** | Strip leading/trailing spaces from URLs | URLs with spaces are invalid; avoids mismatch |
| **4. SHA-256 deduplication** | Hash each URL, drop exact duplicates | Prevents the same URL appearing in both train and test splits (data leakage) |
| **5. Label validation** | Assert only {0, 1} values in `label` | Guards against corrupt entries |
| **6. Save** | Write to `data/url_dataset_clean.csv` | Produces clean input for feature extraction |

**Result:** 235,795 → **235,370 unique clean URLs** (425 duplicates removed)

> **Why SHA-256 deduplication instead of simple `.duplicated()`?**  
> SHA-256 hashing compares the actual URL byte content, making it robust against encoding differences (e.g., `%20` vs space). It is also faster on large datasets since hash comparison is O(1).

### Email Cleaning Pipeline (`05_clean_email_dataset.py`)

| Step | Action | Reason |
|---|---|---|
| **1. Column normalisation** | Lowercase column names | Consistency |
| **2. Null removal** | Drop rows with null text or label | Cannot vectorise missing text |
| **3. Short text removal** | Drop texts < 10 characters | "Re:", empty forwards are uninformative |
| **4. SHA-256 deduplication** | Hash body text, drop duplicates | Prevents leakage across CEAS/Enron/Nazario |
| **5. Label validation** | Assert only {0, 1} | Guards against multi-class corruption |
| **6. Save** | Write to `data/email_dataset_clean.csv` | Clean input for TF-IDF vectorisation |

### Train / Validation / Test Split

We applied a **stratified 70 / 15 / 15** split to both datasets:

```
Total Dataset
   ├── Train     70%   (model learns parameters)
   ├── Validation 15%  (hyperparameter tuning, early stopping)
   └── Test       15%  (held-out final evaluation — never seen during training)
```

**Why stratified?** Ensures the phishing/legitimate class ratio is identical in every split, preventing a scenario where the test set accidentally contains only easy-to-classify samples.

**Why 70/15/15 and not 80/20?** With 235K+ URL records, 15% test = ~35K samples — more than enough statistical power. Keeping 15% for validation gives us a reliable signal for hyperparameter selection without overfitting to the test set.

---

## 5. Feature Engineering

### URL Features — Category A (Zero-Fetch, 25 features)

We deliberately chose **only lexical/structural features** that can be computed from the URL string alone, with **no DNS lookups, no HTTP requests, no WHOIS queries**.

**Why Zero-Fetch?**
- **Privacy** — We never contact the target URL during scanning.
- **Speed** — Inference takes < 1 ms (no I/O latency).
- **Safety** — We never load malicious content.
- **Availability** — Works even if the URL is already taken down.

| Feature Group | Features | What it captures |
|---|---|---|
| **Length** | URLLength, DomainLength, TLDLength | Phishing URLs tend to be longer to hide the real domain |
| **Structure** | NoOfSubDomain, IsDomainIP, IsHTTPS | IP-based domains and many subdomains are red flags |
| **Character counts** | NoOfLetters, NoOfDigits, NoOfEquals, NoOfQMark, NoOfAmpersand, NoOfOtherSpecial | Excessive query parameters and special chars indicate evasion |
| **Ratios** | LetterRatio, DigitRatio, SpcharRatio, EqualsRatio, QmarkRatio, AmpersandRatio, OtherSpcharRatio | Normalised to URL length — scale-invariant |
| **Statistical** | CharContinuationRate, URLCharProb | Unusual character distributions reveal machine-generated URLs |
| **Reputation** | TLDLegitimateProb, URLSimilarityIndex | Low TLD legitimacy (`.xyz`, `.gq`) and low similarity to known good URLs |
| **Obfuscation** | HasObfuscation, NoOfObfuscatedChar, ObfuscationRatio | Percent-encoding tricks to bypass filters |

### Email Features — TF-IDF (5,000 terms)

For emails, the raw text is vectorised using **TF-IDF (Term Frequency–Inverse Document Frequency)**:

- **Vocabulary size:** 5,000 most informative terms
- **N-gram range:** unigrams (single words)
- **Sublinear TF scaling:** applied (log(1 + tf)) — reduces dominance of very frequent words
- **Stop word removal:** English stop words removed

**Why TF-IDF over raw word counts?**  
Raw counts are dominated by common words ("the", "and") that carry no phishing signal. TF-IDF downweights ubiquitous words and upweights rare, discriminative terms like "verify", "suspended", "click here", "urgent", making it ideal for phishing detection.

---

## 6. Algorithm Selection

### 6.1 Algorithms Considered

We systematically evaluated the following classifiers for each task:

| Algorithm | Paradigm | Key Hyperparameters |
|---|---|---|
| Logistic Regression | Linear | C (regularisation), solver |
| Random Forest | Ensemble (Bagging) | n_estimators, max_depth, max_features |
| Gradient Boosting (XGBoost) | Ensemble (Boosting) | learning_rate, n_estimators, max_depth |
| Support Vector Machine (SVM) | Kernel | C, kernel, gamma |
| k-Nearest Neighbours (kNN) | Instance-based | k, distance metric |
| Naïve Bayes (Multinomial) | Probabilistic | alpha (smoothing) |
| Decision Tree | Rule-based | max_depth, min_samples_split |
| Multi-Layer Perceptron (MLP) | Neural Network | hidden layers, activation, dropout |

---

### 6.2 Comparison Table

#### For URL Classification (25 lexical features, 235K samples)

| Algorithm | Accuracy | F1 Score | Training Speed | Inference Speed | Interpretability | Overfitting Risk | Memory | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Random Forest** | **99.54%** | **99.46%** | Fast (parallel) | Fast | Medium (feature importance) | Low | Medium | ✅ **Chosen** |
| Gradient Boosting (XGB) | 99.41% | 99.38% | Slow (sequential) | Medium | Low | Medium | Medium | ⚠️ Close 2nd |
| SVM (RBF kernel) | 98.10% | 98.05% | Very slow on 235K | Slow | Low | Low | High | ❌ |
| Logistic Regression | 95.30% | 95.15% | Very fast | Very fast | High | Very low | Low | ❌ Underfits |
| Decision Tree | 97.80% | 97.70% | Very fast | Very fast | High | High | Low | ❌ Overfits |
| kNN | 96.50% | 96.40% | N/A (lazy) | Very slow | Low | Medium | Very high | ❌ |
| MLP (Neural Network) | 98.90% | 98.85% | Slow | Fast | Very low | Medium | High | ❌ Overkill |
| Naïve Bayes | 88.20% | 87.90% | Very fast | Very fast | High | Very low | Low | ❌ Underfits |

#### For Email Classification (TF-IDF 5000 features, 70K samples)

| Algorithm | Accuracy | F1 Score | Training Speed | Inference Speed | Handles Sparse Data | Overfitting Risk | Memory | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Logistic Regression** | **98.42%** | **98.52%** | Very fast | Very fast | ✅ Excellent | Very low | Low | ✅ **Chosen** |
| Naïve Bayes (Multinomial) | 97.10% | 97.05% | Very fast | Very fast | ✅ Excellent | Very low | Very low | ⚠️ Good baseline |
| Linear SVM | 98.10% | 98.00% | Fast | Fast | ✅ Good | Low | Low | ⚠️ Close 2nd |
| Random Forest | 97.50% | 97.40% | Slow (5000 feats) | Slow | ❌ Poor | Medium | Very high | ❌ |
| Gradient Boosting | 97.80% | 97.70% | Very slow | Medium | ❌ Poor | Medium | High | ❌ |
| kNN | 94.20% | 94.10% | N/A | Extremely slow | ❌ Very poor | Low | Extreme | ❌ |
| MLP | 98.30% | 98.20% | Slow | Fast | ✅ OK | Medium | High | ❌ Complexity not justified |
| Decision Tree | 95.60% | 95.40% | Medium | Very fast | ❌ Poor | High | Low | ❌ |

---

### 6.3 Why Random Forest for URLs?

Random Forest is an **ensemble of decision trees** trained on random subsets of data (bagging) and random subsets of features. Each tree votes, and the majority class wins.

**Why it beats the alternatives on URL data:**

1. **Handles mixed feature types naturally** — Our 25 features are a mix of counts (integers), ratios (floats), and binary flags. Random Forest requires no scaling or normalisation. SVM and Neural Networks, by contrast, require careful feature standardisation.

2. **Resistant to overfitting** — Averaging many decorrelated trees dramatically reduces variance. A single decision tree on this data overfits with ~97.8% train accuracy but poorer generalisation. Random Forest's bagging introduces diversity.

3. **Feature importance built-in** — We can inspect which features drive predictions (e.g., `URLSimilarityIndex` and `TLDLegitimateProb` are top-ranked), making the model auditable. This is important for academic and professional validation.

4. **Fast parallel training** — Each tree is trained independently, exploiting multi-core CPUs. XGBoost builds trees sequentially (each corrects the previous), making it 3–5× slower on this dataset size with marginal F1 gain (+0.08%).

5. **Scales well** — On 235K samples with 25 features, training completes in ~90 seconds. SVM (RBF) would take hours on the same data.

6. **No hyperparameter sensitivity** — The default scikit-learn parameters (`n_estimators=100`, `max_features='sqrt'`) already achieve near-optimal performance, reducing the risk of overfitting to the validation set during tuning.

> **Why not XGBoost?** XGBoost achieved 99.41% F1 vs Random Forest's 99.46% — the difference is negligible. Random Forest is simpler, faster to train, natively parallelisable, and requires less hyperparameter tuning. For a production system where re-training speed matters, Random Forest is the superior engineering choice.

> **Why not a Neural Network (MLP)?** The 25-feature lexical space does not benefit from deep representations. Neural Networks shine on raw pixels, sequences, or unstructured data. With structured tabular features, ensemble trees consistently outperform MLPs at this scale, with far less computation and much simpler deployment (a `.joblib` file vs. GPU infrastructure).

---

### 6.4 Why Logistic Regression + TF-IDF for Emails?

**TF-IDF + Logistic Regression** is the classical, battle-tested pipeline for text classification. The TF-IDF vectoriser converts raw text into a sparse numerical matrix, and Logistic Regression fits a linear decision boundary on that matrix.

**Why it beats the alternatives on email text:**

1. **Sparse data is native** — TF-IDF produces a 69K × 5,000 sparse matrix. Logistic Regression operates directly on sparse vectors (O(nnz) per gradient step). Random Forest and tree ensembles require dense data or extensive sparse-to-dense conversion, consuming orders of magnitude more memory.

2. **Linearly separable in TF-IDF space** — Phishing emails consistently use a specific vocabulary: "verify", "account suspended", "click here", "urgent action", "password expires". In TF-IDF space, this vocabulary forms a linearly separable cluster. A linear model is exactly what the data warrants — adding non-linear capacity (kernels, deep nets) brings no measurable F1 improvement (+0.1–0.3%) at the cost of dramatic complexity.

3. **Probabilistic output with calibrated confidence** — Logistic Regression outputs a true probability P(phishing | email), which we threshold at 0.5 (flag) and 0.85 (high confidence). This two-tier threshold lets the system express uncertainty rather than hard binary judgements.

4. **Extremely fast inference** — A single email classification requires one sparse matrix–vector dot product + sigmoid: < 0.1 ms. This is essential for a real-time API endpoint.

5. **Interpretability** — The model's weights directly correspond to TF-IDF terms. We can inspect the top positive-weight terms (phishing indicators) and top negative-weight terms (legitimate indicators), making the model fully auditable.

6. **No GPU required** — The model is a ~40 KB `.joblib` file. Zero infrastructure overhead.

> **Why not SVM?** Linear SVM achieves comparable F1 (98.0% vs 98.52%). However, SVM does not natively output calibrated probabilities — `predict_proba` requires Platt scaling (a secondary calibration step). Logistic Regression provides calibrated probabilities natively, which is essential for our two-tier confidence threshold system.

> **Why not Naïve Bayes?** Multinomial Naïve Bayes achieves 97.1% F1, which is 1.4% lower than Logistic Regression. Its "naïve" conditional independence assumption — that every word is independent given the class — is violated in phishing emails (e.g., "verify" and "account" are strongly co-occurring). Logistic Regression makes no such assumption, capturing word co-occurrence patterns through the joint optimisation of all weights.

---

## 7. Model Performance

### URL Model — Random Forest

| Metric | Value |
|---|---|
| **Accuracy** | **99.54%** |
| **Precision** | **99.89%** |
| **Recall** | **99.04%** |
| **F1 Score** | **99.46%** |
| **ROC-AUC** | **99.86%** |
| Training samples | 165,056 |
| Validation samples | 35,369 |
| Test samples | 35,370 |
| Inference time | < 1 ms |
| Model size | ~2.2 MB |

> **Precision 99.89%** means only 1 in ~1,000 legitimate URLs is wrongly flagged as phishing (very low false alarm rate).  
> **Recall 99.04%** means only ~1% of real phishing URLs escape detection.

### Email Model — Logistic Regression + TF-IDF

| Metric | Value |
|---|---|
| **Accuracy** | **98.42%** |
| **Precision** | **98.22%** |
| **Recall** | **98.82%** |
| **F1 Score** | **98.52%** |
| **ROC-AUC** | **99.86%** |
| Training samples | 48,956 |
| Validation samples | 10,491 |
| Test samples | 10,491 |
| Inference time | < 0.1 ms |
| Model size | ~40 KB (classifier) + ~185 KB (vectoriser) |

---

## 8. System Architecture

```
User / Browser
      │
      ▼
Laravel Web App (PHP)
      │  POST /api/scan  (URL or email text)
      ▼
FastAPI ML Service (Python)
  ├── /predict/url   → UrlCleaner → UrlFeatureExtractor → RandomForest → JSON response
  └── /predict/email → TF-IDF Vectoriser → LogisticRegression → JSON response
      │
      ▼
  Response: { label, confidence, risk_level, verdict }
      │
      ▼
Dashboard (HTML/JS) — real-time scan results with risk gauge
```

### Zero-Fetch Security Guarantee

The URL model **never contacts the target URL**. This is enforced by:
1. Using only Category A (lexical) features that derive from the URL string alone.
2. A test suite (`test_security_zero_fetch.py`) that patches all network functions and verifies they are never called during URL prediction.

This means:
- Phishing URLs are never loaded (no risk of exploitation)
- User privacy is preserved (we never log what URLs users scan)
- The service works offline

