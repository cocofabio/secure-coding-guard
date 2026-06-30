# Secrets, Crypto, PII, and Payments

Use when code handles API keys, encryption, tokens, personal data, payment,
pricing, invoices, subscriptions, or ledgers.

Required defaults:

- Secrets come from environment variables or secret managers, never source.
- Never put secrets in frontend bundles or logs.
- Use mature crypto libraries and AEAD modes; never design custom crypto.
- Minimize PII fields; encrypt at rest when sensitive; redact logs.
- Use payment provider SDKs for payment intents, idempotency, amount handling,
  and reconciliation.
- Do not trust client-supplied price, role, owner, discount, or payment status.

Non-overridable blockers:

- Verified secrets in source.
- Client-controlled payment amount or role accepted without server lookup.

Residual risk:

- Business invariants and reconciliation correctness require product/domain
  review. Keep provider defaults and red gate active.
