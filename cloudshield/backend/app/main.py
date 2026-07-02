from fastapi import FastAPI

from app.api.router import api_router
from app.config.constants import PUBLIC_PATHS
from app.config.settings import settings
from app.core.handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.middleware.jwt_middleware import JWTMiddleware
from app.middleware.request_context import RequestContextMiddleware

setup_logging()

app = FastAPI(
    title=settings.project_name,
    version=settings.api_version,
    openapi_url=f"{settings.api_prefix}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(JWTMiddleware, public_paths=PUBLIC_PATHS)

register_exception_handlers(app)

app.include_router(api_router, prefix=settings.api_prefix)
