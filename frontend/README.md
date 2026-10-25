# React + Vite Frontend

User interface for the Phishing Email & Link Detection System.

## Architectural Constraints
- **Direct ML Communication Forbidden**: The frontend strictly sends scan requests to the public Laravel API (`http://localhost:8000/api`) and never communicates directly with the internal FastAPI microservice.
- **XSS & Remote Scripting Mitigation**: Submitted email contents are handled in plain text and never rendered as raw unescaped HTML DOM trees.

## Local Development
```bash
npm install
npm run dev
```
