from app.database.collections import SCAN_JOBS
from app.repositories.base_repository import BaseMongoRepository


class ScanJobsRepository(BaseMongoRepository):
    collection_name = SCAN_JOBS

    async def list_recent_by_project(self, project_id: str, limit: int = 100) -> list[dict]:
        from app.utils.mongo import parse_object_id, serialize_document

        cursor = (
            self.collection.find({"project_id": parse_object_id(project_id)})
            .sort("created_at", -1)
            .limit(limit)
        )
        docs = await cursor.to_list(length=limit)
        return [serialize_document(doc) for doc in docs if doc]
