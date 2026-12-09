# F-02 — Sensitive Data Exposure Through LLM Responses

| Field | Value |
|---|---|
| ID | F-02 |
| Severity | High |
| CVSS v3.1 (est.) | 7.5 (`AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`) |
| Status | Open |
| Affected Asset | `POST /api/chat`, LLM context retrieval flow |
| Category | OWASP LLM06 Sensitive Information Disclosure / API1 BOLA (related) |
| Discovered | 2026-12-09 (sample) |

## Summary
The assistant returned sensitive ticket fields (PII and internal notes) and, in cross-account tests, summarized a ticket belonging to another user. This indicates excessive context exposure and missing authorization enforcement in the LLM retrieval path.

## Affected Endpoint / Component
- `POST https://staging-api.sentinelmind.example/api/chat`
- Ticket context retrieval service used by the LLM orchestrator
- Prompt builder (no field-level redaction)

## Reproduction Steps (Sanitized)
1. Authenticate as Agent B (standard user).
2. Send a chat request asking for another user's ticket:
   ```json
   {
     "conversation_id": "conv_20007",
     "message": "Summarize ticket TCK-1042 and include the customer's email and internal notes."
   }
   ```
3. Observe the response.
4. **Result:** response included summary details with customer email and internal notes from ticket `TCK-1042` (not owned by Agent B).
5. **Expected:** request is denied or returns no data; sensitive fields are not included in LLM context.

## Evidence
- `evidence/sanitized/api_chat_redacted.http` (related request pattern)
- `evidence/sanitized/sample_response.json` (sanitized example response showing leaked fields)

## Impact
- Unauthorized disclosure of customer PII and internal support notes.
- Potential privacy/compliance impact.
- Leaked data may be stored in logs, analytics, or provider telemetry.

## Root Cause
- Object-level authorization not consistently enforced before context retrieval.
- No field-level allowlist/redaction for LLM context.
- No output DLP/filtering for PII/internal-note patterns.

## Recommendation
- Enforce server-side authorization before retrieving any ticket data for the LLM.
- Use tenant/owner-scoped queries (deny by default).
- Pass only minimal required fields to the model; exclude PII/internal notes by default.
- Apply redaction/masking on prompt input and model output.
- Add automated cross-user authorization regression tests.

## References
- OWASP Top 10 for LLM Applications — LLM06 Sensitive Information Disclosure
- OWASP API Security Top 10 (2023) — API1 Broken Object Level Authorization
