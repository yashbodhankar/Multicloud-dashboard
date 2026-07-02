from functools import lru_cache

from app.config.settings import Settings, get_settings
from app.repositories.health_repository import HealthRepository
from app.services.health_service import HealthService


@lru_cache
def get_app_settings() -> Settings:
    return get_settings()


def get_health_repository() -> HealthRepository:
    return HealthRepository()


def get_health_service() -> HealthService:
    return HealthService(repository=get_health_repository())
