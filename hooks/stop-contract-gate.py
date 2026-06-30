#!/usr/bin/env python3
"""Stop hook: surface missing high-risk security contracts."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.hook_common import emit_stop_result, has_high_risk_text, read_hook_input


TEXT_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rb", ".php", ".java", ".cs"}


def changed_files(root: Path) -> list[Path]:
    try:
        output = subprocess.check_output(
            ["git", "diff", "--name-only", "HEAD"],
            cwd=root,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        paths = [root / line.strip() for line in output.splitlines() if line.strip()]
        return [path for path in paths if path.exists() and path.suffix in TEXT_SUFFIXES]
    except Exception:
        return [
            path for path in root.rglob("*")
            if path.is_file()
            and path.suffix in TEXT_SUFFIXES
            and ".git" not in path.parts
            and "__pycache__" not in path.parts
        ][:200]


def contract_exists(root: Path) -> bool:
    if (root / "SECURITY_CONTRACT.md").exists():
        return True
    contracts = root / ".security" / "contracts"
    return contracts.exists() and any(contracts.glob("*.y*ml"))


def main() -> int:
    event = read_hook_input()
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("CODEX_PROJECT_DIR") or os.getcwd())
    risky_paths = []
    for path in changed_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if has_high_risk_text(text):
            risky_paths.append(path.relative_to(root))

    if not risky_paths or contract_exists(root):
        return 0

    message = (
        "Secure Coding Guard red gate: high-risk code changed without a security contract. "
        "Create `.security/contracts/<feature>.yaml` from `templates/sec-contract.yaml` "
        f"before release. Risky files: {', '.join(map(str, risky_paths[:8]))}"
    )
    block = os.environ.get("SCG_REQUIRE_CONTRACT", "0") == "1"
    return emit_stop_result(message, block=block, event=event)


if __name__ == "__main__":
    sys.exit(main())
