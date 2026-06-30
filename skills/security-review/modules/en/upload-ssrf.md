# Upload, Path, SSRF, and Webhook Boundaries

Use when code accepts files, file paths, URLs, webhooks, imports, exports, or
server-side fetches.

Required defaults:

- Validate file content, not just extension or client MIME.
- Generate storage names; do not trust original filenames.
- Store uploads outside executable web roots or use object storage.
- Enforce size limits and type allowlists.
- Safe-join paths and verify realpath stays inside the allowed base.
- For server-side fetches, allowlist destinations or block private, loopback,
  link-local, and metadata IP ranges after DNS resolution.
- Re-check redirects before following them.

Red gate triggers:

- `requests.get(user_url)`, `fetch(userUrl)`, or webhook callbacks from request
  input without a destination policy.
- Path joins with user input and no realpath prefix check.
- Uploads stored under public executable directories.
