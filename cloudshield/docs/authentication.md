# Enterprise Authentication

## Folder Structure

```text
backend/app/auth
  jwt.py                         JWT creation, validation, token claims
backend/app/api/dependencies
  security.py                    Current-user and role guard dependencies
backend/app/api/v1/endpoints
  auth.py                        Register, login, refresh, logout, reset, verify, RBAC probes
backend/app/config
  constants.py                   Roles and public route allowlist
  settings.py                    JWT/reset/verification expiry settings
backend/app/database
  collections.py                 Mongo validators and indexes
  init_db.py                     Collection/index bootstrap
backend/app/middleware
  jwt_middleware.py              Protected route enforcement
  request_context.py             Request ID propagation
backend/app/repositories
  users_repository.py            User lookup and token-hash lookup
  auth_tokens_repository.py      Refresh-token persistence, rotation, revocation
  auth_events_repository.py      Authentication audit trail
backend/app/services
  auth_service.py                Enterprise auth workflow orchestration
  password_service.py            Bcrypt hashing and password policy
  token_service.py               JWT issuance and token hashing
backend/app/schemas
  auth.py                        Request/response contracts and password validation
```

## Database Schema

### users

Stores identities and password/reset/verification state.

- `email`: unique lowercase email
- `name`
- `role`: `admin`, `security_analyst`, or `viewer`
- `status`: `active` or `disabled`
- `password_hash`: bcrypt hash only, never plaintext
- `email_verified`
- `email_verification_token_hash`, `email_verification_token_expires_at`
- `password_reset_token_hash`, `password_reset_token_expires_at`
- `project_ids`
- `created_at`, `updated_at`

Indexes:

- unique `email`
- `role`, `status`
- sparse verification/reset token hash lookups

### auth_tokens

Stores hashed refresh tokens for rotation and replay detection.

- `user_id`
- `token_type`: `refresh`
- `token_hash`: SHA-256 hash of the refresh JWT
- `expires_at`
- `revoked`
- `rotated_from_token_id`
- `jti`
- `created_at`, `updated_at`

Indexes:

- unique `token_hash`
- `user_id`, `revoked`
- TTL on `expires_at`

### auth_events

Append-only authentication audit trail.

- `event_type`: `register`, `login`, `login_failed`, `refresh`, `refresh_reuse_detected`, `logout`, `password_reset_requested`, `password_reset_confirmed`, `email_verified`
- `user_id`
- `email`
- `ip_address`
- `user_agent`
- `metadata`
- `created_at`, `updated_at`

Indexes:

- `email`, `created_at`
- `user_id`, `created_at`
- `event_type`, `created_at`

## REST APIs

Public endpoints:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `POST /api/v1/auth/password-reset/request`
- `POST /api/v1/auth/password-reset/confirm`
- `POST /api/v1/auth/email-verification`

Protected endpoints:

- `GET /api/v1/auth/me`
- `GET /api/v1/auth/admin-only`
- `GET /api/v1/auth/security-analyst-only`
- `GET /api/v1/me`

## Security Behavior

- Access tokens are JWT bearer tokens with `sub`, `email`, `role`, `token_type`, `jti`, and `exp` claims.
- Refresh tokens are JWTs, but only their SHA-256 hashes are stored.
- Refresh calls revoke the current refresh token and issue a new access/refresh pair.
- Reuse of a revoked refresh token revokes the user's outstanding refresh tokens and records `refresh_reuse_detected`.
- Passwords are bcrypt hashed and must be at least 12 characters with lowercase, uppercase, number, and symbol.
- Email verification is required before login.
- Password reset tokens and email verification tokens are stored hashed with expiry timestamps.
- Middleware protects every `/api/...` route except the explicit public allowlist.

## Error Handling

- `400`: duplicate registration, invalid/expired reset token, invalid/expired verification token, invalid role
- `401`: missing/invalid bearer token, invalid credentials, invalid refresh token
- `403`: role-based access denial
- `422`: request validation failure, including weak passwords
- `500`: unexpected errors through the global exception handler

## Testing Strategy

- Unit-test password hashing and password policy rejection.
- Unit-test register, email verification, login, refresh rotation, refresh replay detection, logout, and password reset using fake repositories.
- API-test public endpoints, protected-route middleware, missing/invalid JWT rejection, and `token_type=refresh` rejection on protected routes.
- RBAC-test admin, security analyst, and viewer access boundaries.
- Repository-test Mongo indexes and token revocation paths against an isolated test database.
