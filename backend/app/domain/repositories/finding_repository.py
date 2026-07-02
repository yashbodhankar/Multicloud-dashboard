from abc import ABC, abstractmethod

from app.domain.entities.finding import Finding


class FindingRepository(ABC):
    @abstractmethod
    async def list_findings(self, limit: int = 100) -> list[Finding]:
        raise NotImplementedError

    @abstractmethod
    async def create_finding(self, finding: Finding) -> Finding:
        raise NotImplementedError
