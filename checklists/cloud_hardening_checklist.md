# Cloud Hardening Checklist (Assessment-Focused)

Practical checklist for the cloud configuration areas reviewed in this project (IAM, secrets, storage, logging).

## 1. IAM & Access Control
- [ ] Apply least privilege: allow only required actions.
- [ ] Scope resources to specific ARNs (no `Resource: "*" ` unless justified and constrained).
- [ ] Avoid wildcard actions (`*`) in service roles.
- [ ] Use separate roles per workload (API, orchestrator, worker, CI).
- [ ] Use permission boundaries/SCPs where applicable.
- [ ] Require MFA for human console access.
- [ ] Disable/rotate unused keys and credentials.
- [ ] Review trust policies for overly broad principals.
- [ ] Periodically review last-used permissions and remove unused access.
- [ ] Add CI guardrails (policy linting, IaC scanning, deny policies).

## 2. Secrets Management
- [ ] Store secrets in a managed secrets service (not code, not plaintext env files).
- [ ] Restrict `GetSecretValue` to specific secret ARNs.
- [ ] Rotate secrets regularly and after incidents/staff changes.
- [ ] Prevent secrets from being written to logs or LLM prompts.
- [ ] Use short-lived credentials where possible (STS/assumed roles).
- [ ] Audit secret access.

## 3. Storage (S3/Object Storage)
- [ ] Block public access at account and bucket level.
- [ ] Use bucket policies that deny public reads/writes.
- [ ] Enable encryption at rest (KMS where appropriate).
- [ ] Enforce TLS for in-transit access.
- [ ] Enable access logging for sensitive buckets.
- [ ] Use least-privilege bucket policies scoped to prefixes.
- [ ] Enable versioning/lifecycle rules based on data classification.

## 4. Logging & Monitoring
- [ ] Enable CloudTrail/audit logging in all regions.
- [ ] Centralize logs in a protected logging account/bucket.
- [ ] Protect logs from tampering (immutability/WORM where needed).
- [ ] Define retention periods aligned with policy/compliance.
- [ ] Alert on sensitive events (IAM policy changes, root use, secret reads anomalies, public bucket changes).
- [ ] Log application authz failures and suspicious LLM behavior.
- [ ] Ensure logs are redacted (no secrets/PII).

## 5. Network & Service Exposure
- [ ] Restrict inbound access to required ports/sources.
- [ ] Keep admin interfaces private.
- [ ] Use WAF/rate limiting for public endpoints.
- [ ] Segment workloads (prod/staging separation).

## 6. Verification
- [ ] Run policy audit: `python scripts/iam_policy_audit.py --input <policy.json>`
- [ ] Review IAM Access Analyzer / equivalent findings.
- [ ] Validate alerting with test events.
- [ ] Re-test after remediation and capture evidence. 
