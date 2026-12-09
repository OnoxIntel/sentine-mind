# Evidence Log Template

Use this template to track evidence collected during the assessment. All evidence must be sanitized before storage.

## Evidence Item

| Field | Value |
|---|---|
| Evidence ID | E-XX |
| Related Finding | F-XX |
| Date/Time (UTC) | YYYY-MM-DD HH:MM |
| Tester | <name/initials> |
| Source | Burp / Postman / Browser / Cloud Console / Script |
| Asset | <endpoint/resource> |
| Description | <what this evidence shows> |
| File | `evidence/sanitized/<filename>` |
| Redactions Applied | Tokens, emails, names, IDs, hostnames, secrets |
| Integrity Note | <hash/notes if needed> |

## Sanitization Checklist
- [ ] Access tokens/session cookies removed
- [ ] Customer PII masked
- [ ] Internal hostnames/account IDs replaced with example values
- [ ] Secrets/keys removed
- [ ] Ticket IDs anonymized where needed
- [ ] Timestamps preserved only if useful
