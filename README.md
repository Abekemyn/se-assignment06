# Assignment #06 — Code vs Low-code

One feature — an **Appointment Request Validator** — built two ways with identical inputs, rules and
outputs: **Python code** and a **Node-RED low-code** flow. KBTU Software Engineering · Student ID 20B030905.

- **Submission PDF:** [`report/Assignment06.pdf`](report/Assignment06.pdf) (single file; links back here)
- **Live demos:** code → https://a6.systeam.kz · low-code API → https://a6-lowcode.systeam.kz/api/appointment
- **AI assistant used:** Claude Code (fully allowed for this assignment)

## Layout

```
report/Assignment06.pdf     the submission (built from docs/ + screenshots)
docs/            T1 contract · T2 code · T3 low-code · T4 tests · T5 review · T6 security · T7 comparison · T8 decision · ai_use · timings.csv
code/            Python: validate.py / rules.py / app.py / static/index.html
lowcode/         Node-RED: function.js (source) · flows.json (exported flow) · settings.js · build_flow.py
tests/           cases.json (24 shared cases) · run.py (shared HTTP runner) · dast.py
docs/evidence/   test_results, security scans (semgrep, npm audit, DAST), screenshots
```

## Run the tests (against either endpoint)

```
python3 tests/run.py https://a6.systeam.kz          # code   -> 24/24
python3 tests/run.py https://a6-lowcode.systeam.kz  # low-code -> 23/24 (C24 is a documented Node-RED limit)
```

## Result

Code **24/24**, low-code **23/24**. Recommendation: ship the **code** implementation (clean failure
path, zero dependency CVEs, easier to review/port); keep low-code for prototyping/integration. See the PDF.

## Honesty

All tests, time measurements and review findings are real. The review was done by a separate agent
and verified by hand (regression tests red→green). No secrets or personal data in the repo; the
Node-RED editor is private (localhost-only, not proxied, password-protected).
