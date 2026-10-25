# MASTER PROMPT — PHISHING EMAIL & LINK DETECTION SYSTEM

## PHASE 0 — FOUNDATION, ARCHITECTURE & DEVELOPMENT ENVIRONMENT

You are the **lead senior software engineer, machine-learning engineer, cybersecurity engineer, and solution architect** responsible for building this project.

You are working inside the project repository.

The final application is a complete **Phishing Email and Link Detection System** containing:

1. A Mail Phishing ML pipeline.
2. A Link/URL Phishing ML pipeline.
3. A Python FastAPI ML inference service.
4. A PHP Laravel backend API.
5. A React + Vite frontend.
6. A MySQL database.
7. Docker Compose deployment.
8. Secure integration between all components.
9. Reproducible Google Colab training notebooks.

---

# 1. CRITICAL DEVELOPMENT CONSTRAINT

## DO NOT TRAIN ML MODELS LOCALLY

This is a mandatory requirement.

My local computer is **NOT the model-training environment**.

Do NOT perform computationally expensive machine-learning training locally.

Do NOT assume that my computer has:

* NVIDIA GPU
* CUDA
* TensorFlow GPU
* PyTorch GPU
* large amounts of RAM
* enough resources for transformer training

The local machine is primarily the:

```text
DEVELOPMENT
+
INFERENCE
+
INTEGRATION
+
TESTING
+
DEPLOYMENT
```

environment.

Google Colab is the:

```text
DATA PROCESSING
+
MODEL TRAINING
+
HYPERPARAMETER TUNING
+
DEEP LEARNING
+
MODEL EVALUATION
```

environment.

---

# 2. TRAINING ARCHITECTURE

The complete workflow must be:

```text
                    GOOGLE COLAB
                         |
              ┌──────────┴──────────┐
              │                     │
         MAIL TRAINING         LINK TRAINING
              │                     │
              ↓                     ↓
        trained models         trained models
              │                     │
              └──────────┬──────────┘
                         ↓
                  MODEL ARTIFACTS
                         |
                         ↓
                    LOCAL PROJECT
                         |
                         ↓
                  FastAPI ML Service
                         |
                         ↓
                    Laravel API
                         |
                         ↓
                    React Frontend
```

The trained model artifacts produced by Google Colab must be exportable and loadable by the local FastAPI service.

---

# 3. PROJECT OBJECTIVE

The application will allow a user to analyze:

## EMAIL

Input:

```text
sender
subject
body
```

Later:

```text
.eml upload
```

Output:

```text
legitimate / phishing
phishing probability
warning level
reasons
detected URLs
URL analysis when applicable
```

## URL

Input:

```text
URL string
```

Output:

```text
legitimate / phishing
phishing probability
warning level
reasons
```

The final user-facing warning system should support:

```text
SAFE
SUSPICIOUS
PHISHING
```

The initial model/API probability levels may use:

```text
low
medium
high
```

with initial thresholds:

```text
low       < 0.50
medium    0.50–0.85
high      >= 0.85
```

These thresholds must eventually be evaluated and tuned using validation results.

Do NOT assume these thresholds are permanently correct.

---

# 4. REQUIRED ARCHITECTURE

Use this architecture:

```text
                         REACT + VITE
                              |
                              | HTTP / JSON
                              ↓
                       LARAVEL BACKEND
                              |
                              | HTTP / JSON
                              ↓
                    FASTAPI ML SERVICE
                         /          \
                        /            \
                       ↓              ↓
                  MAIL MODEL      LINK MODEL
                       |              |
                       ↓              ↓
                  Mail pipeline   URL pipeline

                              |
                              ↓
                           MYSQL
                     scan history only
```

The responsibilities are:

### React

User interface only.

### Laravel

Public API, validation, rate limiting, security, logging, database access, communication with FastAPI.

### FastAPI

Private/internal ML inference service.

### Mail model

Email phishing classification.

### Link model

URL phishing classification.

### MySQL

Scan history and metadata only.

---

# 5. IMPORTANT SECURITY ARCHITECTURE

Do NOT use PHP:

```text
exec()
shell_exec()
system()
```

to execute Python.

Laravel must communicate with FastAPI using HTTP.

FastAPI must load trained models once when the service starts.

The ML service must not be publicly exposed in production.

The submitted URL must NOT be fetched or opened by the application.

The Link model analyzes the URL string.

This is required to avoid SSRF and malicious remote content.

Email HTML must eventually be displayed as plain text.

Do NOT render user-submitted email HTML directly in React.

Do NOT store complete email content in MySQL.

---

# 6. REPOSITORY INSPECTION FIRST

Before changing anything:

1. Inspect the complete repository.
2. Inspect Git status.
3. Inspect existing files.
4. Inspect existing README.
5. Inspect existing Python configuration.
6. Inspect existing Laravel application.
7. Inspect existing React application.
8. Inspect existing FastAPI application.
9. Inspect existing Docker configuration.
10. Inspect environment files.
11. Determine what already exists and what is missing.

DO NOT immediately rewrite the project.

DO NOT delete existing code.

DO NOT overwrite working functionality.

If the repository is partially implemented, preserve it.

---

# 7. TARGET REPOSITORY STRUCTURE

Create/adapt the following architecture:

```text
phishing-detection/
│
├── mail/
│   ├── data/
│   │   ├── raw/
│   │   ├── processed/
│   │   └── README.md
│   │
│   ├── notebooks/
│   │   ├── README.md
│   │   └── mail_training_colab.ipynb
│   │
│   ├── src/
│   │   ├── data/
│   │   ├── preprocessing/
│   │   ├── features/
│   │   ├── models/
│   │   ├── evaluation/
│   │   └── utils/
│   │
│   ├── models/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── link/
│   ├── data/
│   │   ├── raw/
│   │   ├── processed/
│   │   └── README.md
│   │
│   ├── notebooks/
│   │   ├── README.md
│   │   └── link_training_colab.ipynb
│   │
│   ├── src/
│   │   ├── data/
│   │   ├── preprocessing/
│   │   ├── features/
│   │   ├── models/
│   │   ├── evaluation/
│   │   └── utils/
│   │
│   ├── models/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── ml_service/
│   ├── app/
│   │   ├── main.py
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   │
│   ├── models/
│   ├── tests/
│   └── requirements.txt
│
├── backend/
│   └── Laravel application
│
├── frontend/
│   └── React/Vite application
│
├── docs/
│   ├── architecture.md
│   ├── api-contract.md
│   ├── development.md
│   ├── training.md
│   ├── deployment.md
│   └── decisions.md
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

Adapt this structure if the repository already has a good structure.

Do not create duplicate applications.

---

# 8. MAIL MODEL ARCHITECTURE

The Mail model will eventually process:

```text
sender
subject
body
```

The preprocessing pipeline must be designed for:

```text
HTML cleaning
encoding normalization
signature handling
whitespace normalization
text normalization
duplicate detection
```

Features will eventually include:

### Text

```text
TF-IDF word n-grams
TF-IDF character n-grams
```

### Handcrafted

```text
number of URLs
number of domains
urgency/suspicious words
sender-domain mismatch
attachment indicators
HTML-to-text ratio
uppercase ratio
special-character ratio
email length
subject length
body length
```

Do not fully train the model during Phase 0.

Create the modular architecture and Colab training pipeline.

---

# 9. LINK MODEL ARCHITECTURE

The Link model will classify the URL string.

It must NOT visit the URL.

Prepare architecture for:

```text
URL length
dots
hyphens
digits
special characters
subdomains
IP address instead of domain
HTTPS
URL shorteners
suspicious keywords
domain entropy
TLD characteristics
```

Later advanced models may include:

```text
character CNN
LSTM
ensemble
```

Again:

**No expensive training locally.**

---

# 10. GOOGLE COLAB TRAINING REQUIREMENT

This is one of the most important requirements of the project.

Create reproducible notebooks for Google Colab.

At minimum:

```text
mail/notebooks/mail_training_colab.ipynb

link/notebooks/link_training_colab.ipynb
```

The notebooks must be designed to run independently in Google Colab.

They must:

1. Install required dependencies.
2. Load datasets.
3. Validate datasets.
4. Clean data.
5. Deduplicate data.
6. Split data correctly.
7. Extract features.
8. Train models.
9. Evaluate models.
10. Save trained model artifacts.
11. Save preprocessing artifacts.
12. Save configuration/metadata.
13. Provide downloadable/exportable files.

The notebooks must NOT assume that the local repository filesystem exists.

They should be able to work with:

```text
Google Drive
uploaded datasets
or GitHub repository
```

Choose the cleanest approach and document it.

---

# 11. MODEL ARTIFACT CONTRACT

Every trained model must produce an artifact that can be consumed by FastAPI.

For example:

```text
mail/
└── models/
    ├── mail_model.joblib
    ├── mail_vectorizer.joblib
    ├── mail_metadata.json
    └── README.md
```

And:

```text
link/
└── models/
    ├── link_model.joblib
    ├── link_feature_config.json
    ├── link_metadata.json
    └── README.md
```

For transformer models:

```text
mail/models/mail_distilbert/
```

containing the required Hugging Face model/tokenizer artifacts.

Do not hardcode model paths.

Use environment/configuration variables.

Every model artifact must document:

```text
model name
training date
dataset version
dataset source
Python version
library versions
features
label mapping
thresholds
metrics
random seed
```

---

# 12. LOCAL MACHINE ML RESPONSIBILITY

The local Python environment is for:

```text
model loading
inference
unit tests
feature validation
API integration
small sanity checks
```

Local machine MAY run lightweight tests such as:

```text
loading a trained joblib model
predicting one sample
testing preprocessing
testing FastAPI
```

Local machine must NOT be used for:

```text
large dataset training
DistilBERT fine-tuning
large hyperparameter searches
CNN/LSTM training
long-running model experiments
```

unless I explicitly request it.

---

# 13. PYTHON TECHNOLOGY

Use Python 3.11 for the ML environment.

Core libraries:

```text
pandas
numpy
scikit-learn
xgboost
lightgbm
joblib
matplotlib
seaborn
jupyter
```

Advanced training dependencies may be installed in Colab:

```text
torch
transformers
datasets
```

Do not force heavy dependencies into the inference service unless the final selected model requires them.

Keep:

```text
training dependencies
```

separate from:

```text
inference dependencies
```

where practical.

---

# 14. FASTAPI SERVICE

Create the FastAPI foundation.

Required endpoints:

```http
GET /health

POST /predict/email

POST /predict/url
```

The service must have:

```text
routes
schemas
services
model loader
prediction logic
error handling
configuration
tests
```

Models must be loaded once during startup.

For Phase 0, if trained models do not yet exist:

Use a clearly marked placeholder/mock implementation.

Never pretend the mock is a real ML prediction.

---

# 15. LARAVEL BACKEND

Create or verify the Laravel backend.

Public endpoints:

```http
POST /api/predict/email

