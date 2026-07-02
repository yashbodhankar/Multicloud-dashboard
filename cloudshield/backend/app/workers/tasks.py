from app.workers.celery_app import celery_app


@celery_app.task(name="system.ping")
def system_ping_task() -> dict[str, str]:
    return {"status": "queued"}
