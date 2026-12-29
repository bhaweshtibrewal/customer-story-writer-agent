#!/usr/bin/env python3
"""Check a customer story draft before it goes out for consent or to publication.

Flags names from a private never-print list, email addresses, phone numbers, exact money amounts and [PENDING]
markers. It reports "publishable" only when nothing is flagged and a consent record names this draft's version.

Draft: Markdown with a line "version: <id>" near the top.
Consent JSON: {"version": "<id>", "places": [...], "named": false, "reply_stored_at": "<path>"}

Usage: story_check.py draft.md [--never list.txt] [--consent consent.json]
"""
import argparse
import json
import pathlib
import re
import sys

RE_MAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
RE_PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)")
RE_MONEY = re.compile(r"([$€£¥₹]\s?\d[\d,.]*\s?(k|m|bn|million|billion|lakh|crore)?|\b\d[\d,.]*\s?(usd|eur|gbp|inr|dollars|euros|rupees)\b)", re.I)
RE_PENDING = re.compile(r"\[PENDING[^\]]*\]")
RE_VERSION = re.compile(r"^version:\s*(\S+)", re.I | re.M)


def check(text, never=(), consent=None):
    issues = []
    low = text.lower()
    for term in never:
        t = term.strip()
        if t and re.search(r"(?<!\w)" + re.escape(t.lower()) + r"(?!\w)", low):
            issues.append(("name", t))
    issues += [("email", m.group(0)) for m in RE_MAIL.finditer(text)]
    issues += [("phone", m.group(0).strip()) for m in RE_PHONE.finditer(text)]
    issues += [("amount", m.group(0).strip()) for m in RE_MONEY.finditer(text)]
    issues += [("pending", m.group(0)) for m in RE_PENDING.finditer(text)]
    m = RE_VERSION.search(text)
    version = m.group(1) if m else None
    if not version:
        consent_state = "no version line in draft"
    elif not consent:
        consent_state = "no consent record"
    elif consent.get("version") != version:
        consent_state = f"consent covers version {consent.get('version')}, draft is {version}"
    elif not consent.get("reply_stored_at"):
        consent_state = "consent record has no stored reply"
    else:
        consent_state = "ok"
    publishable = not issues and consent_state == "ok"
    return {"issues": issues, "version": version, "consent": consent_state, "publishable": publishable}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--never")
    ap.add_argument("--consent")
    a = ap.parse_args(argv)
    text = pathlib.Path(a.draft).read_text(encoding="utf-8")
    never = pathlib.Path(a.never).read_text(encoding="utf-8").splitlines() if a.never else []
    consent = json.loads(pathlib.Path(a.consent).read_text(encoding="utf-8")) if a.consent else None
    r = check(text, never, consent)
    for kind, value in r["issues"]:
        shown = value if kind in ("pending", "amount") else "*" * min(len(value), 8)
        print(f"{kind:<8} {shown}")
    print(f"consent: {r['consent']}")
    print("publishable" if r["publishable"] else "not publishable")
    return 0 if r["publishable"] else 1


if __name__ == "__main__":
    sys.exit(main())
