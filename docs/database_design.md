# CloudShield Database Design (MongoDB)

## Design Principles
- Collections optimized for security event ingestion and dashboard read paths.
- Immutable event history where applicable.
- Indexed by tenant/account/source/severity/time for operational triage.
- Schema validation recommended in production for stricter contracts.

## Primary Collections

### 1. `findings`
Represents normalized security findings from scanners and cloud-native services.

Document shape:
```json
{
  "_id": "ObjectId",
  "id": "uuid",
  "cloud_provider": "aws|azure|gcp|onprem",
  "account_id": "string",
  "severity": "critical|high|medium|low|info",
  "title": "string",
  "description": "string",
  "source": "security_hub|s3|trufflehog|zap|custom",
  "status": "open|acknowledged|resolved|suppressed",
  "metadata": { "key": "value" },
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```

Indexes:
- `{ id: 1 }` unique
- `{ account_id: 1, created_at: -1 }`
- `{ severity: 1, status: 1, created_at: -1 }`
- `{ source: 1, created_at: -1 }`

### 2. `scan_jobs`
Tracks requested and executed scan jobs.

Document shape:
```json
{
  "_id": "ObjectId",
  "task_id": "celery_task_id",
  "scan_type": "aws_security_hub|s3|trufflehog|zap",
  "target": "string",
  "requested_by": "user_id",
  "status": "queued|running|success|failed",
  "started_at": "ISODate",
  "finished_at": "ISODate",
  "error": "string|null",
  "summary": { "key": "value" }
}
```

Indexes:
- `{ task_id: 1 }` unique
- `{ status: 1, started_at: -1 }`
- `{ scan_type: 1, started_at: -1 }`

### 3. `users` (if local auth is retained)
For enterprise deployment, this should be replaced by external IdP claims mapping.

Document shape:
```json
{
  "_id": "ObjectId",
  "username": "string",
  "password_hash": "string",
  "role": "admin|analyst|viewer",
  "is_active": true,
  "last_login_at": "ISODate"
}
```

Indexes:
- `{ username: 1 }` unique
- `{ role: 1, is_active: 1 }`

## Data Lifecycle
- Findings retention policy should be configurable by compliance profile.
- Archived findings can be moved to cold storage collection or data lake.
- TTL indexes are suitable for ephemeral scan logs, not for compliance evidence.

## Consistency and Performance
- Use idempotency keys for scanner ingestion to avoid duplicates.
- Keep finding documents denormalized for dashboard speed.
- For high throughput, write ingestion to queue first and batch persistence.
