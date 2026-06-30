#!/usr/bin/env python3
"""Shared helpers for Secure Coding Guard hooks."""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Finding:
    rule_id: str
    level: str
    message: str
    path: str = "<input>"
    line: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "level": self.level,
            "message": self.message,
            "path": self.path,
            "line": self.line,
        }


RULES: list[tuple[str, str, str, re.Pattern[str]]] = [
    (
        "secret.aws_access_key",
        "BLOCK",
        "Looks like an AWS access key in source.",
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ),
    (
        "secret.private_key",
        "BLOCK",
        "Private key material must not be written to source.",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ),
    (
        "auth.password_md5_sha1",
        "BLOCK",
        "Do not use MD5/SHA1/SHA256 directly for password storage; use Argon2id or bcrypt.",
        re.compile(r"\b(?:md5|sha1|sha256)\s*\(|hashlib\.(?:md5|sha1|sha256)\s*\(", re.I),
    ),
    (
        "auth.jwt_none_or_unverified",
        "BLOCK",
        "JWTs must verify signatures with pinned algorithms, issuer, audience, and expiry.",
        re.compile(r"alg\s*[:=]\s*['\"]none['\"]|verify_signature\s*[:=]\s*False|jwt\.decode\s*\(", re.I),
    ),
    (
        "web.csrf_disabled",
        "BLOCK",
        "Do not disable CSRF protection on cookie-authenticated state-changing routes.",
        re.compile(r"csrf_exempt|csrf\s*[:=]\s*false|ignoreMethods\s*[:=]", re.I),
    ),
    (
        "xss.raw_html_sink",
        "BLOCK",
        "Raw HTML sinks require an explicit sanitizer and threat model.",
        re.compile(r"dangerouslySetInnerHTML|\.innerHTML\s*=|v-html\s*=", re.I),
    ),
    (
        "injection.shell_variable",
        "BLOCK",
        "Avoid shell execution with variables; use argument arrays and allowlists.",
        re.compile(r"shell\s*=\s*True|os\.system\s*\(|child_process\.exec\s*\(", re.I),
    ),
    (
        "injection.eval_exec",
        "BLOCK",
        "Do not evaluate untrusted input.",
        re.compile(r"\b(eval|exec)\s*\("),
    ),
    (
        "serialization.unsafe_load",
        "BLOCK",
        "Unsafe deserialization must be replaced with safe loaders or schema-validated JSON.",
        re.compile(r"pickle\.loads\s*\(|yaml\.load\s*\(", re.I),
    ),
    (
        "config.debug_true",
        "BLOCK",
        "Production debug mode must default off.",
        re.compile(r"debug\s*=\s*True|DEBUG\s*=\s*true", re.I),
    ),
    (
        "config.cors_wildcard_credentials",
        "BLOCK",
        "CORS wildcard must not be combined with credentials.",
        re.compile(r"origin\s*[:=]\s*['\"]\*['\"][\s\S]{0,160}credentials\s*[:=]\s*true", re.I),
    ),
    (
        "ssrf.direct_user_url_fetch",
        "WARN",
        "Server-side fetch from user-controlled URL needs allowlist and private-IP checks.",
        re.compile(r"(requests\.get|fetch|axios\.get)\s*\(\s*(?:req\.|request\.|user|url)", re.I),
    ),
]


HIGH_RISK_PATTERNS = [
    re.compile(r"/:id|<id>|\bfindById\b|\bget_object_or_404\b", re.I),
    re.compile(r"\bpayment\b|\bstripe\b|\bprice\b|\bcheckout\b", re.I),
    re.compile(r"\bpassword\b|\bsession\b|\bjwt\b|\blogin\b|\boauth\b", re.I),
    re.compile(r"\bpii\b|\bssn\b|\bemail\b|\bphone\b|\baddress\b", re.I),
    re.compile(r"\bisAdmin\b|\brole\b|\bownerId\b|\btenantId\b"),
]


def read_hook_input() -> dict[str, Any] | None:
    if sys.stdin.isatty():
        return None
    payload = sys.stdin.read()
    if not payload.strip():
        return None
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        return {"raw_stdin": payload}


def extract_tool_text(event: dict[str, Any]) -> tuple[str, str]:
    tool_input = (
        event.get("tool_input")
        or event.get("toolInput")
        or event.get("input")
        or event.get("arguments")
        or {}
    )
    if not isinstance(tool_input, dict):
        return "<input>", str(tool_input)

    path = (
        tool_input.get("file_path")
        or tool_input.get("path")
        or tool_input.get("notebook_path")
        or "<input>"
    )
    text_parts = []
    for key in ("content", "new_string", "command", "code", "text"):
        value = tool_input.get(key)
        if isinstance(value, str):
            text_parts.append(value)
    if not text_parts and isinstance(path, str) and path != "<input>":
        try:
            candidate = Path(path)
            if candidate.exists() and candidate.is_file():
                text_parts.append(candidate.read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            pass
    return str(path), "\n".join(text_parts)


def scan_text(text: str, path: str = "<input>") -> list[Finding]:
    findings: list[Finding] = []
    for rule_id, level, message, pattern in RULES:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append(Finding(rule_id, level, message, path, line))
    return findings


def scan_file(path: Path) -> list[Finding]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    return scan_text(text, str(path))


def has_high_risk_text(text: str) -> bool:
    return any(pattern.search(text) for pattern in HIGH_RISK_PATTERNS)


def format_findings(findings: list[Finding]) -> str:
    return "\n".join(
        f"{f.level} {f.rule_id} {f.path}:{f.line} - {f.message}" for f in findings
    )


def hook_host() -> str:
    return os.environ.get("SCG_HOOK_HOST", "auto").lower()


def is_claude_event(event: dict[str, Any] | None) -> bool:
    if not event:
        return False
    return "hook_event_name" in event or "hookEventName" in event or "CLAUDE_PROJECT_DIR" in os.environ


def emit_pretool_result(findings: list[Finding], event: dict[str, Any] | None) -> int:
    blocking = [f for f in findings if f.level == "BLOCK"]
    if not blocking:
        return 0

    message = format_findings(blocking)
    host = hook_host()
    if host == "claude" or (host == "auto" and is_claude_event(event)):
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": message,
                    }
                }
            )
        )
        return 0

    print(message, file=sys.stderr)
    return 2


def emit_stop_result(message: str, *, block: bool, event: dict[str, Any] | None) -> int:
    host = hook_host()
    if host == "claude" or (host == "auto" and is_claude_event(event)):
        if block:
            print(json.dumps({"decision": "block", "reason": message}))
        else:
            print(
                json.dumps(
                    {
                        "hookSpecificOutput": {
                            "hookEventName": "Stop",
                            "additionalContext": message,
                        }
                    }
                )
            )
        return 0
    if block:
        print(message, file=sys.stderr)
        return 2
    print(message)
    return 0
