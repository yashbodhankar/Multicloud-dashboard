from app.repositories.health_repository import HealthRepository
from app.schemas.health import HealthResponse


class HealthService:
    def __init__(self, repository: HealthRepository) -> None:
        self.repository = repository

    async def get_health(self) -> HealthResponse:
        checks = await self.repository.probe_dependencies()
        status = "ok" if all(checks.values()) else "degraded"
        return HealthResponse(status=status, checks=checks)
