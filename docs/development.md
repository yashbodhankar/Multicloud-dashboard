# CloudShield Development Guide

## Active App

Use the root project:

```text
D:\Multicloud dashboard
```

The root `docker-compose.yml` starts `backend/`, `frontend/`, and `infra/`.

## Local Backend Checks

Install dependencies:

```powershell
python -m pip install -r backend\requirements.txt
```

Run tests:

```powershell
pytest backend/tests/unit
```

Run API locally without Docker:

```powershell
cd backend
$env:MONGODB_URI="mongodb://localhost:27018"
$env:REDIS_URL="redis://localhost:6379/0"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Local Frontend Checks

Install dependencies:

```powershell
cd frontend
npm install
```

Run dev server:

```powershell
npm run dev -- --host 0.0.0.0 --port 5173
```

Build:

```powershell
npm run build
```

## Docker Workflow

Rebuild and start:

```powershell
docker compose up --build -d
```

View status:

```powershell
docker compose ps
```

View logs:

```powershell
docker compose logs -f api
docker compose logs -f frontend
docker compose logs -f worker
```

Stop:

```powershell
docker compose down
```

## Real Data Only

There is no seed script and no dummy dashboard dataset.

Create a user in the UI, then connect real AWS or Google Cloud credentials. The backend will call provider APIs and reject credentials that cannot be used.

## Frontend API Routing

The frontend uses:

```text
VITE_API_BASE_URL=/api/v1
```

The root Nginx service and frontend container both proxy `/api/*` to the FastAPI container, so the app works from:

- `http://localhost`
- `http://localhost:3000`

## Development Scan Behavior

When `ENVIRONMENT=development`, scan dispatch runs inline as a fallback. Scans record scan history but do not generate synthetic findings.

## Generated Files

Ignored:
- `node_modules/`
- `dist/`
- `*.tsbuildinfo`
- Python caches
- `.env`

Do not commit real credentials or secrets.
