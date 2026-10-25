# Cybersecurity & System Security Architecture

**Document Version**: 1.0.0-phase3  
**Status**: Enforced & Verified  

---

## 1. Zero-Fetch URL Analysis Policy (Strict SSRF & Malware Prevention)

The system enforces a non-negotiable **Zero-Fetch URL Policy** for all link evaluation workflows:

### Threat Model & Rationale
When inspecting user-submitted or unknown URLs, traditional inspection systems often make outbound HTTP requests, perform DNS lookups, or follow redirects. In an adversarial context, this introduces severe security risks:
1. **Server-Side Request Forgery (SSRF)**: Attackers submitting cloud metadata endpoints (`http://169.254.169.254/latest/meta-data`) or internal microservice endpoints to pivot through the internal network.
2. **Drive-by Malware & Exploit Delivery**: Visiting hostile websites exposes the server to browser or HTTP client memory corruption exploits.
3. **Attacker Notification**: Resolving DNS queries or requesting URLs informs attackers that their attack has reached an automated security sandbox, enabling evasion or victim tracking.

### Implementation & Hardening
- **Pure Lexical Analysis**: URL classification is performed purely in-memory using statistical, structural, and character-level properties extracted from the URL string.
- **Forbidden Network Primitives**:
  - Outbound HTTP/HTTPS requests to the target URL: **BLOCKED**.
  - DNS address resolution for submitted domain: **BLOCKED**.
  - WHOIS queries and remote reputation lookups: **BLOCKED**.
  - Remote content fetching and link preview unfurling: **BLOCKED**.
- **Container Isolation**: In Docker deployments, `ml_service` is isolated on `internal_ml_network` with `internal: true`, preventing outbound internet routing.
- **Verification**: Verified by automated test suite `ml_service/tests/test_security_zero_fetch.py`, which patches network socket connectors and DNS lookups, guaranteeing 100% offline inference.

---

## 2. Email Privacy & Safe Processing Policy

### Threat Model & Rationale
Phishing emails frequently contain sensitive corporate communications, credentials, or malicious HTML/JavaScript payloads. Storing raw emails or executing untrusted HTML creates privacy violations and Cross-Site Scripting (XSS) risks.

### Implementation Controls
1. **Zero Storage of Raw Email Content**:
   - Neither MySQL database nor local disk stores complete email bodies, subject lines, or raw HTML.
   - Only a cryptographic **SHA-256 hash** (`input_hash`) is persisted in `scan_records` alongside anonymized model metadata (predicted label, probability score, risk band, extracted hyperlinks count).
2. **Safe Preprocessing & XSS Elimination**:
   - `EmailCleaner` utilizes `BeautifulSoup` to parse HTML trees and forcibly deconstructs all `<script>`, `<style>`, and `<noscript>` elements before text extraction.
   - HTML entities are decoded to plain text; raw HTML is never passed to frontend components or rendered as HTML elements.
3. **Log Sanitization**:
   - Application loggers (Laravel `Log::error`, FastAPI `logger.error`) strictly log exception types and generic metadata without printing submitted email text or passwords.
4. **Link De-fanging**:
   - Hyperlinks extracted from email bodies are rendered in the React interface as inert, non-clickable plain text (`div` with user-selectable styling), preventing accidental click-throughs.

---

## 3. Application & Microservice Boundary Hardening

### Inter-Service Communication
- **Strict Prohibition of Shell Execution**: The Laravel API Gateway communicates with the FastAPI microservice exclusively via configured HTTP JSON requests over private networking. Calling Python via PHP `exec()`, `shell_exec()`, `system()`, or `passthru()` is strictly forbidden.
- **Read-Only Model Mounts**: Model weights (`.joblib`, `.json`) are mounted into containers as read-only volumes (`:ro`), preventing runtime tampering or persistence modification.
- **Rate Limiting**: Public API routes are throttled (`throttle:60,1`) to mitigate scraping, brute-force inference, and Denial of Service (DoS).
- **Graceful Fail-Closed Behavior**: If an ML model is unready or fails to evaluate, endpoints return HTTP 503 Service Unavailable rather than false negatives or unhandled 500 stack traces.
