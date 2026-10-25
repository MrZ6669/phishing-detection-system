# Dataset Registry & Provenance Inventory

This document establishes the official dataset inventory, provenance records, and legal/licensing metadata for all candidate email and URL phishing corpora.

---

## 1. Master Inventory Table

### Mail Datasets
| Dataset ID | Name | Domain | Primary Source | Original Source | Records | Labels | Format | Status | Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `MAIL_ZENODO_CURATED_V1` | Curated Phishing Emails | Email | Zenodo (8339691) | Multi-corpus aggregation | ~82,486 | Phishing / Legit / Spam | CSV / Archive | Verified | Primary Multi-Source Benchmark |
| `MAIL_CEAS_08_V1` | CEAS 2008 Corpus | Email | Zenodo (8339691) | CEAS Challenge 2008 | ~39,154 | Phishing / Ham | CSV | Verified | Primary Training Component |
| `MAIL_NAZARIO_V1` | Nazario Phishing Feed | Email | Zenodo / Monkey.org | Jose Nazario Corpus | ~4,500 | Phishing | MBOX / CSV | Verified | Pure Phishing Reference Corpus |
| `MAIL_ENRON_V1` | Enron Email Corpus | Email | Zenodo / CMU | Enron Corp / CALO Project | ~33,000 | Legitimate / Ham | CSV | Verified | Primary Benign Reference Corpus |
| `MAIL_SPAMASSASSIN_V1` | SpamAssassin Public Corpus | Email | Zenodo / Apache | Apache SpamAssassin Project | ~6,047 | Spam / Ham | Archive / CSV | Verified | Reference & Contrast Corpus |
| `MAIL_NIGERIAN_FRAUD_V1` | Nigerian 419 Scam Emails | Email | Zenodo / Kaggle | Advance-Fee Fraud Archive | ~3,977 | Scam / Advance-Fee Fraud | CSV | Verified | Social Engineering Contrast |
| `MAIL_TREC_07_V1` | TREC 2007 Spam Track | Email | Zenodo / NIST | NIST TREC Conference | ~75,419 | Spam / Ham | Raw / CSV | Verified | Reference Benchmark |

### URL Datasets
| Dataset ID | Name | Domain | Primary Source | Original Source | Records | Labels | Format | Status | Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `URL_PHIUSIIL_V1` | PhiUSIIL Phishing URL | URL | UCI Machine Learning (ID: 967) | Mendeley / Univ. of Hyderabad | 235,795 | 1: Legit (134,850), 0: Phish (100,945) | CSV | Verified | Primary Supervised Benchmark |
| `URL_TRANCO_V1` | Tranco Top 1M List | URL / Domain | Tranco-List.eu | NDSS 2019 Research Project | 1,000,000 | Ranked Popularity (1 to 1M) | CSV | Verified | Benign Domain Candidate Source |

---

## 2. In-Depth Provenance Profiles

