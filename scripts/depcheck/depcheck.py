#!/usr/bin/env python3
"""Registry existence and lightweight slopsquatting checks."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


POPULAR = {
    "npm": {
        "react",
        "next",
        "express",
        "lodash",
        "axios",
        "typescript",
        "vite",
        "vue",
        "webpack",
        "eslint",
        "jest",
    },
    "pypi": {
        "requests",
        "flask",
        "django",
        "fastapi",
        "numpy",
        "pandas",
        "pytest",
        "sqlalchemy",
        "pydantic",
        "cryptography",
    },
}


@dataclass(frozen=True)
class PackageFinding:
    package: str
    ecosystem: str
    level: str
    rule_id: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {
            "package": self.package,
            "ecosystem": self.ecosystem,
            "level": self.level,
            "rule_id": self.rule_id,
            "message": self.message,
        }


def distance(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (ca != cb),
                )
            )
        previous = current
    return previous[-1]


def registry_url(ecosystem: str, package: str) -> str:
    if ecosystem == "npm":
        return f"https://registry.npmjs.org/{urllib.parse.quote(package, safe='@/')}"
    if ecosystem == "pypi":
        return f"https://pypi.org/pypi/{urllib.parse.quote(package)}/json"
    raise ValueError(f"Unsupported ecosystem: {ecosystem}")


def exists_in_registry(ecosystem: str, package: str, timeout: float) -> bool:
    request = urllib.request.Request(registry_url(ecosystem, package), headers={"User-Agent": "secure-coding-guard/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def check_package(ecosystem: str, package: str, *, offline: bool, timeout: float) -> list[PackageFinding]:
    findings: list[PackageFinding] = []
    normalized = package.lower().strip()
    if not normalized or normalized.startswith("-") or normalized in {".", ".."}:
        return findings

    close_names = [
        name for name in POPULAR.get(ecosystem, set())
        if normalized != name and distance(normalized.replace("-", ""), name.replace("-", "")) <= 1
    ]

    exists = True if offline else exists_in_registry(ecosystem, package, timeout)
    if not exists:
        message = "Package does not exist in the official registry."
        if close_names:
            message += f" It is also close to: {', '.join(sorted(close_names))}."
        findings.append(PackageFinding(package, ecosystem, "BLOCK", "dep.not_found", message))
        return findings

    if close_names:
        findings.append(
            PackageFinding(
                package,
                ecosystem,
                "WARN",
                "dep.close_to_popular",
                f"Package name is close to popular package(s): {', '.join(sorted(close_names))}. Verify intent before installing.",
            )
        )

    return findings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check package existence before install.")
    parser.add_argument("packages", nargs="+")
    parser.add_argument("--ecosystem", choices=["npm", "pypi"], required=True)
    parser.add_argument("--offline", action="store_true", help="Skip registry calls; only run local name heuristics.")
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--json", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    findings: list[PackageFinding] = []
    try:
        for package in args.packages:
            findings.extend(check_package(args.ecosystem, package, offline=args.offline, timeout=args.timeout))
    except Exception as exc:  # Fail closed for pre-install checks.
        findings.append(
            PackageFinding("<registry>", args.ecosystem, "BLOCK", "dep.registry_error", f"Registry check failed: {exc}")
        )

    if args.json:
        print(json.dumps([finding.to_dict() for finding in findings], indent=2))
    else:
        for finding in findings:
            print(f"{finding.level} {finding.rule_id} {finding.ecosystem}:{finding.package} - {finding.message}")
    return 2 if any(f.level == "BLOCK" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
