# CloudShield Monorepo Foundation

This repository provides the production-ready foundation for CloudShield using clean architecture and modular boundaries. Business logic is intentionally excluded.

## Monorepo Layout
- backend: FastAPI async service foundation
- frontend: React + TypeScript + Tailwind app foundation
- infrastructure: service configs for observability and reverse proxy
- docker: container build definitions
- docs: architecture and startup documents
- scripts: developer utility scripts
- .github: CI and collaboration templates

## Stack
- Backend: FastAPI, Python 3.12
- Frontend: React, TypeScript, Tailwind, React Router, Axios, Zustand
- Infra: MongoDB, Redis, Celery, Prometheus, Grafana, Nginx

## Quick Start
See docs/startup-guide.md
