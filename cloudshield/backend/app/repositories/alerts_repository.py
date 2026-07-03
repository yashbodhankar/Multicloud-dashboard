from app.database.collections import ALERTS
from app.repositories.base_repository import BaseMongoRepository


class AlertsRepository(BaseMongoRepository):
    collection_name = ALERTS

    async def list_unacknowledged(self, project_id: str, limit: int = 100) -> list[dict]:
        from app.utils.mongo import parse_object_id

        return await self.list(
            filters={"project_id": parse_object_id(project_id), "status": {"$in": ["new", "failed"]}},
            limit=limit,
        )
