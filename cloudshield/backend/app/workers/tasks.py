import asyncio
from dataclasses import asdict

from app.scanners.base import ScanContext
from app.scanners.registry import get_scanner_manager
from app.workers.celery_app import celery_app


@celery_app.task(name="system.ping")
def system_ping_task() -> dict[str, str]:
    return {"status": "queued"}


@celery_app.task(name="scanner.run", bind=True, autoretry_for=(), max_retries=0)
def run_scanner_task(self, scanner_name: str, context: dict) -> dict:
    async def run() -> dict:
        manager = get_scanner_manager()
        summary = await manager.run_scan(scanner_name, ScanContext(**context))
        return asdict(summary)

    return asyncio.run(run())
