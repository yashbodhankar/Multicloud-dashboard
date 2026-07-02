# Startup Guide

## Prerequisites
- Docker Desktop (with Compose)
- Python 3.12 (for local backend dev)
- Node.js 22+ (for local frontend dev)

## 1) Configure Environment
1. Copy environment file:
   - Windows PowerShell: Copy-Item .env.example .env
   - Bash: cp .env.example .env
2. Adjust any local overrides.

## 2) Start Full Stack (Docker)
1. From repository root, run:
   - docker compose up --build
2. Services:
   - Nginx: http://localhost:80
   - Backend API docs: http://localhost/docs
   - Frontend direct: http://localhost:3000
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3001

## 3) Optional Local Development
### Backend
1. cd backend
2. pip install -r requirements.txt
3. uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

### Frontend
1. cd frontend
2. npm install
3. npm run dev

## 4) Quality Gates
### Backend
- ruff check app tests
- black --check app tests
- mypy app
- pytest

### Frontend
- npm run lint
- npm run build

## 5) Bootstrap Scripts
- scripts/bootstrap.ps1
- scripts/bootstrap.sh
