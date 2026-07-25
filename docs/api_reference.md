# CloudShield API Reference

Base URL:

```text
http://localhost:8000/api/v1
```

Interactive docs:

```text
http://localhost:8000/docs
```

All protected endpoints require:

```http
Authorization: Bearer <token>
```

## Auth

### `POST /auth/login`

Request:

```json
{
  "username": "your-user",
  "password": "YourPassword1"
}
```

Response:

```json
{
  "access_token": "jwt",
  "token_type": "bearer",
  "role": "admin"
}
```

### `POST /auth/register`

Creates a new workspace user and returns a token.

```json
{
  "username": "newadmin",
  "password": "StrongPass1",
  "email": "newadmin@example.com",
  "full_name": "New Admin",
  "preferred_clouds": ["aws", "gcp"],
  "cloud_api_key": "optional-key",
  "subscription_plan": "starter"
}
```

## User Profile

### `GET /users/me`

Returns current user profile, preferences, and subscription.

### `PATCH /users/me`

Updates profile preferences.

```json
{
  "email": "admin@example.com",
  "full_name": "Admin User",
  "preferred_clouds": ["aws", "gcp"],
  "cloud_api_key": "optional-new-key"
}
```

### `PATCH /users/me/subscription`

Admin/analyst only.

```json
{
  "plan": "business",
  "seats": 5,
  "billing_cycle": "monthly"
}
```

## Cloud Accounts

### `GET /cloud-accounts`

Lists connected AWS and Google Cloud accounts.

### `POST /cloud-accounts`

Admin/analyst only.

AWS access key example:

```json
{
  "name": "AWS Production",
  "provider": "aws",
  "account_id": "123456789012",
  "auth_type": "access_key",
  "region": "us-east-1",
  "access_key_id": "AKIA..."
}
```

AWS role example:

```json
{
  "name": "AWS Role Account",
  "provider": "aws",
  "account_id": "123456789012",
  "auth_type": "role",
  "region": "us-east-1",
  "role_arn": "arn:aws:iam::123456789012:role/CloudShieldReadOnly"
}
```

Google Cloud example:

```json
{
  "name": "Google Cloud Production",
  "provider": "gcp",
  "account_id": "gcp-billing-001",
  "auth_type": "api_key",
  "region": "us-central1",
  "project_id": "cloudshield-prod",
  "service_account_json": "{\"type\":\"service_account\",...}"
}
```

### `POST /cloud-accounts/{id}/sync`

Admin/analyst only. Refreshes dashboard inventory for an account.

### `DELETE /cloud-accounts/{id}`

Admin only.

## Findings

### `GET /findings?limit=50`

Lists latest findings.

### `GET /findings/summary`

Returns risk score, severity counts, open findings, and compliance counts.

### `POST /findings`

Admin/analyst only. Creates a finding manually.

### `PATCH /findings/{id}`

Admin/analyst only. Updates triage state.

```json
{
  "status": "resolved",
  "remediation_state": "completed"
}
```

## Scans

### `POST /scans/trigger`

Admin/analyst only.

```json
{
  "scan_type": "gcp_security",
  "target": "cloudshield-prod"
}
```

Supported `scan_type` values:
- `aws_security_hub`
- `gcp_security`
- `s3`
- `trufflehog`
- `zap`

### `GET /scans/history`

Returns recent scan runs. Scan runs do not create synthetic findings.

## Compliance

### `GET /compliance/summary`

Returns mapped control counts and built-in control metadata.

## Reports

### `GET /reports/findings.csv`

Downloads findings as CSV.

### `GET /reports/findings.json`

Downloads findings and executive summary as JSON.
