#!/usr/bin/env python3
"""Shared test runner — runs the 13 cases in cases.json against ONE endpoint.

Usage: python3 run.py <base_url> [out.json]
  e.g. python3 run.py http://127.0.0.1:8120
The endpoint must accept POST <base>/api/appointment with a JSON body and return
the decision JSON (and HTTP 400 with {"errors":["bad_request"]} on a bad body).

Writes a JSON result file and prints a short summary. The SAME runner is used for
the code endpoint and the Node-RED endpoint, so results are comparable.
"""
import json
import os
import sys
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))


def post(base, body_bytes, content_type):
    req = urllib.request.Request(base.rstrip("/") + "/api/appointment", data=body_bytes,
                                 headers={"Content-Type": content_type}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, None
    except Exception as e:  # noqa
        return 0, {"_error": str(e)}


def check(case, status, body):
    exp = case["expect"]
    if body is None or not isinstance(body, dict):
        return False, "no/invalid JSON"
    if "http_status" in exp:
        ok = (status == exp["http_status"]
              and body.get("status") == exp["status"]
              and sorted(body.get("errors") or []) == sorted(exp["errors"]))
        return ok, "http=%s status=%s errors=%s" % (status, body.get("status"), body.get("errors"))
    if exp["status"] == "accepted":
        ok = body.get("status") == "accepted" and body.get("reference") == exp["reference"]
        return ok, "status=%s ref=%s" % (body.get("status"), body.get("reference"))
    # rejected
    ok = body.get("status") == "rejected" and sorted(body.get("errors") or []) == sorted(exp["errors"])
    return ok, "status=%s errors=%s" % (body.get("status"), body.get("errors"))


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8120"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "results_code.json")
    cases = json.load(open(os.path.join(HERE, "cases.json")))
    results = []
    refs = {}
    for c in cases:
        if "raw_body" in c:
            status, body = post(base, c["raw_body"].encode("utf-8"), c.get("content_type", "text/plain"))
        else:
            status, body = post(base, json.dumps(c["input"]).encode("utf-8"), "application/json")
        ok, got = check(c, status, body)
        if isinstance(body, dict) and body.get("reference"):
            refs[c["id"]] = body["reference"]
        # extra idempotency assertion
        if ok and c.get("expect", {}).get("same_reference_as"):
            other = c["expect"]["same_reference_as"]
            if refs.get(other) and refs.get(c["id"]) and refs[other] != refs[c["id"]]:
                ok, got = False, got + " (ref != %s)" % other
        results.append({"id": c["id"], "category": c["category"], "desc": c["desc"],
                        "expected": c["expect"], "http": status, "got": got, "result": "PASS" if ok else "FAIL"})
    passed = sum(1 for r in results if r["result"] == "PASS")
    summary = {"base": base, "total": len(results), "pass": passed, "fail": len(results) - passed}
    json.dump({"summary": summary, "results": results}, open(out, "w"), indent=2)
    print(json.dumps(summary))
    for r in results:
        if r["result"] == "FAIL":
            print("FAIL", r["id"], r["desc"], "->", r["got"])
    sys.exit(0 if summary["fail"] == 0 else 1)


if __name__ == "__main__":
    main()
