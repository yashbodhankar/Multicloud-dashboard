# MongoDB Design - CloudShield

This document defines the production MongoDB design for:
- Users
- AuthTokens
- AuthEvents
- Projects
- CloudAccounts
- ScanJobs
- Findings
- Reports
- Alerts
- AuditLogs

Notes:
- IDs are MongoDB ObjectId values.
- Timestamps are UTC BSON Date values.
- Multi-collection consistency is maintained through application-level transactions where required.

## Users
Purpose:
- Identity, RBAC role assignment, and project membership mapping.

Schema:
- _id: ObjectId
- email: string (lowercase, unique)
- name: string
- role: enum(admin, security_analyst, viewer)
- status: enum(active, disabled)
- password_hash: string
- email_verified: boolean
- email_verification_token_hash: string|null
- email_verification_token_expires_at: date|null
- password_reset_token_hash: string|null
- password_reset_token_expires_at: date|null
- project_ids: ObjectId[]
- created_at: date
- updated_at: date

Indexes:
- uq_users_email (unique): email
- idx_users_role_status: role, status
- idx_users_verify_hash: email_verification_token_hash
- idx_users_reset_hash: password_reset_token_hash

Validation:
- Required: email, name, role, status, password_hash, email_verified, created_at, updated_at
- role/status constrained with enum values.

Relationships:
- Users -> Projects (owner_user_id)
- Users -> ScanJobs (requested_by)
- Users -> Reports (generated_by)
- Users -> AuditLogs (actor_user_id)

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b000"},
  "email": "admin@cloudshield.io",
  "name": "Platform Admin",
  "role": "admin",
  "status": "active",
  "password_hash": "$2b$12$...",
  "email_verified": true,
  "email_verification_token_hash": null,
  "email_verification_token_expires_at": null,
  "password_reset_token_hash": null,
  "password_reset_token_expires_at": null,
  "project_ids": [{"$oid": "66d8d95f0e2d5b7bd5d2b100"}],
  "created_at": {"$date": "2026-07-02T10:00:00Z"},
  "updated_at": {"$date": "2026-07-02T10:00:00Z"}
}
```

Optimization strategy:
- Keep role and status in root document for fast RBAC filtering.
- Use covered queries on email for authentication lookups.

## AuthTokens
Purpose:
- Stores hashed refresh tokens for rotation, revocation, expiry, and replay detection.

Schema:
- _id: ObjectId
- user_id: ObjectId
- token_type: enum(refresh)
- token_hash: string
- expires_at: date
- revoked: boolean
- rotated_from_token_id: ObjectId|null
- jti: string
- created_at: date
- updated_at: date

Indexes:
- uq_auth_tokens_hash (unique): token_hash
- idx_auth_tokens_user_revoked: user_id, revoked
- ttl_auth_tokens_expires: expires_at

Validation:
- Required: user_id, token_type, token_hash, expires_at, revoked, created_at, updated_at.

## AuthEvents
Purpose:
- Append-only authentication audit trail for registration, login, reset, verification, refresh, logout, and refresh-token reuse.

Schema:
- _id: ObjectId
- event_type: string
- user_id: ObjectId|null
- email: string
- ip_address: string|null
- user_agent: string|null
- metadata: object|null
- created_at: date
- updated_at: date

Indexes:
- idx_auth_events_email_created: email, created_at desc
- idx_auth_events_user_created: user_id, created_at desc
- idx_auth_events_type_created: event_type, created_at desc

Validation:
- Required: event_type, email, created_at, updated_at.

## Projects
Purpose:
- Tenant-like boundary grouping cloud accounts, findings, reports, and alerts.

Schema:
- _id: ObjectId
- name: string
- description: string|null
- owner_user_id: ObjectId
- status: enum(active, archived)
- tags: string[]
- created_at: date
- updated_at: date

Indexes:
- idx_projects_owner_status: owner_user_id, status
- idx_projects_name: name

Validation:
- Required: name, owner_user_id, status, created_at, updated_at.
- status constrained to active/archived.

Relationships:
- Projects -> CloudAccounts (project_id)
- Projects -> ScanJobs (project_id)
- Projects -> Findings (project_id)
- Projects -> Reports (project_id)
- Projects -> Alerts (project_id)

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b100"},
  "name": "Acme Production",
  "description": "Primary production estate",
  "owner_user_id": {"$oid": "66d8d95f0e2d5b7bd5d2b000"},
  "status": "active",
  "tags": ["pci", "prod"],
  "created_at": {"$date": "2026-07-02T10:00:00Z"},
  "updated_at": {"$date": "2026-07-02T10:00:00Z"}
}
```

Optimization strategy:
- Use owner_user_id + status for dashboard listing and policy-scoped retrieval.