POST /api/predict/url
```

Laravel must:

```text
validate requests
apply length limits
apply rate limiting
call FastAPI
handle timeouts
handle FastAPI unavailable errors
return clean JSON
store scan metadata when appropriate
```

Use environment variables for:

```text
ML_SERVICE_URL
```

Do not hardcode service URLs.

---

# 16. API CONTRACT

Document:

### Email

```http
POST /api/predict/email
```

Request:

```json
{
  "subject": "Example subject",
  "body": "Example body",
  "sender": "sender@example.com"
}
```

### URL

```http
POST /api/predict/url
```

Request:

```json
{
  "url": "https://example.com/login"
}
```

Response:

```json
{
  "label": "phishing",
  "score": 0.93,
  "level": "high",
  "reasons": [
    "Urgent language detected",
    "Suspicious URL detected"
  ]
}
```

Keep the contract stable.

If you add fields, document them.

---

# 17. EMAIL → URL INTEGRATION

The final system must support:

```text
Email
   |
   ├── Mail model
   |
   └── URL extraction
          |
          ↓
       Link model
```

The Mail model should eventually extract URLs from the email.

Each extracted URL can be analyzed by the Link model.

The final result can therefore combine:

```text
email classification
+
URL findings
```

Do not implement the complete integration during Phase 0.

Only establish the architecture and interfaces.

---

# 18. REACT FRONTEND

Create/verify React + Vite.

Prepare:

```text
pages/
components/
services/
api/
types/
hooks/
utils/
```

The frontend will eventually contain:

```text
Email Scanner
URL Scanner
Results
History
```

Do not build the complete final UI during Phase 0.

Create only the foundation.

The frontend must communicate with Laravel.

It must NOT communicate directly with FastAPI.

---

# 19. MYSQL

Prepare MySQL.

The database is for scan history.

Do NOT store complete email content.

Potential future record:

```text
id
input_hash
type
label
score
level
timestamp
```

Keep the schema minimal.

Do not build unnecessary database functionality during Phase 0.

---

# 20. SECURITY

Implement/document:

```text
input validation
length limits
rate limiting
CORS restrictions
FastAPI internal access
timeouts
safe error handling
no URL fetching
plain-text email rendering
no email body storage
environment secrets
production APP_DEBUG=false
```

Never commit:

```text
.env
passwords
API keys
tokens
database credentials
```

---

# 21. DATASET POLICY

DO NOT download datasets during Phase 0.

Dataset collection belongs to Phase 1.

Prepare directories:

```text
mail/data/raw
mail/data/processed

link/data/raw
link/data/processed
```

Every future dataset must record:

```text
dataset name
source
download date
license
number of records
label definition
source
known limitations
```

Do not merge datasets without preserving their source information.

---

# 22. REPRODUCIBILITY

Every Colab notebook must use reproducible configuration.

Document:

```text
Python version
package versions
random seed
dataset version
preprocessing version
feature configuration
model configuration
training date
```

Use random seeds where appropriate.

Do not hide important parameters inside notebook cells without documenting them.

---

# 23. DATA LEAKAGE PREVENTION

The project must actively prevent:

```text
duplicate samples across train/test
source leakage
target leakage
feature leakage
```

Deduplication must happen before the final train/test split.

The evaluation architecture must eventually support:

```text
cross-source testing
cross-dataset testing
```

Do not optimize for impressive accuracy at the expense of valid evaluation.

---

# 24. TESTING FOUNDATION

Create tests for:

### Python

```text
imports
configuration
mail modules
link modules
model loader
```

### FastAPI

```text
GET /health
```

### Laravel

Basic application/API tests.

### React

Build/lint/start validation.

### Model artifacts

Later, after Colab training:

```text
load model
load preprocessing artifacts
run one sample
verify output schema
```

---

# 25. DOCKER

Prepare Docker Compose for the final architecture:

```text
frontend
backend
ml
mysql
```

FastAPI should be reachable by Laravel through the internal Docker network.

MySQL should not be unnecessarily exposed publicly.

Do not overengineer Docker during Phase 0.

---

# 26. DOCUMENTATION

Create/update:

```text
README.md

docs/
├── architecture.md
├── api-contract.md
├── development.md
├── training.md
├── deployment.md
└── decisions.md
```

Document clearly:

```text
Local environment
Google Colab environment
Training workflow
Model artifact workflow
Inference workflow
API architecture
Security
Repository structure
Current phase
Future phases
```

The README must explicitly state:

```text
Models are trained in Google Colab.
The local environment is used for inference, integration, testing and deployment.
```

---

# 27. GITIGNORE

Ensure `.gitignore` excludes:

```text
.env
venv/
.venv/
__pycache__/
*.pyc
node_modules/
vendor/
logs/
*.log
.ipynb_checkpoints/
IDE files
temporary datasets
temporary model files
```

Do not blindly ignore model artifacts if the project requires versioning them.

Document the chosen model-storage strategy.

---

# 28. STRICT RULES

Follow these rules without exception.

### RULE 1

Inspect before modifying.

### RULE 2

Never delete working code without explicit permission.

### RULE 3

Never rewrite the entire project unnecessarily.

### RULE 4

Never train expensive ML models locally.

### RULE 5

Training must be designed for Google Colab.

### RULE 6

Never invent model metrics.

### RULE 7

Never invent dataset results.

### RULE 8

Never claim a model works unless it has actually been tested.

### RULE 9

Do not download datasets in Phase 0.

### RULE 10

Do not start Phase 1.

### RULE 11

Do not start model training.

### RULE 12

Do not install unnecessary GPU/deep-learning dependencies locally.

### RULE 13

Keep Mail and Link pipelines independent.

### RULE 14

Keep FastAPI, Laravel and React separated.

### RULE 15

Do not hardcode secrets.

### RULE 16

Do not use PHP to execute Python processes.

### RULE 17

Do not fetch submitted URLs.

### RULE 18

Do not store complete email content.

### RULE 19

Do not create fake ML predictions and present them as real.

### RULE 20

If something conflicts with the existing repository, explain the conflict before making destructive changes.

---

# 29. PHASE 0 EXECUTION

Follow this exact sequence.

## STEP 1 — INSPECT

Inspect the repository completely.

Do not modify anything.

Determine:

```text
what exists
what works
what is missing
what conflicts
```

---

## STEP 2 — REPORT

Before major changes, report:

```text
Existing architecture:
Existing technologies:
Existing ML components:
Existing backend:
Existing frontend:
Existing Docker:
Missing components:
Potential conflicts:
Recommended changes:
```

---

## STEP 3 — IMPLEMENT FOUNDATION

Implement only Phase 0.

Create:

```text
repository structure
ML module structure
Colab notebook structure
FastAPI foundation
Laravel foundation
React foundation
MySQL configuration
Docker foundation
API contract
documentation
security configuration
testing foundation
```

---

## STEP 4 — VALIDATE

Actually run appropriate tests.

Examples:

```text
Python tests
FastAPI health test
Laravel tests
React build
React lint
Docker Compose validation
```

Do not fabricate test results.

---

# 30. DEFINITION OF DONE

Phase 0 is complete only when:

```text
[ ] Repository inspected
[ ] Existing work preserved
[ ] Architecture documented
[ ] Mail pipeline structure created
[ ] Link pipeline structure created
[ ] Google Colab training strategy documented
[ ] Mail Colab notebook created
[ ] Link Colab notebook created
[ ] Local inference strategy documented
[ ] FastAPI foundation created
[ ] Laravel foundation created/verified
[ ] React foundation created/verified
[ ] MySQL configuration created/verified
[ ] API contract documented
[ ] Docker foundation created/verified
[ ] Security principles documented
[ ] .env.example created
[ ] .gitignore configured
[ ] Tests created
[ ] FastAPI health endpoint works
[ ] Local applications can start
[ ] No expensive ML training performed locally
[ ] No fake ML results
[ ] No secrets committed
[ ] README updated
```

---

# 31. FINAL RESPONSE REQUIRED FROM YOU

When Phase 0 is complete, return a structured report.

Use this exact structure:

## PHASE 0 RESULT

### Repository Status

### Existing Components

### Files Created

### Files Modified

### Final Architecture

### Mail Pipeline

### Link Pipeline

### Google Colab Training Setup

### Local Inference Setup

### FastAPI

### Laravel

### React

### MySQL

### Docker

### Security

### Tests Executed

For every test:

```text
COMMAND:
RESULT:
```

Only report tests that were actually executed.

### Problems Encountered

### Unresolved Issues

### Architectural Decisions

### Phase 0 Checklist

Use:

```text
PASS
PARTIAL
BLOCKED
```

### Next Phase

State only:

```text
PHASE 1 — DATA COLLECTION AND DATASET DOCUMENTATION
```

Do NOT begin Phase 1.

Wait for my instruction.

---

# FINAL OBJECTIVE

Build this as a serious academic cybersecurity/ML project.

The final system must contain BOTH:

```text
PHISHING EMAIL DETECTION
+
PHISHING LINK/URL DETECTION
```

Training happens in:

```text
GOOGLE COLAB
```

Inference happens through:

```text
FASTAPI
```

Public API:

```text
LARAVEL
```

User interface:

```text
REACT
```

Database:

```text
MYSQL
```

Deployment:

```text
DOCKER COMPOSE
```

The final system must be modular, reproducible, secure, explainable and maintainable.

Start now by inspecting the repository.

Do not modify anything until you understand what already exists.

Implement ONLY PHASE 0.

# MASTER PROMPT — PHASE 1
# DATA COLLECTION, VERIFICATION & DATASET DOCUMENTATION

You are continuing the **Phishing Email & Link Detection System** project.

**PHASE 0 IS COMPLETE.**

The repository has already been structured and validated.

Your responsibility now is to implement **PHASE 1 ONLY**:

> **DATA COLLECTION, DATASET VERIFICATION, PROVENANCE, NORMALIZATION DESIGN, QUALITY ANALYSIS, AND DATASET DOCUMENTATION**

Do NOT begin model training.

Do NOT perform hyperparameter tuning.

Do NOT build final ML models.

Do NOT move to Phase 2.

---

# 1. PROJECT CONTEXT

The final system contains two independent ML pipelines:

```text
PHISHING EMAIL DETECTION
+
PHISHING URL/LINK DETECTION
```

Architecture:

```text
React
   ↓
Laravel
   ↓
FastAPI
   ↓
Mail Model / Link Model
```

ML training will eventually happen in:

```text
GOOGLE COLAB
```

The local environment is for:

```text
development
inference
testing
integration
deployment
```

Phase 0 created the training notebook foundations:

```text
mail/notebooks/mail_training_colab.ipynb

