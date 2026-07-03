from app.database.collections import FINDINGS
from app.repositories.base_repository import BaseMongoRepository


class FindingsRepository(BaseMongoRepository):
    collection_name = FINDINGS

    async def list_open_by_project(self, project_id: str, limit: int = 100) -> list[dict]:
        from app.utils.mongo import parse_object_id

        return await self.list(
            filters={"project_id": parse_object_id(project_id), "status": "open"},
            limit=limit,
        )