## CloudAccounts
Purpose:
- Stores configured cloud accounts/subscriptions linked to projects.

Schema:
- _id: ObjectId
- project_id: ObjectId
- provider: enum(aws, azure, gcp)
- account_identifier: string
- name: string
- region_scope: string[]
- status: enum(connected, revoked, error)
- last_synced_at: date|null
- created_at: date
- updated_at: date

Indexes:
- idx_accounts_project_provider: project_id, provider
- uq_accounts_identifier_provider (unique): account_identifier, provider

Validation:
- Required: project_id, provider, account_identifier, status, created_at, updated_at.
- provider/status constrained to enum values.

Relationships:
- CloudAccounts -> ScanJobs (cloud_account_id)
- CloudAccounts -> Findings (cloud_account_id)

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b200"},
  "project_id": {"$oid": "66d8d95f0e2d5b7bd5d2b100"},
  "provider": "aws",
  "account_identifier": "123456789012",
  "name": "acme-prod",
  "region_scope": ["us-east-1", "eu-west-1"],
  "status": "connected",
  "last_synced_at": {"$date": "2026-07-02T10:10:00Z"},
  "created_at": {"$date": "2026-07-02T10:00:00Z"},
  "updated_at": {"$date": "2026-07-02T10:10:00Z"}
}
```

Optimization strategy:
- Keep provider and account_identifier indexed for idempotent onboarding/upsert.

## ScanJobs
Purpose:
- Tracks scan lifecycle, status transitions, and execution metadata.

Schema:
- _id: ObjectId
- project_id: ObjectId
- cloud_account_id: ObjectId
- scan_type: string
- status: enum(queued, running, succeeded, failed, canceled)
- requested_by: ObjectId
- started_at: date|null
- completed_at: date|null
- error_message: string|null
- created_at: date
- updated_at: date

Indexes:
- idx_scanjobs_project_created: project_id, created_at desc
- idx_scanjobs_status_created: status, created_at desc

Validation:
- Required: project_id, cloud_account_id, scan_type, status, requested_by, created_at, updated_at.
- status constrained to lifecycle enum.

Relationships:
- ScanJobs -> Findings (scan_job_id)

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b300"},
  "project_id": {"$oid": "66d8d95f0e2d5b7bd5d2b100"},
  "cloud_account_id": {"$oid": "66d8d95f0e2d5b7bd5d2b200"},
  "scan_type": "security_hub_sync",
  "status": "queued",
  "requested_by": {"$oid": "66d8d95f0e2d5b7bd5d2b000"},
  "started_at": null,
  "completed_at": null,
  "error_message": null,
  "created_at": {"$date": "2026-07-02T10:20:00Z"},
  "updated_at": {"$date": "2026-07-02T10:20:00Z"}
}
```

Optimization strategy:
- Keep append-mostly pattern and index by created_at for queue/monitoring views.

## Findings
Purpose:
- Canonical security issues generated by scans and cloud-native sources.

Schema:
- _id: ObjectId
- project_id: ObjectId
- cloud_account_id: ObjectId
- scan_job_id: ObjectId
- resource_id: string
- title: string
- description: string|null
- severity: enum(critical, high, medium, low, info)
- status: enum(open, acknowledged, resolved, suppressed)
- source: string
- first_seen_at: date|null
- last_seen_at: date|null
- metadata: object|null
- created_at: date
- updated_at: date

Indexes:
- idx_findings_project_severity_status: project_id, severity, status
- idx_findings_scan_job: scan_job_id
- idx_findings_resource_source: resource_id, source

Validation:
- Required: project_id, cloud_account_id, scan_job_id, resource_id, severity, status, title, created_at, updated_at.
- severity/status constrained by enum.

