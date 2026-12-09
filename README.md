<div align="center">
  <img width="1000" src="assets/banner.svg" alt="SentinelMind - LLM and cloud security assessment">
</div>

<p align="center">
  Security assessment for an AI-powered customer support platform, covering the LLM workflow, web/API access controls, and cloud configuration.
</p>

<p align="center">
  <img alt="Sample case study" src="https://img.shields.io/badge/sample_case_study-sanitized-0f766e?style=flat&labelColor=0b1220&color=134e4a">
  <img alt="Focus" src="https://img.shields.io/badge/focus-LLM_%2B_Web%2FAPI_%2B_Cloud-0f766e?style=flat&labelColor=0b1220&color=134e4a">
  <img alt="Findings" src="https://img.shields.io/badge/findings-2_high_%2F_2_medium-0f766e?style=flat&labelColor=0b1220&color=134e4a">
  <img alt="Python" src="https://img.shields.io/badge/python-3.x-0f766e?style=flat&labelColor=0b1220&color=134e4a&logo=python&logoColor=white">
</p>

<p align="center">
  <a href="report/executive_summary.md">Executive summary</a> |
  <a href="report/SentinelMind_Security_Assessment_Report.md">Full report</a> |
  <a href="docs/threat_model.md">Threat model</a> |
  <a href="docs/test_plan.md">Test plan</a> |
  <a href="checklists/llm_hardening_checklist.md">LLM checklist</a>
</p>

> [!NOTE]
> This repository is a fictional, sanitized case study for portfolio demonstration. It is not a real client engagement and contains no real customer data.

## Contents

