# T5 — Agentic code review

A **separate agent** (not the one that wrote the code) reviewed the Python implementation with **no
automatic edits**, for correctness, security, maintainability, test coverage and failure handling. It
returned 14 findings (F1–F14). Each was then **verified by hand**: for F1, F3, F4, F6 and F7 a
regression test was written and run **red** against the live code before any fix (see T4 cases
C15/C17/C18/C19 and C24, and the red run recorded in the git history / `docs/evidence`).

Classification key: **Confirmed** (reproduced), **Plausible-unverified** (sound by reading, not
exploited in-session), **Info/intended** (real but required by the contract).

| ID | Finding | Sev | Classification | Evidence (location · repro/test) | Disposition |
| --- | --- | --- | --- | --- | --- |
| F1 | `date.fromisoformat` accepts non-canonical forms (`20261203`, ISO-week) → wrong/duplicate reference | high | **Confirmed** | `validate.py:validate_date` · test **C15** red→green | **Fixed** — strict `^\d{4}-\d{2}-\d{2}$` gate |
| F2 | Lone-surrogate / non-ASCII email reaches `sha1(...).encode()` → `UnicodeEncodeError`, no response | high | **Confirmed** | `rules.py:make_reference` · reviewer repro `"\ud800@x.com"` | **Fixed** — ASCII-only email (`validate_email`) + `decide` wrapped in try/except → 500 JSON, never a dropped connection |
| F3 | Deeply nested JSON raises `RecursionError`, not caught → no 400 (AC5 violation) | med | **Confirmed** | `app.py:do_POST` · test **C24** red→green (code) | **Fixed** — `except Exception` around `json.loads` |
| F4 | Wrong-typed `reason` (e.g. number) silently accepted | med | **Confirmed** | `validate.py:validate_reason` · test **C17** red→green | **Fixed** — explicit `isinstance` check |
| F5 | No socket timeout / unbounded threads → slowloris DoS | med | **Plausible-unverified** | `app.py` `ThreadingHTTPServer` | **Partially fixed** — `Handler.timeout=10`; nginx fronts it; a hard connection cap is a documented residual (T8) |
| F6 | Name regex accepts punctuation-only (`--`), and is narrow (`José` rejected) | low-med | **Confirmed** (the `--` half) | `validate.py:NAME_CHARS_RE` · test **C19** red→green | **Fixed** — require ≥1 letter; the Latin+KZ/RU letter set is the **intended** scope (documented in T1) |
| F7 | Email unbounded length, non-ASCII allowed | low-med | **Confirmed** | `validate.py:validate_email` · test **C18** red→green | **Fixed** — ≤254 chars, ASCII-only |
| F8 | `int(Content-Length)` lenient (`+1`, `1_0`, spaces) → smuggling-style risk | low | **Confirmed** | `app.py:do_POST` | **Fixed** — `re.fullmatch(r"\d+", ...)` |
| F9 | 32-bit reference → birthday collisions ~65k requests | low | **Info/intended** (contract) | `rules.py:make_reference` | **Documented** residual risk (T8); use full hash if persistence is added |
| F10 | Contract's sample `message` order differs from code output | low | **Confirmed** | `T1_contract.md` vs `rules.py` | **Fixed** — contract clarifies the message lists the sorted codes |
| F11 | HTTP hardening: Server header leaked Python version; no CSP; no Content-Type check | low | **Plausible-unverified** | `app.py:_send` | **Partially fixed** — `version_string` no longer leaks the Python version; demo page already XSS-safe (`textContent`); CSP/external-script = documented improvement |
| F12 | Duplicated normalization; `REFERENCE_TODAY` not injectable; `int(PORT)` can crash at import | low-med | **Confirmed** | `validate.py`/`rules.py` | **Partially fixed** — `REFERENCE_TODAY` now injectable via `A6_REFERENCE_TODAY`; dedup noted as future work |
| F13 | 13 tests miss many codes/edges (`date_invalid_format`, `reason_too_long`, missing fields, …) | med | **Confirmed** | `tests/cases.json` | **Fixed** — added 11 cases (C14–C24) |
| F14 | `reason` excluded from reference → same-slot different-reason share a reference | info | **Info/intended** (contract) | `rules.py` | **Documented**; C23 pins reason normalization |

## Summary

- **Confirmed:** F1, F2, F3, F4, F6, F7, F8, F10, F12, F13 (ten). **Plausible-unverified:** F5, F11
  (two). **Info/intended:** F9, F14 (two). No finding was **unsupported** — all 14 described a real
  property of the code; two were simply required by the contract rather than defects.
- **Fixed:** F1, F2, F3, F4, F6, F7, F8, F10 fully; F5, F11, F12 partially; F13 by new tests —
  well beyond the required "at least two significant fixes".
- Every fix was mirrored into the Node-RED function where it is a rule change (F4, F6, F7; F1's date
  gate was already present in the flow) and re-verified: **code 24/24, low-code 23/24** (C24 is the
  documented platform limitation, not a review defect).
