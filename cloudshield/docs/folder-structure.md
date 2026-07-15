# Folder Structure Guide

## Root
- backend: FastAPI service and core architecture layers.
- frontend: web application scaffold.
- infrastructure: environment and runtime tooling configs.
- docker: build recipes for containerized services.
- docs: architecture and operational documentation.
- scripts: local bootstrap/automation scripts.
- .github: CI/CD and collaboration standards.

## backend
- app/main.py: FastAPI bootstrap.
- app/api: API routes and versioning.
- app/auth: JWT creation/validation and authentication helpers.
- app/middleware: request context and JWT route protection.
- app/repositories: Mongo repositories for users, auth tokens, audit events, and domain records.
- app/scanners: scanner base class, manager, queue, retry, normalization, progress, and health framework.
- app/services: auth, token, password, health, reporting, and scanner services.
- app/schemas: Pydantic API contracts.
- app/core: settings, DI, logging, shared concerns.
- app/domain: enterprise domain model and interfaces.
- app/application: use-case and orchestration layer.
- app/infrastructure: adapter layer for Mongo, Redis, Celery, SDKs.
- tests: backend tests.

## frontend
- src/app: app shell.
- src/routes: route definitions.
- src/services: API clients.
- src/store: global state.
- src/components: reusable UI units.
- src/pages: page-level composition.

## infrastructure
- reverse-proxy/nginx: Nginx runtime config.
- monitoring/prometheus: scrape and metric config.
- monitoring/grafana: datasource/dashboard provisioning.

## docker
- backend/Dockerfile: backend image build.
- frontend/Dockerfile: frontend image build.
