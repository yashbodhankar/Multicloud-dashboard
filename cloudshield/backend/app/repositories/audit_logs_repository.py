from app.database.collections import AUDIT_LOGS
from app.repositories.base_repository import BaseMongoRepository


class AuditLogsRepository(BaseMongoRepository):
    collection_name = AUDIT_LOGS

    async def list_for_entity(self, entity: str, entity_id: str, limit: int = 200) -> list[dict]:
        from app.utils.mongo import parse_object_id

        return await self.list(
            filters={"entity": entity, "entity_id": parse_object_id(entity_id)},
            limit=limit,
        )
