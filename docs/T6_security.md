# T6 — Security

Scope note: **only our own systems were scanned** (`a6.systeam.kz`, `a6-lowcode.systeam.kz`, the
local code). No third-party target was probed.

## 1. Threat model

**Assets:** the integrity of the accept/reject decision; service availability; the server host; the
Node-RED editor; no personal data is stored (fictional inputs only), so confidentiality risk is low.

**Trust boundaries:**
1. Internet → nginx (TLS termination, `*.systeam.kz`).
2. nginx → the app (`127.0.0.1:8120`) / the Node-RED endpoint (`127.0.0.1:8121`, only `/api/appointment` proxied).
3. The Node-RED **editor** (`/_editor`) — a privileged surface — is inside the boundary: localhost-only, not proxied, password-protected.

**Attack surfaces:** the single `POST /api/appointment` JSON endpoint (untrusted body); the demo HTML
page (reflected input); the Node-RED admin API; the dependency supply chain.

**Likely abuse:** malformed/oversized bodies to crash or hang the service (DoS); XSS via reflected
input on the demo page; injection via the name/email/reason fields; discovery and takeover of the
Node-RED editor; exploiting a vulnerable transitive dependency.

## 2. Input / output validation

- **Input:** every field is validated against an allowlist (slots), strict formats (date regex,
  ASCII email ≤254), length bounds, and a `<`/`>` reject on free-text. Unknown fields are ignored.
  Wrong types are rejected, not coerced (post-F4 fix).
- **Output:** JSON only, with `X-Content-Type-Options: nosniff`. The demo page renders every value
  with `textContent` (never `innerHTML`), so reflected input cannot execute.

## 3. Injection / XSS / transport — DAST results (live)

`tests/dast.py` against both live endpoints (evidence: `docs/evidence/security/dast_*.txt`):

| Probe | Code | Low-code |
| --- | --- | --- |
| `<img onerror>` in name | rejected `name_invalid`, no HTML reflected | same |
| `<script>` in reason | rejected `reason_invalid_chars` | same |
| `' OR '1'='1` email | rejected `email_invalid` | same |
| CRLF in reason | accepted; returned as JSON-escaped **data** (not a header) — no header injection | same |
| Oversized body (~20 KB) | **HTTP 400** (10 KB body cap) | HTTP 200 (no small-body cap; default ~5 MB) |
| Malformed JSON | **HTTP 400** `bad_request` | **HTTP 500** (framework error) |

No XSS reflection and no SQL/NoSQL store exists (the service has no database). The code has a tighter
DoS posture (10 KB body cap, socket timeout) and a clean 400 on malformed input; **Node-RED 500s on
malformed JSON** and accepts much larger bodies.

## 4. SAST / DAST / SCA

- **SAST (semgrep 1.187.0, `p/python` + `p/javascript`):** 1 finding — `insecure-hash-algorithm-sha1`
  at `rules.py:22`. **Assessed:** sha1 is used only as a non-secret deterministic identifier (marked
  `usedforsecurity=False`), not for integrity or passwords. Accepted with rationale; moving to a
  truncated sha256 is a no-risk option but would change every reference value. Evidence:
  `docs/evidence/security/semgrep.json`.
- **DAST:** the custom probe above (no 5xx on handled input; no reflection). The one real 5xx is
  Node-RED's 500 on malformed JSON (C24).
- **SCA:**
  - **Code:** `grep` of imports shows **only Python standard library** (`re, datetime, hashlib, json,
    os, http`) → **zero third-party runtime dependencies** → empty supply-chain surface.
  - **Low-code:** `npm audit` on `node-red@4.0.9` → **307 dependencies, 21 known vulnerabilities
    (4 critical, 9 high, 6 moderate, 2 low)**. Evidence: `docs/evidence/security/npm_audit.json`.
    These are in the platform, not our flow, but they are part of the deployed attack surface.

## 5. Authorization, public exposure, secrets

- No user auth is needed (no accounts; `has_auth=false`). The **Node-RED editor** is the one
  privileged surface: bound to `127.0.0.1`, not proxied by nginx, and password-protected
  (bcrypt via env). The public surface is only `POST /api/appointment`.
- **Secrets:** none in the repo. The admin password hash and `credentialSecret` come from
  environment variables; a pre-push scan (grep for tokens/keys/`.env`) is clean.

## 6. AI agent — tool permissions & prompt-injection exposure

- The build used **Claude Code** with file, shell, and network tools. Mitigations actually applied:
  the independent review agent ran **read-only** (no edits); scans targeted **only our own**
  systems; new services bound to `127.0.0.1` behind nginx; no secrets printed.
- **Prompt-injection exposure of the product:** the service treats the request body purely as
  **data** — it is parsed, validated, and compared, never `eval`'d, templated into HTML, or executed.
  There is no LLM in the runtime path, so there is no model to inject. The demo page's `textContent`
  rendering means attacker-controlled strings cannot become markup or script.
- **Prompt-injection exposure of the build:** untrusted inputs (e.g. the vulnerable-dependency
  report, web-less) were handled as data; no fetched/untrusted content was executed as instructions.

## 7. Security checklist

| Control | Code | Low-code |
| --- | --- | --- |
| Input validation (allowlist, formats, length, types) | ✓ | ✓ |
| Output encoding / no XSS reflection | ✓ (`textContent`) | ✓ (JSON only) |
| Malformed-body handling | ✓ 400 | ✗ 500 (platform) |
| Body-size / DoS guard | ✓ 10 KB + socket timeout | partial (large default) |
| HTTPS only, HSTS redirect | ✓ | ✓ |
| No secrets in repo | ✓ | ✓ (env) |
| Admin surface protected | n/a | ✓ localhost + unproxied + password |
| SCA clean | ✓ 0 deps | ✗ 21 vulns in platform |
| SAST clean | 1 informational (sha1) | 0 |
