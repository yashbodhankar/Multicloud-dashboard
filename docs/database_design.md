# CloudShield Database Design

CloudShield uses MongoDB. The default database name is `cloudshield`.

Host access while Docker Compose is running:

```text
mongodb://localhost:27018
```

Container access:

```text
mongodb://mongo:27017
```

## Collections

### `users`

Stores registered profiles, preferences, and subscription state.

```json
{
  "username": "admin",
  "email": "admin@cloudshield.local",
  "full_name": "Admin",
  "role": "admin",
  "password_hash": "pbkdf2_sha256$...",
  "preferences": {
    "preferred_clouds": ["aws", "gcp"],
    "cloud_api_key_masked": "abcd****wxyz"
  },
  "subscription": {
    "plan": "enterprise",
    "status": "active",
    "seats": 3,
    "billing_cycle": "monthly"
  },
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```

Recommended indexes:

```javascript
db.users.createIndex({ username: 1 }, { unique: true })
db.users.createIndex({ role: 1 })
```

### `cloud_accounts`

Stores connected AWS and Google Cloud accounts with masked credential identifiers and summarized inventory.

```json
{
  "id": "uuid",
  "name": "AWS Production",
  "provider": "aws",
  "account_id": "123456789012",
  "auth_type": "access_key",
  "region": "us-east-1",
  "access_key_id_masked": "AKIA****DEMO",
  "api_key_masked": null,
  "role_arn": null,
  "project_id": null,
  "validation_status": "ready",
  "inventory_status": "synced",
  "resources": [
    {
      "id": "123456789012-s3",
      "type": "storage",
      "name": "S3 buckets",
      "count": 18,
      "status": "review_public_access"
    }
  ],
  "service_counts": {
    "compute": 12,
    "storage": 18,
    "identity": 64
  },
  "estimated_monthly_cost": 2450,
  "last_synced_at": "ISODate",
  "created_by": "admin",
  "created_at": "ISODate"
}
```

Recommended indexes:

```javascript
db.cloud_accounts.createIndex({ id: 1 }, { unique: true })
db.cloud_accounts.createIndex({ provider: 1, account_id: 1 })
db.cloud_accounts.createIndex({ created_by: 1, created_at: -1 })
```

### `findings`

Stores normalized security findings from cloud scanners.

```json
{
  "id": "uuid",
  "cloud_provider": "aws",
  "account_id": "123456789012",
  "severity": "critical",
  "title": "S3 bucket allows public access",
  "description": "A production storage bucket should be reviewed.",
  "source": "s3",
  "resource": "prod-customer-exports",
  "category": "storage_security",
  "recommendation": "Block public access and review bucket policy.",
  "compliance_mapping": ["CIS AWS Foundations 2.1.1", "PCI DSS 3.4"],
  "status": "open",
  "remediation_state": "not_started",
  "risk_score": 10,
  "metadata": {},
  "created_at": "ISODate"
}
```

Recommended indexes:

```javascript
db.findings.createIndex({ id: 1 }, { unique: true })
db.findings.createIndex({ account_id: 1, created_at: -1 })
db.findings.createIndex({ severity: 1, status: 1, created_at: -1 })
db.findings.createIndex({ cloud_provider: 1, source: 1 })
```

### `scan_runs`

Stores dashboard scan history.

```json
{
  "id": "uuid",
  "scan_type": "gcp_security",
  "target": "cloudshield-prod",
  "requested_by": "admin",
  "status": "completed",
  "finding_count": 1,
  "started_at": "ISODate",
  "finished_at": "ISODate",
  "metadata": {
    "execution_mode": "celery"
  }
}
```

Recommended indexes:

```javascript
db.scan_runs.createIndex({ id: 1 }, { unique: true })
db.scan_runs.createIndex({ status: 1, started_at: -1 })
db.scan_runs.createIndex({ requested_by: 1, started_at: -1 })
```

## Data Policy

CloudShield does not seed dummy cloud accounts, findings, or scan runs.
Dashboard data appears only after a registered user connects real cloud credentials or creates findings manually.
