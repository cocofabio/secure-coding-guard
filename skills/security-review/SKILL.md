---
name: security-review
description: Use when coding or reviewing authentication, authorization, login, sessions, JWT, OAuth, passwords, database queries, SQL/NoSQL, command execution, XSS, uploads, downloads, paths, SSRF, webhooks, payments, PII, secrets, crypto, CORS, admin APIs, dependency installation, npm/pip packages, or security-sensitive AI integrations. Also use for Chinese requests mentioning 登录, 权限, 数据库, 上传, 支付, 个人数据, 后台接口, 密钥, 加密, 依赖, 越权, 注入, 跨站, 文件上传, SSRF, or vibe coding 安全.
---

# Secure Coding Guard

Use this skill as a friction-scaled guardrail for AI-assisted coding. Stay quiet
for harmless work. Become explicit at security boundaries.

## Language and Loading

Use the user's language for responses. Load only the relevant files:

- English references: `references/en/`
- Chinese references: `references/zh-CN/`
- English modules: `skills/security-review/modules/en/`
- Chinese modules: `skills/security-review/modules/zh-CN/`
- API bad-to-good maps: `skills/security-review/apis/`

Always read `references/<lang>/security-defaults-baseline.md` for high-risk
features. Read `references/<lang>/L1-enforcement-spec.md` when a tool finding,
override, suppression, dependency check, or red gate is involved.

## Friction Levels

1. No trigger: UI, copy, docs, tests, harmless refactors, and code that does
   not touch untrusted input, credentials, persistence, permissions, network
   fetches, or dependency changes. Do not interrupt.
2. Quiet defaults: ordinary CRUD, validation, and rendering. Generate secure
   patterns by default and mention only material security choices.
3. Guided check: auth, authz, database, upload, SSRF, PII, secrets, crypto,
   CORS, admin APIs, and dependency changes. Load the matching module and run
   diff-scoped checks when tools are available.
4. Red gate: payments, admin authorization, sensitive PII, hand-written
   authentication/session logic, and obvious missing object-level auth. Require
   a security contract, keep narrowed defaults, and leave an evidence trail.

## Workflow

1. Classify the task before coding or review:
   - Identify trust boundaries, data classification, authn/authz surface, and
     dependency changes.
   - If none apply, continue normally.
2. Route to the smallest relevant module:
   - Object access, route IDs, resource ownership -> `access-control.md`
   - Login, password, JWT, session, CSRF -> `auth.md`
   - SQL, shell, XSS, template rendering -> `injection-xss.md`
   - Upload, download, paths, SSRF, webhooks -> `upload-ssrf.md`
   - Secrets, crypto, PII, payments -> `data-payment.md`
   - CORS, debug, headers, deployment -> `config-deploy.md`
   - New imports or package installs -> `dependencies.md`
   - LLM tools, prompts, agent actions -> `ai-integration.md`
3. Apply non-negotiable defaults:
   - Parameterize queries; never concatenate untrusted input into SQL/shell.
   - Scope every object query by the current subject; authn is not authz.
   - Store secrets outside source and frontend bundles.
   - Use provider SDKs for payments; do not trust client price, role, or owner.
   - Use mature auth/session/crypto libraries; do not hand-roll primitives.
4. Enforce deterministic findings:
   - BLOCK only high-confidence findings from the enforcement spec.
   - WARN lower-confidence or no-fix findings; do not block on noisy signals.
   - For dependencies, check registry existence before install.
5. Handle risk acceptance:
   - Suppression and override are the same primitive: explicit, scoped,
     reasoned, expiring, and auditable.
   - Override releases only the specific gate. It never disables secure
     defaults, narrowed capability, or core rules.
6. Finish honestly:
   - If BLOCK findings remain, do not claim the work is complete.
   - If semantic risk remains, state the red gate and required human review.
   - Report checks run, findings, accepted risk, and residual risk briefly.

## Output Contract

For guided or red-gate work, include:

- Security surface: what triggered the skill.
- Defaults applied: concrete controls added or preserved.
- Gate result: BLOCK/WARN/INFO summary.
- Evidence: contract path or risk acceptance path when created.
- Residual risk: only what remains material.
