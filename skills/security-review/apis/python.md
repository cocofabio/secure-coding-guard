# Python dangerous primitive map

Use these replacements when Python code touches sensitive data or untrusted
input.

| Bad primitive | Safe default |
| --- | --- |
| `hashlib.md5(password)` / `hashlib.sha1(password)` | `argon2-cffi` or `passlib` with Argon2id/bcrypt |
| `random.random()` for tokens | `secrets.token_urlsafe()` or `secrets.token_bytes()` |
| `pickle.loads(untrusted)` | JSON plus schema validation; signed payloads if integrity is required |
| `yaml.load(data)` | `yaml.safe_load(data)` |
| `subprocess.run(cmd, shell=True)` | `subprocess.run([program, arg], shell=False)` |
| f-string SQL | parameterized DB driver or ORM query builder |
| `requests.get(user_url)` | allowlisted destination fetch wrapper with private-IP and redirect checks |
| `open(os.path.join(base, user_path))` | safe join plus realpath prefix check |
| `debug=True` in production | environment-specific config, default debug off |
| hand-written session cookies | framework session middleware with `HttpOnly`, `Secure`, `SameSite`, and max age |
