from pymongo import ASCENDING, DESCENDING, IndexModel

USERS = "users"
AUTH_TOKENS = "auth_tokens"
AUTH_EVENTS = "auth_events"
PROJECTS = "projects"
CLOUD_ACCOUNTS = "cloud_accounts"
SCAN_JOBS = "scan_jobs"
FINDINGS = "findings"
REPORTS = "reports"
ALERTS = "alerts"
AUDIT_LOGS = "audit_logs"

COLLECTION_VALIDATORS: dict[str, dict] = {
    USERS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "email",
                "name",
                "role",
                "status",
                "password_hash",
                "email_verified",
                "created_at",
                "updated_at",
            ],
            "properties": {
                "email": {"bsonType": "string", "description": "RFC5322 lowercase email"},
                "name": {"bsonType": "string"},
                "role": {"enum": ["admin", "security_analyst", "viewer"]},
                "status": {"enum": ["active", "disabled"]},
                "password_hash": {"bsonType": "string"},
                "email_verified": {"bsonType": "bool"},
                "email_verification_token_hash": {"bsonType": ["string", "null"]},
                "email_verification_token_expires_at": {"bsonType": ["date", "null"]},
                "password_reset_token_hash": {"bsonType": ["string", "null"]},
                "password_reset_token_expires_at": {"bsonType": ["date", "null"]},
                "project_ids": {"bsonType": ["array"], "items": {"bsonType": "objectId"}},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    AUTH_TOKENS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "user_id",
                "token_type",
                "token_hash",
                "expires_at",
                "revoked",
                "created_at",
                "updated_at",
            ],
            "properties": {
                "user_id": {"bsonType": "objectId"},
                "token_type": {"enum": ["refresh"]},
                "token_hash": {"bsonType": "string"},
                "expires_at": {"bsonType": "date"},
                "revoked": {"bsonType": "bool"},
                "rotated_from_token_id": {"bsonType": ["objectId", "null"]},
                "jti": {"bsonType": ["string", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    AUTH_EVENTS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["event_type", "email", "created_at", "updated_at"],
            "properties": {
                "event_type": {"bsonType": "string"},
                "user_id": {"bsonType": ["objectId", "null"]},
                "email": {"bsonType": "string"},
                "ip_address": {"bsonType": ["string", "null"]},
                "user_agent": {"bsonType": ["string", "null"]},
                "metadata": {"bsonType": ["object", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    PROJECTS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["name", "owner_user_id", "status", "created_at", "updated_at"],
            "properties": {
                "name": {"bsonType": "string"},
                "description": {"bsonType": ["string", "null"]},
                "owner_user_id": {"bsonType": "objectId"},
                "status": {"enum": ["active", "archived"]},
                "tags": {"bsonType": ["array"], "items": {"bsonType": "string"}},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    CLOUD_ACCOUNTS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "project_id",
                "provider",
                "account_identifier",
                "status",
                "created_at",
                "updated_at",
            ],
            "properties": {
                "project_id": {"bsonType": "objectId"},
                "provider": {"enum": ["aws", "azure", "gcp"]},
                "account_identifier": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "region_scope": {"bsonType": ["array"], "items": {"bsonType": "string"}},
                "status": {"enum": ["connected", "revoked", "error"]},
                "last_synced_at": {"bsonType": ["date", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    SCAN_JOBS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "project_id",
                "cloud_account_id",
                "scan_type",
                "status",
                "requested_by",
                "created_at",
                "updated_at",
            ],
            "properties": {
                "project_id": {"bsonType": "objectId"},
                "cloud_account_id": {"bsonType": "objectId"},
                "scan_type": {"bsonType": "string"},
                "scanner_name": {"bsonType": ["string", "null"]},
                "status": {"enum": ["queued", "running", "succeeded", "failed", "canceled"]},
                "requested_by": {"bsonType": "objectId"},
                "task_id": {"bsonType": ["string", "null"]},
                "attempt_count": {"bsonType": ["int", "long", "null"]},
                "max_attempts": {"bsonType": ["int", "long", "null"]},
                "findings_count": {"bsonType": ["int", "long", "null"]},
                "progress": {"bsonType": ["object", "null"]},
                "started_at": {"bsonType": ["date", "null"]},
                "completed_at": {"bsonType": ["date", "null"]},
                "error_message": {"bsonType": ["string", "null"]},
                "metadata": {"bsonType": ["object", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    FINDINGS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "project_id",
                "cloud_account_id",
                "scan_job_id",
                "resource_id",
                "severity",
                "status",
                "title",
                "created_at",
                "updated_at",
            ],
            "properties": {
                "project_id": {"bsonType": "objectId"},
                "cloud_account_id": {"bsonType": "objectId"},
                "scan_job_id": {"bsonType": "objectId"},
                "resource_id": {"bsonType": "string"},
                "title": {"bsonType": "string"},
                "description": {"bsonType": ["string", "null"]},
                "severity": {"enum": ["critical", "high", "medium", "low", "info"]},
                "status": {"enum": ["open", "acknowledged", "resolved", "suppressed"]},
                "source": {"bsonType": "string"},
                "first_seen_at": {"bsonType": ["date", "null"]},
                "last_seen_at": {"bsonType": ["date", "null"]},
                "metadata": {"bsonType": ["object", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    REPORTS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["project_id", "type", "status", "generated_by", "created_at", "updated_at"],
            "properties": {
                "project_id": {"bsonType": "objectId"},
                "type": {"enum": ["executive", "compliance", "technical"]},
                "status": {"enum": ["queued", "generating", "ready", "failed"]},
                "generated_by": {"bsonType": "objectId"},
                "storage_path": {"bsonType": ["string", "null"]},
                "summary": {"bsonType": ["object", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    ALERTS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["project_id", "finding_id", "rule", "status", "created_at", "updated_at"],
            "properties": {
                "project_id": {"bsonType": "objectId"},
                "finding_id": {"bsonType": "objectId"},
                "rule": {"bsonType": "string"},
                "channel": {"enum": ["email", "slack", "webhook"]},
                "status": {"enum": ["new", "sent", "failed", "acknowledged"]},
                "last_attempt_at": {"bsonType": ["date", "null"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
            },
        }
    },
    AUDIT_LOGS: {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["actor_user_id", "action", "entity", "entity_id", "created_at"],
            "properties": {
                "actor_user_id": {"bsonType": "objectId"},
                "action": {"bsonType": "string"},
                "entity": {"bsonType": "string"},
                "entity_id": {"bsonType": "objectId"},
                "metadata": {"bsonType": ["object", "null"]},
                "ip_address": {"bsonType": ["string", "null"]},
                "created_at": {"bsonType": "date"},
            },
        }
    },
}

COLLECTION_INDEXES: dict[str, list[IndexModel]] = {
    USERS: [
        IndexModel([("email", ASCENDING)], unique=True, name="uq_users_email"),
        IndexModel([("role", ASCENDING), ("status", ASCENDING)], name="idx_users_role_status"),
        IndexModel([("email_verification_token_hash", ASCENDING)], sparse=True, name="idx_users_verify_hash"),
        IndexModel([("password_reset_token_hash", ASCENDING)], sparse=True, name="idx_users_reset_hash"),
    ],
    AUTH_TOKENS: [
        IndexModel([("token_hash", ASCENDING)], unique=True, name="uq_auth_tokens_hash"),
        IndexModel([("user_id", ASCENDING), ("revoked", ASCENDING)], name="idx_auth_tokens_user_revoked"),
        IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0, name="ttl_auth_tokens_expires"),
    ],
    AUTH_EVENTS: [
        IndexModel([("email", ASCENDING), ("created_at", DESCENDING)], name="idx_auth_events_email_created"),
        IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], sparse=True, name="idx_auth_events_user_created"),
        IndexModel([("event_type", ASCENDING), ("created_at", DESCENDING)], name="idx_auth_events_type_created"),
    ],
    PROJECTS: [
        IndexModel([("owner_user_id", ASCENDING), ("status", ASCENDING)], name="idx_projects_owner_status"),
        IndexModel([("name", ASCENDING)], name="idx_projects_name"),
    ],
    CLOUD_ACCOUNTS: [
        IndexModel([("project_id", ASCENDING), ("provider", ASCENDING)], name="idx_accounts_project_provider"),
        IndexModel([("account_identifier", ASCENDING), ("provider", ASCENDING)], unique=True, name="uq_accounts_identifier_provider"),
    ],
    SCAN_JOBS: [
        IndexModel([("project_id", ASCENDING), ("created_at", DESCENDING)], name="idx_scanjobs_project_created"),
        IndexModel([("status", ASCENDING), ("created_at", DESCENDING)], name="idx_scanjobs_status_created"),
        IndexModel([("scanner_name", ASCENDING), ("status", ASCENDING)], name="idx_scanjobs_scanner_status"),
    ],
    FINDINGS: [
        IndexModel([("project_id", ASCENDING), ("severity", ASCENDING), ("status", ASCENDING)], name="idx_findings_project_severity_status"),
        IndexModel([("scan_job_id", ASCENDING)], name="idx_findings_scan_job"),
        IndexModel([("resource_id", ASCENDING), ("source", ASCENDING)], name="idx_findings_resource_source"),
    ],
    REPORTS: [
        IndexModel([("project_id", ASCENDING), ("created_at", DESCENDING)], name="idx_reports_project_created"),
        IndexModel([("status", ASCENDING)], name="idx_reports_status"),
    ],
    ALERTS: [
        IndexModel([("project_id", ASCENDING), ("status", ASCENDING)], name="idx_alerts_project_status"),
        IndexModel([("finding_id", ASCENDING)], name="idx_alerts_finding"),
    ],
    AUDIT_LOGS: [
        IndexModel([("actor_user_id", ASCENDING), ("created_at", DESCENDING)], name="idx_audit_actor_created"),
        IndexModel([("entity", ASCENDING), ("entity_id", ASCENDING), ("created_at", DESCENDING)], name="idx_audit_entity_created"),
    ],
}
