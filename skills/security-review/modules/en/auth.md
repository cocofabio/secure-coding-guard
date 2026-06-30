# Authentication, Sessions, JWT, and CSRF

Use when code handles login, signup, password reset, sessions, cookies, JWT,
OAuth, CSRF, or credentials.

Required defaults:

- Store passwords with Argon2id or bcrypt through a mature library.
- Never use raw hashes such as MD5, SHA1, or SHA256 for passwords.
- Pin JWT algorithms and verify signature, `exp`, `aud`, and `iss`.
- Use constant-time comparisons for secrets and tokens.
- Use framework session middleware with `HttpOnly`, `Secure`, `SameSite`, max
  age, idle timeout, and rotation on login or privilege change.
- Enable CSRF protection for cookie-authenticated state changes.

Red gate triggers:

- Hand-written auth/session logic.
- `alg:none`, signature disabled, or token decoded without verification.
- Password reset or login without rate limiting.
- CSRF middleware disabled on state-changing cookie-auth endpoints.

Residual risk:

- Session lifetime, reset semantics, and enumeration resistance remain partly
  semantic. Prefer framework implementations over custom code.
