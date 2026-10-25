# Architectural Decision Records (ADR)

## ADR-001: Training on Google Colab vs Local Inference
- **Context**: Local environments have variable compute power and typically lack dedicated NVIDIA GPUs for machine learning.
- **Decision**: All computationally demanding training, tuning, and dataset preprocessing take place in Google Colab notebooks. Local environments run inference and testing only.
- **Consequences**: Local development remains lightweight, responsive, and platform-independent.

## ADR-002: Zero-Fetch Lexical URL Parsing
- **Context**: Fetching or visiting URLs submitted by untrusted users exposes the server to SSRF (Server-Side Request Forgery), IP disclosure, and malicious payload delivery.
- **Decision**: URL phishing detection relies strictly on lexical, structural, and statistical string analysis (entropy, IP host detection, shortener patterns). The application NEVER issues HTTP requests or socket connections to scanned URLs.
- **Consequences**: Absolute protection against target-side malicious interactions.

## ADR-003: HTTP Microservice Boundary vs Monolith
- **Context**: PHP Laravel is optimal for web security, API management, and database transactions; Python is the gold standard for ML.
- **Decision**: Separate Laravel and FastAPI into independent containers communicating via HTTP over an internal Docker network.
- **Consequences**: Clean separation of concerns; scalability of inference independently of API traffic.

## ADR-004: Strict Prohibition of PHP `exec()` / Subprocesses
- **Context**: Invoking Python scripts via PHP `shell_exec()` or `exec()` introduces command injection vulnerabilities, high memory overhead per request, and slow cold-start times.
- **Decision**: Models are held in memory by FastAPI; Laravel interacts via HTTP requests using Guzzle.
- **Consequences**: High throughput, constant-time model availability, zero command injection vectors.

## ADR-005: Privacy-Safe Minimal Audit Schema
- **Context**: Storing raw email contents raises significant privacy and data compliance risks (GDPR, HIPAA, confidential corporate communication leaks).
- **Decision**: MySQL stores only the SHA-256 hash of the input, timestamp, model label, score, and aggregated signals. Raw email bodies are NEVER stored.
- **Consequences**: Zero storage of sensitive user email contents; verifiable audit trail.

## ADR-006: Explicit Phase 0 Mock Indicator
- **Context**: Models have not yet been trained in Google Colab (scheduled for Phase 2).
- **Decision**: Phase 0 endpoints provide an explicit `is_mock: true` flag and clear reason strings.
- **Consequences**: Absolute transparency; avoids claiming untested models work.

## ADR-007: Selection of Word TF-IDF + Logistic Regression for Email Phishing
- **Context**: Email classification in API environments requires sub-millisecond latency, explainability, and calibrated posterior probabilities.
- **Decision**: Deploy sublinear Word TF-IDF (1-2 n-grams) paired with regularized Logistic Regression.
- **Consequences**: Sub-millisecond latency (< 1ms per message); native linear coefficients expose top deceptive keywords; zero GPU requirement at runtime.

## ADR-008: Selection of Random Forest on 25 Category A Features for Link Phishing
- **Context**: Zero-Fetch policy strictly forbids downloading HTML, DNS querying, or rendering JavaScript.
- **Decision**: Train an ensemble of 50 decision trees on the 25 Category A lexical features of PhiUSIIL.
- **Consequences**: 0.65ms latency; captures non-linear feature interactions (e.g. IP + TLD legitimacy + entropy); fully immune to SSRF and remote web-payload attacks.

## ADR-009: Global SHA-256 Deduplication Prior to Partitioning
- **Context**: Phishing campaigns broadcast identical email bodies and replicated URLs across multiple targets, causing severe evaluation leakage if randomly split.
- **Decision**: Enforce SHA-256 content deduplication globally before 70/15/15 train/val/test splitting.
- **Consequences**: Guarantees held-out test splits contain novel templates, ensuring honest evaluation metrics.

## ADR-010: Colab Training Provenance, Model Selection, and Production Artifact Promotion
- **Context**: Heavy ML training, large hyperparameter sweeps, and multi-gigabyte dataset processing exceed local environment constraints and are strictly restricted to Google Colab. A strict boundary must exist between lightweight sample/reference baseline artifacts (used for local API and pipeline unit tests) and verified production-trained artifacts.
- **Decision**:
  1. **Strict Colab Training Isolation**: All production ML training, full dataset downloading, and model fitting take place exclusively in Google Colab notebooks. Local machines perform inference, integration, and testing only.
  2. **Sample Baselines vs. Production Artifacts**: The `.joblib` models currently in `mail/models/` and `link/models/` represent deterministic reference artifacts generated on small sample datasets (`mail_normalized_v1_sample.csv` and `url_normalized_v1_sample.csv`) to enable local FastAPI and unit test execution. They are NOT the final full-dataset models.
  3. **Verified Model Selection Rationale**: Model selection balances validation performance against operational constraints (sub-millisecond latency, zero C++ runtime dependencies, native explainability, and calibrated posterior probabilities). Simpler linear/tree baselines are selected over marginal ensemble gains only when operational metrics warrant.
  4. **Strict URL Feature Parity**: Training pipelines and production inference must execute identical feature logic. In-memory heuristic features (`TLDLegitimateProb`, `URLCharProb`, `URLSimilarityIndex`) must remain strictly Zero-Fetch compliant with zero DNS or HTTP calls.
  5. **Artifact Promotion Gate**: Production artifacts will be promoted into the repository ONLY after:
     - Verified execution in Google Colab with actual download hashes and execution logs.
     - Held-out test evaluation with genuine confusion matrices and metrics.
     - Proven parity between training feature extraction and inference feature extraction.
     - Successful local model loading, inference consistency, latency benchmarks, and Docker config validation.
- **Status**: Full-scale training and production artifact promotion remain **PENDING** Colab execution. Current status is **READY FOR COLAB EXECUTION**.

