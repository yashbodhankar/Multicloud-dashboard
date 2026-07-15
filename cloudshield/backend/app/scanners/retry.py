import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TypeVar

from app.scanners.errors import ScannerRetryableError

T = TypeVar("T")


@dataclass(slots=True)
class RetryPolicy:
    max_attempts: int = 3
    backoff_seconds: float = 1.0
    retryable_exceptions: tuple[type[Exception], ...] = (ScannerRetryableError,)

    async def run(
        self,
        operation: Callable[[int], Awaitable[T]],
        on_retry: Callable[[int, Exception], Awaitable[None]] | None = None,
    ) -> T:
        last_error: Exception | None = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                return await operation(attempt)
            except self.retryable_exceptions as exc:
                last_error = exc
                if attempt == self.max_attempts:
                    break
                if on_retry is not None:
                    await on_retry(attempt, exc)
                await asyncio.sleep(self.backoff_seconds * attempt)
        raise last_error or ScannerRetryableError("Scanner retry failed")
