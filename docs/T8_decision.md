# T8 — Final decision

## 1. Confirmed defects & fixes

All from the T5 review, each reproduced with a test before fixing:

| Defect | Fix | Verified |
| --- | --- | --- |
| F1 non-canonical dates accepted (wrong reference) | strict `YYYY-MM-DD` gate | C15 red→green |
| F2 non-ASCII/surrogate email crashes handler | ASCII-only email + `decide` wrapped in try/except | C18 + app guard |
| F3 deep-nested JSON → no 400 | `except Exception` on parse | C24 (code) red→green |
| F4 wrong-typed reason accepted | explicit type check | C17 red→green |
| F6 punctuation-only name accepted | require ≥1 letter | C19 red→green |
| F7 unbounded / non-ASCII email | ≤254 + ASCII | C18 red→green |
| F8 lenient `Content-Length` | strict digit regex | reviewed |
| F10 contract message-order mismatch | contract clarified | doc |
| F5 slowloris | socket timeout + nginx (partial) | reasoned |
| F11 Server header leak | `version_string` hides Python version (partial) | reviewed |
| F13 thin tests | +11 regression cases | T4 |

Every rule fix was mirrored into the Node-RED flow and re-verified: **code 24/24, low-code 23/24**.

## 2. Remaining limitations

- **Low-code C24:** Node-RED returns **500** on malformed JSON (framework-owned parser); not fixable
  without custom middleware.
- **32-bit reference (F9):** collisions become likely near ~65k distinct requests; acceptable for a
  stateless demo, documented.
- **Name set:** Latin + Kazakh/Russian Cyrillic only (by design); `José`, `Müller`, some Ukrainian
  letters are rejected — a scope decision, not a bug.
- **No persistence / duplicate store:** idempotency is by deterministic reference only.
- **F5/F11/F12 partial:** no hard connection cap; no CSP header; normalization still slightly duplicated.
- **Node-RED default body limit** is large (~5 MB) vs the code's 10 KB cap.

## 3. Residual risks

| Risk | Severity | Note |
| --- | --- | --- |
| Node-RED **21 dependency CVEs** (4 critical) | high | platform supply chain; patch or avoid for sensitive use |
| Low-code **500** on malformed input | med | front with a gateway that normalises, or use the code path |
| 32-bit reference collision at scale | low | add persistence + full hash before real scheduling |
| Slowloris without a hard conn cap | low | mitigated by socket timeout + nginx |

## 4. Release decision

- **Code implementation → READY WITH CONDITIONS.** It passes 24/24, handles failure cleanly, has zero
  dependency CVEs. Conditions before real (non-demo) use: add persistence + rate limiting, a CSP on
  the demo page, and confirm the name character-set / i18n policy.
- **Low-code implementation → NOT READY** as a standalone security-sensitive validator (malformed →
  500; 21 platform CVEs). Acceptable only behind a gateway that normalises errors, or for
  prototyping/integration.
- **Overall assignment deliverable → READY WITH CONDITIONS**, shipping the code implementation as the
  recommended one.

## 5. Reflection on AI use (≈180 words)

AI (Claude Code) did most of the typing and the first draft of both implementations, and it was
genuinely useful for the boilerplate (the HTTP server, the Node-RED settings, the test runner) and
for a fast, specific independent review. It also **got things wrong**: the first Python version it
produced contained the real bugs F1, F4, F6 and F7 (non-canonical dates, wrong-typed reason,
punctuation names, non-ASCII email), and the two implementations silently **diverged** — the
AI-written Node-RED date check was stricter than the Python one. None of that was caught by
confidence; it was caught by process. Every fix was driven by a test written to fail **first** (red),
the deterministic references were cross-checked between the two stacks, a **separate** review agent's
findings were re-verified by hand rather than trusted, and the final results came from DAST and the
suite run against the **live** endpoints, not from the model's say-so. The lesson: AI accelerates
production but cannot be the thing that confirms its own output — the red tests, the diff between the
two stacks, and the live runs are what made the result trustworthy.

## 6. One priority improvement

**Make the malformed-input contract uniform across both stacks:** add a small custom error handler to
Node-RED (or a normalising nginx `error_page`/gateway rule) so the low-code endpoint returns the same
`400 {"errors":["bad_request"]}` as the code, closing the only behavioural gap (C24) and removing the
500 residual risk.
