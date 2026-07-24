from datetime import timezone

from app.domain.entities.finding import Finding
from app.domain.repositories.finding_repository import FindingRepository
from app.domain.services.risk_engine import RiskEngine
from app.infrastructure.db.mongo import get_database


class MongoFindingRepository(FindingRepository):
    def __init__(self) -> None:
        self.collection = get_database()["findings"]

    async def list_findings(self, limit: int = 100) -> list[Finding]:
        cursor = self.collection.find().sort("created_at", -1).limit(limit)
        docs = await cursor.to_list(length=limit)
        findings: list[Finding] = []
        for doc in docs:
            created_at = doc["created_at"]
            findings.append(
                Finding(
                    id=doc["id"],
                    cloud_provider=doc["cloud_provider"],
                    account_id=doc["account_id"],
                    severity=doc["severity"],
                    title=doc["title"],
                    description=doc["description"],
                    source=doc["source"],
                    resource=doc.get("resource", doc.get("metadata", {}).get("resource", "unknown")),
                    category=doc.get("category", "security"),
                    recommendation=doc.get(
                        "recommendation",
                        "Review the finding and apply the recommended control.",
                    ),
                    compliance_mapping=doc.get("compliance_mapping", []),
                    status=doc.get("status", "open"),
                    remediation_state=doc.get("remediation_state", "not_started"),
                    risk_score=doc.get("risk_score", 0),
                    metadata=doc.get("metadata", {}),
                    created_at=created_at.astimezone(timezone.utc),
                )
            )
        return findings

    async def create_finding(self, finding: Finding) -> Finding:
        if finding.risk_score == 0:
            finding.risk_score = RiskEngine().score_finding(finding)

        await self.collection.insert_one(
            {
                "id": finding.id,
                "cloud_provider": finding.cloud_provider,
                "account_id": finding.account_id,
                "severity": finding.severity,
                "title": finding.title,
                "description": finding.description,
                "source": finding.source,
                "resource": finding.resource,
                "category": finding.category,
                "recommendation": finding.recommendation,
                "compliance_mapping": finding.compliance_mapping,
                "status": finding.status,
                "remediation_state": finding.remediation_state,
                "risk_score": finding.risk_score,
                "metadata": finding.metadata,
                "created_at": finding.created_at,
            }
        )
        return finding
