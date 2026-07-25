# CloudShield - Multi-Cloud Security & Compliance Dashboard

CloudShield is a local multi-cloud security dashboard for managing users, cloud preferences, AWS and Google Cloud account connections, security findings, scans, compliance summaries, reports, and subscriptions.

The active application is the root project:
- Backend: `backend/`
- Frontend: `frontend/`
- Infrastructure: `infra/`
- Docker Compose: `docker-compose.yml`

The nested `cloudshield/` folder is a separate scaffold and is not the app started by the root Docker Compose file.

## Features
- Create a new workspace user or sign in with a registered user.
- Save cloud preferences and masked API keys.
- Connect AWS and Google Cloud accounts.
- Sync cloud inventory into the dashboard.
- Trigger scan runs without generating synthetic findings.
- View and update security findings.
- Review compliance mappings and export reports.
- Manage subscription plan, seats, and billing cycle.
- Run with MongoDB, Redis, Celery, Nginx, Prometheus, and Grafana.

## Quick Start
1. Make sure Docker Desktop is running.
2. Create `.env` if it does not exist:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Start or rebuild the full stack:
   ```powershell
   docker compose up --build -d
   ```
4. Open:
   - Frontend: http://localhost:3000
   - API docs: http://localhost:8000/docs
   - API base: http://localhost:8000/api/v1
   - Grafana: http://localhost:3001
   - Prometheus: http://localhost:9090

## Common Commands
```powershell
docker compose ps
docker compose logs -f api
docker compose logs -f frontend
docker compose down
pytest backend/tests/unit
cd frontend; npm run build
```

## Documentation
- Startup guide: `START_PROJECT.txt`
- Architecture: `docs/architecture.md`
- Database design: `docs/database_design.md`
- API reference: `docs/api_reference.md`
- Development guide: `docs/development.md`

## Security Notes
- Do not commit credentials, passwords, API keys, service-account JSON, or cloud secrets.
- Cloud account sync uses real provider credentials and fails if the provider API cannot be reached.
- Replace local auth with enterprise OIDC/SAML before production use.
- Use a proper secrets manager in production.
