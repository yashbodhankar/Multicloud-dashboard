from app.domain.repositories.finding_repository import FindingRepository


class ListFindingsUseCase:
    def __init__(self, repository: FindingRepository) -> None:
        self.repository = repository

    async def execute(self, limit: int = 100):
        return await self.repository.list_findings(limit=limit)
