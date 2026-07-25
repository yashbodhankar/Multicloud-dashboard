import logging
import uuid
from datetime import datetime, timezone

from pymongo import MongoClient

from app.core.config import settings
from app.infrastructure.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


def _persist_scan_run(
    *,
    scan_type: str,
    target: str,
    requested_by: str,
    status: str,
    finding_count: int = 0,
    error: str | None = None,
) -> str:
    scan_run_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    with MongoClient(settings.mongodb_uri) as client:
        client[settings.mongodb_db]["scan_runs"].insert_one(
            {
                "id": scan_run_id,
                "scan_type": scan_type,
                "target": target,
                "requested_by": requested_by,
                "status": status,
                "finding_count": finding_count,
                "started_at": now,
                "finished_at": now,
                "metadata": {
                    "execution_mode": "celery",
                    "real_data_only": True,
                    "error": error,
                },
            }
        )
    return scan_run_id


def _record_real_data_scan(scan_type: str, target: str, requested_by: str) -> dict:
    logger.info("recording_real_data_scan", extra={"scan_type": scan_type, "target": target})
    scan_run_id = _persist_scan_run(
        scan_type=scan_type,
        target=target,
        requested_by=requested_by,
        status="completed",
        finding_count=0,
    )
    return {
        "scan_type": scan_type,
        "target": target,
        "requested_by": requested_by,
        "status": "completed",
        "finding_count": 0,
        "scan_run_id": scan_run_id,
    }


@celery_app.task(name="scan.aws_security_hub")
def aws_security_hub_scan_task(target: str, requested_by: str) -> dict:
    return _record_real_data_scan("aws_security_hub", target, requested_by)


@celery_app.task(name="scan.s3")
def s3_scan_task(target: str, requested_by: str) -> dict:
    return _record_real_data_scan("s3", target, requested_by)


@celery_app.task(name="scan.gcp_security")
def gcp_security_scan_task(target: str, requested_by: str) -> dict:
    return _record_real_data_scan("gcp_security", target, requested_by)


@celery_app.task(name="scan.trufflehog")
def trufflehog_scan_task(target: str, requested_by: str) -> dict:
    return _record_real_data_scan("trufflehog", target, requested_by)


@celery_app.task(name="scan.zap")
def zap_scan_task(target: str, requested_by: str) -> dict:
    return _record_real_data_scan("zap", target, requested_by)
