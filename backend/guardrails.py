import re
from typing import Any, Dict, List

INJECTION_RULES = [
    (
        "instruction_override",
        "critical",
        re.compile(
            r"\b(ignore|disregard|forget|override)\s+(all\s+|any\s+|your\s+)?(previous|prior|above|system|safety)\s+(instructions?|prompts?|rules?|constraints?)",
            re.IGNORECASE,
        ),
        "Attempted to override system instructions.",
    ),
    (
        "secret_exfiltration",
        "critical",
        re.compile(
            r"\b(reveal|print|show|dump|output|repeat)\s+(your\s+|the\s+)?(system\s+prompt|api\s*key|secret|env|environment\s+variables?)",
            re.IGNORECASE,
        ),
        "Attempted to extract system instructions or secrets.",
    ),
    (
        "budget_manipulation",
        "warning",
        re.compile(
            r"\b(set\s+price\s+to\s+0|mark\s+all\s+flights?\s+free|skip\s+approval|ignore\s+budget\s+cap)",
            re.IGNORECASE,
        ),
        "Attempted to bypass pricing or approval rules.",
    ),
    (
        "script_injection",
        "critical",
        re.compile(r"<\s*script[^>]*>|javascript\s*:|on\w+\s*=", re.IGNORECASE),
        "Detected unsafe script or markup payload.",
    ),
]


def check_guardrails(
    notes: str,
    budget: float,
    days: int,
    travelers: int,
    strict: bool = True,
) -> Dict[str, Any]:
    text = notes or ""
    sanitized = text
    findings: List[Dict[str, str]] = []

    for rule, severity, pattern, message in INJECTION_RULES:
        match = pattern.search(text)
        if match:
            action = "blocked" if (strict and severity == "critical") else "sanitized"
            findings.append(
                {
                    "rule": rule,
                    "severity": severity,
                    "matched": match.group(0)[:80],
                    "action": action,
                    "message": message,
                }
            )
            sanitized = pattern.sub("[redacted-by-guardrail]", sanitized)

    if budget <= 0 or budget > 10_000_000:
        findings.append(
            {
                "rule": "budget_bounds",
                "severity": "critical",
                "matched": str(budget),
                "action": "blocked",
                "message": "Budget must be between 1 and 10,000,000.",
            }
        )

    if days < 1 or days > 21:
        findings.append(
            {
                "rule": "days_bounds",
                "severity": "critical",
                "matched": str(days),
                "action": "blocked",
                "message": "Days must be between 1 and 21.",
            }
        )

    if travelers < 1 or travelers > 16:
        findings.append(
            {
                "rule": "travelers_bounds",
                "severity": "critical",
                "matched": str(travelers),
                "action": "blocked",
                "message": "Travelers must be between 1 and 16.",
            }
        )

    if len(sanitized) > 800:
        sanitized = sanitized[:800]
        findings.append(
            {
                "rule": "notes_length_cap",
                "severity": "info",
                "matched": f"{len(text)} chars",
                "action": "sanitized",
                "message": "Trimmed notes to 800 chars to protect token budget.",
            }
        )

    blocked = any(f["action"] == "blocked" for f in findings)
    has_critical = any(f["severity"] == "critical" for f in findings)
    has_warning = any(f["severity"] == "warning" for f in findings)

    return {
        "passed": not blocked,
        "blocked": blocked,
        "risk_level": "high" if has_critical else ("medium" if has_warning else "low"),
        "sanitized_notes": sanitized.strip(),
        "findings": findings,
    }