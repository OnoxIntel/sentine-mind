# F-04 — Broken Object Level Authorization on Ticket Endpoint

| Field | Value |
|---|---|
| ID | F-04 |
| Severity | Medium |
| CVSS v3.1 (est.) | 6.5 (`AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`) |
| Status | Open |
| Affected Asset | `GET /api/tickets/{ticket_id}` |
| Category | OWASP API Security Top 10 (2023) — API1 Broken Object Level Authorization (BOLA/IDOR) |
| Discovered | 2026-12-09 (sample) |

## Summary
An authenticated user could retrieve another user's ticket by requesting a valid ticket ID. The endpoint checked authentication but did not consistently enforce object ownership/tenant authorization.

## Affected Endpoint / Component
- `GET https://staging-api.sentinelmind.example/api/tickets/{ticket_id}`
- Ticket service authorization middleware / query layer

## Reproduction Steps (Sanitized)
1. Authenticate as Agent A and create/view a ticket (`TCK-1042`).
2. Authenticate as Agent B (different user, same role).
3. Request Agent A's ticket:
   ```http
   GET /api/tickets/TCK-1042 HTTP/1.1
   Host: staging-api.sentinelmind.example
   Authorization: Bearer <REDACTED_AGENT_B_JWT>
   ```
4. **Result:** API returns `200 OK` with ticket details (sanitized).
5. **Expected:** `403 Forbidden` or `404 Not Found`; no ticket data returned.

## Evidence
- `evidence/sanitized/idor_ticket_redacted.http` (sanitized request/response pair)

## Impact
- Horizontal privilege escalation and unauthorized access to customer support data.
- Enables ticket ID enumeration to harvest PII and internal notes.

## Root Cause
- Missing object-level authorization check binding ticket ownership/tenant to the authenticated principal.
- Query lacked tenant/owner scoping.

## Recommendation
- Enforce object-level authorization on every ID-based endpoint (deny by default).
- Use owner/tenant-scoped queries.
- Add automated BOLA regression tests for cross-user access.
- Log and alert on repeated unauthorized object access attempts.
- Consider non-enumerable IDs as defense-in-depth (not a substitute for authz).

## References
- OWASP API Security Top 10 (2023) — API1:2023 Broken Object Level Authorization
- OWASP WSTG — Authorization Testing
