# Link Pipeline Datasets Directory

This directory stores raw and processed datasets for the URL phishing pipeline.

## Phase 1 Dataset Catalog & Canonical Schema
- **Primary Source**: PhiUSIIL Phishing URL Dataset ([UCI ID: 967](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset)).
- **Record Count**: 235,795 total instances (134,850 legitimate, 100,945 phishing).
- **Verified Labels**: `1` = Legitimate URL, `0` = Phishing URL.
- **Reference Candidate Source**: Tranco Top 1M list (`https://tranco-list.eu/`).
- **Canonical Schema**: `url_id`, `url`, `label`, `source_dataset`.
- **Sample File**: `link/data/processed/url_normalized_v1_sample.csv`.
- **Zero-Fetch Rule**: URLs are never fetched or visited; only 25 Category A lexical features are production compatible.

