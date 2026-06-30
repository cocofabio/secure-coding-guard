# L1 Enforcement Spec

This document defines how Secure Coding Guard blocks, warns, accepts risk, and
protects its own gate configuration.

## Principles

1. Cooperative walls are useful in the agent loop, but non-cooperative walls
   belong at pre-commit, CI, deploy, or release.
2. BLOCK must be high precision. Noisy checks become WARN so the wall does not
   get disabled.
3. Gate configuration cannot self-amputate. Project-local config can add
   context and acceptance records, but cannot disable core BLOCK rules.
4. Override releases only one gate. It never disables secure defaults or
   narrowed capability.

## Friction Matrix

| Level | Where | Behavior |
| --- | --- | --- |
| T0 probe | prompt/project guidance | Classify risk cheaply |
| T1 in-loop | before claiming done | Fast diff checks and secure defaults |
| T2 pre-commit | git commit | Non-cooperative staged checks |
| T3 CI/deploy | PR, merge, release | Full repo and heavyweight checks |

T1 should run fast checks only: dependency existence before install, secrets,
dangerous primitives, and small diff pattern checks. Full Semgrep, CodeQL, or
large scans belong in T2/T3.

## BLOCK Findings

Non-overridable:

- Verified secrets in source or frontend bundles.
- Nonexistent packages in official registries.
- Likely slopsquatting package names when provenance is weak.

Overridable only with risk acceptance:

- Password hashing with MD5/SHA1/SHA256.
- JWT `alg:none`, disabled verification, or decode-only auth.
- SQL/shell injection primitives.
- Unsafe deserialization or `eval`/`exec` on untrusted input.
- Raw HTML sinks without explicit sanitizer.
- Wildcard CORS with credentials.
- Production debug mode.
- Missing object-level authorization signal in high-risk resources.

## WARN Findings

- Medium or lower-confidence static findings.
- HIGH vulnerabilities with no available fix version.
- New or low-reputation packages that exist but lack trust signals.
- Security headers or CSP improvements that are context-dependent.

## Risk Acceptance

Suppression and override are the same primitive: explicit acceptance of a known
risk. Store at least:

```yaml
rule_id: ""
fingerprint: ""
file_or_component: ""
risk_level: ""
reason: ""
accepted_by: ""
accepted_at: ""
expires_at: ""
scope: ""
default_controls_preserved: true
```

Rules:

- Bind acceptance to a specific finding fingerprint.
- Expire acceptance by default.
- Do not create global silence.
- New findings of the same class still trigger.
- BLOCK override does not disable secure defaults, provider-backed flows,
  scoped queries, encryption, minimization, or narrowed capability.

## Config Integrity

- Core BLOCK rules ship with the plugin and are versioned.
- Project `.semgrepignore`, `.gitleaksignore`, hook config, and CI config cannot
  remove core BLOCK rules.
- Project config may add local allowlists or risk acceptance records only.
- T3 reads core rules from a trusted source, not from the untrusted PR branch.
- Changes to gate config, ignore files, or risk acceptance files are sensitive
  changes and should trigger review.

## Dependency Policy

- Query the official registry before running install scripts.
- BLOCK nonexistent packages and likely slopsquatting.
- BLOCK HIGH/CRITICAL vulnerable dependencies only when a fix version exists.
- WARN high-severity no-fix findings so users see the risk without dead-ending
  the build.
