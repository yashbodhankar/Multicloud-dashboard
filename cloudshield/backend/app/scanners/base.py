from abc import ABC, abstractmethod


class Scanner(ABC):
    @abstractmethod
    async def scan(self, target: str) -> dict:
        raise NotImplementedError
