# CloudShield Architecture

CloudShield is a FastAPI + React multi-cloud security dashboard. The root project is the active app started by `docker-compose.yml`.

## Runtime Topology

- `nginx`: edge reverse proxy on `http://localhost`.
- `frontend`: React/Vite static build served by Nginx on `http://localhost:3000`.
- `api`: FastAPI service on `http://localhost:8000`.
- `mongo`: MongoDB on container port `27017`, host port `27018`.
- `redis`: Redis for Celery broker/result backend.
- `worker`: Celery worker for scan tasks.
- `beat`: Celery beat process reserved for scheduled jobs.
- `prometheus`: metrics at `http://localhost:9090`.
- `grafana`: dashboards at `http://localhost:3001`.

Both root Nginx and the frontend container proxy `/api/*` to the API service, so the frontend works from `http://localhost` and `http://localhost:3000`.

## Backend Layers

The backend follows a clean architecture layout:

- `app/api`: FastAPI routers, auth dependencies, RBAC checks, HTTP response mapping.
- `app/application`: DTOs and use-case orchestration.
- `app/domain`: core entities, repository interfaces, scanner service interfaces, risk engine.
- `app/infrastructure`: Mongo repositories, scanner dispatch, Celery tasks, cloud inventory adapters, database clients.
- `app/core`: settings, logging, token/password security.

The API layer depends on application services and infrastructure factories. Domain code stays independent from FastAPI, Mongo, and Celery.

## Main User Flow

1. User signs in or registers a new workspace.
2. Backend issues a JWT with a role claim.
3. User saves cloud preferences and subscription settings.
4. User connects AWS or Google Cloud account details.
5. Backend masks credential identifiers and stores dashboard-ready inventory summaries.
6. Dashboard loads profile, subscription, cloud accounts, findings, risk summary, compliance summary, and scan history.
7. User triggers scans or syncs cloud account inventory.
8. Findings can be triaged by changing status.
9. Reports can be exported as CSV or JSON.

## Auth And RBAC

Registered users are persisted in MongoDB with PBKDF2 password hashes.
The first registered user becomes admin. Later registered users become analysts.
No demo users are enabled.

Roles:
- `admin`: manage cloud accounts, findings, scans, preferences, subscriptions.
- `analyst`: manage scans, preferences, subscriptions, and findings.
- `viewer`: read-only dashboard and reports.

## Scan Execution

Supported scan types:
- `aws_security_hub`
- `gcp_security`
- `s3`
- `trufflehog`
- `zap`

In development, scan dispatch can run inline to keep the dashboard usable even if Celery is unavailable. Scans do not generate synthetic findings; findings must come from real integrations or manual analyst creation.

## Observability

FastAPI metrics are exposed for Prometheus. Grafana is provisioned from `infra/grafana`.

## Production Hardening Checklist

- Replace local auth with OIDC/SAML.
- Store cloud secrets in AWS Secrets Manager, Vault, or equivalent.
- Encrypt sensitive fields at rest.
- Add tenant isolation if serving multiple organizations.
- Enforce TLS and secure cookies.
- Expand real cloud SDK integrations for deeper security findings.
- Add audit log persistence for all management actions.