### 2.1 MAIL_ZENODO_CURATED_V1
- **Dataset Name**: Phishing Email Curated Datasets
- **Domain**: Email Phishing
- **Source**: Zenodo ([10.5281/zenodo.8339691](https://doi.org/10.5281/zenodo.8339691))
- **Authors**: Arifa I. Champa, Md Fazle Rabbi, Minhaz F. Zibran
- **Publications**:
  1. A. I. Champa, M. F. Rabbi, and M. F. Zibran, "Why phishing emails escape detection: A closer look at the failure points," in *12th International Symposium on Digital Forensics and Security (ISDFS)*, 2024.
  2. A. I. Champa, M. F. Rabbi, and M. F. Zibran, "Curated datasets and feature analysis for phishing email detection with machine learning," in *3rd IEEE International Conference on Computing and Machine Intelligence (ICMI)*, 2024.
- **License**: Creative Commons Attribution 4.0 International (CC-BY 4.0)
- **Version**: 1.0.0
- **Format**: CSV / Structured archives
- **Aggregated Records**: 11 distinct datasets: `CEAS_08`, `Enron`, `Ling`, `Nazario`, `Nazario_5`, `Nigerian_5`, `Nigerian_Fraud`, `SpamAssassin`, `TREC_05`, `TREC_06`, `TREC_07`.
- **Known Limitations**: Aggregates disparate corpora collected between 1995 and 2022; temporal shift and varying historical threat vectors must be controlled. Cross-corpus email overlap exists between CEAS and Nazario.

### 2.2 MAIL_CEAS_08_V1
- **Dataset Name**: CEAS 2008 Anti-Spam Challenge Corpus
- **Original Source**: Collaboration: Electronic Messaging, Anti-Abuse, and Spam Conference (CEAS 2008).
- **Authors**: Gordon Cormack et al.
- **Record Count**: 39,154 messages.
- **Label Definition**: Binary labels distinguishing legitimate ham from phishing/fraudulent spam.
- **Canonical Mapping**: `1` $\rightarrow$ `phishing`, `0` $\rightarrow$ `legitimate`.
- **Known Limitations**: Header artifacts and specific competition formatting metadata can leak target labels if not stripped during preprocessing.

### 2.3 MAIL_NAZARIO_V1
- **Dataset Name**: Jose Nazario Phishing Corpus
- **Original Source**: Monkey.org Phishing Archive (Jose Nazario, Arbor Networks).
- **URL**: `https://monkey.org/~jose/phishing/`
- **Record Count**: ~4,500 raw phishing emails (spanning 2005 to 2007).
- **Label Definition**: Exclusively phishing emails (`phishing`). Contains zero benign samples.
- **Role**: Pure attack corpus. Must be paired with benign corpora (e.g. Enron) using stratified splitting.

### 2.4 MAIL_ENRON_V1
- **Dataset Name**: Enron Email Corpus
- **Original Source**: Federal Energy Regulatory Commission (FERC) investigation / SRI International / Carnegie Mellon University.
- **Authors**: William W. Cohen et al.
- **URL**: `https://www.cs.cmu.edu/~enron/`
- **License**: Publicly released public domain corpus.
- **Record Count**: ~33,000 deduplicated clean corporate messages.
- **Label Definition**: Authentic legitimate corporate communications (`legitimate`).
- **Role**: Primary benign/ham baseline for legitimate corporate email communications.
- **Known Limitations**: Historical text dating from 1999–2002; reflects internal corporate communications and lacks modern marketing email styles.

### 2.5 MAIL_SPAMASSASSIN_V1
- **Dataset Name**: Apache SpamAssassin Public Corpus
- **Original Source**: The Apache Software Foundation.
- **URL**: `https://spamassassin.apache.org/old/publiccorpus/`
- **License**: Apache License / Public Domain.
- **Record Count**: 6,047 messages (easy_ham, hard_ham, spam).
- **Label Definition**: Spam vs Ham.
- **CRITICAL DISTINCTION — SPAM VS PHISHING**:
  - **Spam**: Unsolicited commercial bulk marketing, pharmaceutical pitches, SEO advertising.
  - **Phishing**: Targeted deceptive social engineering intended to steal authentication credentials, banking access, or proprietary data.
  - SpamAssassin contains bulk spam, of which only a subset constitutes actual phishing. It must NOT be treated as purely phishing; in this project, it serves as a secondary reference corpus and test contrast set.

### 2.6 URL_PHIUSIIL_V1
- **Dataset Name**: PhiUSIIL Phishing URL Dataset
- **Primary Source**: UCI Machine Learning Repository ([Dataset ID: 967](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset))
- **Alternative Mirror**: Mendeley Data ([doi:10.17632/shwpxscxy2.2](https://data.mendeley.com/datasets/shwpxscxy2))
- **Authors**: Arvind Prasad, Shalini Chandra (School of Computer and Information Sciences, University of Hyderabad)
- **Publication**: A. Prasad and S. Chandra, "PhiUSIIL: A novel phishing URL detection framework using similarity index and incremental learning," *Computers & Security*, vol. 136, p. 103545, 2024.
- **License**: Creative Commons Attribution 4.0 International (CC-BY 4.0)
- **Verified Record Count**: 235,795 total instances
  - **Legitimate**: 134,850 instances
  - **Phishing**: 100,945 instances
- **Features**: 54 engineered features + identifier columns (`FILENAME`, `URL`, `Domain`, `TLD`, `Title`) + 1 label column.
- **VERIFIED LABEL DEFINITION**:
  - **`1` = Legitimate URL**
  - **`0` = Phishing URL**
- **Zero-Fetch Assessment**: 25 features are pure lexical string features (Category A: Production Compatible); 29 features require webpage HTML or DNS queries (Category B: Production Incompatible under Zero-Fetch policy). See [docs/url-feature-compatibility.md](./url-feature-compatibility.md).

### 2.7 URL_TRANCO_V1
- **Dataset Name**: Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation
- **Source**: `https://tranco-list.eu/`
- **Authors**: Victor Le Pochat, Tom Van Goethem, Samaneh Tajalizadehkhoob, Maciej Korczyński, Wouter Joosen
- **Publication**: NDSS Symposium 2019.
- **License**: Open research data.
- **Role**: Benign candidate reference list.
- **CRITICAL POLICY ON TRANCO**:
  - Tranco is a **popularity ranking**, NOT a guarantee of benignity.
  - Popular platforms (e.g. `drive.google.com`, `sites.google.com`, `s3.amazonaws.com`, `github.io`, compromised high-traffic websites) frequently host active phishing lures.
  - Therefore, Tranco domains MUST NOT be automatically labeled as unquestioned ground-truth legitimate without explicit path/lexical inspection.

---

## 3. Canonical Schemas

### 3.1 Canonical Mail Schema (`mail_normalized_v1.csv`)
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `email_id` | String | Unique, Non-null | Standardized identifier (e.g. `MAIL_0001`) |
| `sender` | String | Nullable | Sender email address (`From:` header) |
| `subject` | String | Nullable | Subject header string |
| `body` | String | Non-null | Cleaned plain-text / normalized email body |
| `label` | Enum | `['phishing', 'legitimate']` | Strictly binary canonical label |
| `source_dataset` | String | Non-null | Upstream provenance identifier |

### 3.2 Canonical URL Schema (`url_normalized_v1.csv`)
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `url_id` | String | Unique, Non-null | Standardized identifier (e.g. `URL_0001`) |
| `url` | String | Non-null | Full raw URL string |
| `label` | Enum | `['phishing', 'legitimate']` | Strictly binary canonical label |
| `source_dataset` | String | Non-null | Upstream provenance identifier |
