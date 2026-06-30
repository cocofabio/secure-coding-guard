#!/usr/bin/env python3
"""PreToolUse Bash hook: block nonexistent packages before install scripts run."""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.hook_common import emit_pretool_result, read_hook_input, Finding


DEP_MODULE = Path(__file__).resolve().parents[1] / "scripts" / "depcheck" / "depcheck.py"
spec = importlib.util.spec_from_file_location("scg_depcheck", DEP_MODULE)
depcheck = importlib.util.module_from_spec(spec)
assert spec and spec.loader
sys.modules["scg_depcheck"] = depcheck
spec.loader.exec_module(depcheck)


INSTALL_PATTERNS = [
    ("npm", re.compile(r"\b(?:npm\s+install|npm\s+i|pnpm\s+add|yarn\s+add)\s+([^;&|]+)")),
    ("pypi", re.compile(r"\b(?:pip(?:3)?\s+install|uv\s+add|poetry\s+add)\s+([^;&|]+)")),
]


def extract_packages(command: str) -> list[tuple[str, str]]:
    packages: list[tuple[str, str]] = []
    for ecosystem, pattern in INSTALL_PATTERNS:
        for match in pattern.finditer(command):
            chunk = match.group(1)
            for token in re.split(r"\s+", chunk.strip()):
                if not token or token.startswith("-") or token in {"&&", "\\"}:
                    continue
                if token.startswith(("http://", "https://", "git+", "./", "../")):
                    continue
                if ecosystem == "pypi":
                    token = re.split(r"[<>=!~\[]", token, 1)[0]
                packages.append((ecosystem, token))
    return packages


def command_from_event(event: dict | None) -> str:
    if not event:
        return ""
    tool_input = event.get("tool_input") or event.get("toolInput") or event.get("input") or {}
    if isinstance(tool_input, dict):
        return str(tool_input.get("command") or "")
    return ""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check package install commands before they run.")
    parser.add_argument("command", nargs="*", help="Command string to parse when not running as a hook.")
    parser.add_argument("--offline", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    event = read_hook_input()
    command = command_from_event(event) if event is not None else " ".join(args.command)
    packages = extract_packages(command)
    findings: list[Finding] = []

    for ecosystem, package in packages:
        for result in depcheck.check_package(ecosystem, package, offline=args.offline, timeout=8.0):
            findings.append(Finding(result.rule_id, result.level, result.message, f"{ecosystem}:{package}", 1))

    if event is not None:
        return emit_pretool_result(findings, event)

    print(json.dumps([finding.to_dict() for finding in findings], indent=2))
    return 2 if any(f.level == "BLOCK" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
