import logging

from app.infrastructure.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="scan.aws_security_hub")
def aws_security_hub_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_security_hub_scan", extra={"target": target, "requested_by": requested_by})
    return {
        "scan_type": "aws_security_hub",
        "target": target,
        "requested_by": requested_by,
        "status": "queued",
    }


@celery_app.task(name="scan.s3")
def s3_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_s3_scan", extra={"target": target, "requested_by": requested_by})
    return {
        "scan_type": "s3",
        "target": target,
        "requested_by": requested_by,
        "status": "queued",
    }


@celery_app.task(name="scan.trufflehog")
def trufflehog_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_trufflehog_scan", extra={"target": target, "requested_by": requested_by})
    return {
        "scan_type": "trufflehog",
        "target": target,
        "requested_by": requested_by,
        "status": "queued",
    }


@celery_app.task(name="scan.zap")
def zap_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_zap_scan", extra={"target": target, "requested_by": requested_by})
    return {
        "scan_type": "zap",
        "target": target,
        "requested_by": requested_by,
        "status": "queued",
    }