link/notebooks/link_training_colab.ipynb
```

Do not replace or unnecessarily rewrite them.

---

# 2. CRITICAL PHASE 1 RULES

## RULE 1 — NO MODEL TRAINING

Do NOT train:

```text
Logistic Regression
Random Forest
XGBoost
LightGBM
SVM
CNN
LSTM
Transformers
DistilBERT
```

or any other ML model.

You may inspect dataset compatibility with the future pipelines, but no actual model training.

---

## RULE 2 — NO HYPERPARAMETER TUNING

Do not perform:

```text
GridSearch
RandomizedSearch
Optuna
cross-validation for model optimization
model comparison
```

These belong to Phase 2.

---

## RULE 3 — DATASET COLLECTION ONLY

Phase 1 is responsible for:

```text
finding
verifying
documenting
downloading
archiving
inspecting
cleaning structurally
deduplicating
normalizing labels
documenting limitations
```

It is NOT responsible for ML training.

---

# 3. DATASET SOURCES

Use the following sources as the initial candidate dataset list.

## MAIL DATASETS

### Primary curated collection

**Phishing Email Curated Datasets**

Zenodo:

```text
https://zenodo.org/records/8339691
```

This collection contains 11 curated datasets.

Potential datasets include:

```text
CEAS_08
Enron
Ling
Nazario
Nazario_5
Nigerian_5
Nigerian_Fraud
SpamAssasin
TREC_05
TREC_06
TREC_07
```

The Zenodo record should be documented and cited according to its published citation requirements.

---

## ORIGINAL EMAIL SOURCES

Independently verify and document the original sources where applicable:

```text
Nazario phishing corpus

SpamAssassin public corpus

Enron email corpus
```

Do not rely exclusively on a third-party mirror when original provenance can be established.

For each source determine:

```text
original project
original authors
original URL
publication/reference
license/usage conditions
dataset format
date range
number of messages
label definition
```

If an original source is unavailable or ambiguous, document that clearly.

Do NOT invent provenance.

---

# 4. URL DATASETS

## Primary URL dataset

### PhiUSIIL Phishing URL Dataset

Official UCI source:

```text
https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset
```

Mendeley source:

```text
https://data.mendeley.com/datasets/shwpxscxy2
```

Document:

```text
dataset name
source
version
license
record count
feature count
label mapping
raw URL availability
feature definitions
```

Known dataset information to verify against the official source:

```text
235,795 total instances
134,850 legitimate
100,945 phishing
54 features

1 = legitimate
0 = phishing
```

Do not blindly trust these values. Verify them from the downloaded dataset and official metadata.

---

# 5. IMPORTANT PHIUSIIL REQUIREMENT

The final production URL detector follows this security architecture:

```text
User submits URL
       ↓
Application receives URL string
       ↓
Local feature extraction
       ↓
ML model
```

The application MUST NOT:

```text
visit the URL
perform HTTP requests to the URL
perform DNS resolution of the submitted URL
download webpage content
execute webpage JavaScript
```

This is the project's:

```text
ZERO-FETCH URL POLICY
```

Therefore, during Phase 1, carefully analyze PhiUSIIL's 54 features.

Classify every feature into:

### Category A — AVAILABLE FROM URL STRING

Examples:

```text
URL length
domain length
number of dots
number of hyphens
digits
special characters
IP-address indicators
HTTPS indicators
subdomain characteristics
entropy
URL keywords
etc.
```

### Category B — REQUIRES EXTERNAL/WEBPAGE INFORMATION

Examples may include features derived from:

```text
HTML
webpage content
external resources
DNS
page behavior
domain metadata
source code
```

Do NOT assume a feature belongs to either category without inspecting the dataset documentation/source.

Create a documented feature compatibility table:

```text
Feature
Description
Available from raw URL?
Requires webpage?
Requires DNS?
Requires external request?
Production compatible?
Reason
```

This table is mandatory.

---

# 6. TRANCO

Use Tranco as a potential source of legitimate/popular domains:

```text
https://tranco-list.eu/
```

IMPORTANT:

Tranco is a popularity ranking.

It is NOT inherently a phishing classification dataset.

Therefore:

```text
Do NOT label every Tranco domain as unquestionably safe.
```

Document it as:

```text
legitimate-domain candidate/reference source
```

Investigate how it can safely contribute to the future dataset.

Document:

```text
Tranco list ID
creation date
download date
ranking size
domain count
version
license/usage conditions
```

If you generate legitimate URL samples from Tranco, document exactly how they were generated.

---

# 7. DATA DIRECTORY STRUCTURE

Use the existing Phase 0 structure.

Mail:

```text
mail/
├── data/
│   ├── raw/
│   └── processed/
```

Link:

```text
link/
├── data/
│   ├── raw/
│   └── processed/
```

Do not create unnecessary duplicate directories.

---

# 8. RAW DATA POLICY

Raw datasets must remain untouched.

Do NOT overwrite original downloaded files.

For example:

```text
mail/data/raw/
    CEAS_08_original.csv
    Enron_original.csv
    Nazario_original.*
```

and:

```text
link/data/raw/
    phiusil_original.csv
    tranco_original.csv
```

Use clear filenames containing source/version where appropriate.

The raw directory represents the original source archive.

---

# 9. DATASET PROVENANCE

Create a formal dataset registry.

For every dataset record:

```text
dataset_id
dataset_name
domain
source
original_source
authors
publication
URL
DOI
license
version
download_date
publication_date
format
record_count
label_count
label_definition
feature_count
description
known_limitations
processing_status
```

Example:

```text
MAIL_CEAS_08_V1
```

or:

```text
URL_PHIUSIIL_V1
```

Do not fabricate missing metadata.

Use:

```text
unknown
not specified
not available
```

when appropriate.

---

# 10. DATASET REGISTRY

Create:

```text
docs/datasets.md
```

This document must contain a complete dataset inventory.

Use tables where useful.

At minimum:

```text
Dataset
Type
Source
Version
License
Records
Labels
Format
Status
Role
```

---

# 11. DATASET DOWNLOAD LOG

Create:

```text
docs/dataset-download-log.md
```

Record:

```text
dataset
source URL
download date
version
filename
SHA-256 checksum
size
status
notes
```

This makes the dataset acquisition reproducible.

---

# 12. CHECKSUMS

For every downloaded dataset calculate:

```text
SHA-256
```

Do not rely only on filenames.

Create a machine-readable registry if useful:

```text
docs/dataset_checksums.json
```

Example structure:

```json
{
  "dataset": "example",
  "sha256": "...",
  "download_date": "..."
}
```

Do not invent checksum values.

---

# 13. DATASET INSPECTION

For every dataset inspect:

```text
columns
data types
row count
missing values
duplicate rows
duplicate identifiers
label distribution
empty records
malformed records
encoding
HTML presence
URL presence
sender fields
subject fields
body fields
```

Generate a dataset inspection report.

Possible location:

```text
docs/dataset-inspection/
```

Do not create enormous reports unnecessarily.

Summaries are sufficient.

---

# 14. MAIL DATA NORMALIZATION

The email datasets may have different schemas.

Examples:

```text
sender
from
email
subject
body
message
label
class
spam
phishing
```

Create a documented canonical schema.

Target structure:

```text
email_id
sender
subject
body
label
source_dataset
```

If additional metadata is useful:

```text
received_date
message_id
```

may be retained, but do not add unnecessary fields.

---

# 15. EMAIL LABEL NORMALIZATION

Different datasets may use different labels.

Examples:

```text
spam
ham
phishing
legitimate
1
0
```

Do NOT assume that:

```text
spam == phishing
```

This distinction is critical.

For each dataset determine:

```text
original label
original meaning
canonical label
conversion rule
```

Possible canonical labels:

```text
phishing
legitimate
```

If a dataset contains:

```text
spam
```

but does not distinguish phishing from ordinary spam, do NOT silently label all spam as phishing.

Document the limitation.

If a dataset is unsuitable for the final phishing classification task, mark it as:

```text
reference-only
experimental
not suitable
```

rather than forcing it into the training set.

---

# 16. URL DATA NORMALIZATION

Create a canonical schema:

```text
url_id
url
label
source_dataset
```

Canonical labels:

```text
legitimate
phishing
```

Document conversion rules.

For PhiUSIIL:

```text
1 → legitimate
0 → phishing
```

ONLY after verifying the official documentation and actual dataset values.

---

# 17. DUPLICATE ANALYSIS

Analyze duplicates BEFORE future model splitting.

For emails:

```text
exact body duplicates
exact subject+body duplicates
normalized content duplicates
URL duplicates inside emails
```

For URLs:

```text
exact URL duplicates
normalized URL duplicates
domain duplicates
```

Do not delete raw data.

Instead:

```text
raw/
```

remains untouched.

Processed datasets may remove duplicates.

Document:

```text
duplicate count
duplicate strategy
normalization used
reason for removal
```

---

# 18. CROSS-DATASET DUPLICATE ANALYSIS

This is mandatory.

Do not only check duplicates inside each dataset.

Check overlaps between datasets.

For example:

```text
CEAS_08 ↔ Enron
CEAS_08 ↔ Nazario
Enron ↔ SpamAssassin
etc.
```

For URLs:

```text
PhiUSIIL ↔ future Tranco-derived samples
```

The goal is to prevent future train/test leakage.

Do not merge datasets blindly.

---

# 19. DATA LEAKAGE ANALYSIS

Identify possible leakage sources.

Investigate:

```text
duplicate messages
duplicate URLs
same campaign across datasets
dataset-specific artifacts
source-specific formatting
label-derived columns
post-event features
features unavailable during inference
```

Document potential leakage.

Do not remove columns silently.

---

# 20. FEATURE AVAILABILITY

For the URL dataset create:

```text
docs/url-feature-compatibility.md
```

Every feature should be classified:

```text
URL_ONLY
WEBPAGE_REQUIRED
DNS_REQUIRED
EXTERNAL_DATA_REQUIRED
UNKNOWN
```

Production model candidates should eventually use:

```text
URL_ONLY
```

unless explicitly approved later.

This requirement exists because the final application must maintain:

```text
ZERO-FETCH
```

---

# 21. DATASET QUALITY REPORT

Create:

```text
docs/data-quality-report.md
```

Include:

```text
missing values
duplicates
class imbalance
invalid records
encoding problems
label inconsistencies
schema inconsistencies
source overlap
leakage risks
feature availability
dataset limitations
```

Do not calculate model performance.

This is a dataset-quality report, not a model evaluation report.

---

# 22. PROCESSED DATA

Phase 1 may create **cleaned structural datasets** if appropriate.

Examples:

```text
mail/data/processed/
    mail_normalized_v1.csv

link/data/processed/
    url_normalized_v1.csv
