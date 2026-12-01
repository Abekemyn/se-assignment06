# T7 — Comparison of the two approaches

## 1. Measured effort (real timestamps)

Times are **wall-clock between phase markers**, recorded with `date +%s` in this AI-assisted build
(`docs/timings.csv`). Honest caveat: they approximate relative effort, not human-hours, and the
**code was built first**, so its "setup" absorbed the one-time design of the rules; the low-code
"implementation" then **reused** that design (porting, not designing). Read them with that in mind.

| Phase | Code (Python) | Low-code (Node-RED) | Note |
| --- | --- | --- | --- |
| setup | 168 s | 14 s | code: no install, but carried rule design; low-code: `npm i node-red` |
| implementation | 62 s | 102 s | code: 3 layers from scratch; low-code: port rules into a function node + wire flow + security settings |
| debugging | 121 s | (folded) 22 s + mirror | review-driven fixes (F1–F8) applied to code and **mirrored** to the flow in one cycle |
| testing | 1 s | 1 s | same shared runner |
| **measured total** | **~352 s (5.9 min)** | **~139 s (2.3 min)** | low-code total is lower mainly because it reused the design and the fix cycle was counted under code |

**Reading:** the low-code path was quick to *wire* once the rules existed; the code path carried the
design and the harder failure-path work. Setup clearly favours code when the language is already
present; when a platform must be installed and learned, low-code adds that fixed cost.

## 2. Evidence matrix

| Criterion | Code (Python, stdlib) | Low-code (Node-RED) | Evidence |
| --- | --- | --- | --- |
| **Tests passed** | **24 / 24** | 23 / 24 | T4; C24 fails on low-code |
| **Failure-path control** | clean `400 {bad_request}` on malformed input | **500** (framework owns the JSON parser) | T4 C24, T6 DAST |
| **Customization** | total — any logic, any response shape, any header | constrained — `crypto` needs `functionGlobalContext`; parser/error path not customizable without middleware | T3, C24 |
| **Maintainability** | plain `.py` files, 3 layers, unit-testable, line-diffable in review | logic lives inside a function-node string in `flows.json`; harder to diff/review | repo |
| **Security — dependencies (SCA)** | **0 third-party deps** | **307 deps, 21 known vulns (4 critical/9 high)** | T6 `npm_audit.json` |
| **Security — SAST** | 1 informational (sha1, `usedforsecurity=False`) | 0 | T6 `semgrep.json` |
| **DoS posture** | 10 KB body cap + socket timeout | larger default body limit; no app-level cap | T6 DAST |
| **Portability / versioning** | runs anywhere Python 3 runs; text files version cleanly in git | needs the Node-RED runtime; flow JSON is less reviewable; platform must be version-pinned | repo |
| **Cost** | $0 (stdlib) | $0 (self-hosted OSS), but ~70 MB install + ongoing patching of 307 deps | T6 |
| **Time to wire a simple change** | edit code + restart | drag/rewire in the editor (visual) | — |
| **Speed to first working version (reused design)** | moderate | fast | T7 §1 |

## 3. Conclusion — which to choose

For **this** feature — a deterministic validator with a **strict failure contract** — **the code
(Python) approach is the better choice** and is what I would ship. It owns the whole request lifecycle
(a clean `400` instead of Node-RED's `500` on malformed input), carries **zero** dependency/CVE
surface against Node-RED's 307 deps / 21 vulns, and is far easier to review, test and port because it
is plain text in three small layers.

Node-RED is **not** a poor tool — it matched every business rule, was quick to wire visually, and is
an excellent fit when the job is **integrating services with little custom logic** (HTTP in → a few
transform/route nodes → HTTP out), where its palette and visual flow save real time. Its weaknesses
here are exactly the things this feature needs most: precise control of the error path and a small,
auditable surface.

**Recommendation:** ship the **code** implementation for this validator; keep the low-code flow as a
rapid-prototyping / integration option. Where a team lacks developers, the low-code version is a
reasonable second choice **if** the malformed-input `500` is fronted by a gateway that normalises it.
