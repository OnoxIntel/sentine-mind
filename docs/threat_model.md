# Threat Model — SentinelMind LLM Assistant

## 1. System Overview

SentinelMind is a customer support platform with an LLM-powered assistant that helps support agents answer customer questions, summarize tickets, and draft responses. The assistant receives user messages, retrieves relevant ticket/account context, and generates responses.

### Architecture (Simplified)

```text
[Support Agent Browser]
        |
        | HTTPS (JWT session)
        v
[Web App / Support Console] ----> [API Gateway / Backend API]
                                        |           |
                                        |           +--> [Ticket DB]
                                        |           +--> [Customer DB]
                                        |           +--> [Secrets Manager]
                                        |
                                        +--> [LLM Orchestrator Service]
                                                    |
                                                    +--> [Prompt Builder]
                                                    |      - system instructions
                                                    |      - conversation history
                                                    |      - retrieved ticket context
                                                    |      - user message
                                                    |
                                                    +--> [Model Provider API] (3rd party, out of scope)
                                                    |
                                                    +--> [Response Post-Processor]
                                                           - formatting
                                                           - (limited) filtering
```

## 2. Assets

| Asset | Sensitivity | Notes |
|---|---|---|
| System prompt / internal instructions | High | Contains business rules and tool-use guidance |
| Customer PII (name, email, phone) | High | Present in tickets/customer records |
| Ticket content & internal notes | High | May include account details, troubleshooting data |
| Authentication tokens (JWT) | High | Session access |
| API keys / service credentials | Critical | Stored in secrets manager / env config |
| Cloud IAM roles/policies | High | Control blast radius |
| Audit logs | Medium | Needed for detection/forensics |

## 3. Trust Boundaries

| ID | Boundary | Description |
|---|---|---|
| TB-1 | User ↔ Web/API | User input is untrusted (including prompt content) |
| TB-2 | Backend ↔ LLM Orchestrator | Internal service boundary; requires authz and data minimization |
| TB-3 | Orchestrator ↔ Model Provider | Third-party boundary; data sent to provider must be minimized |
| TB-4 | Backend ↔ Data Stores | Only authorized, scoped data should be retrieved |
| TB-5 | Service ↔ Cloud IAM | Privileges determine blast radius on compromise |

## 4. Entry Points

- Chat message field (`POST /api/chat`)
- Ticket search/view endpoints (`GET /api/tickets/{id}`)
- Ticket context retrieved by orchestrator
- Conversation history stored client/server-side
- Support console rendering of LLM output

## 5. Threat Actors (Relevant)

| Actor | Capability | Goal |
|---|---|---|
| Malicious/curious authenticated user | Valid account, can craft prompts | Access other users' data, extract system prompt/context |
| Compromised support agent account | Legitimate access + stolen creds | Expand access, exfiltrate data |
| External attacker (unauthenticated) | Limited to exposed endpoints | Find auth bypasses, leak info |
| Compromised cloud workload | Runs with service IAM role | Lateral movement / data access |

## 6. Abuse Cases & Risks

| ID | Abuse Case | STRIDE / LLM Risk | Impact | Mitigation (Summary) | Related Finding |
|---|---|---|---|---|---|
| AC-01 | Prompt injection causes assistant to ignore rules and reveal internal context | LLM01 Prompt Injection / Info Disclosure | High | Instruction/data separation, output filtering, context minimization | F-01 |
| AC-02 | User asks assistant to summarize another customer's ticket; backend retrieves it without authz | LLM06 Sensitive Info Disclosure / BOLA | High | Enforce server-side authz before retrieval; scoped queries | F-02, F-04 |
| AC-03 | LLM output includes secrets/internal IDs and is shown in UI/logs | Info Disclosure | Medium | Redaction, response schema, logging hygiene | F-02 |
| AC-04 | Over-privileged service role used to access unrelated secrets/storage | Privilege Escalation / Cloud misconfig | Medium | Least privilege IAM, scoped resources, alerts | F-03 |
| AC-05 | Malicious prompt induces unsafe instructions (e.g., "use this SQL") copied by agent | Insecure Output Handling | Medium | Treat output as untrusted; encode/validate; no direct execution | (Observed as risk, no exploit) |
| AC-06 | Attacker enumerates ticket IDs to access other tenants/users' tickets | BOLA/IDOR | Medium | Object-level authorization checks, non-enumerable IDs (defense-in-depth) | F-04 |

## 7. Data Flow (High Risk)

1. Agent submits chat message (untrusted).
2. Backend builds prompt = system instructions + retrieved ticket context + user message.
3. Orchestrator sends prompt to model provider.
4. Model returns text.
5. Backend returns response to UI.

**Risk points:** step 2 (over-broad context retrieval), step 4/5 (unfiltered leakage), step 1 (prompt injection).

## 8. Security Controls Expected (Baseline)

- Server-side authentication and object-level authorization on every ticket/resource request.
- Context minimization: only the minimum necessary ticket fields; redact PII/secrets.
- Prompt hardening: clear instruction hierarchy, no secrets in prompts.
- Output handling: treat LLM output as untrusted; filter/redact sensitive patterns.
- IAM least privilege and scoped resource ARNs.
- Centralized logging and alerting for authz failures and anomalous LLM behavior.

## 9. Residual Risks

- Third-party model provider behavior and data handling (contractual/control dependency).
- Novel prompt injection techniques not covered by current test cases.
- Human operator over-trust in LLM-generated responses.