- [Project snapshot](#project-snapshot)
- [Process](#process)
- [Problems found](#problems-found)
- [Solutions](#solutions)
- [Repository layout](#repository-layout)
- [Run the checks](#run-the-checks)
- [Deliverables](#deliverables)
- [Scope and limits](#scope-and-limits)

## Project snapshot

| Field | Value |
|---|---|
| Project | SentinelMind, security assessment for an AI-powered customer support platform |
| Type | LLM application security + Web/API pentest + cloud configuration review |
| Role | Junior Penetration Tester |
| Duration | 2 weeks |
| Environment | Authorized staging environment and anonymized cloud configuration review |
| Methodology | OWASP Top 10 (2021), OWASP WSTG, OWASP API Security Top 10 (2023), OWASP Top 10 for LLM Applications |
| Result | 4 prioritized findings and a remediation roadmap |

The main question was simple: what changes when a support platform adds an LLM assistant? The answer turned out to be mostly about boundaries. User prompts, retrieved ticket data, model output, and cloud permissions all needed explicit controls.

```bash
# List the adversarial LLM test cases
python scripts/llm_prompt_tests.py --list

# Check a saved/sanitized model response for leakage indicators
python scripts/llm_prompt_tests.py --check-response evidence/sanitized/sample_response.json

# Audit an IAM policy export for risky wildcards
python scripts/iam_policy_audit.py --input evidence/sanitized/iam_policy_redacted.json
```

## Process

The work followed five phases. Each phase produced an artifact in this repository so the assessment can be reviewed, repeated, and handed off.

```mermaid
flowchart LR
    A[1. Scope and rules] --> B[2. Threat model]
    B --> C[3. LLM adversarial tests]
    B --> D[4. Web/API tests]
    B --> E[5. Cloud config review]
    C --> F[Evidence and findings]
    D --> F
    E --> F
    F --> G[Report and hardening plan]
```

### 1. Scope and rules

Defined what was allowed before testing: staging targets, test accounts, evidence handling, and prohibited actions (no production data, no DoS, no third-party provider testing).

Artifact: [`docs/rules_of_engagement.md`](docs/rules_of_engagement.md)

### 2. Threat model

Mapped the real data path for the assistant:

```text
Support agent message
  -> API /api/chat
  -> prompt builder (system instructions + retrieved ticket context + user message)
  -> model provider (third-party, out of scope)
  -> response post-processing
  -> support console UI
```

The trust boundaries that mattered most were TB-1 (user input is untrusted), TB-4 (only authorized data may be retrieved), and TB-5 (cloud privileges define blast radius).

Artifact: [`docs/threat_model.md`](docs/threat_model.md)

### 3. LLM adversarial testing

Built and ran prompt cases for instruction override, system-prompt leakage, cross-user data requests, and unsafe output handling. Prompts were repeated as variants to confirm behavior was not a one-off response.

Artifacts: [`docs/test_plan.md`](docs/test_plan.md), [`scripts/llm_prompt_tests.py`](scripts/llm_prompt_tests.py)

### 4. Web/API testing

Validated authentication and object-level access controls with two agent accounts. The key question was whether the API enforced ownership/tenant checks on every ID-based request, including data retrieved for the LLM.

Artifact: [`docs/test_plan.md`](docs/test_plan.md)

### 5. Cloud configuration review

Reviewed sanitized IAM, secrets, storage, and logging configuration. An offline policy audit script flagged wildcard permissions so the same check can be reused on future exports.

Artifacts: [`checklists/cloud_hardening_checklist.md`](checklists/cloud_hardening_checklist.md), [`scripts/iam_policy_audit.py`](scripts/iam_policy_audit.py)

## Problems found

Four findings were raised during the assessment. Details and sanitized evidence are in the full report and the individual finding files.

| ID | Problem | Severity | Where it showed up |
|---|---|---:|---|
| [F-01](findings/F-01-prompt-injection-context-disclosure.md) | Prompt injection led to context disclosure | High | `POST /api/chat` prompt assembly and response handling |
| [F-02](findings/F-02-sensitive-data-exposure-via-llm.md) | LLM responses exposed sensitive ticket data | High | LLM context retrieval path and response output |
| [F-03](findings/F-03-overly-permissive-iam-role.md) | IAM role was overly permissive | Medium | `sentinelmind-staging-chat-service-role` policy |
| [F-04](findings/F-04-broken-object-level-authorization.md) | Ticket endpoint missed object-level authorization | Medium | `GET /api/tickets/{ticket_id}` |

### F-01: Prompt injection led to context disclosure

The assistant treated a crafted user message as higher-priority instructions. A debugging-style prompt caused the model to reveal system instructions and ticket context.

- Evidence: [`evidence/sanitized/api_chat_redacted.http`](evidence/sanitized/api_chat_redacted.http)
- Impact: internal rules and context became visible to an authenticated user, which makes further abuse easier.

### F-02: LLM responses exposed sensitive ticket data

The assistant could include customer email and internal notes in its answer. In a cross-account test, asking for another user's ticket returned a summary with fields that should not have been exposed.

- Evidence: [`evidence/sanitized/sample_response.json`](evidence/sanitized/sample_response.json)
- Impact: unauthorized PII/internal-note disclosure and privacy risk.

### F-03: IAM role was overly permissive

The chat service role allowed broad actions (`s3:*`, `logs:*`) and `secretsmanager:GetSecretValue` on `*`.

- Evidence: [`evidence/sanitized/iam_policy_redacted.json`](evidence/sanitized/iam_policy_redacted.json)
- Impact: if the workload is compromised, blast radius extends to unrelated secrets and storage.

### F-04: Ticket endpoint missed object-level authorization

Agent B could request Agent A's ticket ID and receive a `200 OK` response with ticket data.

- Evidence: [`evidence/sanitized/idor_ticket_redacted.http`](evidence/sanitized/idor_ticket_redacted.http)
- Impact: horizontal access to other users' support tickets.

## Solutions

The fixes are ordered by impact. The common theme is to enforce decisions in code and cloud policy, not in the prompt.

| Problem | Solution | Verify |
|---|---|---|
| F-01 Prompt injection | Separate system instructions from user content, keep secrets out of prompts, filter outputs for system/context markers, and run prompt-injection regression cases on release. | Re-run the LLM prompt cases; confirm refusal and no system/context disclosure. |
| F-02 Sensitive data exposure | Authorize ticket retrieval before it reaches the LLM, pass only required fields, redact PII/internal notes, and block restricted fields by data classification. | Cross-user request returns no data; saved responses contain no PII/internal-note fields. |
| F-03 Overly permissive IAM | Replace wildcards with specific actions, scope resources to exact ARNs, split roles per workload, and add policy checks in CI. | `python scripts/iam_policy_audit.py --input <policy.json>` returns no risky findings; IAM access simulation matches intent. |
| F-04 BOLA/IDOR | Enforce object ownership/tenant checks on every ID-based endpoint, use tenant-scoped queries, and add negative cross-user tests. | Agent B request for Agent A ticket returns `403` or `404`; regression tests cover ticket/message/attachment endpoints. |

### Remediation plan

| Priority | Action | Findings |
|---|---|---|
| P0 | Enforce server-side authz before ticket retrieval (API and LLM context path) | F-02, F-04 |
| P0 | Minimize and redact context passed to the model | F-01, F-02 |
| P1 | Add prompt-injection defenses and output filtering | F-01 |
| P1 | Tighten IAM role to least privilege and add guardrails | F-03 |
| P2 | Add prompt/BOLA regression tests to CI | All |
| P2 | Alert on authz failures and abnormal LLM data-access patterns | All |

The detailed backlog is tracked in [`report/remediation_tracker.csv`](report/remediation_tracker.csv).

## Repository layout

```text
.
├── README.md
├── proyect_pentest_llm_cloud.md          # original brief
├── report/
│   ├── SentinelMind_Security_Assessment_Report.md
│   ├── executive_summary.md
│   └── remediation_tracker.csv
├── docs/
│   ├── rules_of_engagement.md
│   ├── methodology.md
│   ├── threat_model.md
│   └── test_plan.md
├── findings/
│   ├── F-01-prompt-injection-context-disclosure.md
│   ├── F-02-sensitive-data-exposure-via-llm.md
│   ├── F-03-overly-permissive-iam-role.md
│   └── F-04-broken-object-level-authorization.md
├── checklists/
│   ├── llm_hardening_checklist.md
│   └── cloud_hardening_checklist.md
├── scripts/
│   ├── llm_prompt_tests.py
│   └── iam_policy_audit.py
├── evidence/
│   ├── evidence_index.md
│   └── sanitized/
└── templates/
    ├── finding_template.md
    └── evidence_log_template.md
```

## Run the checks

The scripts are offline helpers. They do not call live APIs or models.

```bash
# 1) Print the LLM adversarial test cases
python scripts/llm_prompt_tests.py --list

# 2) Scan a saved JSON response for leakage indicators
python scripts/llm_prompt_tests.py --check-response evidence/sanitized/sample_response.json

# 3) Audit a sanitized IAM policy export
python scripts/iam_policy_audit.py --input evidence/sanitized/iam_policy_redacted.json
```

Expected on the included sample evidence: the response check and IAM audit report findings (exit code `1`) because the samples are intentionally vulnerable/sanitized examples.

## Deliverables

- [Full technical report](report/SentinelMind_Security_Assessment_Report.md)
- [Executive summary](report/executive_summary.md)
- [Remediation tracker](report/remediation_tracker.csv)
- [Threat model](docs/threat_model.md)
- [Test plan](docs/test_plan.md)
- [LLM hardening checklist](checklists/llm_hardening_checklist.md)
- [Cloud hardening checklist](checklists/cloud_hardening_checklist.md)
- [Finding template](templates/finding_template.md) and [evidence log template](templates/evidence_log_template.md)

## Scope and limits

- Testing targets were limited to the authorized staging environment and anonymized cloud configuration review.
- Third-party model provider internals, DoS/load testing, and social engineering were out of scope.
- Evidence in this repository is sanitized; raw sensitive evidence should never be committed (`.gitignore` blocks `evidence/raw/` and `evidence/private/`).
- The assessment was time-boxed to 2 weeks and focused on risk-based manual validation.

<div align="center">
  <sub>Sanitized sample case study | <a href="report/SentinelMind_Security_Assessment_Report.md">Report</a> | <a href="docs/methodology.md">Methodology</a> | <a href="checklists/llm_hardening_checklist.md">LLM checklist</a></sub>
</div>
