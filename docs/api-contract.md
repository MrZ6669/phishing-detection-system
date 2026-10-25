# API Contract Specification

This document defines the formal HTTP contracts exposed by the Laravel Public API Gateway and the internal FastAPI inference microservice.

---

## 1. Public API (Laravel Gateway)

### 1.1 Health Check
- **Endpoint**: `GET /api/health`
- **Rate Limit**: Unthrottled
- **Response**: `200 OK`
```json
{
  "status": "ok",
  "database": "ok",
  "ml_service": {
    "status": "healthy",
    "version": "1.0.0-phase2",
    "models_loaded": {
      "mail_model": true,
      "link_model": true
    }
  },
  "timestamp": "2026-10-07T18:00:00Z"
}

```

---

### 1.2 Predict Email Phishing
- **Endpoint**: `POST /api/predict/email`
- **Rate Limit**: 60 requests / minute per client IP
- **Request Headers**:
  - `Content-Type: application/json`
  - `Accept: application/json`
- **Request Body**:
```json
{
  "subject": "Urgent: Verify your account credentials",
  "body": "Dear user, your account has been flagged. Please click http://phish-site.com/verify to restore access.",
  "sender": "security-alert@suspicious-bank.com"
}
```
- **Validation Rules**:
  - `subject`: optional string, max 5,000 characters
  - `body`: required string, min 1 character, max 100,000 characters
  - `sender`: optional string, valid email format or address string, max 320 characters

- **Response Body**: `200 OK`
```json
{
  "label": "phishing",
  "score": 0.885,
  "level": "high",
  "reasons": [
    "Email text patterns correlate with known phishing heuristics.",
    "Suspicious urgency keywords detected in email body.",
    "Discrepancy detected between sender address domain and embedded URLs."
  ],
  "extracted_urls": [
    "http://phish-site.com/verify"
  ],
  "is_mock": false
}
```

---

### 1.3 Predict Link / URL Phishing
- **Endpoint**: `POST /api/predict/url`
- **Rate Limit**: 60 requests / minute per client IP
- **Request Headers**:
  - `Content-Type: application/json`
  - `Accept: application/json`
- **Request Body**:
```json
{
  "url": "http://192.168.1.50/banking/login"
}
```
- **Validation Rules**:
  - `url`: required string, min 3 characters, max 4,096 characters

- **Response Body**: `200 OK`
```json
{
  "label": "phishing",
  "score": 0.92,
  "level": "high",
  "reasons": [
    "URL uses an IP address instead of a recognized domain name.",
    "URL contains high-risk credentials or security keywords."
  ],
  "is_mock": false
}
```

---

## 2. Risk Level Thresholds
Probabilities map to risk levels:
- **Low**: Score < 0.50 (Classified as `legitimate`)
- **Medium**: 0.50 <= Score < 0.85 (Classified as `phishing` / `suspicious`)
- **High**: Score >= 0.85 (Classified as `phishing`)
