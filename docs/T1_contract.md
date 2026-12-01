# T1 — Feature contract & baseline

**Assignment #06** · Abubakir Yntykbayev · ID 20B030905 · Software Engineering (KBTU)

## Application

**Appointment Request Validator** — a tiny, safe demo app. A person asks for an appointment slot;
the system validates the request against fixed rules and either **accepts** it (returning a stable
reference) or **rejects** it with a precise list of reasons. **Fictional data only** — no payments,
no real student records, no real credentials, no database of real people.

## The one function

`validateAppointmentRequest(input) → decision` — the single feature, implemented identically in two
approaches (code and low-code). Same inputs, same rules, same outputs.

## User, problem, scope (≈200 words)

**User.** A student or staff member who wants to request a fixed-length appointment (for example an
advising slot), and the small office that receives these requests.

**Problem.** Requests arrive with typos, past or weekend dates, out-of-hours times, and duplicates.
Someone has to check each one by hand, which is slow and inconsistent. The office needs one
deterministic check that accepts a well-formed request, rejects a bad one with clear reasons, and
never books the same request twice.

**Scope — in.** One pure validation+decision function exposed over a tiny HTTP+JSON endpoint, plus a
minimal HTML form to demonstrate it. Deterministic rules (a fixed "today" reference so results are
reproducible). Idempotent reference generation so a repeated identical request returns the same
reference.

**Scope — out.** No persistence/database, no authentication or accounts, no email sending, no
calendar integration, no payments, no real personal data. No multi-slot scheduling or capacity
limits (one request is judged on its own). These are deliberately excluded to keep the feature small,
safe and identical across both implementations.

## Rules (authoritative — both implementations follow these exactly)

Reference "today" is **fixed** at **2026-12-01** (`REFERENCE_TODAY`) so every result is reproducible.

| Field | Rule | Error code on failure |
| --- | --- | --- |
| `name` | required; trimmed length 2–60; letters (Latin/Cyrillic), space, `-`, `'` only; no `<` `>` | `name_invalid` |
| `email` | required; matches `^[^@\s]+@[^@\s]+\.[^@\s]+$` | `email_invalid` |
| `date` | required; `YYYY-MM-DD`, real date | `date_invalid_format` |
| `date` | strictly **after** 2026-12-01 | `date_past` |
| `date` | within 30 days (≤ 2026-12-31) | `date_too_far` |
| `date` | Monday–Friday only | `date_weekend` |
| `time` | one of `09:00 10:00 11:00 12:00 13:00 14:00 15:00 16:00` | `time_invalid` |
| `reason` | optional; trimmed length ≤ 200; no `<` `>` | `reason_too_long` / `reason_invalid_chars` |

- A **missing** required field yields its `*_invalid` / `*_invalid_format` code.
- Unknown/extra fields are **ignored**, not errors.
- `errors` is returned **sorted alphabetically** (deterministic).
- **Reference** (accepted only): `APT-` + first 8 hex of `sha1(name_norm + "|" + email_lower + "|" + date + "|" + time)`, uppercased. Same input → same reference (**idempotent**).
- **Normalization** (accepted): `name` trimmed + inner whitespace collapsed; `email` trimmed + lowercased; `reason` trimmed (or `null` if empty).

## Inputs / outputs / sample data

**Input (JSON):**
```json
{ "name": "Aru Zhan", "email": "aru@example.com", "date": "2026-12-03", "time": "10:00", "reason": "advising" }
```
**Accepted output:**
```json
{ "status": "accepted", "reference": "APT-XXXXXXXX",
  "appointment": { "name": "Aru Zhan", "email": "aru@example.com", "date": "2026-12-03", "time": "10:00", "reason": "advising" },
  "message": "Appointment request accepted." }
```
**Rejected output:**
```json
{ "status": "rejected", "errors": ["date_weekend","email_invalid"], "message": "Request rejected: email_invalid, date_weekend." }
```
**Malformed request (non-JSON / wrong type):** HTTP 400,
`{ "status":"rejected", "errors":["bad_request"], "message":"Invalid request body." }`

## Acceptance criteria (observable)

- **AC1 (happy path):** a valid request → `accepted` + an `APT-` reference + normalized fields.
- **AC2 (idempotency / repeated operations):** the same valid request submitted twice → identical reference both times.
- **AC3 (invalid input):** a request violating one rule → `rejected`, `errors` lists exactly that code, no reference.
- **AC4 (multiple errors + messages):** several violations → `errors` lists **all** offending codes (sorted) and a readable message.
- **AC5 (failure handling):** a non-JSON / empty / wrong-type body → HTTP 400, `errors:["bad_request"]`, service stays up (no crash).
- **AC6 (robustness):** unknown/extra fields are ignored; the known rules still decide the outcome.

## Tools & environment (baseline)

- OS: Linux (Ubuntu), server `vmi3033789`.
- Code approach: **Python 3.12.3** standard library only (no third-party runtime deps).
- Low-code approach: **Node-RED** (self-hosted, installed during T3; version recorded there), Node.js **v20.20.2**, npm **10.8.2**.
- Security tooling (installed during T6): semgrep (SAST), pip-audit (SCA), plus a custom DAST probe and `npm audit` for the Node-RED host.
- AI assistant: **Claude Code**.
- Baseline snapshot: this contract is the frozen starting point; the first code implementation is archived at `docs/evidence/first_code_snapshot/` (T2).

The shared test set (≥8 cases) was written from this contract **before** either implementation was
built or compared — see `tests/cases.json` and `docs/T4_tests.md`.
