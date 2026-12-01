# Architecture & workflow overview

The **same** function — `validateAppointmentRequest(input) → decision` — is built two ways, with
identical inputs, rules and outputs (the contract in the next section is authoritative).

**Code (Python):** three separate layers behind a tiny stdlib HTTP server, deployed on the owner's
nginx server over HTTPS.

```
Internet → nginx (TLS, a6.systeam.kz) → 127.0.0.1:8120 (http.server)
           app.py (transport) → rules.py (decision + reference) → validate.py (input rules)
```

**Low-code (Node-RED):** one visual flow exposed over HTTPS; the editor is private.

```
Internet → nginx (TLS, a6-lowcode.systeam.kz, /api/appointment only) → 127.0.0.1:8121 (Node-RED)
           [http in] → [function: validate + decide] → [http response]
           editor (/_editor): localhost-only, not proxied, password-protected
```

Both are driven by the **same** HTTP test runner (`tests/run.py`) over the same 24 cases, so every
comparison is on identical inputs. The screenshots section shows both running.
