# Injection and XSS

Use when code builds SQL/NoSQL queries, shell commands, templates, HTML, URLs,
or client-side rendering sinks.

Required defaults:

- Parameterize database queries.
- Avoid shell; when unavoidable, use argument arrays and allowlists.
- Keep framework auto-escaping on.
- Reject `javascript:` and dangerous URL schemes in user-provided links.
- Use DOMPurify or an equivalent sanitizer for explicit rich text.

BLOCK primitives:

- String-built SQL with untrusted input.
- `shell=True`, `os.system`, or `exec` with variables.
- `eval`, `exec`, unsafe deserialization.
- `dangerouslySetInnerHTML`, `innerHTML`, or `v-html` without a sanitizer.

Residual risk:

- Context-specific encoding and stored XSS through indirect sinks can remain
  after primitive checks. Keep rendering defaults conservative.