Relationships:
- Findings -> Alerts (finding_id)

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b400"},
  "project_id": {"$oid": "66d8d95f0e2d5b7bd5d2b100"},
  "cloud_account_id": {"$oid": "66d8d95f0e2d5b7bd5d2b200"},
  "scan_job_id": {"$oid": "66d8d95f0e2d5b7bd5d2b300"},
  "resource_id": "arn:aws:s3:::acme-prod-public",
  "title": "Public S3 bucket",
  "description": "Bucket ACL allows public read",
  "severity": "high",
  "status": "open",
  "source": "s3-scanner",
  "first_seen_at": {"$date": "2026-07-02T10:21:00Z"},
  "last_seen_at": {"$date": "2026-07-02T10:21:00Z"},
  "metadata": {"control_id": "S3.1"},
  "created_at": {"$date": "2026-07-02T10:21:00Z"},
  "updated_at": {"$date": "2026-07-02T10:21:00Z"}
}
```

Optimization strategy:
- Build major dashboard filters around project, severity, and status index prefix.
- Maintain normalized status values to avoid expensive text filters.

## Reports
Purpose:
- Metadata for generated security/compliance reports and storage location.

Schema:
- _id: ObjectId
- project_id: ObjectId
- type: enum(executive, compliance, technical)
- status: enum(queued, generating, ready, failed)
- generated_by: ObjectId
- storage_path: string|null
- summary: object|null
- created_at: date
- updated_at: date

Indexes:
- idx_reports_project_created: project_id, created_at desc
- idx_reports_status: status

Validation:
- Required: project_id, type, status, generated_by, created_at, updated_at.
- type/status constrained by enum.

Relationships:
- Reports reference Projects and Users.

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b500"},
  "project_id": {"$oid": "66d8d95f0e2d5b7bd5d2b100"},
  "type": "compliance",
  "status": "ready",
  "generated_by": {"$oid": "66d8d95f0e2d5b7bd5d2b000"},
  "storage_path": "s3://cloudshield-reports/acme-prod/2026-07/report.pdf",
  "summary": {"critical": 4, "high": 17},
  "created_at": {"$date": "2026-07-02T10:30:00Z"},
  "updated_at": {"$date": "2026-07-02T10:31:00Z"}
}
```

Optimization strategy:
- Keep report metadata small; large report artifacts remain in object storage.

## Alerts
Purpose:
- Tracks alert notifications derived from findings and policy rules.

Schema:
- _id: ObjectId
- project_id: ObjectId
- finding_id: ObjectId
- rule: string
- channel: enum(email, slack, webhook)
- status: enum(new, sent, failed, acknowledged)
- last_attempt_at: date|null
- created_at: date
- updated_at: date

Indexes:
- idx_alerts_project_status: project_id, status
- idx_alerts_finding: finding_id

Validation:
- Required: project_id, finding_id, rule, status, created_at, updated_at.
- channel/status constrained by enum.

Relationships:
- Alerts reference Findings and Projects.

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b600"},
  "project_id": {"$oid": "66d8d95f0e2d5b7bd5d2b100"},
  "finding_id": {"$oid": "66d8d95f0e2d5b7bd5d2b400"},
  "rule": "high-or-critical-open",
  "channel": "slack",
  "status": "new",
  "last_attempt_at": null,
  "created_at": {"$date": "2026-07-02T10:22:00Z"},
  "updated_at": {"$date": "2026-07-02T10:22:00Z"}
}
```

Optimization strategy:
- Query unacknowledged alerts by project/status index for low-latency alert center.

## AuditLogs
Purpose:
- Immutable operational and security audit trail.

Schema:
- _id: ObjectId
- actor_user_id: ObjectId
- action: string
- entity: string
- entity_id: ObjectId
- metadata: object|null
- ip_address: string|null
- created_at: date

Indexes:
- idx_audit_actor_created: actor_user_id, created_at desc
- idx_audit_entity_created: entity, entity_id, created_at desc

Validation:
- Required: actor_user_id, action, entity, entity_id, created_at.

Relationships:
- References user actor and any target entity.

Example document:
```json
{
  "_id": {"$oid": "66d8d95f0e2d5b7bd5d2b700"},
  "actor_user_id": {"$oid": "66d8d95f0e2d5b7bd5d2b000"},
  "action": "alert.acknowledge",
  "entity": "alert",
  "entity_id": {"$oid": "66d8d95f0e2d5b7bd5d2b600"},
  "metadata": {"reason": "accepted risk"},
  "ip_address": "10.12.3.8",
  "created_at": {"$date": "2026-07-02T10:40:00Z"}
}
```

Optimization strategy:
- Keep logs append-only and shard by created_at in high-volume deployments.
- Optionally apply retention/archive policy to cold storage for long-term compliance.

## Repository Classes
Implemented asynchronous repository classes:
- UsersRepository
- AuthTokensRepository
- AuthEventsRepository
- ProjectsRepository
- CloudAccountsRepository
- ScanJobsRepository
- FindingsRepository
- ReportsRepository
- AlertsRepository
- AuditLogsRepository

Code location:
- app/repositories/base_repository.py (shared CRUD)
- app/repositories/users_repository.py
- app/repositories/auth_tokens_repository.py
- app/repositories/auth_events_repository.py
- app/repositories/projects_repository.py
- app/repositories/cloud_accounts_repository.py
- app/repositories/scan_jobs_repository.py
- app/repositories/findings_repository.py
- app/repositories/reports_repository.py
- app/repositories/alerts_repository.py
- app/repositories/audit_logs_repository.py

Collection bootstrap:
- app/database/collections.py (validators + indexes)
- app/database/init_db.py (create/update validation and indexes)
