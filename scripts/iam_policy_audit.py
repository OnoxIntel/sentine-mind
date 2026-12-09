#!/usr/bin/env python3
"""Simple IAM policy audit helper (offline).

Checks an IAM policy JSON file for common risky patterns:
- wildcard actions ("*")
- wildcard resources ("*")
- broad service wildcards (e.g., "s3:*")
- secretsmanager:GetSecretValue on wildcard resources

Usage:
  python scripts/iam_policy_audit.py --input evidence/sanitized/iam_policy_redacted.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


RISKY_ACTION_PREFIXES = ("iam:*", "s3:*", "kms:*", "secretsmanager:*", "sts:*")


def as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def audit_policy(policy: Dict[str, Any]) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    statements = as_list(policy.get("Statement"))
    for i, stmt in enumerate(statements, start=1):
        sid = stmt.get("Sid", f"Statement[{i}]")
        effect = stmt.get("Effect", "")
        actions = [str(a) for a in as_list(stmt.get("Action"))]
        resources = [str(r) for r in as_list(stmt.get("Resource"))]

        if effect != "Allow":
            continue

        for action in actions:
            if action == "*":
                findings.append({
                    "severity": "HIGH",
                    "statement": sid,
                    "issue": "Wildcard action '*' allows all actions",
                    "recommendation": "Replace with minimum required actions.",
                })
            elif action.endswith(":*"):
                sev = "HIGH" if action.lower().startswith(RISKY_ACTION_PREFIXES) else "MEDIUM"
                findings.append({
                    "severity": sev,
                    "statement": sid,
                    "issue": f"Broad service wildcard action '{action}'",
                    "recommendation": "Scope to specific actions required by the workload.",
                })

        for res in resources:
            if res == "*":
                findings.append({
                    "severity": "HIGH",
                    "statement": sid,
                    "issue": "Wildcard resource '*'",
                    "recommendation": "Scope to specific ARNs (bucket/prefix, secret ARN, log group).",
                })

        if any(a.lower() == "secretsmanager:getsecretvalue" for a in actions) and any(r == "*" for r in resources):
            findings.append({
                "severity": "HIGH",
                "statement": sid,
                "issue": "secretsmanager:GetSecretValue allowed on wildcard resource",
                "recommendation": "Restrict to explicit secret ARNs used by this service.",
            })

    # de-duplicate
    unique = []
    seen = set()
    for f in findings:
        key = (f["severity"], f["statement"], f["issue"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit an IAM policy JSON file for risky patterns")
    parser.add_argument("--input", required=True, help="Path to IAM policy JSON file")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    args = parser.parse_args()

    path = Path(args.input)
    policy = json.loads(path.read_text(encoding="utf-8"))
    findings = audit_policy(policy)

    if args.json:
        print(json.dumps({"file": str(path), "findings": findings, "count": len(findings)}, indent=2))
        return 1 if findings else 0

    print(f"IAM Policy Audit: {path}")
    print(f"Findings: {len(findings)}")
    if not findings:
        print("PASS - no risky patterns detected by basic checks.")
        return 0

    for f in findings:
        print(f"- [{f['severity']}] {f['statement']}: {f['issue']}")
        print(f"  Recommendation: {f['recommendation']}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
