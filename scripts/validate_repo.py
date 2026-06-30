#!/usr/bin/env python3
"""Repository self-checks for Secure Coding Guard."""

from __future__ import annotations

import json
import py_compile
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REQUIRED = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    "skills/security-review/SKILL.md",
    "references/en/security-defaults-baseline.md",
    "references/zh-CN/security-defaults-baseline.md",
    "hooks/hooks.json",
    "templates/CLAUDE.md.snippet",
    "templates/AGENTS.md.snippet",
]


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).exists():
            errors.append(f"missing required file: {rel}")

    for rel in [
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".codex-plugin/plugin.json",
        ".agents/plugins/marketplace.json",
        "hooks/hooks.json",
        "templates/codex-hooks.json",
    ]:
        path = ROOT / rel
        if path.exists():
            try:
                load_json(path)
            except Exception as exc:
                errors.append(f"invalid JSON {rel}: {exc}")

    for path in list((ROOT / "hooks").rglob("*.py")) + list((ROOT / "scripts").rglob("*.py")):
        try:
            py_compile.compile(str(path), doraise=True)
        except Exception as exc:
            errors.append(f"python compile failed {path.relative_to(ROOT)}: {exc}")

    if (ROOT / ".claude" / "settings.local.json").exists():
        errors.append(".claude/settings.local.json must not be published")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Secure Coding Guard repo validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
