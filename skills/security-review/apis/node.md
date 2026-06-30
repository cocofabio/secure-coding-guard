# Node.js dangerous primitive map

Use these replacements when JavaScript or TypeScript code touches sensitive
data or untrusted input.

| Bad primitive | Safe default |
| --- | --- |
| `crypto.createHash("md5"|"sha1")` for passwords | `argon2` or `bcrypt` |
| `Math.random()` for tokens | `crypto.randomBytes()` or Web Crypto CSPRNG |
| `jwt.decode()` or `alg: "none"` | `jsonwebtoken.verify()` / `jose` with pinned algorithms, `aud`, `iss`, `exp` |
| template SQL strings | parameterized queries or ORM |
| `child_process.exec(userInput)` | `spawn`/`execFile` with argument arrays and allowlists |
| `dangerouslySetInnerHTML`, `innerHTML`, `v-html` | framework escaping; DOMPurify for explicit rich text |
| `fetch(req.body.url)` | allowlisted URL fetch wrapper with private-IP and redirect checks |
| raw upload filename | generated storage key plus content sniffing and size limits |
| `cors({ origin: "*", credentials: true })` | explicit origin allowlist |
| client-supplied `price`, `role`, `ownerId` | server-side lookup and authorization |
