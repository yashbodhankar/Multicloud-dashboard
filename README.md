# CloudShield - Multi-Cloud Security & Compliance Dashboard

CloudShield is an enterprise-grade security and compliance platform for multi-cloud environments. This repository contains a production-ready baseline architecture with modular backend services, a typed frontend, asynchronous job processing, observability, and secure-by-default runtime patterns.

## Tech Stack
- Backend: FastAPI (Python, async)
- Frontend: React + TypeScript + Tailwind CSS + Vite
- Database: MongoDB
- Cache/Queue: Redis
- Background Jobs: Celery
- Reverse Proxy: Nginx
- Monitoring: Prometheus + Grafana
- Auth: JWT + RBAC
- Cloud SDK: boto3
- Scanners: AWS Security Hub, S3 scanner, TruffleHog, OWASP ZAP (adapter stubs included)

## Architecture Summary
- Clean Architecture with clear boundaries:
  - `domain`: entities, repository interfaces, service interfaces
  - `application`: DTOs and use-cases
  - `infrastructure`: DB clients, repository implementations, external integrations, async tasks
  - `api`: FastAPI routing and HTTP contracts
- SOLID principles via dependency inversion and interface-driven design.
- Repository pattern for persistence isolation.
- Async-first FastAPI and Motor Mongo client.

## Quick Start
1. Copy environment template:
   - `cp .env.example .env` (or manually create `.env` on Windows)
2. Start services:
   - `docker compose up --build`
3. Endpoints:
   - API: http://localhost:8000/api/v1
   - API docs: http://localhost:8000/docs
   - Frontend: http://localhost:3000
   - Grafana: http://localhost:3001
   - Prometheus: http://localhost:9090
4. Optional demo data:
   - Windows: `.\scripts\seed_demo_data.ps1`
   - Bash: `./scripts/seed_demo_data.sh`

## Security Notes
- Do not commit real credentials.
- Use secrets manager in production (AWS Secrets Manager/Vault).
- Rotate JWT secrets and enforce short-lived access tokens.
- Scanner adapters are intentionally structured for extension with hardened runtime controls.

## Tests
- Backend unit tests: `pytest backend/tests/unit`

## Project Structure
See `docs/architecture.md` and `docs/database_design.md`.
