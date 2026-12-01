# T3 — Low-code implementation (Node-RED)

Self-hosted **Node-RED v4.0.9** on the owner's server (no third-party account, no paid plan).

## Workflow

```
[ http in: POST /api/appointment ] → [ function: validate + decide ] → [ http response ]
```

- **Inputs:** the `http in` node receives the POST and parses the JSON body into `msg.payload`.
- **Rules:** the `function` node holds the **same rules** as the Python code (ported 1:1) — name/
  email/date/time/reason validation, the `REFERENCE_TODAY = 2026-12-01` window, the weekday and
  slot checks, and the idempotent `APT-` reference (sha1). Source: `lowcode/function.js`.
- **Outputs:** the function sets `msg.statusCode` (200 or 400) and `msg.payload` (the decision JSON);
  the `http response` node returns it with `Content-Type: application/json` and `X-Content-Type-Options: nosniff`.
- **Sample data:** the same shared runner (`tests/run.py`) drives this endpoint over HTTP, exactly as
  for the code version, so the two are compared on identical inputs. (Node-RED `inject` nodes could
  also carry sample payloads; the HTTP runner was used for parity.)

Exported flow: `lowcode/flows.json` (regenerate from the readable source with
`python3 lowcode/build_flow.py`).

## Platform limitations & workarounds (real)

| Limitation | Workaround |
| --- | --- |
| `crypto` is not available inside a function node by default | exposed it via `functionGlobalContext: { crypto: require('crypto') }` in `settings.js` |
| A deterministic sha1 reference cannot be expressed with pure no-code nodes (switch/change/template) | used one **function** node so the logic matches the code exactly; a pure switch/change graph would fragment the rules and still could not compute sha1 |
| No built-in automated test framework | reused the **same external HTTP runner** as the code approach (fair, identical inputs) |
| `http in` with a non-JSON body (`text/plain`) delivers a non-object `msg.payload` | the function treats any non-object payload as `bad_request` → HTTP 400 (verified with C12) |
| Date math risks timezone drift | used `Date.UTC(...)` and integer day differences to match Python's `date` arithmetic |
| The editor/admin API is a powerful surface | bound to `127.0.0.1`, moved to `/_editor` (not proxied by nginx), and protected with an admin password (bcrypt, via env — not committed) |

## Nothing mocked or simulated

Every result from this flow is computed by the function node against the live request — no stubbed
responses, no hard-coded outputs. The non-JSON case (C12) returns a real HTTP 400 from the running
flow. The shared test run against this endpoint is **13/13 PASS** (`tests/results_lowcode.json`),
identical to the code endpoint (same references, same error lists).

## Security of the low-code host

- Node-RED binds `127.0.0.1:8121` only (never `0.0.0.0`).
- nginx (`a6-lowcode.systeam.kz`) proxies **only** `/api/appointment`; the editor under `/_editor`
  is **not** proxied and is unreachable from the internet. Admin password adds defence in depth.
- `credentialSecret` and the admin hash come from environment variables; **no secrets in the repo**.
