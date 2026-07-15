from app.database.collections import SCAN_JOBS
from app.repositories.base_repository import BaseMongoRepository


class ScanJobsRepository(BaseMongoRepository):
    collection_name = SCAN_JOBS

    async def mark_queued(self, scan_job_id: str, task_id: str | None = None) -> dict | None:
        updates = {"status": "queued"}
        if task_id:
            updates["task_id"] = task_id
        return await self.update_by_id(scan_job_id, updates)

    async def update_progress(self, scan_job_id: str, progress: dict) -> dict | None:
        return await self.update_by_id(scan_job_id, {"progress": progress})

    async def list_recent_by_project(self, project_id: str, limit: int = 100) -> list[dict]:
        from app.utils.mongo import parse_object_id, serialize_document

        cursor = (
            self.collection.find({"project_id": parse_object_id(project_id)})
            .sort("created_at", -1)
            .limit(limit)
        )
        docs = await cursor.to_list(length=limit)
        return [serialize_document(doc) for doc in docs if doc]
