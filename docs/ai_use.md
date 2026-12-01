# AI-use record

**AI assistant: Claude Code.** AI use was fully allowed for this assignment and was used throughout.
Every test result, time measurement and review finding in this report is real (not simulated).

| Stage | Date | Prompt (brief) | Output used | Problems found | Edits / own decisions | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| Contract & tests (T1) | 2026-12-01 | "Turn the brief into one deterministic validate+decide feature with a fixed reference date, exact rules, and ≥8 pre-written tests" | the contract and the 13 base cases | ambiguity in date window / idempotency | chose fixed `REFERENCE_TODAY`, sha1 idempotent reference; wrote tests before code | contract reviewed; references computed independently |
| Code (T2) | 2026-12-01 | "Implement in Python stdlib, 3 layers (validate/rules/transport), HTTP+JSON, demo form" | `code/*.py`, `static/index.html` | first draft had bugs (see T5) | split layers; XSS-safe `textContent`; 10 KB body cap | smoke test + full suite 24/24 |
| Low-code (T3) | 2026-12-01 | "Same feature in self-hosted Node-RED; export the flow; protect the editor" | `lowcode/function.js`, `flows.json`, `settings.js` | `crypto` not in function node; editor exposure | `functionGlobalContext` for crypto; localhost + unproxied `/_editor` + password | suite 23/24 vs live |
| Tests (T4) | 2026-12-01 | "Shared runner over HTTP for both endpoints; no simulated pass" | `tests/run.py` | the two stacks diverged (date strictness) | one runner for both; red before green | live runs on both demos |
| Review (T5) | 2026-12-01 | "Independent agent: review the Python code, classify findings, no auto-edits" | 14 findings | F1–F4, F6, F7 confirmed real bugs | re-verified each by hand; fixed 8+; mirrored to flow | regression tests red→green |
| Security (T6) | 2026-12-01 | "Threat model; run semgrep/npm audit; DAST probe; agent perms & prompt-injection" | scan configs + probe | sha1 (SAST); 21 Node-RED CVEs; 500 on malformed | assessed sha1 as non-security; scanned only own systems | semgrep.json, npm_audit.json, dast_*.txt |
| Comparison (T7) | 2026-12-01 | "Measured times + evidence matrix + recommendation" | matrix | time measurement is noisy | measured with timestamps; based verdict on evidence | timings.csv |
| Decision (T8) | 2026-12-01 | "Release decision + reflection + one improvement" | decision | — | Ready-with-conditions (code); Not-ready (low-code) | whole report |

**Sources of truth for every claim:** the git history (staged commits per task), the live endpoints
`https://a6.systeam.kz` and `https://a6-lowcode.systeam.kz`, and the evidence files under
`docs/evidence/` and `tests/`.
