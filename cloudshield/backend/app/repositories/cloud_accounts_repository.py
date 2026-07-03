from app.database.collections import CLOUD_ACCOUNTS
from app.repositories.base_repository import BaseMongoRepository


class CloudAccountsRepository(BaseMongoRepository):
    collection_name = CLOUD_ACCOUNTS

    async def list_by_project(self, project_id: str, limit: int = 100) -> list[dict]:
        from app.utils.mongo import parse_object_id

        return await self.list(filters={"project_id": parse_object_id(project_id)}, limit=limit)
