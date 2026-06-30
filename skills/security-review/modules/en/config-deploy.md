# Configuration and Deployment

Use when code touches CORS, debug mode, error handling, headers, cookies,
network binding, deployment, or environment configuration.

Required defaults:

- Production debug off.
- CORS uses explicit allowlists; never wildcard with credentials.
- Add security headers through framework middleware.
- Avoid default credentials.
- Do not expose stack traces, internal paths, schemas, or secrets to users.
- Bind services with least exposure needed.

BLOCK primitives:

- `debug=True` or equivalent production setting.
- CORS wildcard combined with credentials.
- Default admin credentials in source.

Residual risk:

- CSP correctness and deployment topology are partly contextual. Keep defaults
  conservative and document required environment variables.
