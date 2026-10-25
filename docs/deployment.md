# Deployment Architecture & Operations Guide

## Docker Compose Production Setup
The entire multi-tier system deploys cleanly via Docker Compose:

```bash
docker compose up -d --build
```

### Services & Port Allocation
| Service | Container Name | Host Port | Internal Network | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend** | `phish_frontend` | `3000` | `app_network` | Nginx serving compiled React + Vite bundle |
| **Backend** | `phish_backend` | `8000` | `app_network`, `internal_ml_network` | Laravel API Gateway & rate limiting |
| **ML Service** | `phish_ml_service` | *None* | `internal_ml_network` (isolated) | Uvicorn/FastAPI internal ML inference |
| **Database** | `phish_mysql` | `3306` | `app_network` | MySQL 8.0 scan history database |

## Network Security Boundary
- The `internal_ml_network` is an internal Docker bridge. The `ml_service` container has no port mapped to the public Internet or host machine.
- Only the `backend` container can communicate with `ml_service:8001`.
- The MySQL container is placed on `app_network` for backend migrations and queries.

## Security Checklist Before Production
- Set `APP_ENV=production` and `APP_DEBUG=false`.
- Generate strong, random passwords for `DB_PASSWORD` and `DB_ROOT_PASSWORD`.
- Restrict frontend CORS settings in Laravel to the specific frontend domain.
- Ensure `.env` is never committed to Git.
