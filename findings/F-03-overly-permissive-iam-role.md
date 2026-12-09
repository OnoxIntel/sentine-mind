# F-03 — Overly Permissive IAM Role

| Field | Value |
|---|---|
| ID | F-03 |
| Severity | Medium |
| CVSS v3.1 (est.) | 6.5 (`AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:N`) |
| Status | Open |
| Affected Asset | `sentinelmind-staging-chat-service-role` (sanitized) |
| Category | Cloud Misconfiguration / IAM Least Privilege Violation |
| Discovered | 2026-12-09 (sample) |

## Summary
The LLM orchestrator service role used wildcard actions and wildcard resources, granting broader permissions than required. This increases blast radius if the workload is compromised.

## Affected Component
- IAM role/policy attached to staging chat/LLM orchestrator service (sanitized export)

## Reproduction Steps (Review)
1. Obtain sanitized IAM policy export for the service role.
2. Review allowed actions and resources.
3. Run `python scripts/iam_policy_audit.py --input evidence/sanitized/iam_policy_redacted.json`.
4. **Result:** policy allows `s3:*`, `logs:*`, and `secretsmanager:GetSecretValue` on `*`.
5. **Expected:** least-privilege actions scoped to specific ARNs.

## Evidence
- `evidence/sanitized/iam_policy_redacted.json`
- Script output from `scripts/iam_policy_audit.py`

## Impact
- If the service is compromised, attacker may access unrelated secrets or storage.
- Enables lateral movement and data exfiltration.
- Increases incident response scope and containment difficulty.

## Root Cause
- Development-era broad policy was not reduced before staging/release.
- No automated IAM policy linting/guardrails in place.

## Recommendation
- Replace wildcards with minimum required actions.
- Scope resources to exact ARNs (bucket/prefix, log group, specific secrets).
- Separate IAM roles per workload (orchestrator, API, workers).
- Add CI checks for IAM policies (linting, SCPs, permission boundaries).
- Enable audit alerts for anomalous secrets access.

## References
- CIS AWS Foundations Benchmark (IAM least privilege principles)
- AWS IAM Best Practices — Grant least privilege
