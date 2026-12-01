# T2 — Code implementation (Python)

Python 3 **standard library only** (no third-party runtime deps), in three separate layers:

- `code/validate.py` — **input validation** (field rules; pure, no I/O).
- `code/rules.py` — **business logic**: normalize → validate → decide; idempotent `APT-` reference.
- `code/app.py` — **transport**: a tiny `http.server` bound to `127.0.0.1:8120`; serves the demo form
  and `POST /api/appointment`; strict body handling (400 on malformed, 10 KB cap, socket timeout).
- `code/static/index.html` — demo form; renders results with `textContent` only (XSS-safe).

Validation, logic and transport are deliberately **separate** so each is testable and the rules can
be reused by the Node-RED port unchanged.

## Build & run

No build step. From `code/`:

```
python3 app.py            # http://127.0.0.1:8120  (A6_PORT to change the port)
curl -X POST http://127.0.0.1:8120/api/appointment \
     -H 'Content-Type: application/json' \
     -d '{"name":"Aru Zhan","email":"aru@example.com","date":"2026-12-03","time":"10:00"}'
```

In production it runs under PM2 behind nginx at `https://a6.systeam.kz`.

## AI prompts, significant edits, own decisions

- Prompt: *"Implement the contract in Python stdlib, three layers, HTTP+JSON, with an XSS-safe demo
  form."* The AI's first draft worked on the happy path but carried the bugs later found in review
  (F1 non-canonical dates, F4 wrong-typed reason, F6 punctuation names, F7 non-ASCII email).
- Own decisions: fixed `REFERENCE_TODAY` for reproducibility; **idempotent** reference via
  `sha1(name|email|date|time)`; errors returned **sorted**; unknown fields ignored; a 10 KB body cap
  and per-connection socket timeout as DoS guards.
- Significant edits (post-review, each test-driven): strict date gate, ASCII email, reason type check,
  name letter requirement, strict `Content-Length`, broad exception on JSON parse, `version_string`
  that hides the Python version. See T5 and the git history.
