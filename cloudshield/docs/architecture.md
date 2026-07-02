# CloudShield Foundation Architecture

## Principles
- Clean Architecture boundaries (domain, application, infrastructure, interface)
- Dependency Injection for infrastructure resources
- Async-first API design
- Strict environment-based configuration
- Modular monorepo layout for independent scaling

## Backend Foundation
- FastAPI application with API versioning: /api/v1
- Layer placeholders:
  - domain: core models and interfaces
  - application: use-cases and orchestration
  - infrastructure: external adapters (DB, queue, SDKs)
  - api: transport layer
- DI entry point for Mongo client lifecycle in core/di.py
- Structured logging via JSON formatter

## Frontend Foundation
- React + TypeScript + Vite
- React Router for route orchestration
- Axios service client bootstrap
- Zustand store bootstrap for state management
- Tailwind for design system styling

## Infrastructure Foundation
- MongoDB for persistence
- Redis for cache and broker backend
- Celery worker process for background orchestration
- Prometheus + Grafana for observability
- Nginx reverse proxy entrypoint
