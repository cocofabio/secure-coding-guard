# Dependencies and Slopsquatting

Use before installing packages or when imports, package manifests, lockfiles,
or Docker build steps change.

Required defaults:

- Check package existence in the official registry before installation.
- Block nonexistent names and likely slopsquatting variants.
- Prefer mature packages with maintenance history.
- Pin versions with lockfiles.
- Block HIGH/CRITICAL vulnerabilities only when a fix version exists; warn
  loudly when there is no fix path.

Non-overridable blockers:

- Package absent from the official registry.
- Name is suspiciously close to a known package and has weak provenance.

Use `scripts/depcheck/depcheck.py` or `hooks/pre-install-depcheck.py` for the
deterministic existence check.
