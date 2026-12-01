# T4 — Shared test set & results

The **24** test cases in `tests/cases.json` were written from the T1 contract **before** either
implementation existed (the first 13 were committed in T1; 11 regression cases C14–C24 were added
after the T5 review to cover gaps it found — they were run **red** against the code first, see T5).
Coverage: normal, boundary values, invalid input, repeated/idempotent operations, error messages,
and failure handling.

The **same** runner (`tests/run.py`) drives both endpoints over HTTP, so the comparison is on
identical inputs. **No simulated response is counted as a pass** — every row below is a real HTTP
call to the live endpoint. Evidence: `tests/results_code.json`, `tests/results_lowcode.json`
(runs against `https://a6.systeam.kz` and `https://a6-lowcode.systeam.kz`).

**Result: Code 24/24 · Low-code 23/24.**

| # | Category | Case | Expected | Code | Low-code | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | normal | Valid request (happy path) | accepted APT-14CB1DDB | PASS | PASS | PASS |
| C02 | boundary | Latest allowed date (+30 days, weekday) | accepted APT-CCE43F14 | PASS | PASS | PASS |
| C03 | boundary | Earliest allowed date (+1 day), last slot | accepted APT-622D9A1A | PASS | PASS | PASS |
| C04 | invalid | Date too far (+31 days) | rejected [date_too_far] | PASS | PASS | PASS |
| C05 | invalid | Date in the past (weekday) | rejected [date_past] | PASS | PASS | PASS |
| C06 | invalid | Weekend date | rejected [date_weekend] | PASS | PASS | PASS |
| C07 | invalid | Invalid email format | rejected [email_invalid] | PASS | PASS | PASS |
| C08 | invalid | Time slot outside business hours | rejected [time_invalid] | PASS | PASS | PASS |
| C09 | invalid | Injection/XSS in name and reason | rejected [name_invalid, reason_invalid_chars] | PASS | PASS | PASS |
| C10 | error-messages | Multiple violations at once | rejected [date_weekend, email_invalid, name_invalid, time_invalid] | PASS | PASS | PASS |
| C11 | repeated | Repeated identical request is idempotent | accepted APT-14CB1DDB (same ref) | PASS | PASS | PASS |
| C12 | failure-handling | Non-JSON body (text/plain) | HTTP 400, [bad_request] | PASS | PASS | PASS |
| C13 | robustness | Unknown/extra field is ignored | accepted APT-14CB1DDB | PASS | PASS | PASS |
| C14 | invalid | Impossible calendar date (2026-02-30) | rejected [date_invalid_format] | PASS | PASS | PASS |
| C15 | invalid | Non-canonical date "20261203" (F1) | rejected [date_invalid_format] | PASS | PASS | PASS |
| C16 | boundary | Reason too long (201 chars) | rejected [reason_too_long] | PASS | PASS | PASS |
| C17 | invalid | Wrong-typed reason (number) (F4) | rejected [reason_invalid_chars] | PASS | PASS | PASS |
| C18 | invalid | Non-ASCII email (F7) | rejected [email_invalid] | PASS | PASS | PASS |
| C19 | invalid | Punctuation-only name "--" (F6) | rejected [name_invalid] | PASS | PASS | PASS |
| C20 | invalid | All required fields missing | rejected [date_invalid_format, email_invalid, name_invalid, time_invalid] | PASS | PASS | PASS |
| C21 | boundary | Today not allowed (date_past edge) | rejected [date_past] | PASS | PASS | PASS |
| C22 | boundary | Sunday is a weekend | rejected [date_weekend] | PASS | PASS | PASS |
| C23 | normal | Whitespace-only reason → null | accepted APT-14CB1DDB | PASS | PASS | PASS |
| C24 | failure-handling | Deeply nested JSON (F3) | HTTP 400, [bad_request] | PASS | **FAIL** | code PASS / low-code FAIL |

## The one difference — C24

For a malformed JSON body (`[[[[…`), the **code** returns a clean `HTTP 400 {"errors":["bad_request"]}`.
**Node-RED returns `HTTP 500 Internal Server Error`** — its Express JSON body-parser rejects the
payload *before* the function node runs, and that framework error path is not customizable without
adding custom middleware. This is a real platform limitation (not a mock), confirmed live, and it is
carried into the comparison (T7) and the residual risks (T8). The code's own `C12` (text/plain) and
`C24` both pass because its transport layer owns the parse and the error shape.
