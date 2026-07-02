from fastapi import APIRouter, Depends

from app.core.di import get_health_service
from app.schemas.health import HealthResponse
from app.services.health_service import HealthService

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
async def health(service: HealthService = Depends(get_health_service)) -> HealthResponse:
    return await service.get_health()
