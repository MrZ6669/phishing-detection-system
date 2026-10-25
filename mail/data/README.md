# Mail Pipeline Datasets Directory

This directory stores raw and processed datasets for the email phishing pipeline.

## Phase 1 Dataset Catalog & Canonical Schema
- **Primary Source**: Zenodo Curated Phishing Emails Collection ([DOI: 10.5281/zenodo.8339691](https://doi.org/10.5281/zenodo.8339691)).
- **Curated Corpora**: CEAS_08, Enron, Nazario, SpamAssassin, Nigerian_Fraud.
- **Canonical Schema**: `email_id`, `sender`, `subject`, `body`, `label`, `source_dataset`.
- **Sample File**: `mail/data/processed/mail_normalized_v1_sample.csv`.
- **Policy**: Raw files in `mail/data/raw/` remain strictly immutable. Normalized datasets reside in `mail/data/processed/`.

