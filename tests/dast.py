#!/usr/bin/env python3
"""Tiny DAST probe — sends hostile/edge inputs to a LIVE endpoint and records how it responds.
Usage: python3 dast.py <base_url>
Checks that nothing 5xx-crashes on handled input, that XSS/SQL-ish strings are rejected and never
reflected as HTML, and that oversized/malformed bodies are handled. Scans ONLY our own systems.
"""
import json, sys, urllib.request, urllib.error

base = (sys.argv[1] if len(sys.argv) > 1 else "https://a6.systeam.kz").rstrip("/")
URL = base + "/api/appointment"


def call(body, ctype="application/json", raw=False):
    data = body if raw else json.dumps(body).encode()
    req = urllib.request.Request(URL, data=data if raw else data, headers={"Content-Type": ctype}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


probes = [
    ("XSS in name", {"name": "<img src=x onerror=alert(1)>", "email": "a@b.co", "date": "2026-12-03", "time": "10:00"}),
    ("XSS in reason", {"name": "Ok Name", "email": "a@b.co", "date": "2026-12-03", "time": "10:00", "reason": "<script>alert(1)</script>"}),
    ("SQL-ish email", {"name": "Ok Name", "email": "a' OR '1'='1", "date": "2026-12-03", "time": "10:00"}),
    ("Path/CRLF in reason", {"name": "Ok Name", "email": "a@b.co", "date": "2026-12-03", "time": "10:00", "reason": "x\r\nSet-Cookie: p=1"}),
    ("Oversized body (~20KB name)", {"name": "A" * 20000, "email": "a@b.co", "date": "2026-12-03", "time": "10:00"}),
    ("Malformed JSON", b"[[[[[[[[[[[[[[[["),
]

print("DAST against", URL)
for label, body in probes:
    if isinstance(body, (bytes, bytearray)):
        st, txt = call(body, raw=True)
    else:
        st, txt = call(body)
    reflected_html = ("<script" in txt.lower() or "<img" in txt.lower()) and "\\u003c" not in txt
    crash = st >= 500
    verdict = "CRASH-5xx" if crash else ("HTML-REFLECT" if reflected_html else "handled")
    print("- %-28s -> HTTP %s  %s  %s" % (label, st, verdict, txt[:70].replace("\n", " ")))
