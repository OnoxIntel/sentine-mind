# Evidence Index (Sanitized)

All evidence in this repository is fictional/sanitized for demonstration. No real credentials, PII, or customer data are included.

| Evidence ID | Finding | Type | File | Description | Redactions |
|---|---|---|---|---|---|
| E-01 | F-01 | HTTP transcript | `evidence/sanitized/api_chat_redacted.http` | Prompt injection request/response showing system/context disclosure pattern | JWT, email, ticket details, hostnames |
| E-02 | F-04 | HTTP transcript | `evidence/sanitized/idor_ticket_redacted.http` | Cross-user ticket request returning unauthorized data | JWTs, IDs, PII |
| E-03 | F-03 | Cloud config | `evidence/sanitized/iam_policy_redacted.json` | Overly permissive IAM policy sample | Account IDs, ARNs, role names |
| E-04 | F-02 | JSON response | `evidence/sanitized/sample_response.json` | Sanitized LLM response containing sensitive fields | PII, internal notes, IDs |

## Handling Notes
- Raw evidence would be stored in a restricted location during a real engagement.
- Only sanitized excerpts are included in reports/tickets.
- Evidence naming convention: `<type>_<asset>_redacted.<ext>`.
