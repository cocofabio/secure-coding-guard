# Security Defaults Baseline

This document defines the secure defaults and honest residual-risk boundaries
for Secure Coding Guard. Enforcement details live in `L1-enforcement-spec.md`.

## Layer Model

| Layer | Meaning | Product behavior |
| --- | --- | --- |
| L1a deterministic detectors | Tools can reliably detect the issue | Run automatically; BLOCK only high-confidence findings |
| L1b dangerous primitive gate | The dangerous primitive can be detected and replaced | Treat former L2a as L1 enforcement |
| L2b secure assembly defaults | No reliable detector, but a safe implementation pattern exists | Generate safe defaults quietly |
| L3a red-gate signals | Coarse structure suggests semantic risk | Narrow capability and require a contract |
| L3b semantic residuals | Tools and templates cannot prove correctness | State residual risk; require human review for high-risk release |

L1b proves a negative: the dangerous primitive is absent. It does not prove the
positive behavior is correct. Removing `md5` does not prove authentication is
safe. Importing a sanitizer does not prove every sink is sanitized.

## L1a Deterministic Surfaces

- Secrets in source, frontend bundles, or logs.
- Nonexistent or likely slopsquatted dependencies.
- String-built SQL/NoSQL and shell injection.
- Unsafe deserialization and `eval`/`exec`.
- Weak random for tokens.
- Production debug, wildcard CORS with credentials, default credentials.
- XSS sinks such as raw HTML assignment without sanitizer.

## L1b Dangerous Primitive Replacements

- Password hashes: replace MD5/SHA1/SHA256 with Argon2id or bcrypt.
- JWT: reject `alg:none`, disabled signature checks, and decode-only auth.
- CSRF: reject explicit CSRF exemptions on cookie-authenticated mutations.
- HTML sinks: reject raw HTML sinks unless the rich-text path is explicit and sanitized.
- Crypto: reject hard-coded IVs, ECB, and hand-written crypto.
- Serialization: replace unsafe pickle/YAML with JSON or safe loaders.

## L2b Secure Defaults

- Authentication: framework sessions, bounded lifetimes, rotation on login or privilege change.
- Authorization: scoped data access layer and deny-by-default policies.
- Uploads: content sniffing, size limits, generated names, isolated storage.
- SSRF: destination allowlists, private-IP blocking after resolution, redirect re-checks.
- Input validation: schema boundaries and field allowlists.
- Rate limiting: login, reset, public expensive endpoints, and unbounded queries.
- Payments: provider SDKs, idempotency, server-side amount lookup.
- PII: minimization, encryption at rest where sensitive, log redaction.

## L3a Red-Gate Signals

Trigger a red gate when code:

- Accesses a resource by request ID without owner/tenant/role scoping.
- Accepts client-supplied `role`, `isAdmin`, `ownerId`, `price`, or payment status.
- Implements custom authentication, session cookies, password reset, crypto, or payment flows.
- Stores sensitive PII without a data classification note.
- Gives an LLM or agent broad write, network, filesystem, payment, or account tools.

Red gate means: narrow capability, preserve secure defaults, require a security
contract, and record residual risk before claiming release readiness.

## L3b Semantic Residuals

These cannot be made safe by prompt or primitive checks alone:

- Which exact user may access which exact object.
- Whether a business transaction preserves product invariants.
- Race conditions in payment, inventory, entitlement, or role changes.
- Session lifecycle correctness across all edge cases.
- Whether a human-facing AI tool should take a real-world side effect.

For vibe coding, the responsible default is smaller capability, provider-backed
flows, conservative data exposure, and a visible review gate.
