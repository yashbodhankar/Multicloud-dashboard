# TODO - Frontend workflow + pages

- [ ] Step 1: Confirm unified frontend tree (`cloudshield/frontend/src`) and update entry/routing if needed.
- [ ] Step 2: Add auth-aware routing (routes for /, /login, /findings, /scans, /cloud-accounts, /reports, /audit-logs).
- [ ] Step 3: Implement `LoginPage` and basic auth store (token + role) in `cloudshield/frontend/src`.
- [x] Step 4: Implement guard (`AuthenticatedRoute`) and decide whether `/` requires login (set as protected).

- [x] Step 5: Update `HomePage` sidebar to navigate using `Link` to the new pages.

- [ ] Step 6: Add page skeletons (Findings/Scans/Cloud Accounts/Reports/Audit Logs) wired to existing components later.
- [ ] Step 7: Run frontend dev server and verify navigation + guard behavior.

