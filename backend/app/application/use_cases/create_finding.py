import uuid

from app.domain.entities.finding import Finding
from app.domain.repositories.finding_repository import FindingRepository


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
            metadata=metadata,
        )
        return await self.repository.create_finding(finding)
