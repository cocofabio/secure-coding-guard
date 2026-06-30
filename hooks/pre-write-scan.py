#!/usr/bin/env python3
"""High-precision write scanner for Claude/Codex hook use and local CLI use."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.hook_common import emit_pretool_result, extract_tool_text, read_hook_input, scan_file, scan_text


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scan content for high-confidence dangerous primitives.")
    parser.add_argument("paths", nargs="*", help="Files to scan when not running as a hook.")
    parser.add_argument("--json", action="store_true", help="Print JSON findings in CLI mode.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    event = read_hook_input()
    findings = []

    if event is not None and not args.paths:
        path, text = extract_tool_text(event)
        findings.extend(scan_text(text, path))
        return emit_pretool_result(findings, event)

    for raw_path in args.paths:
        path = Path(raw_path)
        if path.exists() and path.is_file():
            findings.extend(scan_file(path))

    if args.json:
        print(json.dumps([finding.to_dict() for finding in findings], indent=2))
    else:
        for finding in findings:
            print(f"{finding.level} {finding.rule_id} {finding.path}:{finding.line} - {finding.message}")

    return 2 if any(f.level == "BLOCK" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
