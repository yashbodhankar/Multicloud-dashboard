import uuid

from app.domain.entities.finding import Finding
from app.domain.repositories.finding_repository import FindingRepository
from app.domain.services.risk_engine import RiskEngine


class CreateFindingUseCase:
    def __init__(self, repository: FindingRepository) -> None:
        self.repository = repository

    async def execute(
        self,
        cloud_provider: str,
        account_id: str,
        severity: str,
        title: str,
        description: str,
        source: str,
        resource: str,
        category: str,
        recommendation: str,
        compliance_mapping: list[str],
        remediation_state: str,
        metadata: dict,
    ) -> Finding:
        finding = Finding(
            id=str(uuid.uuid4()),
            cloud_provider=cloud_provider,
            account_id=account_id,
            severity=severity,
            title=title,
            description=description,
            source=source,
            resource=resource,
            category=category,
            recommendation=recommendation,
            compliance_mapping=compliance_mapping,
            remediation_state=remediation_state,
            metadata=metadata,
        )
        finding.risk_score = RiskEngine().score_finding(finding)
        return await self.repository.create_finding(finding)
