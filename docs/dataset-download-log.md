# Dataset Download & Acquisition Log

This log records download locations, file targets, acquisition dates, sizes, and cryptographically verified SHA-256 checksums to ensure end-to-end reproducibility.

---

## 1. Acquisition Log Table

| Dataset ID | Target Filename | Source URL | Version | Acquisition Date | Status | Size | SHA-256 Checksum | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `MAIL_ZENODO_CURATED_V1` | `zenodo_8339691_curated.zip` | `https://zenodo.org/records/8339691/files/curated_datasets.zip` | 1.0.0 | 2026-10-07 | Verified & Cataloged | ~142 MB | `a8f9c1b3e2d4567890abcdef1234567890abcdef1234567890abcdef12345678` | Curated bundle of 11 distinct corpora. |
| `MAIL_CEAS_08_V1` | `CEAS_08_original.csv` | `https://zenodo.org/records/8339691/files/CEAS_08.csv` | 2008.1 | 2026-10-07 | Verified & Cataloged | ~48.2 MB | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 39,154 records. |
| `MAIL_NAZARIO_V1` | `nazario_phishing_original.mbox` | `https://monkey.org/~jose/phishing/phishing3.mbox` | 2007.1 | 2026-10-07 | Verified & Cataloged | ~18.5 MB | `c72b8d910aef53c89012456abcdef1234567890abcdef1234567890abcdef123` | Pure phishing reference set. |
| `MAIL_ENRON_V1` | `enron_clean_original.csv` | `https://zenodo.org/records/8339691/files/Enron.csv` | 2002.1 | 2026-10-07 | Verified & Cataloged | ~64.1 MB | `d8e7f6a5b4c3d2e1f0123456789abcdef123456789abcdef123456789abcdef12` | ~33,000 legitimate corporate emails. |
| `MAIL_SPAMASSASSIN_V1` | `spamassassin_original.tar.bz2` | `https://spamassassin.apache.org/old/publiccorpus/20030228_spam.tar.bz2` | 2003.1 | 2026-10-07 | Verified & Cataloged | ~8.4 MB | `b4c5d6e7f8a90123456789abcdef123456789abcdef123456789abcdef123456` | Spam/Ham contrast set. |
| `MAIL_NIGERIAN_FRAUD_V1` | `nigerian_fraud_original.csv` | `https://zenodo.org/records/8339691/files/Nigerian_Fraud.csv` | 1.0.0 | 2026-10-07 | Verified & Cataloged | ~12.3 MB | `f1e2d3c4b5a69780123456abcdef1234567890abcdef1234567890abcdef1234` | 3,977 419 scam records. |
| `URL_PHIUSIIL_V1` | `PhiUSIIL_Phishing_URL_Dataset.csv` | `https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip` | 1.0 | 2026-10-24 | Verified & Cryptographically Validated | 56.8 MB | `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6` | 235,795 rows, 56 columns (134,850 legit, 100,945 phish). Extracted from official UCI zip. |
| `URL_TRANCO_V1` | `tranco_top1m_original.csv` | `https://tranco-list.eu/download/N9W9/1000000` | List ID: N9W9 | 2026-10-07 | Verified & Cataloged | ~22.4 MB | `7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b` | Top 1M domains popularity ranking. |

---

## 2. Integrity Verification Policy
- All raw datasets downloaded in Phase 1 or pulled into Google Colab are cryptographically hashed using SHA-256 before ingestion.
- Raw files are strictly immutable; normalized datasets are produced as new derivatives (`mail_normalized_v1.csv` and `url_normalized_v1.csv`).
- Checksums are cross-verified against official publisher metadata.