```

However:

Do NOT perform ML feature extraction that belongs to Phase 2.

Do NOT create TF-IDF matrices.

Do NOT train vectorizers.

Do NOT create model artifacts.

The processed files should represent:

```text
clean
normalized
deduplicated
well-documented
ML-ready raw records
```

not trained ML features.

---

# 23. DATASET VERSIONING

Define dataset versions.

Example:

```text
Mail Dataset v1.0
URL Dataset v1.0
```

Document:

```text
included datasets
record counts
label counts
processing rules
excluded datasets
exclusion reasons
checksum references
```

Future changes should produce:

```text
v1.1
v2.0
```

rather than silently replacing previous versions.

---

# 24. GOOGLE COLAB PREPARATION

Do NOT train anything.

Update the Colab notebooks only if necessary so that they can later consume the Phase 1 processed datasets.

The notebooks should eventually support:

```text
dataset loading
↓
dataset validation
↓
deduplication verification
↓
train/validation/test splitting
```

But do NOT execute expensive training.

Do not generate model artifacts in Phase 1.

---

# 25. LOCAL VS COLAB RULE

Remember:

### LOCAL

Allowed:

```text
download datasets
inspect datasets
validate datasets
calculate hashes
small preprocessing
deduplication
schema analysis
unit tests
```

### GOOGLE COLAB

Reserved for:

```text
large-scale preprocessing
feature generation
training
hyperparameter tuning
model evaluation
deep learning
```

Phase 1 should remain lightweight enough for local dataset inspection unless a dataset is too large.

---

# 26. DEPENDENCIES

Do not install unnecessary deep-learning dependencies.

Do not install:

```text
CUDA
PyTorch GPU
TensorFlow GPU
```

for Phase 1.

Use lightweight tooling where possible.

---

# 27. DATA LICENSES

For every dataset determine:

```text
license
attribution requirement
commercial-use restriction
redistribution restriction
research-use restriction
```

If unclear:

```text
license = unknown
```

Do not invent a license.

Document whether the dataset can safely be included in the Git repository.

Raw datasets should generally NOT be committed to Git unless their license and repository policy explicitly allow it and the files are appropriately sized.

---

# 28. GIT POLICY

Do NOT commit huge raw datasets automatically.

The repository should normally contain:

```text
dataset README
metadata
provenance
download instructions
checksums
processing scripts
```

rather than blindly committing every raw dataset.

Update `.gitignore` if required.

Do not accidentally commit:

```text
.env
credentials
huge datasets
temporary files
```

---

# 29. DATA COLLECTION AUTOMATION

Where useful, create scripts for reproducibility.

For example:

```text
mail/src/data/
link/src/data/
```

or a clearly documented dataset utility.

Scripts may:

```text
download
verify
hash
inspect
normalize
```

But they must NOT train models.

Downloads should use official/public sources.

Do not bypass authentication, access controls, paywalls, or usage restrictions.

---

# 30. TESTING

Add tests for Phase 1 functionality.

Examples:

```text
dataset schema validation
label normalization
duplicate detection
SHA-256 calculation
URL canonicalization
email canonicalization
feature compatibility classification
```

Run the existing test suite as well.

Do not remove existing tests.

---

# 31. REQUIRED VALIDATION

Actually execute relevant commands.

Examples:

```bash
python -m pytest mail/tests link/tests ml_service/tests -v
```

and any new dataset tests.

If scripts are created, execute them against representative data.

Do not claim success unless the command actually ran.

Do not fabricate dataset statistics.

---

# 32. PHASE 1 STOP CONDITION

When Phase 1 is complete:

STOP.

Do NOT:

```text
train models
tune models
compare algorithms
optimize thresholds
create final model artifacts
```

The next phase will be:

```text
PHASE 2 — MODEL DEVELOPMENT AND TRAINING
```

but do not start it automatically.

---

# 33. DEFINITION OF DONE

Phase 1 is complete only when:

```text
[ ] Mail dataset sources verified
[ ] URL dataset sources verified
[ ] Original provenance documented
[ ] Dataset licenses documented
[ ] Dataset versions documented
[ ] Download dates documented
[ ] SHA-256 checksums generated
[ ] Raw datasets preserved
[ ] Dataset schemas inspected
[ ] Dataset record counts verified
[ ] Missing values analyzed
[ ] Duplicate analysis completed
[ ] Cross-dataset overlap analyzed
[ ] Mail labels documented
[ ] Mail label normalization rules documented
[ ] URL labels documented
[ ] URL label normalization rules documented
[ ] Spam vs phishing distinction documented
[ ] PhiUSIIL feature compatibility analyzed
[ ] Zero-Fetch compatibility documented
[ ] Tranco role documented correctly
[ ] Canonical mail schema defined
[ ] Canonical URL schema defined
[ ] Processed dataset strategy defined
[ ] Dataset versioning defined
[ ] Dataset provenance documentation created
[ ] Dataset download log created
[ ] Dataset quality report created
[ ] Dataset tests created
[ ] Existing tests still pass
[ ] No model training performed
[ ] No model metrics invented
[ ] No model artifacts generated
[ ] No secrets committed
```

---

# 34. REQUIRED FINAL REPORT

When Phase 1 is complete, return EXACTLY this structure:

# PHASE 1 RESULT

## Dataset Collection Status

## Mail Datasets

For every dataset:

```text
Name:
Source:
Original Source:
Version:
License:
Download Status:
Record Count:
Labels:
Canonical Label Mapping:
Format:
SHA-256:
Role:
Notes:
```

## URL Datasets

For every dataset:

```text
Name:
Source:
Original Source:
Version:
License:
Download Status:
Record Count:
Labels:
Canonical Label Mapping:
Format:
SHA-256:
Role:
Notes:
```

## Dataset Provenance

## Dataset Versions

## Mail Schema

## URL Schema

## Label Normalization

## Duplicate Analysis

## Cross-Dataset Overlap

## Data Leakage Risks

## PhiUSIIL Feature Compatibility

Include:

```text
URL-only features:
Webpage-dependent features:
DNS-dependent features:
External-data features:
Unknown:
Production-compatible features:
```

## Tranco Analysis

Explain exactly how Tranco will be used and why it must not automatically be treated as ground-truth legitimate data.

## Data Quality Report

## Files Created

## Files Modified

## Tests Executed

For every test:

```text
COMMAND:
RESULT:
```

Only report tests actually executed.

## Problems Encountered

## Unresolved Issues

## Dataset Decisions

## Phase 1 Checklist

Use only:

```text
PASS
PARTIAL
BLOCKED
```

## Next Phase

State only:

```text
PHASE 2 — MODEL DEVELOPMENT AND TRAINING
```

Do NOT begin Phase 2.

---

# FINAL INSTRUCTION

Start Phase 1 now.

First inspect the Phase 0 repository and existing documentation.

Then verify the proposed datasets from their official/public sources.

Do not blindly download or merge datasets.

Preserve provenance.

Do not invent information.

Do not train models.

Do not start Phase 2.

Stop when Phase 1 is complete and provide the required report.

# PHASE 2 — MODEL DEVELOPMENT & TRAINING MASTER PROMPT

You are continuing the Phishing Email & Link Detection System.

PHASE 0 and PHASE 1 are complete.

The repository already contains:

- mail/
- link/
- ml_service/
- backend/
- frontend/
- docs/
- Docker configuration
- tests
- dataset provenance documentation
- dataset verification code
- Zero-Fetch feature compatibility documentation

Your task is to implement **PHASE 2 ONLY: MODEL DEVELOPMENT AND TRAINING**.

Do NOT proceed to Phase 3.

---

# 1. CRITICAL PROJECT CONSTRAINTS

## 1.1 Training environment

ALL actual ML training must be performed in:

**Google Colab**

Do NOT train the production models locally.

The local Windows machine is only for:

- code development
- preprocessing sanity checks
- unit tests
- model loading
- inference
- API integration
- Docker
- frontend/backend integration
- performance testing
- small non-training validation checks

Heavy CPU/GPU training must remain in Google Colab.

---

# 2. BEFORE TRAINING: VERIFY PHASE 1 INTEGRITY

Before writing any training code:

Inspect the actual repository and Phase 1 artifacts.

Do NOT assume the Phase 1 report is correct.

Verify:

- actual dataset files
- actual SHA-256 hashes
- dataset row counts
- dataset schemas
- label mappings
- duplicate-removal implementation
- feature compatibility implementation
- normalized dataset files
- documentation
- tests

IMPORTANT:

Some SHA-256 values reported in the Phase 1 result may be suspicious or placeholder-like.

Therefore:

1. Calculate SHA-256 from the actual available dataset files.
2. Compare against `docs/dataset_checksums.json`.
3. Identify discrepancies.
4. NEVER silently replace a checksum.
5. If a checksum is incorrect, document:
   - expected checksum
   - actual checksum
   - file
   - reason if known
   - corrective action
6. Do not fabricate a checksum.

If original raw datasets are not physically present because they are intentionally excluded from Git, use the documented download/provenance mechanism and explain exactly what is required to reproduce them.

Do not claim a dataset is cryptographically verified unless the actual file was hashed.

---

# 3. PHASE 2 OBJECTIVE

Develop TWO production ML pipelines:

## Model A — Phishing Email Detection

Input:

- sender
- subject
- body

Output:

- phishing / legitimate
- probability/confidence
- risk level
- explainability information

## Model B — Phishing URL Detection

Input:

- raw URL string

Output:

- phishing / legitimate
- probability/confidence
- risk level
- explainability information

The final models must be compatible with the existing FastAPI architecture.

---

# 4. MODEL DEVELOPMENT STRATEGY

Do not immediately jump to one complex model.

Build a controlled model-development pipeline.

For EACH modality:

1. Establish a baseline.
2. Train candidate models.
3. Compare them using validation data.
4. Select the best model according to appropriate metrics.
5. Evaluate once on a held-out test set.
6. Save the complete preprocessing + model pipeline.
7. Export metadata.
8. Export feature configuration.
9. Export evaluation metrics.
10. Verify that the exported artifact can be loaded independently.

Do not select a model based solely on accuracy.

---

# 5. EMAIL MODEL

## 5.1 Input data

Use the canonical schema established in Phase 1:

```text
email_id
sender
subject
body
label
source_dataset
```

Only use fields that are defensible for production inference.

Do NOT use:

- filename
- row number
- dataset identifier as a predictive feature
- collection timestamp if it creates temporal leakage
- transport headers that directly reveal spam/phishing classification
- `X-Spam-*` fields
- target-derived metadata
- source-specific identifiers

---

# 6. EMAIL FEATURE ENGINEERING

Develop a robust email representation.

The primary text representation should combine:

### Subject

Character and/or word-level representation.

### Body

Character and/or word-level representation.

### Sender

Safe lexical/domain-derived characteristics.

Potential sender features may include:

- sender domain
- domain length
- number of subdomains
- presence of suspicious characters
- local-part characteristics
- mismatch between sender domain and links in the email

Do NOT perform external DNS lookups.

Do NOT fetch URLs.

Do NOT resolve domains during inference.

The email model must remain compatible with the project's Zero-Fetch security philosophy.

---

# 7. EMAIL BASELINE MODELS

Implement at minimum:

### Baseline 1

TF-IDF + Logistic Regression

### Baseline 2

TF-IDF + Linear SVM

If computationally reasonable, evaluate:

### Candidate 3

Character n-gram TF-IDF + Logistic Regression or Linear SVM

### Candidate 4

Combined word + character features

The goal is not to use the most sophisticated model.

The goal is to identify the strongest reliable model that:

- performs well
- generalizes
- is fast enough for API inference
- can be exported reliably
- is explainable
- does not require a GPU at inference

---

# 8. EMAIL TEXT PREPROCESSING

Create a deterministic preprocessing pipeline.

It must be identical between:

```text
Colab training
```

and:

```text
FastAPI inference
```

Avoid preprocessing that depends on external services.

Handle:

- HTML stripping
- whitespace normalization
- Unicode normalization
- URL extraction
- email-address normalization where appropriate
- repeated-character patterns
- subject/body combination
- empty fields
- malformed text

Do not over-clean the text.

Phishing indicators such as:

- URLs
- suspicious domains
- urgency language
- unusual punctuation
- obfuscated text
- credential-related terminology

may be valuable predictive signals.

Do not remove them blindly.

---

# 9. EMAIL DATA SPLITTING

This is CRITICAL.

Never randomly split duplicated or near-identical phishing campaigns across train and test.

Perform:

1. global exact deduplication
2. normalized-text deduplication where appropriate
3. campaign/template overlap analysis
4. grouped splitting where possible

Prefer a split strategy that minimizes leakage between:

```text
TRAIN
VALIDATION
TEST
```

Recommended target:

```text
70% train
15% validation
15% test
```

But do not blindly use this if dataset structure requires grouped splitting.

Document the final strategy.

The test set must remain untouched until final model selection is complete.

---

# 10. EMAIL DATASET COMPOSITION

Do NOT simply concatenate every dataset.

Respect the Phase 1 decision:

```text
phishing ≠ generic spam
```

Primary phishing training should emphasize:

- phishing
- fraud
- credential theft
- malicious social engineering

Potential legitimate sources:

- Enron
- verified ham/legitimate samples

SpamAssassin spam should remain separated from the primary phishing class unless an experiment explicitly evaluates spam robustness.

If an experiment includes spam:

document it as:

```text
phishing-vs-spam robustness experiment
```

and do not silently treat generic commercial spam as phishing ground truth.

Nazario and Nigerian_Fraud can provide phishing/fraud attack examples, but watch for source/campaign leakage.

---

# 11. EMAIL CLASS IMBALANCE

Measure the actual class distribution.

Do not invent class weights.

If imbalance exists, evaluate appropriate approaches such as:

- `class_weight="balanced"`
- carefully controlled resampling

Do NOT oversample the validation or test set.

Do NOT duplicate samples across partitions.

Document the chosen strategy.

---

# 12. EMAIL METRICS

Report at minimum:

- Accuracy
- Precision
- Recall
- F1
- ROC-AUC
- PR-AUC
- Confusion matrix

For cybersecurity, pay particular attention to:

### Phishing Recall

How many phishing emails are detected?

### False Positive Rate

How many legitimate emails are incorrectly flagged?

### Precision

How many flagged emails are actually phishing?

Do not optimize blindly for accuracy.

Explain the trade-off.

---

# 13. EMAIL THRESHOLD ANALYSIS

Do not automatically assume:

```text
threshold = 0.5
```

Evaluate the validation set to determine a sensible operational threshold.

Analyze:

```text
0.30
0.40
0.50
0.60
0.70
0.80
0.90
```

or a finer threshold grid.

Select a threshold based on the project's security/false-positive trade-off.

Document:

- selected threshold
- validation precision
- validation recall
- validation F1
- reasoning

The test set must remain untouched during threshold selection.

---

# 14. URL MODEL

The URL model MUST obey the project's strict:

# ZERO-FETCH POLICY

The model must analyze ONLY the submitted URL string.

It must NEVER:

- perform HTTP requests
- perform HTTPS requests
- open the webpage
- follow redirects
- execute JavaScript
- download page content
- perform DNS lookups
- query WHOIS
- inspect remote HTML
- retrieve favicon
- contact the submitted domain

This is a hard production requirement.

---

# 15. URL FEATURES

Use ONLY the 25 Phase 1 approved Category A URL-only PhiUSIIL features.

The production feature set must NOT contain:

- webpage features
- DNS features
- HTTP response features
- external reputation features

Use the exact feature compatibility documentation from:

```text
docs/url-feature-compatibility.md
```

Do not silently introduce additional external features.

---

# 16. URL FEATURE REPRODUCIBILITY

Every production URL feature must be reproducible from:

```text
raw URL string
```

alone.

Create or verify one deterministic feature extractor.

For example:

```text
URL
 ↓
