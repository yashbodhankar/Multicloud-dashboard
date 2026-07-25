from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.middleware import SecurityHeadersMiddleware
from app.infrastructure.db.mongo import close_mongo_client, create_indexes

configure_logging()


def validate_runtime_security() -> None:
    if settings.is_production:
        if settings.jwt_secret in {"change_me", "change_me_in_production"}:
            raise RuntimeError("JWT_SECRET must be changed in production")
        if not settings.credential_encryption_key:
            raise RuntimeError("CREDENTIAL_ENCRYPTION_KEY is required in production")


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_runtime_security()
    await create_indexes()
    yield
    close_mongo_client()


app = FastAPI(
    title=settings.project_name,
    version="1.0.0",
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(api_router, prefix="/api/v1")

Instrumentator().instrument(app).expose(app, include_in_schema=False)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
