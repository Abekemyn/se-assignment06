"""Business-logic layer — pure, no I/O.

Turns a request dict into a decision dict. Separate from input validation
(`validate.py`) and from transport (`app.py`).
"""
import hashlib
import re

from validate import collect_errors


def _norm_name(v):
    return re.sub(r"\s+", " ", v.strip()) if isinstance(v, str) else ""


def make_reference(name, email, date, time):
    """Deterministic, idempotent reference: same input -> same reference."""
    key = "{}|{}|{}|{}".format(_norm_name(name), (email or "").strip().lower(),
                               (date or "").strip(), (time or "").strip())
    # sha1 here is a non-security deterministic identifier (not integrity/passwords);
    # usedforsecurity=False marks that intent for SAST tools.
    return "APT-" + hashlib.sha1(key.encode("utf-8"), usedforsecurity=False).hexdigest()[:8].upper()


def decide(data):
    """Validate and decide. Returns an 'accepted' or 'rejected' decision dict."""
    if not isinstance(data, dict):
        return {"status": "rejected", "errors": ["bad_request"],
                "message": "Invalid request body."}

    errors = collect_errors(data)
    if errors:
        return {"status": "rejected", "errors": errors,
                "message": "Request rejected: " + ", ".join(errors) + "."}

    name = _norm_name(data.get("name"))
    email = (data.get("email") or "").strip().lower()
    date = (data.get("date") or "").strip()
    time = (data.get("time") or "").strip()
    reason = data.get("reason")
    reason = reason.strip() if isinstance(reason, str) else ""

    return {
        "status": "accepted",
        "reference": make_reference(name, email, date, time),
        "appointment": {"name": name, "email": email, "date": date,
                        "time": time, "reason": reason or None},
        "message": "Appointment request accepted.",
    }
