# CloudShield TODO

The root `backend/` and `frontend/` folders are the active app. The nested `cloudshield/` folder is not used by root Docker Compose.

## Completed Local Flow

- [x] New user registration and registered-user login.
- [x] User profile, cloud preferences, and masked API key storage.
- [x] Subscription management.
- [x] AWS and Google Cloud account connection.
- [x] Cloud inventory sync summaries.
- [x] Dashboard KPIs, accounts, scan history, compliance, reports, and findings.
- [x] Finding status management.
- [x] Startup docs without seeded dummy data.
- [x] Docker frontend API proxy for `localhost:3000`.

## Production Follow-Up

- [ ] Replace local auth with OIDC/SAML identity provider.
- [ ] Store real cloud credentials in a secrets manager.
- [ ] Expand AWS and Google Cloud SDK integrations into full security finding ingestion.
- [ ] Add tenant isolation if multiple organizations use the system.
- [ ] Add audit log persistence for account, subscription, and finding changes.
- [ ] Add end-to-end browser tests for login, onboarding, cloud account connection, scan trigger, and finding triage.
- [ ] Add MongoDB schema validation and migration/index bootstrap.
