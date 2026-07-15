from app.scanners.base import ScanContext
from app.workers.celery_app import celery_app


class ScannerTaskQueue:
    task_name = "scanner.run"

    def enqueue(self, scanner_name: str, context: ScanContext) -> str:
        task = celery_app.send_task(
            self.task_name,
            kwargs={
                "scanner_name": scanner_name,
                "context": {
                    "scan_job_id": context.scan_job_id,
                    "project_id": context.project_id,
                    "cloud_account_id": context.cloud_account_id,
                    "provider": context.provider,
                    "account_identifier": context.account_identifier,
                    "region_scope": context.region_scope,
                    "metadata": context.metadata,
                },
            },
        )
        return task.id