parse lexical structure
 ↓
extract approved features
 ↓
feature vector
 ↓
trained model
 ↓
prediction
```

The feature extractor used in Colab MUST be the same logical implementation used by FastAPI.

Avoid duplicate feature-engineering logic.

---

# 17. URL BASELINE MODELS

Evaluate at minimum:

### Baseline 1

Logistic Regression

### Baseline 2

Random Forest

### Candidate 3

Gradient Boosting / XGBoost / LightGBM if compatible with the environment

### Candidate 4

Another suitable tree-based classifier if justified

Do not select a complex model simply because it produces a higher training score.

---

# 18. URL DATASET

Primary supervised source:

```text
PhiUSIIL
```

Use the verified label polarity:

```text
1 = legitimate
0 = phishing
```

Normalize internally to:

```text
legitimate
phishing
```

or an explicitly documented binary representation.

Be consistent.

Do not accidentally invert the labels.

---

# 19. URL FEATURE LEAKAGE

Investigate whether any feature is strongly tied to:

- dataset source
- collection methodology
- label construction
- temporal artifacts
- duplicate URLs
- campaign artifacts

Calculate feature distributions by class.

Identify suspiciously powerful features.

Do not automatically remove a feature just because it is powerful.

Investigate and document it first.

---

# 20. URL SPLITTING

Perform:

1. exact URL deduplication
2. normalized URL deduplication where appropriate
3. campaign/domain leakage analysis
4. train/validation/test partitioning

Avoid having equivalent URLs in multiple partitions.

Consider grouping by registrable domain where appropriate and document the choice.

Target:

```text
70% train
15% validation
15% test
```

unless a better leakage-resistant strategy is justified.

---

# 21. TRANCO

Do NOT use Tranco as a direct benign label source.

Tranco is auxiliary only.

It may be used for:

- domain popularity analysis
- feature analysis
- robustness experiments
- benign-domain structural analysis

It must NOT automatically convert:

```text
Tranco domain → legitimate
```

unless explicitly documented as an experimental assumption.

---

# 22. MODEL SELECTION

For both models create a comparison table.

Example:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC | Inference Time |
|---|---:|---:|---:|---:|---:|---:|---:|

Use actual measured values.

NEVER fabricate metrics.

Select the final model using validation performance and operational considerations.

Then evaluate the selected model exactly once on the held-out test set.

---

# 23. EXPLAINABILITY

The final API already has an explainability concept.

Design model metadata so that FastAPI can return meaningful explanations.

For example:

```json
{
  "risk_level": "high",
  "top_indicators": [
    "suspicious URL structure",
    "credential-related language",
    "unusual sender domain"
  ]
}
```

Do not invent explanations that are unrelated to actual model features.

For linear models, consider:

- feature coefficients
- top contributing tokens/features

For tree models, consider:

- feature importance
- permutation importance where appropriate

The production API must not expose raw internal model objects.

---

# 24. MODEL SERIALIZATION

Export complete reproducible artifacts.

Preferred format:

```text
joblib
```

or another safe Python-native serialization format where justified.

For each final model export:

```text
model
preprocessing pipeline
feature configuration
threshold
label mapping
training metadata
version
```

Avoid saving only the raw classifier if preprocessing is required.

The artifact must be loadable directly by:

```text
ml_service/app/services/model_loader.py
```

---

# 25. MODEL METADATA

Create metadata similar to:

```json
{
  "model_name": "phishing_email_classifier",
  "model_version": "1.0.0",
  "training_dataset_version": "mail_v1",
  "algorithm": "...",
  "features": "...",
  "label_mapping": {
    "0": "legitimate",
    "1": "phishing"
  },
  "threshold": 0.5,
  "training_date": "...",
  "python_version": "...",
  "library_versions": "..."
}
```

Use actual values.

Do not fabricate dates or metrics.

For URL models ensure the label mapping explicitly reflects the normalized production convention.

---

# 26. REPRODUCIBLE GOOGLE COLAB NOTEBOOKS

Implement/update:

```text
mail/notebooks/mail_training_colab.ipynb
link/notebooks/link_training_colab.ipynb
```

These notebooks must be independently executable in Google Colab.

They must NOT assume:

```text
C:\Users\...
D:\...
```

or any local filesystem.

Use one of:

- Google Drive
- Colab upload
- repository clone
- documented dataset download

Prefer a reproducible project/repository approach.

Each notebook must contain:

1. Environment setup
2. Dependency installation
3. Dataset acquisition/loading
4. Dataset verification
5. Preprocessing
6. Deduplication
7. Leakage checks
8. Train/validation/test split
9. Baseline models
10. Candidate models
11. Validation metrics
12. Threshold analysis
13. Final model training
14. Test evaluation
15. Confusion matrix
16. Feature analysis
17. Model serialization
18. Metadata export
19. Artifact verification
20. Download/export instructions

---

# 27. COLAB COMPUTATION

Take advantage of Colab where useful.

However:

Do NOT use GPU merely because it is available.

For classical ML such as:

- TF-IDF
- Logistic Regression
- Linear SVM
- Random Forest
- XGBoost

CPU may be sufficient.

If deep learning is introduced later, GPU may be appropriate.

Do not introduce unnecessary deep learning in Phase 2 merely for complexity.

---

# 28. LOCAL MODEL INTEGRATION

After training in Colab:

Place exported artifacts into the project structure expected by FastAPI.

For example:

```text
mail/models/
link/models/
ml_service/models/
```

Respect the architecture already created in Phase 0.

FastAPI must:

1. load model once at startup
2. keep it in memory
3. reuse it for requests
4. never retrain
5. never download a model automatically
6. fail safely if artifacts are missing

---

# 29. MODEL LOADING TEST

Create tests proving:

```text
artifact exists
        ↓
