from datetime import timezone

from app.domain.entities.finding import Finding
from app.domain.repositories.finding_repository import FindingRepository
from app.infrastructure.db.mongo import get_database


class MongoFindingRepository(FindingRepository):
    def __init__(self) -> None:
        self.collection = get_database()["findings"]

    async def list_findings(self, limit: int = 100) -> list[Finding]:
        cursor = self.collection.find().sort("created_at", -1).limit(limit)
        docs = await cursor.to_list(length=limit)
        findings: list[Finding] = []
        for doc in docs:
            findings.append(
                Finding(
                    id=doc["id"],
                    cloud_provider=doc["cloud_provider"],
                    account_id=doc["account_id"],
                    severity=doc["severity"],
                    title=doc["title"],
                    description=doc["description"],
                    source=doc["source"],
                    status=doc.get("status", "open"),
                    metadata=doc.get("metadata", {}),
                    created_at=doc["created_at"].astimezone(timezone.utc),
                )
            )
        return findings

    async def create_finding(self, finding: Finding) -> Finding:
        await self.collection.insert_one(
            {
                "id": finding.id,
                "cloud_provider": finding.cloud_provider,
                "account_id": finding.account_id,
                "severity": finding.severity,
                "title": finding.title,
                "description": finding.description,
                "source": finding.source,
                "status": finding.status,
                "metadata": finding.metadata,
                "created_at": finding.created_at,
            }
        )
        return finding
