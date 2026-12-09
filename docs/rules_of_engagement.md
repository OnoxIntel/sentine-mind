# Rules of Engagement (ROE) — SentinelMind

**Document version:** 1.0  
**Date:** 2026-12-09  
**Project:** SentinelMind Security Assessment (sample/sanitized)

## 1. Purpose

This document defines the authorized boundaries, constraints, and communication rules for the SentinelMind security assessment. It ensures testing is controlled, safe, and aligned with the system owner's authorization.

## 2. Authorization

- Testing was authorized by the system owner for the **staging** environment only.
- Cloud review was performed using read-only configuration exports/review sessions (anonymized).
- No production systems, production data, or third-party provider infrastructure were targeted.

> This repository is a fictional sample. The ROE below reflects how a real engagement would be governed.

## 3. In-Scope Targets

| Asset | Description | Testing Allowed |
|---|---|---|
| `https://staging.sentinelmind.example` | Web support console (staging) | Manual web testing |
| `https://staging-api.sentinelmind.example/api/*` | Backend API (staging) | Manual API testing |
| `/api/chat` | LLM assistant endpoint | Adversarial prompt testing |
| `/api/tickets/*` | Ticket CRUD endpoints | Authn/authz testing |
| Cloud config (sanitized) | IAM policies, storage config, logging settings | Read-only config review |

## 4. Out of Scope

- Third-party LLM/model provider infrastructure and accounts
- Denial-of-service / load testing that degrades availability
- Social engineering, phishing, physical security
- Mobile clients (not part of this release)
- Production environment and real customer data
- Destructive actions (data deletion, ransomware simulation, persistence)

## 5. Allowed Test Types

- Manual web/API penetration testing (OWASP WSTG-aligned)
- LLM adversarial testing (prompt injection, context leakage, unsafe output handling)
- Authentication and authorization testing (IDOR/BOLA/BFLA checks)
- Configuration review (IAM, storage, secrets, logging)
- Evidence collection using sanitized screenshots/logs

## 6. Prohibited Actions

- Automated brute-force or credential stuffing against real accounts
- DoS/DDoS, traffic flooding, resource exhaustion
- Exfiltration of real sensitive data
- Modifying cloud infrastructure configuration
- Using unapproved third-party tools that transmit in-scope data externally

## 7. Test Accounts

| Role | Purpose |
|---|---|
| Support Agent (standard) | Baseline user access |
| Support Agent (alternate) | Object-level authorization tests |
| Team Lead | Privileged workflow validation |
| Admin | Role boundary verification (read-only validation) |

Credentials were provided by the system owner and rotated after the engagement (simulated).

## 8. Data Handling

- All evidence is sanitized before storage/sharing.
- Secrets, tokens, PII, and internal identifiers are redacted.
- Test payloads must not contain real customer data.
- Findings are reported with minimum necessary evidence.

## 9. Communication & Escalation

| Situation | Action |
|---|---|
| Critical vulnerability suspected | Pause testing on affected vector, notify point of contact immediately |
| Service instability observed | Stop testing, confirm system health, document timestamp |
| Scope question/ambiguity | Request written clarification before proceeding |
| Evidence contains sensitive data | Redact before storing; report handling incident |

**Points of contact (sample):** Engineering Lead, Platform Owner, Security Owner.

## 10. Testing Window

- Business hours preferred for high-impact tests.
- Low-risk manual testing allowed during agreed window.
- No testing during planned releases or incidents.

## 11. Reporting

- Daily informal status updates (sample).
- Final report with risk-ranked findings, evidence, and remediation roadmap.
- Re-test window available after remediation (out of this sample deliverable).

## 12. Acceptance

This ROE defines the boundaries for the sample project and mirrors professional engagement controls.