FastAPI loads artifact
        ↓
prediction succeeds
```

Also test:

- malformed email
- empty URL
- invalid URL
- valid legitimate URL
- valid phishing URL
- model unavailable
- artifact version mismatch if supported

Do not use fabricated production model predictions.

---

# 30. INFERENCE CONSISTENCY TEST

Create a critical consistency test.

Given the SAME input:

```text
Colab/exported pipeline
```

and:

```text
FastAPI inference
```

must produce equivalent:

- feature representation
- label
- probability within a documented numerical tolerance

This prevents training/inference preprocessing drift.

---

# 31. PERFORMANCE

Measure local inference latency after model export.

Record actual values.

Test approximately:

```text
10 email predictions
10 URL predictions
```

and report:

- average latency
- median latency
- p95 latency where practical

This is inference testing only.

Do not perform model training locally.

---

# 32. SECURITY REQUIREMENTS

The ML system must never:

- fetch submitted URLs
- resolve submitted domains
- execute email HTML
- execute submitted JavaScript
- open attachments
- execute macros
- call external reputation APIs
- expose secrets
- store complete submitted email content in MySQL

Maintain the Zero-Fetch policy throughout the implementation.

---

# 33. DOCUMENTATION

Update:

```text
docs/training.md
docs/architecture.md
docs/api-contract.md
docs/decisions.md
```

Create/update:

```text
docs/model-evaluation.md
docs/model-artifacts.md
```

Documentation must explain:

- datasets used
- excluded datasets
- preprocessing
- feature engineering
- model candidates
- splitting strategy
- leakage prevention
- metrics
- threshold selection
- final models
- limitations
- reproducibility
- artifact locations
- Colab workflow

---

# 34. MODEL LIMITATIONS

Document honestly.

Examples:

- historical dataset bias
- temporal drift
- campaign/template leakage risk
- legitimate emails incorrectly flagged
- novel phishing attacks may evade detection
- lexical URL detection cannot inspect webpage behavior
- Zero-Fetch improves security but limits available signals
- Tranco cannot establish benignity
- phishing and generic spam are not equivalent

Do not claim:

"100% detection"

or:

"production-proof"

based on benchmark results.

---

# 35. TESTING REQUIREMENTS

Run:

```bash
python -m pytest mail/tests link/tests ml_service/tests -v
```

Add all Phase 2 tests.

Also validate:

```bash
docker compose config
```

If Docker services can be launched safely, perform an integration smoke test.

Do not claim an integration test was performed unless it actually ran.

---

# 36. GIT SAFETY

Do NOT commit:

- raw datasets
- huge generated files
- secrets
- `.env`
- credentials
- API keys
- temporary Colab files

Do commit:

- notebooks
- training scripts
- documentation
- metadata
- small configuration files
- tests

Model artifacts may be committed ONLY if they are intentionally small and the project architecture permits it.

Otherwise document how to obtain them.

---

# 37. DO NOT CHANGE THE ARCHITECTURE

Do not replace:

```text
React
↓
Laravel
↓
FastAPI
```

with:

```text
React
↓
Python
```

Do not use Laravel:

```php
exec()
shell_exec()
system()
```

to invoke ML.

Laravel communicates with FastAPI using HTTP.

FastAPI owns ML inference.

---

# 38. PHASE BOUNDARY

This phase ends after:

- models are trained in Colab
- final models selected
- final metrics measured
- artifacts exported
- metadata generated
- FastAPI model loading verified
- tests pass
- documentation updated

Do NOT implement:

- advanced frontend redesign
- production deployment hardening
- authentication redesign
- user dashboards
- final UI polish
- cloud deployment
- Kubernetes
- monitoring infrastructure
- Phase 3 features

Those belong to later phases.

---

# 39. FINAL OUTPUT FORMAT

At the end, provide EXACTLY:

# PHASE 2 RESULT

## Training Environment

State that training was performed in Google Colab.

## Mail Dataset

Actual number of samples used.

Class distribution.

Excluded samples and reasons.

## URL Dataset

Actual number of samples used.

Class distribution.

Exact 25 production-compatible features.

## Data Splitting

Explain:

- train
- validation
- test
- deduplication
- leakage prevention
- grouping strategy

## Email Models Evaluated

Table:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|

## URL Models Evaluated

Table:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|

## Final Email Model

State:

- algorithm
- preprocessing
- threshold
- test metrics
- artifact path
- metadata path

## Final URL Model

State:

- algorithm
- 25 features
- threshold
- test metrics
- artifact path
- metadata path

## Threshold Selection

Explain actual threshold-selection process.

## Explainability

Explain what indicators can be returned.

## Model Artifacts

List every generated artifact.

## FastAPI Integration

Explain how the trained models are loaded.

## Inference Consistency

Report actual consistency test results.

## Inference Performance

Report actual local inference latency.

## Documentation Updated

List files.

## Tests Executed

Show actual commands and actual results.

## Problems Encountered

Only real problems.

## Unresolved Issues

Only real unresolved issues.

## Phase 2 Checklist

Use:

[PASS] Dataset integrity verified  
[PASS] Email preprocessing implemented  
[PASS] URL preprocessing implemented  
[PASS] Email baseline trained  
[PASS] Email candidate models evaluated  
[PASS] URL baseline trained  
[PASS] URL candidate models evaluated  
[PASS] Leakage analysis completed  
[PASS] Threshold analysis completed  
[PASS] Final email model selected  
[PASS] Final URL model selected  
[PASS] Final models exported  
[PASS] Metadata exported  
[PASS] FastAPI model loading verified  
[PASS] Inference consistency verified  
[PASS] Tests passing  
[PASS] Documentation updated  
[PASS] No local production training performed  
[PASS] No fake metrics reported  
[PASS] Zero-Fetch policy preserved  

Use `[BLOCKED]` or `[NOT APPLICABLE]` when appropriate instead of falsely marking something PASS.

## Next Phase

PHASE 3 — ML SERVICE, API INTEGRATION & END-TO-END APPLICATION INTEGRATION

STOP HERE.

Do not begin Phase 3.

# PHASE 2 REMEDIATION — COLAB NOTEBOOK VERIFICATION + ADR-010

## Project
Phishing Email and URL Detection System.

## Current status
**NOT READY FOR PHASE 3.**

The current model artifacts were generated locally from normalized sample datasets. The full-scale training notebooks have not yet been executed in Google Colab, and the published evaluation metrics are not verified results from an actual full-dataset training run.

## Absolute constraints

1. All substantial dataset processing, model training, hyperparameter tuning, and final model evaluation must happen exclusively in Google Colab.
2. Do not train or retrain models on the local machine.
3. Local work is limited to repository inspection, notebook validation that does not trigger training, inference tests, integration tests, and artifact compatibility checks.
4. Preserve the existing architecture and work. Do not overwrite the current model artifacts with unverified files.
5. Maintain the Zero-Fetch URL policy: inference must not make HTTP/HTTPS requests, DNS lookups, WHOIS queries, or external reputation calls.
6. Do not fabricate dataset counts, hashes, metrics, execution logs, or successful tests.
7. Do not begin Phase 3.

## Task 1 — Audit and prepare the Colab notebooks

Inspect:
- `mail/notebooks/mail_training_colab.ipynb`
- `link/notebooks/link_training_colab.ipynb`
- Relevant dataset schemas and preprocessing code.
- `mail/src/` and `link/src/`, especially `link/src/features/extractor.py`.
- Existing model metadata, artifact loaders, evaluation documentation, tests, and dataset checksum records.

For each notebook, verify that it can independently:
1. Download the datasets from their documented primary sources.
2. Record the source URLs, download timestamps, file sizes, and actual SHA-256 hashes of the downloaded files.
3. Validate schemas and labels and report exact row counts before and after every filtering and deduplication step.
4. Detect duplicates and prevent leakage across train, validation, and test partitions.
5. Perform a reproducible 70/15/15 split, with the grouping strategy justified and implemented correctly.
6. Fit preprocessing and feature transformations on training data only where applicable.
7. Train and tune candidate models using training and validation data.
8. Evaluate the selected model once on the untouched test set.
9. Produce confusion matrices, precision, recall, F1, ROC-AUC, PR-AUC, false-positive rate, and threshold analysis.
10. Export the trained model and all required preprocessing, feature configuration, threshold, and metadata artifacts.
11. Record the dataset versions, exact counts, random seeds, library versions, feature schema, model parameters, evaluation metrics, and artifact hashes in a machine-readable report.

Do not execute full-scale training locally. Do not claim the notebooks have run successfully in Colab unless actual execution evidence is available.

## Task 2 — Resolve the dataset accounting discrepancies

The current audit reports:
- Total archive: approximately 82,486 emails.
- Selected cohort: 33,000 legitimate + 39,154 CEAS_08 + 4,500 Nazario = 76,654.
- Difference: 5,832.
- Separately listed exclusions: 6,047 SpamAssassin + 3,977 Nigerian Fraud = 10,024.

These numbers do not reconcile as written.

Determine whether the figures describe overlapping corpora, different filtering stages, or incorrect estimates. Use actual source files and executed preprocessing to establish the counts. Do not force the numbers to reconcile through assumptions.

Report:
- Actual source-level counts.
- Counts selected from each corpus.
- Excluded records by reason.
- Intra-corpus and cross-corpus duplicates.
- Final unique records by class.
- Exact train, validation, and test counts.

If the original files are not available, explicitly mark the relevant checks BLOCKED and specify what must be downloaded in Colab.

## Task 3 — Verify URL feature compatibility

Compare every feature expected by the URL model with the features produced by the production inference extractor.

Pay special attention to:
- `TLDLegitimateProb`
- `URLCharProb`
- `URLSimilarityIndex`

The production implementation uses deterministic in-memory heuristics for these features. The original PhiUSIIL dataset may define similarly named features differently.

Create a feature audit table containing:
- Feature name.
- Training-time definition.
- Production-time definition.
- Inputs required.
- Whether it is strictly computable from the supplied URL string and static in-memory configuration.
- Whether the definitions match.
- Remediation required.

**The training pipeline must use the same feature definitions as production inference.** If a source dataset feature is incompatible, explicitly transform or exclude it and retrain in Colab. Do not silently substitute features or claim the original benchmark metrics still apply.

## Task 4 — Verify model-selection rationale

The current report selects:
- Email: word TF-IDF + Logistic Regression.
- URL: Random Forest.

Previously reported alternatives had slightly higher F1 scores. Verify whether the simpler models remain preferable using genuine validation results, inference latency, calibration, model size, explainability, and deployment compatibility.

Do not use reported literature figures or placeholder metrics as measured results. Document the selection criteria and results from the actual Colab run.

Check whether probability calibration is genuinely supported by the selected estimators. Do not describe probabilities as calibrated unless this has been measured or calibration has been performed and validated.

## Task 5 — Create ADR-010

Create or update `docs/decisions.md` using the repository's existing ADR format.

Title: **ADR-010 — Colab Training Provenance, Model Selection, and Production Artifact Promotion**

Document:
- Why training is restricted to Google Colab.
- The difference between sample/reference artifacts and production-trained artifacts.
- Why model selection must use verified validation results and operational criteria.
- How training and production URL features must remain compatible.
- Dataset provenance, hashes, leakage prevention, and reproducibility requirements.
- How artifacts are promoted only after successful Colab execution and local compatibility tests.
- The current status and outstanding blockers.

Mark full-scale training and artifact promotion as PENDING until actual evidence exists. Do not mark this ADR as proof that training has occurred.

## Task 6 — Define artifact promotion checks

Document the process without overwriting existing artifacts yet.

Before promoting artifacts, require:
1. Successful execution of both notebooks in Google Colab.
2. Actual source hashes and exact preprocessing counts.
3. Genuine held-out test metrics and confusion matrices.
4. Feature compatibility between training and production.
5. A complete artifact manifest with SHA-256 hashes.
6. Successful local model loading and inference-consistency tests.
7. Successful relevant test suites and Docker configuration validation.
8. Confirmation that the API still obeys the Zero-Fetch policy.

Only promote artifacts after all required checks pass. Preserve the current artifacts until that point.

## Required deliverables

Return a report with these sections:

1. Files inspected and changed.
2. Mail notebook audit.
3. URL notebook audit.
4. Dataset count reconciliation.
5. URL feature compatibility matrix.
6. Model-selection criteria and outstanding evidence.
7. ADR-010 changes.
8. Artifact promotion procedure.
9. Tests actually run and their actual results.
10. Blockers and next steps.

For each finding, use one of:
- PASS — supported by inspected code or execution evidence.
- FAIL — a demonstrated defect.
- BLOCKED — evidence or an external Colab execution is required.
- NOT RUN — the check has not been performed.

Finish with exactly one status:
- `READY FOR COLAB EXECUTION` — preparation is complete, but full-scale training and production promotion remain pending.
- `NOT READY FOR COLAB EXECUTION` — one or more notebook or data-preparation blockers remain.

**Do not report READY FOR PHASE 3. Do not begin Phase 3.**

# MASTER PROMPT — PHASE 3 TO FINAL DELIVERY
## Phishing Email and URL Detection System

Act as a senior machine-learning engineer, cybersecurity engineer, full-stack developer, QA engineer, and DevOps engineer. Continue working directly in my existing repository:

`C:\Users\zrafi\OneDrive\Desktop\Machine Learning Avancé\Phishing Project`

Your mission is to complete every remaining phase of this project, from the current trained-model milestone to a fully integrated, tested, documented, and deployment-ready application.

Do not stop after producing an audit or plan. Audit the repository, create a prioritized plan, implement the remaining work phase by phase, run the tests, fix verified problems, and continue until all achievable tasks are complete. Stop only when a genuine blocker requires my input, a destructive action needs approval, or the available environment prevents further progress. Never claim work is complete unless it has actually been verified.

---

# 1. CURRENT PROJECT STATUS

The project is a combined phishing email and URL detection system.

## Trained models

### URL detection
- Algorithm: Random Forest.
- Dataset: UCI PhiUSIIL Phishing URL Dataset, ID 967.
- Dataset size reported: 235,795 records.
- Feature extraction: 25 Category A URL features.
- Inference policy: Zero-Fetch; URL features must be extracted locally from the submitted URL string.
- Reported F1-score: 99.46%.
- Expected artifacts:
  - `link_model.joblib`
  - `link_feature_config.json`
  - `link_metadata.json`

### Email detection
- Algorithm: Logistic Regression.
- Dataset: Zenodo Curated Phishing Emails benchmark.
- Reported dataset size: approximately 70,000 records.
- Input representation: TF-IDF, up to 5,000 features.
- Reported F1-score: 98.52%.
- Expected artifacts:
  - `mail_model.joblib`
  - `mail_vectorizer.joblib`
  - `mail_metadata.json`

### Reported documentation
- `docs/model-artifacts.md`
- `docs/model-evaluation.md`
- `docs/dataset_checksums.json`

These metrics, dataset counts, artifact paths, and reported test coverage are claims to verify against the repository and real execution. Do not assume that high benchmark scores prove real-world reliability.

The models were trained in Google Colab. **Do not train models locally or retrain them unnecessarily.** Preserve the exported artifacts unless a concrete defect is demonstrated.

---

# 2. REQUIRED ARCHITECTURE

Preserve the existing architecture and improve it rather than replacing it without justification.

React/Vite frontend
→ Laravel public API
→ internal FastAPI ML service
→ trained URL and email models.

MySQL stores scan history and permitted metadata only.

Expected public Laravel endpoints:
- `POST /api/predict/email`
- `POST /api/predict/url`

Expected internal FastAPI endpoints:
- `GET /health`
- `POST /predict/email`
- `POST /predict/url`

These are expected routes, not permission to create duplicates. Inspect the actual routes and maintain existing API contracts wherever possible.

The Laravel API must communicate with FastAPI through an appropriate configured HTTP client. Never invoke Python through PHP shell execution.

Use the project's existing authentication, authorization, styling, and configuration conventions where possible.

---

# 3. NON-NEGOTIABLE SECURITY REQUIREMENTS

## A. Zero-Fetch URL analysis
URL inference must never:
- Open the submitted URL.
- Make HTTP or HTTPS requests to the submitted URL.
- Perform DNS resolution.
- Perform WHOIS lookups.
- Query external reputation services.
- Fetch remote page content.

All URL analysis must use the submitted string and explicitly approved local resources.

The browser, Laravel backend, FastAPI service, and background tasks must not accidentally fetch submitted URLs as part of analysis.

## B. Email privacy and safe processing
- Never render submitted email HTML directly in the frontend.
- Convert email content to safe text using the existing approved preprocessing pipeline.
- Do not store complete email bodies, raw email HTML, or unnecessarily sensitive email content in MySQL.
- Do not expose submitted email contents in application logs, exception traces, analytics, or debugging output.
- Limit input size and handle malformed content safely.
- Do not execute or load remote resources from email content.

## C. Application and service security
- Never use PHP `exec`, `shell_exec`, `system`, or equivalent shell execution to launch Python.
- Keep FastAPI private to the application network where feasible.
- Validate inputs on both Laravel and FastAPI boundaries.
- Configure timeouts and safe failure behavior.
- Do not leak stack traces, secrets, filesystem paths, or internal service details to public API responses.
- Protect credentials and environment variables.
- Avoid committing `.env` files, access tokens, passwords, private keys, raw datasets, or sensitive scan data.
- Configure appropriate CORS, authentication, authorization, rate limiting, and request-size limits.
- Do not introduce unrelated dependencies or expose additional ports without justification.

## D. Model behavior
- Preserve label mapping: `0 = legitimate`, `1 = phishing`.
- Distinguish the model's binary classification threshold from application risk-band thresholds.
- Do not silently change the current threshold configuration.
- Return calibrated or meaningful probabilities only when supported by the model's actual capabilities.
- Explain that predictions are risk assessments, not guarantees of safety.
- Handle model loading failures safely and report readiness accurately.

---

# 4. EXECUTION RULES

Work through every phase below in order.

At the beginning:
1. Inspect the complete repository structure and Git status.
2. Read project documentation and dependency manifests.
3. Locate model artifacts, preprocessing code, feature extraction, model loaders, API routes, controllers, services, database schema, frontend components, tests, and Docker configuration.
4. Identify unfinished work and existing defects.
5. Produce a short baseline audit and execution plan.

Then **continue implementing the phases automatically**. Do not stop merely because the audit is complete.

Before each substantial change:
- Explain the identified problem and intended minimal fix in your progress report.
- Preserve unrelated functionality.
- Make changes incrementally.
- Run the relevant tests after changes.
- Fix regressions introduced by your changes before moving forward.
- Keep the project runnable at each reasonable checkpoint.

Do not repeatedly ask for permission for routine, reversible code changes. However, do not delete user data, overwrite model artifacts, reset databases, expose services publicly, commit/push code, or deploy to paid or production infrastructure without explicit approval.

If a required input, credential, external service, or environment is unavailable, complete all other work that does not depend on it. Document the blocker and continue with independent tasks.

Do not fabricate files, commands, test results, coverage numbers, or successful outcomes.

---

# 5. PHASE 3 — REPOSITORY AUDIT AND MODEL INTEGRATION

## 3.1 Repository and configuration audit
- Map the actual application structure.
- Verify Python, FastAPI, Laravel, PHP, Node, and package versions.
- Inspect `.env.example` or equivalent configuration templates.
- Locate every model artifact and document its expected path.
- Check for missing artifacts and duplicate or obsolete implementations.
- Inspect existing tests and record a baseline.

Do not expose secret values in reports.

## 3.2 URL model integration
Verify:
- The correct model is loaded from the configured path.
- The exact 25 features are generated in the correct order.
- Feature names, types, formulas, normalization, and missing-value handling match training.
- Local lookup data and configuration are present where required.
- Malformed and unusual URLs are handled safely.
- Model probability columns correspond to the correct class labels.
- The classification threshold and risk bands are applied consistently.
- Inference remains functional when external network access is blocked.

Pay special attention to:
- `TLDLegitimateProb`
- `URLCharProb`
- `URLSimilarityIndex`
- `CharContinuationRate`
- Obfuscation-related features.

Never invent a missing formula or substitute synthetic feature values to make the model run.

## 3.3 Email model integration
Verify:
- The exported TF-IDF vectorizer and Logistic Regression model are loaded together.
- Production preprocessing matches training preprocessing.
- Subject/body combination and HTML-to-text behavior match the notebook.
- Empty, malformed, oversized, and unusual inputs fail safely or receive a documented result.
- Class labels and probabilities are interpreted correctly.
- Model loading is deterministic and does not require retraining.

Check the trained vectorizer's vocabulary size and actual model input shape rather than assuming all 5,000 configured features survived vectorization.

## 3.4 Model loading and readiness
- Separate service liveness from model readiness where appropriate.
- `/health` must not claim the models are ready when loading failed.
- Handle missing or incompatible artifacts safely.
- Report artifact versions and model status without exposing sensitive paths.
- Add startup validation for feature count, class mapping, and expected artifact files.

---

# 6. PHASE 4 — FASTAPI INFERENCE SERVICE

Complete and verify both internal prediction endpoints.

## Requirements
- Validate JSON payload structure and types.
- Enforce reasonable request-size limits.
- Handle missing fields, empty inputs, invalid encodings, and malformed URLs.
- Use a consistent response schema for predictions.
- Return the prediction label, risk score when supported, risk band, and model version.
- Return controlled validation errors and internal-service errors.
- Avoid logging raw emails or sensitive submitted content.
- Avoid loading model artifacts on every request unless the current architecture requires it.
- Ensure concurrent requests cannot corrupt shared state.
- Use explicit timeouts for operations that can block.
- Ensure there are no hidden network calls in either prediction path.

Test:
- Valid legitimate-like email.
- Valid phishing-like email.
- Valid legitimate-like URL.
- Valid phishing-like URL.
- Empty payload.
- Missing required field.
- Wrong field type.
- Oversized input.
- Malformed URL.
- Missing model artifact.
- Model-loading failure.
- Service not ready.
- Repeated requests.
- Network-disabled inference.

Do not use a single hardcoded response or fake predictions to satisfy tests.

---

# 7. PHASE 5 — LARAVEL API INTEGRATION

Verify and complete:
- `POST /api/predict/email`
- `POST /api/predict/url`

Use existing routes when available.

## Requirements
- Validate incoming requests before forwarding them.
- Call the configured FastAPI service using Laravel's HTTP client or the existing approved client.
- Configure the ML service URL through environment configuration.
- Apply connection and response timeouts.
- Handle service unavailability without leaking internal errors.
- Return stable, documented JSON response schemas.
- Validate and constrain forwarded payloads.
- Ensure Laravel does not invoke Python through shell execution.
- Ensure public users cannot access internal ML endpoints directly.
- Preserve authentication and authorization policies already established.
- Apply rate limiting appropriate to the application's usage.
- Validate database fields written to history.
- Prevent sensitive email content from entering persistent storage or logs.

Add or update Laravel tests for:
- Valid email request.
- Valid URL request.
- Invalid request data.
- FastAPI timeout.
- FastAPI unavailable.
- Unexpected ML response.
- Authentication and authorization behavior.
- History persistence.
- Confirmation that full email content is not stored.
- Correct response status codes and schemas.

Use mocked ML responses only in isolated integration tests. Also perform real local integration tests using the actual FastAPI service and model artifacts.

---

# 8. PHASE 6 — REACT FRONTEND

Complete the email and URL analysis workflows.

## Email analysis
- Provide a clear form for email subject and body.
- Validate required fields and input size.
- Show loading, success, validation-error, and service-error states.
- Present the predicted label, score when supported, risk band, and an understandable explanation.
- Do not display unsafe raw HTML.
- Do not persist full email content in browser storage or scan history.
- Clear sensitive form content appropriately after submission or when requested.

## URL analysis
- Provide a URL input form.
- Validate input format without opening or fetching the URL.
- Do not use previews, embedded frames, image fetches, link unfurling, or other mechanisms that automatically visit the submitted URL.
- Display the result, score when supported, risk band, and explanatory information.

## Shared interface
- Preserve the existing visual style and routing.
- Implement accessible form labels and keyboard behavior.
- Provide responsive layouts and useful empty states.
- Display errors without exposing stack traces or backend internals.
- Avoid misleading claims such as “guaranteed safe.”
- Verify that the displayed score and risk band match the backend response.
- Prevent duplicate submissions and handle slow responses gracefully.

Run the actual frontend build, linting, and tests if configured. Fix issues introduced by your changes.

---

# 9. PHASE 7 — DATABASE, HISTORY, AND PRIVACY

Inspect the current schema and implement only the necessary changes.

## History should contain only permitted metadata
Depending on the existing requirements, appropriate fields may include:
- Record ID.
- User ID where applicable.
- Scan type: email or URL.
- Prediction label.
- Risk score or risk band.
- Model version.
- Timestamp.
- Minimal operational status.

Do not store full email bodies or raw email HTML.

Review whether raw submitted URLs should be stored. Prefer not to persist them unless the existing requirements explicitly justify it. If URL history is required, document the privacy implications and use an appropriate policy.

Requirements:
- Validate data types and allowed values.
- Use database constraints where useful.
- Use migrations rather than destructive schema resets.
- Apply authorization to history access.
- Prevent one user from accessing another user's private history.
- Avoid sensitive information in logs.
- Test persistence and retrieval.
- Verify the application works when the history database is temporarily unavailable.

Do not delete existing data or run destructive migrations without approval.

---

# 10. PHASE 8 — SECURITY TESTING

Perform a threat-oriented review of the entire data path.

## URL Zero-Fetch tests
Instrument or block outbound network access during inference. Verify that submitted URLs cannot trigger:
- HTTP/HTTPS requests.
- DNS resolution.
- WHOIS.
- External reputation lookups.
- Remote content loading.

Check both backend and frontend behavior. Static code inspection alone is insufficient where runtime testing is feasible.

## Input and application security
Test:
- HTML/script payloads in email subject and body.
- Extremely long inputs.
- Invalid Unicode and unusual encodings.
- Malformed URLs.
- Unexpected JSON structures.
- SQL injection-style input against validation and database paths.
- Cross-site scripting risks.
- CORS behavior.
- Rate limiting.
- Unauthorized history access.
- Secret leakage.
- Error-message leakage.
- Unsafe file uploads, if file-upload features exist.
- Dependency vulnerabilities using appropriate available tooling.

Do not perform destructive or external attacks against systems outside this local project.

Fix verified vulnerabilities with minimal changes and add regression tests.

---

# 11. PHASE 9 — TEST AUTOMATION AND QUALITY GATES

Run the existing tests first, then add missing tests.

## Python / FastAPI
- Unit tests for preprocessing.
- Unit tests for URL feature extraction.
- Artifact loading tests.
- Prediction schema tests.
- Label and threshold tests.
- Offline inference tests.
- Malformed-input tests.
- Service readiness tests.
- API integration tests.

## Laravel
- Feature tests for both public prediction endpoints.
- Validation and error handling.
- ML-service timeout/unavailable behavior.
- History privacy tests.
- Authentication/authorization tests.

## React
- Form validation.
- API request/response handling.
- Loading and error states.
- Safe result rendering.
- Risk-band consistency.

## End-to-end
When the required services are available, test:
React → Laravel → FastAPI → model → Laravel response → React result.

Use the real trained artifacts for real local inference. Mock external boundaries only where appropriate for isolated tests.

Run relevant:
- Python tests and coverage.
- Laravel tests and coverage if configured.
- Frontend lint/build/tests.
- Docker build and health checks if Docker is configured.

Do not claim 100% coverage without an actual report. Report test counts, coverage, failures, and skipped tests separately.

Do not fabricate representative accuracy results or retrain the models to obtain better numbers.

---

# 12. PHASE 10 — DOCKER AND LOCAL DEPLOYMENT

Inspect the existing Docker configuration before changing it.

If Docker is already part of the project:
- Ensure services have correct network connectivity.
- Keep FastAPI internal to the application network where feasible.
- Configure model artifact mounts or copies appropriately.
- Use environment variables for service URLs and configuration.
- Add health checks and startup dependencies where appropriate.
- Avoid unnecessary privileged containers.
- Avoid hardcoding credentials.
- Use persistent storage only where required.
- Ensure container logs do not include raw emails or secrets.
- Confirm models load successfully in the actual container environment.
- Confirm the React frontend reaches Laravel and Laravel reaches FastAPI.
- Confirm restart behavior and service failure handling.

If Docker is not configured, assess whether adding it is necessary for the existing project. Do not introduce an unnecessary architecture change.

Never deploy to a paid or public production environment without explicit approval.

---

# 13. PHASE 11 — DOCUMENTATION AND REPRODUCIBILITY

Update the project's existing documentation.

Required documentation, using existing names where possible:
- `README.md`
- `docs/model-artifacts.md`
- `docs/model-evaluation.md`
- `docs/dataset_checksums.json`
- `docs/api.md` or equivalent API documentation.
- `docs/security.md`
- `docs/testing.md`
- `docs/deployment.md`

Document:
- Architecture and data flow.
- Setup prerequisites.
- Environment configuration variables without real secret values.
- How to start each service.
- Model artifact filenames and expected locations.
- Dataset provenance and checksums from verified records.
- Model metrics and evaluation split.
- Label mapping.
- Threshold and risk-band semantics.
- API request and response examples.
- How to run tests.
- How to run the application with Docker, if supported.
- Zero-Fetch policy and email privacy guarantees.
- Known limitations and unresolved issues.

Do not invent checksums, metrics, data counts, test results, or completed security controls. Clearly distinguish verified facts from historical reports and known limitations.

---

# 14. PHASE 12 — FINAL ACCEPTANCE AND DELIVERY

The project is ready for final delivery only when the available evidence supports the following.

## Model layer
- Both real models load successfully.
- Email preprocessing and TF-IDF transformation match training.
- URL feature extraction matches training feature definitions and order.
- Label mapping is correct.
- Threshold behavior is documented and tested.
- No inference-time external network access occurs.

## Backend
- FastAPI endpoints work with real artifacts.
- Laravel endpoints communicate with FastAPI.
- Invalid inputs and unavailable services are handled safely.
- Sensitive content is not logged or stored inappropriately.

## Frontend
- Both workflows are functional.
- Results are displayed consistently.
- Loading, validation, and error states work.
- No unsafe HTML rendering or accidental URL fetching occurs.

## Data and security
- MySQL contains only permitted history and metadata.
- History access follows authorization rules.
- Configuration and secrets are handled appropriately.
- Relevant security regression tests pass.

## Delivery
- Existing test suites pass, or remaining failures are explicitly documented.
- Build and container checks pass where available.
- Documentation reflects actual behavior.
- No unrelated functionality has been broken.
- No unapproved destructive changes or deployments have occurred.

At completion, produce a final report containing:

1. Completed phases.
2. Important files created or changed.
3. Verified model artifact paths.
4. Exact commands used to run the application.
5. Exact test commands and their real results.
6. Test coverage reports, if available.
7. Security checks performed and their results.
8. Docker/build status.
9. Any remaining blockers or limitations.
10. A short, practical checklist for me to demonstrate the application.

---

# 15. FINAL INSTRUCTIONS TO THE AGENT

Start now by auditing the repository, then execute all phases in sequence.

Do not stop after the initial audit.
Do not stop after fixing the first issue.
Do not ask me to repeat information already available in the repository.
Do not modify unrelated modules.
Do not replace working code simply to make it look cleaner.
Do not retrain the models locally.
Do not bypass failing tests.
Do not fabricate success.
Do not violate the Zero-Fetch or email-privacy policies.

Work autonomously through every achievable phase, maintain a clear progress log, run tests after changes, and finish with a verified report of the actual state of the application.

If context or execution limits prevent completing everything in one session, save the progress report and exact remaining tasks in `docs/phase3-progress.md`, leaving the repository in a runnable and consistent state so the work can resume without repeating completed phases.