# Access Control

Use when code reads, updates, deletes, lists, exports, or administers resources.

Required defaults:

- Treat authentication and authorization as separate checks.
- Scope object queries by current subject, tenant, organization, or role.
- Use deny-by-default policies for resource access.
- Avoid direct object access by unscoped `id`.
- Keep admin and owner operations behind function-level authorization.

Red gate triggers:

- Route contains `/:id` or `<id>` and the query is not scoped.
- Code checks only `isAuthenticated` before touching another user's object.
- Request body can set `ownerId`, `userId`, `role`, `isAdmin`, or tenant.
- Admin endpoint has no explicit role or capability check.

Residual risk:

- The tool can detect missing or suspicious structure, but it cannot infer
  the correct business policy for every object.
