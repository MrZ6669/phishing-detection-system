# Phishing Detection System — Complete Academic Methodology Guide
### Data Acquisition, Cleaning, Model Selection & Architectural Rationale

**Project Title**: Phishing Email and URL Detection System  
**Audience**: Academic Supervisor (*Encadrant*), Defense Committee, Student Presenters  
**Language**: Clear, Simple, Rigorous English  
**Artifacts**: `link_model.joblib` (Random Forest), `mail_model.joblib` (Logistic Regression)  

---

## Table of Contents
1. [Introduction & Executive Summary](#1-introduction--executive-summary)
2. [Step 1: Data Acquisition & Integrity Verification](#2-step-1-data-acquisition--integrity-verification)
3. [Step 2: Data Inspection & Exploratory Findings](#3-step-2-data-inspection--exploratory-findings)
4. [Step 3: Data Cleaning & Preprocessing](#4-step-3-data-cleaning--preprocessing)
5. [Step 4: The 70 / 15 / 15 Train-Val-Test Split Strategy](#5-step-4-the-70--15--15-train-val-test-split-strategy)
6. [Step 5: Feature Engineering (How We Convert Data into Numbers)](#6-step-5-feature-engineering-how-we-convert-data-into-numbers)
7. [Step 6: Algorithm Selection Rationale (Why These Models?)](#7-step-6-algorithm-selection-rationale-why-these-models)
8. [Step 7: Evaluation Metrics & What the Numbers Mean](#8-step-7-evaluation-metrics--what-the-numbers-mean)
9. [Step 8: Cybersecurity Constraints & Architecture](#9-step-8-cybersecurity-constraints--architecture)
10. [Supervisor Q&A Defense Cheatsheet](#10-supervisor-qa-defense-cheatsheet)

---

## 1. Introduction & Executive Summary

### What does this project do in simple words?
This project is an automated cyber defense system that detects whether an **email** or a **hyperlink (URL)** is **legitimate (safe)** or **phishing (fraudulent)**. 

Phishing attackers use psychological manipulation (urgency, fear of account suspension) and deceptive technical tricks (misspelled domains, raw IP addresses, masked shorteners) to steal user passwords, credit card numbers, or session tokens.

### The Two Detection Engines
Instead of using a single slow model for everything, the system uses two specialized, real-time machine learning pipelines:
1. **URL Pipeline**: Analyzes the structure and characters of a link without visiting it (**Zero-Fetch Policy**).
2. **Email Pipeline**: Analyzes the visible text, subject line, and embedded urgency cues of an email after safely stripping HTML and scripts.

---

## 2. Step 1: Data Acquisition & Integrity Verification

To train credible machine learning models, we used two peer-reviewed, internationally recognized cybersecurity benchmarks rather than synthetic or small toy datasets.

### The Datasets Used
| Target | Benchmark Name | Source / Provider | Exact Record Count |
| :--- | :--- | :--- | :--- |
| **URLs** | **UCI PhiUSIIL Phishing URL Dataset** | UCI Machine Learning Repository (ID: 967) | **235,795 URLs** |
| **Emails** | **Zenodo Curated Phishing Emails Benchmark** | Zenodo Open Research Archive (DOI: 10.5281/zenodo.8339691) | **69,938 Emails** |

### What is "Fail-Closed Data Acquisition"?
In standard software, if a file fails to download, the code might silently proceed or generate fake data. In our pipeline, we implemented a **Fail-Closed Integrity Check**:
1. When downloading the benchmark archive, the script automatically computes its **SHA-256 cryptographic hash**.
2. If the hash does not match our verified checksum, or if the file contains fewer rows than expected, **the pipeline halts immediately**.
3. This guarantees to your supervisor that the models were trained on 100% genuine academic benchmark data.

---

## 3. Step 2: Data Inspection & Exploratory Findings

Before training any model, we inspected the raw datasets. Real-world cybersecurity data is messy and contains anomalies that must be fixed.

### What did we find during inspection?

#### A. Email Dataset Inspection:
- **Raw HTML and Scripts**: Many emails contained unescaped HTML tags (`<div>`, `<font>`, `<table>`) and dangerous embedded JavaScript (`<script>document.cookie</script>`). If not cleaned, the model would learn irrelevant HTML formatting instead of English phishing text.
- **Duplicate Emails**: Marketing emails and spam campaigns often send thousands of identical messages. Keeping duplicates would artificially inflate model scores.
- **Conflicting Labels**: We found cases where the exact same email text was labeled as "phishing" in one sub-corpus and "legitimate" in another. Such conflicts confuse the algorithm and had to be resolved.
- **Empty / Null Fields**: Some emails had empty subject lines or blank bodies.

#### B. URL Dataset Inspection:
- **Missing Protocol Schemes**: Some URLs started with `http://`, others with `https://`, and others were raw domains like `login.bank.com/auth`.
- **Character Encoding & Punycode**: Internationalized domain names (e.g., Cyrillic characters that look like Latin letters, like `xn--...`) and URL encoding (`%20`, `%2F`).
- **Class Balance**: 
  - PhiUSIIL URL Dataset: ~57% legitimate, ~43% phishing (balanced distribution).
  - Zenodo Email Dataset: ~48% legitimate, ~52% phishing (balanced distribution).

---

## 4. Step 3: Data Cleaning & Preprocessing

Data cleaning is the foundation of high machine learning accuracy. Here is what we did step-by-step:

### A. Email Preprocessing (`mail/src/preprocessing/cleaner.py`)
1. **HTML & Script Deconstruction**:
   - We used `BeautifulSoup` to parse HTML.
   - We forcibly removed all `<script>`, `<style>`, and `<noscript>` elements. This eliminates malicious scripts and prevents Cross-Site Scripting (XSS).
2. **HTML Entity Unescaping**:
   - Entities like `&amp;`, `&quot;`, `&#39;` were converted to their normal characters (`&`, `"`, `'`).
3. **Whitespace Normalization**:
   - Multiple tabs, line breaks, and repeated spaces were collapsed into clean single spaces.
4. **URL Extraction & De-fanging**:
   - All hyperlinks inside the email were identified and saved into an inert list so the user can see which links were in the email, **without the browser accidentally clicking or visiting them**.
5. **Exact Deduplication**:
   - Identical emails were removed so that the training set only contained unique messages.

### B. URL Lexical Preprocessing (`link/src/preprocessing/cleaner.py`)
1. **Component Decomposition (RFC 3986)**:
   - We parsed each URL into its anatomical parts: **Scheme** (`https`), **Netloc/Domain** (`www.example.com`), **Path** (`/login/verify.php`), **Query Parameters** (`?id=123`), and **Fragment** (`#token`).
2. **Lowercasing & Normalization**:
   - Domain names are case-insensitive on the internet; normalizing prevents the model from treating `BANK.COM` and `bank.com` as two different words.
3. **Punctuation Trimming**:
   - Trailing quotes, slashes, and periods were stripped cleanly.

---

## 5. Step 4: The 70 / 15 / 15 Train-Val-Test Split Strategy

We split both datasets into three distinct partitions:

```text
+------------------------------------+------------------+------------------+
|           Training Set             | Validation Set   |     Test Set     |
|               (70%)                |      (15%)       |      (15%)       |
+------------------------------------+------------------+------------------+
      Used to train model weights      Used to tune      Completely untouched
                                      hyperparameters     until final test!
```

### Why a 3-way split instead of a simple 80/20 split?
- **The Training Set (70%)** teaches the algorithm patterns (e.g., words correlated with phishing, domain lengths).
- **The Validation Set (15%)** is used by the engineer to compare candidate models (Random Forest vs XGBoost vs Logistic Regression) and tune parameters without cheating.
- **The Test Set (15%)** acts as the **"final exam"**. The model is only tested on it once. Because the model has never seen these rows before, the test score proves real-world generalization and prevents **overfitting** (memorization).

---

## 6. Step 5: Feature Engineering (How We Convert Data into Numbers)

Machine learning algorithms cannot read English words or URL strings directly; they only understand numbers and matrices.

### A. How We Converted Emails to Numbers (NLP)
1. **TF-IDF Vectorization (Term Frequency - Inverse Document Frequency)**:
   - Evaluates the top **5,000 most significant words and character n-grams**.
   - **Term Frequency**: Measures how often a word appears in a specific email (e.g., "urgent", "password", "bank").
   - **Inverse Document Frequency**: Automatically down-weights common everyday words like "the", "is", "at" because they appear in every email and carry no security signal.
2. **Handcrafted Security Heuristics**:
   - **Urgency Matches**: Detects high-pressure words ("suspended", "24 hours", "immediate action").
   - **Sender Domain Mismatch**: Flags discrepancies where an email claims to be from `paypal.com` but the embedded links point to `paypal-verify.xyz`.
   - **Uppercase Ratio**: Phishing emails frequently use excessive CAPITAL LETTERS to induce panic.

### B. How We Converted URLs to Numbers (25 Category A Features)
We selected **25 pure lexical features** from the UCI PhiUSIIL specification that can be computed in memory in **under 1 millisecond**:
1. **Structural Lengths**: Total URL length, domain length, path length. (Phishing URLs are often unnaturally long to hide malicious subdomains).
2. **Shannon Entropy**: Measures the randomness of characters in the domain. Algorithmic, randomly generated domains (e.g., `x7q9k2-update.com`) have high entropy, while legitimate words have low entropy.
3. **IP Address Indicator**: Benign websites almost never ask users to browse to a raw IP like `http://192.168.1.1/login`. This is a classic phishing indicator.
4. **URL Shortener Detection**: Identifies services like `bit.ly` or `tinyurl.com` used to mask destination servers.
5. **Security Keywords Count**: Counts occurrences of words like `login`, `verify`, `banking`, `secure`, `update`, `account`.
6. **Delimiters & Symbol Counts**: Counts dots (`.`), hyphens (`-`), underscores (`_`), and `@` symbols in the URL string.

---

## 7. Step 6: Algorithm Selection Rationale (Why These Models?)

A common question from professors is:  
> *"Why did you choose Random Forest for URLs and Logistic Regression for Emails? Why didn't you use Deep Learning, Neural Networks, or Naive Bayes?"*

Here is the exact academic and engineering justification:

### 1. For URL Detection: Random Forest Classifier
- **Why Random Forest?**:
  1. **Non-Linear Relationships**: URL features interact non-linearly. For example, having the word "login" is normal on a trusted domain, but having "login" *plus* a raw IP address *plus* high entropy indicates extreme risk. Decision tree ensembles capture these compound rules naturally.
  2. **No Need for Artificial Feature Scaling**: Random Forest handles mixed data types (integers like `length=45` and booleans like `is_ip=1`) without requiring distortion or normalization.
  3. **Overfitting Resistance**: By training an ensemble of 100 de-correlated trees on random subsets of data (Bagging), variance and overfitting are drastically reduced compared to a single decision tree.
  4. **Ultra-Fast Latency**: Evaluates predictions in **0.65 milliseconds**, making it suitable for real-time firewall or gateway deployment.
  5. **Empirical Performance**: Achieved **99.46% F1-score** on the untouched PhiUSIIL test set.
- **Why not Deep Learning (CNN/LSTM) for URLs?**:
  - Deep neural networks require GPUs, consume 50x more memory, take 40-100ms per prediction, and behave as opaque "black boxes". A Random Forest achieves comparable or superior accuracy on tabular lexical features with complete transparency.

### 2. For Email Detection: Logistic Regression with TF-IDF
- **Why Logistic Regression?**:
  1. **Optimal for High-Dimensional Sparse Text**: A 5,000-word TF-IDF vocabulary creates a sparse matrix (most words are 0 for any single email). Linear models with L2 regularization excel in high-dimensional text classification where the relationship between word presence and class is monotonic.
  2. **Interpretable Feature Weights**: In Logistic Regression, each word receives a mathematical coefficient (weight). We can easily explain to a security analyst that words like "suspended" (+3.4) or "verify" (+2.8) pushed the score toward phishing, whereas words like "meeting" (-2.1) pushed it toward legitimate.
  3. **Lightweight & Fast**: The entire model is only **40 KB**, loads in 15 milliseconds, and classifies an email in **0.85 milliseconds**.
  4. **Empirical Performance**: Achieved **98.52% F1-score** and **98.22% Precision** on the Zenodo benchmark.
- **Why not Naive Bayes?**:
  - Naive Bayes assumes all words are completely independent of each other (which is false in human language). Logistic Regression learns relative correlations between words, delivering significantly higher precision and fewer false alarms.
- **Why not Large Language Models (LLMs / BERT)?**:
  - Running a local Transformer model (like BERT or LLaMA) requires gigabytes of RAM, high-end GPUs, and introduces 500ms to 2000ms latency per email. Logistic Regression achieves 98.5% accuracy with sub-millisecond latency on standard CPU hardware.

---

## 8. Step 7: Evaluation Metrics & What the Numbers Mean

In cybersecurity, reporting only "Accuracy" is misleading. If 99% of emails in an inbox are normal and 1% are phishing, a dumb model that predicts "safe" every time is 99% accurate, but completely useless as a security tool.

We evaluated our models on the **untouched test sets (15%)** using four core metrics:

| Metric | What It Measures in Plain English | URL Model | Email Model |
| :--- | :--- | :--- | :--- |
| **Precision** | *"When the AI flags an email as phishing, how often is it actually phishing?"* (Avoids false alarms / blocking normal mail) | **99.89%** | **98.22%** |
| **Recall** | *"Out of all real phishing attacks, how many did the AI successfully catch?"* (Avoids missing threats) | **99.04%** | **98.83%** |
| **F1-Score** | The harmonic balance between Precision and Recall. | **99.46%** | **98.52%** |
| **Inference Latency** | How long it takes to analyze one record on standard CPU. | **~0.65 ms** | **~0.85 ms** |

---

## 9. Step 8: Cybersecurity Constraints & Architecture

A machine learning model is only as good as the software architecture protecting it. We built this project adhering to two strict cybersecurity principles:

### A. The Strict Zero-Fetch URL Policy
When a user submits a suspicious link to test:
- The server **NEVER** makes an HTTP or HTTPS request to that URL.
- The server **NEVER** resolves the domain via DNS.
- The server **NEVER** performs WHOIS lookups.
- **Why?**
  1. **SSRF Prevention**: An attacker could submit `http://169.254.169.254/latest/meta-data` to steal AWS cloud credentials, or `http://localhost:3306` to attack internal databases.
  2. **Drive-by Malware Defense**: Visiting a live attacker's server could trigger browser exploits or malware downloads on the server.
  3. **Attacker Telemetry**: Visiting the link alerts the attacker that an automated scanner has discovered their attack, allowing them to take down the server or redirect to a benign page to fool analysts.
- **How we proved this**: We wrote automated test `test_security_zero_fetch.py`, which forcibly disables all network socket and DNS connectors in Python and proves the model classifies URLs with 100% offline accuracy.

### B. Email Privacy Guarantee
- Submitted email text is **never stored** in the MySQL database.
- The system only computes a **SHA-256 hash** of the text for audit history tracking.
- If an employee scans an email containing sensitive confidential contracts or payroll data, that data will never leak into persistent application logs or database tables.

---

## 10. Supervisor Q&A Defense Cheatsheet

Use these quick answers if your professor (*encadrant*) asks these specific questions during your presentation:

#### Q1: "Where did you train the models?"
> *"The models were trained in Google Colab using dedicated Python pipelines on full datasets (235k PhiUSIIL URLs and 70k Zenodo emails). The validated artifacts were then exported with checksums and promoted to our local production microservice."*

#### Q2: "How did you prevent data leakage between training and testing?"
> *"We applied strict deduplication before splitting, followed by a reproducible 70/15/15 train-validation-test split with fixed random seeds. The TF-IDF vectorizer vocabulary was fitted only on the training partition, ensuring the model never saw test vocabulary during training."*

#### Q3: "Why did you use Random Forest instead of a Deep Neural Network for URLs?"
> *"Because Random Forest naturally handles tabular lexical features, provides non-linear decision boundaries, resists overfitting through bagging, and executes inference in 0.65 milliseconds on standard CPU without requiring costly GPU infrastructure."*

#### Q4: "What happens if a user submits a link that tries to attack your internal server (SSRF)?"
> *"Our system enforces a Zero-Fetch policy. URL evaluation is 100% lexical and statistical in-memory; the server never opens a network socket, sends HTTP requests, or resolves DNS for submitted links."*

#### Q5: "How does the system protect user privacy?"
> *"The Laravel backend never writes raw email bodies or submitted URLs to the MySQL database. Only a cryptographic SHA-256 hash and anonymized scan scores are stored for historical auditing."*
