from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.api.router import api_router
from app.config.constants import PUBLIC_PATHS
from app.config.settings import settings
from app.core.handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.database.init_db import ensure_collections
from app.database.mongo import get_mongo_client
from app.middleware.jwt_middleware import JWTMiddleware
from app.middleware.request_context import RequestContextMiddleware

setup_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    await ensure_collections(get_mongo_client().get_default_database())
    yield

app = FastAPI(
    title=settings.project_name,
    version=settings.api_version,
    openapi_url=f"{settings.api_prefix}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(JWTMiddleware, public_paths=PUBLIC_PATHS)

register_exception_handlers(app)

app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/metrics", include_in_schema=False)
async def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
