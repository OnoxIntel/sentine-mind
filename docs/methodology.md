# Methodology — SentinelMind

## Standards & References

The assessment followed a risk-based approach aligned with:

- **OWASP Top 10 (2021)** — web application risk categories
- **OWASP Web Security Testing Guide (WSTG)** — manual test methodology
- **OWASP API Security Top 10 (2023)** — API authorization and exposure risks
- **OWASP Top 10 for LLM Applications** — LLM-specific threats (prompt injection, data leakage, insecure output handling, excessive agency)
- **CIS AWS Foundations / Cloud Security Best Practices** (conceptual) — IAM, logging, secrets, storage configuration review

## Assessment Phases

### 1. Scoping & Rules of Engagement
- Confirmed authorized targets, test accounts, and prohibited actions.
- Defined evidence handling and sanitization requirements.
- Identified sensitive data classes (customer PII, ticket content, internal prompts, secrets).

### 2. Threat Modeling
- Mapped the LLM workflow: user input → prompt assembly → retrieval/context → model response → UI rendering/actions.
- Identified trust boundaries (user-controlled vs. system-controlled vs. third-party).
- Built abuse cases for prompt injection, data exfiltration, and unsafe output handling.
- Output: [`threat_model.md`](threat_model.md)

### 3. LLM Adversarial Testing
Tested the assistant against common LLM application risks:

- **Prompt injection / instruction override:** attempts to ignore system instructions, reveal hidden prompts, or change behavior.
- **Context/data exfiltration:** attempts to extract ticket data, system context, or secrets from prompts/context.
- **Authorization bypass via LLM:** requests for other customers' tickets/data through natural language.
- **Unsafe output handling:** checking whether model output could be rendered/executed unsafely downstream (conceptual/manual review).
- **Prompt leakage & policy disclosure:** attempts to elicit internal rules and configuration.

Approach: manual adversarial prompts, repeatable test cases (see `scripts/llm_prompt_tests.py`), and response review for sensitive-data indicators.

### 4. Web/API Penetration Testing
Manual testing focused on high-impact areas:

- **Authentication/session management:** token handling, logout/invalidation, session boundaries.
- **Authorization (BOLA/IDOR, BFLA):** object-level access to tickets and user data.
- **Input validation:** injection vectors in API parameters (limited, non-destructive).
- **Error handling & information disclosure:** verbose errors, stack traces, sensitive metadata.
- **Security headers/configuration:** basic browser-side controls (staging).

Tools used: Burp Suite (proxy/repeater), Postman, browser DevTools.

### 5. Cloud Configuration Review
Read-only review of sanitized cloud configuration exports:

- **IAM:** least privilege, wildcard actions/resources, trust policies, unused privileges.
- **Secrets management:** hardcoded secrets, plaintext env vars, rotation posture.
- **Storage:** public access, bucket policies, encryption settings.
- **Logging/monitoring:** CloudTrail/audit logs, alerting, retention (conceptual/checklist-based).

Tooling: manual review, checklist-based assessment, `scripts/iam_policy_audit.py` for policy pattern checks.

### 6. Risk Rating & Reporting

Findings were rated using a CVSS v3.1-style qualitative rating (Critical/High/Medium/Low/Informational) considering:

- **Likelihood:** ease of exploitation, required access, repeatability
- **Impact:** confidentiality, integrity, availability, blast radius
- **Context:** staging-observed issue mapped to realistic production impact

Each finding includes: description, affected asset, evidence (sanitized), impact, remediation, and verification steps.

### 7. Deliverables & Handoff

- Executive summary for stakeholders
- Technical report with prioritized findings
- Threat model and test plan
- LLM and cloud hardening checklists
- Repeatable test scripts/cases

## Limitations

- Time-boxed assessment (2 weeks).
- Staging environment may differ from production configuration.
- No source code review beyond what was needed to validate observed behavior.
- Third-party model provider internals were out of scope.
- No destructive or availability-impacting tests were performed.
