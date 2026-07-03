from app.database.collections import PROJECTS
from app.repositories.base_repository import BaseMongoRepository


class ProjectsRepository(BaseMongoRepository):
    collection_name = PROJECTS

    async def list_by_owner(self, owner_user_id: str, limit: int = 100) -> list[dict]:
        from app.utils.mongo import parse_object_id

        return await self.list(filters={"owner_user_id": parse_object_id(owner_user_id)}, limit=limit)
