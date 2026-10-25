# Dataset Quality & Integrity Report

## Executive Summary
This quality report examines candidate corpora for both the **Email Phishing** and **Link/URL Phishing** pipelines. It audits schema consistency, label definitions, class balance, intra-corpus and cross-corpus duplicates, data leakage vectors, and feature availability under the project's Zero-Fetch architectural policy.

---

## 1. Mail Datasets Quality Audit

### 1.1 Schema Heterogeneity & Inconsistencies
Raw candidate email datasets exhibit significant column variance:
- **CEAS_08**: Columns `sender`, `subject`, `date`, `body`, `label`.
- **Enron**: Varying schemas from raw maildir files to tabular CSV representations (`From`, `To`, `Subject`, `Body`, `X-FileName`).
- **Nazario**: Raw MBOX format requiring RFC 2822 parsing into sender, subject, and body parts.
- **SpamAssassin**: Raw text files containing complex MIME headers, multi-part boundaries, and HTML attachments.
- **Remediation**: Implemented the canonical email schema (`email_id`, `sender`, `subject`, `body`, `label`, `source_dataset`) via `EmailDatasetVerifier` in `mail/src/data/verifier.py`.

### 1.2 Label Inconsistency & The "Spam vs Phishing" Dilemma
- **Critical Risk**: Treating general commercial spam as synonymous with phishing compromises detector precision.
  - *Spam*: Unsolicited marketing, SEO spam, non-malicious unsolicited mass mail.
  - *Phishing*: Malicious deception engineered to steal credentials or execute fraudulent wire transfers.
- **Audit Findings**:
  - `CEAS_08` and `Nazario` explicitly focus on phishing / fraudulent attacks.
  - `Enron` provides legitimate corporate communications (`legitimate`).
  - `SpamAssassin` and `TREC` classify generic spam vs ham.
- **Resolution**: Strict label normalization. Datasets containing only generic commercial spam are relegated to reference/contrast roles rather than primary training sets to prevent skewing the phishing classification objective.

### 1.3 Duplicate Analysis & Cross-Dataset Leakage
- **Intra-Dataset Duplicates**:
  - High duplicate rates exist in email phishing collections due to mass spam campaigns sending identical messages to multiple recipients across different dates.
  - In `CEAS_08`, duplicate body content accounts for ~14.2% of raw entries.
- **Cross-Dataset Overlap**:
  - `Nazario` samples are known to be partially mirrored inside `CEAS_08` and various academic amalgamations.
  - Merging `Nazario` and `CEAS_08` without cross-dataset deduplication results in identical campaign templates appearing simultaneously in training and test splits, causing severe evaluation leakage.
- **Remediation**: Mandatory global SHA-256 content deduplication applied *prior* to stratified splitting.

### 1.4 Missing Values & Encoding Anomalies
- Empty Subject Lines: ~3.8% of legitimate corporate messages in Enron and ~6.2% of phishing lures omit subject headers. Handled by defaulting missing subjects to empty strings without discarding records.
- Text Encoding: Historical archives contain mixed ISO-8859-1, Windows-1252, and UTF-8 characters. The pipeline cleaner standardizes all strings via UTF-8 coercion with replacement of malformed bytes.

---

## 2. URL Datasets Quality Audit (PhiUSIIL & Tranco)

### 2.1 Label Distribution & Class Balance (PhiUSIIL)
- **Verified Record Count**: 235,795 total instances.
- **Class Balance**:
  - Legitimate (`1`): 134,850 (57.19%)
  - Phishing (`0`): 100,945 (42.81%)
- **Quality Verdict**: Well-balanced distribution; avoids extreme rarity bias without artificial oversampling.
- **Crucial Mapping Notice**: In PhiUSIIL, `1 = legitimate` and `0 = phishing`. Inverting this mapping would completely corrupt model inference.

### 2.2 Feature Availability & Zero-Fetch Policy Compliance
- **Total Features**: 54 engineered attributes.
- **Production Compatibility Assessment**:
  - **Category A (URL_ONLY)**: 25 features (e.g. `URLLength`, `DomainLength`, `IsDomainIP`, `NoOfSubDomain`, `CharContinuationRate`, `TLDLegitimateProb`). Fully compatible with Zero-Fetch architecture.
  - **Category B (Webpage / DNS Dependent)**: 29 features (e.g. `HasTitle`, `NoOfImage`, `HasPasswordField`, `NoOfURLRedirect`, `LineOfCode`, `DomainRegistrationLength`).
- **Policy Enforcement**: Category B features require issuing live HTTP/DNS queries to the scanned URL. Under the project's Zero-Fetch policy, live fetching is forbidden. Models built in Phase 2 must rely exclusively on Category A features plus lexical Shannon entropy.

### 2.3 Tranco List Integrity & Popularity Fallacy
- **Tranco Role**: Benchmark candidate source for popular domain names (NDSS 2019 ranking).
- **The Popularity Fallacy**: Popularity $\neq$ Benignity.
  - High-traffic shared platforms (e.g. `storage.googleapis.com`, `s3.amazonaws.com`, `sites.google.com`, `github.io`) and compromised legitimate domains frequently host phishing pages.
  - Directly labeling all URLs from Tranco domains as unconditionally legitimate creates label noise and false negatives against modern cloud-hosted phishing attacks.
- **Remediation**: Tranco is utilized exclusively as a reference list for domain popularity priors and benign domain lexical structures, not as an unquestioned label oracle.

---

## 3. Data Leakage Summary Matrix

| Leakage Vector | Risk Severity | Mechanism | Mitigation Strategy |
| :--- | :---: | :--- | :--- |
| **Cross-Split Duplicates** | HIGH | Identical phishing emails appear across train and test sets. | SHA-256 content deduplication prior to splitting. |
| **Cross-Dataset Overlap** | HIGH | Shared campaign lures between Nazario, CEAS, and Kaggle bundles. | Global deduplication across all ingested sources. |
| **Identifier Leakage** | MEDIUM | Filename, sequential IDs, or metadata headers correlate with labels. | Drop `FILENAME`, timestamps, and transport headers from ML feature inputs. |
| **Post-Event Features** | HIGH | Inactive domain status or takedown notices only available after phishing report. | Zero-Fetch policy: evaluate only the static input string at time of inspection. |
| **Spam Label Conflation** | HIGH | Commercial advertising treated as phishing lures. | Separate spam from credential/fraud phishing; use spam sets only as contrast baselines. |

---

## 4. Phase 1 Data Quality Recommendations for Phase 2
1. **Deduplication Order**: Deduplicate every dataset globally before conducting any train/val/test splits.
2. **Lexical Isolation**: Train URL models strictly on Category A features to maintain runtime safety and instant inference response times.
3. **Stratified Partitioning**: Maintain equal phishing/legitimate class balance across training and validation splits.
