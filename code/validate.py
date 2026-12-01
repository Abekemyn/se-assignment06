"""Input validation layer — pure, no I/O.

Each validator returns an error code (str) or None, or a list of codes for `date`.
Rules are the authoritative ones from docs/T1_contract.md. Reference "today" is fixed
(overridable via A6_REFERENCE_TODAY for tests) so results are reproducible.
"""
import os
import re
import datetime

REFERENCE_TODAY = datetime.date.fromisoformat(os.environ.get("A6_REFERENCE_TODAY", "2026-12-01"))
MAX_DAYS = 30
SLOTS = {"09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"}

# letters (Latin + Kazakh/Russian Cyrillic), space, hyphen, apostrophe; 2..60, >=1 letter
NAME_CHARS_RE = re.compile(r"^[A-Za-zА-Яа-яЁёҚқҒғҰұҮүІіҢңӨөӘәҺһ'\- ]{2,60}$")
NAME_LETTER_RE = re.compile(r"[A-Za-zА-Яа-яЁёҚқҒғҰұҮүІіҢңӨөӘәҺһ]")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")  # strict YYYY-MM-DD (ASCII digits)


def _str(v):
    return v if isinstance(v, str) else ""


def validate_name(v):
    s = _str(v).strip()
    if "<" in s or ">" in s:
        return "name_invalid"
    if not NAME_CHARS_RE.match(s) or not NAME_LETTER_RE.search(s):
        return "name_invalid"
    return None


def validate_email(v):
    s = _str(v).strip()
    if len(s) > 254 or not s.isascii():  # ASCII-only avoids surrogate crashes + cross-impl drift
        return "email_invalid"
    return None if EMAIL_RE.match(s) else "email_invalid"


def validate_date(v):
    s = _str(v).strip()
    if not DATE_RE.match(s):  # reject non-canonical forms (e.g. "20261203", "2026-W49-4")
        return ["date_invalid_format"]
    try:
        d = datetime.date.fromisoformat(s)
    except ValueError:
        return ["date_invalid_format"]
    errs = []
    if d <= REFERENCE_TODAY:
        errs.append("date_past")
    elif (d - REFERENCE_TODAY).days > MAX_DAYS:
        errs.append("date_too_far")
    if d.weekday() >= 5:  # 5=Sat, 6=Sun
        errs.append("date_weekend")
    return errs


def validate_time(v):
    return None if _str(v).strip() in SLOTS else "time_invalid"


def validate_reason(v):
    if v is None:
        return None
    if not isinstance(v, str):  # a wrong-typed reason is not silently dropped
        return "reason_invalid_chars"
    s = v.strip()
    if "<" in s or ">" in s:
        return "reason_invalid_chars"
    if len(s) > 200:
        return "reason_too_long"
    return None


def collect_errors(data):
    """Return the sorted, de-duplicated list of error codes for the whole request."""
    errs = []
    for code in (validate_name(data.get("name")),
                 validate_email(data.get("email")),
                 validate_time(data.get("time")),
                 validate_reason(data.get("reason"))):
        if code:
            errs.append(code)
    errs.extend(validate_date(data.get("date")))
    return sorted(set(errs))
