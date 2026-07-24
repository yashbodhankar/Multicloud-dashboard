from app.domain.repositories.finding_repository import FindingRepository
from app.domain.services.risk_engine import RiskEngine, RiskSummary


class SummarizeRiskUseCase:
    def __init__(self, repository: FindingRepository, risk_engine: RiskEngine) -> None:
        self.repository = repository
        self.risk_engine = risk_engine

    async def execute(self, limit: int = 500) -> RiskSummary:
        findings = await self.repository.list_findings(limit=limit)
        return self.risk_engine.summarize(findings)
