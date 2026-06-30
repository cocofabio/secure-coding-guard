# Secure Coding Guard

**Newer, larger models did not produce safer code.**

Secure Coding Guard is a bilingual Claude Code + Codex plugin that adds
security tripwires for AI-assisted coding. It is inspired by two observations
from recent AI coding research: coding activity can rise much faster than
shipped, reviewed software, and agent-generated code can still miss basic
security properties even when the model is newer or larger.

The goal is not to turn every edit into a security audit. The goal is to make
safe defaults quiet, deterministic blockers precise, and high-risk surfaces
hard to ship by accident.

## What it does

- Routes AI coding tasks into a security workflow when they touch authentication,
  authorization, database queries, uploads, payments, PII, admin APIs, SSRF,
  secrets, crypto, CORS, or new dependencies.
- Runs deterministic high-confidence checks before risky writes and installs.
- Separates gates from defaults: an override can release one finding, but it
  cannot disable secure defaults or shrink the core ruleset.
- Provides English and Chinese references, modules, and project snippets.
- Ships as one repository with two adapters: Claude Code plugin metadata and
  Codex plugin metadata.

## Repository layout

```text
secure-coding-guard/
├── .claude-plugin/             # Claude plugin manifest and marketplace catalog
├── .codex-plugin/              # Codex plugin manifest
├── .agents/plugins/            # Codex marketplace catalog
├── skills/security-review/     # Bilingual security-review skill
├── hooks/                      # Deterministic hook scripts and hook configs
├── scripts/depcheck/           # Registry existence / slopsquatting CLI
├── references/                 # EN/ZH baseline and enforcement specs
├── rulesets/                   # Core gate rule descriptions and checksums
├── templates/                  # CLAUDE.md, AGENTS.md, contract, acceptance templates
└── tests/                      # Standard-library tests and fixtures
```

## Claude Code

Install the marketplace from this repository, then install the plugin:

```text
/plugin marketplace add <this-repo-url>
/plugin install secure-coding-guard@secure-coding-guard
```

For local development:

```bash
claude --plugin-dir .
```

Optional project probe:

```bash
cp templates/CLAUDE.md.snippet CLAUDE.md
```

The Claude adapter uses `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`,
`skills/security-review/SKILL.md`, and `hooks/hooks.json`.

## Codex

Codex can load the plugin metadata and skill from `.codex-plugin/plugin.json`.
For local marketplace testing, add the repository marketplace:

```bash
codex plugin marketplace add <this-repo-url>
```

Optional project probe:

```bash
cp templates/AGENTS.md.snippet AGENTS.md
```

Codex hook installation is intentionally explicit. Copy
`templates/codex-hooks.json` to `.codex/hooks.json` in the target project and
replace `__PLUGIN_ROOT__` with this plugin directory. This avoids hidden hook
execution in projects that have not opted in.

## Quick checks

Run the local validation suite:

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
```

Try the scanners:

```bash
python3 hooks/pre-write-scan.py tests/fixtures/vulnerable.py
python3 scripts/depcheck/depcheck.py --ecosystem pypi requests
```

## Safety model

Secure Coding Guard uses four levels of friction:

| Level | When | Behavior |
| --- | --- | --- |
| No trigger | UI, docs, tests, harmless refactors | Stay quiet |
| Quiet defaults | Ordinary CRUD or validation | Prefer safe generation patterns |
| Guided check | Auth, authz, uploads, PII, SSRF, new deps | Load the relevant module and run diff checks |
| Red gate | Payments, admin authz, sensitive PII, hand-written auth/session logic | Require a security contract, keep secure defaults, and leave evidence |

Hard blockers are deliberately narrow: verified secrets, nonexistent or likely
slopsquatted packages, and high-confidence dangerous primitives. Lower-confidence
findings are warnings so the guard does not become noise.

## Design principles

- **Gate vs. score separation**: only high-precision findings block.
- **Override only opens one gate**: it never disables secure defaults.
- **Config cannot self-amputate**: project-local ignore files cannot turn off
  the core ruleset.
- **L2a is enforced as L1b**: dangerous primitives such as `md5` passwords,
  `alg:none`, `csrf_exempt`, and raw HTML sinks are treated as deterministic
  gates.
- **L3 remains honest**: business logic, object-level authorization, payment
  invariants, and subtle session semantics get narrowed and flagged, not falsely
  "solved" by a prompt.

## Status

This is an early public plugin skeleton. It is useful as a safety workflow and
deterministic tripwire layer, not as a substitute for threat modeling, security
review, SAST/DAST, or penetration testing.
