#!/usr/bin/env python3
"""Check a customer story draft before it goes out for consent or to publication.

Flags names from a private never-print list, email addresses, phone numbers, exact money amounts and [PENDING]
markers. It reports "publishable" only when nothing is flagged, the names were checked against a list and a consent record
names this draft's version.

Never-print list: one name per line (a # line is a note), or a CSV: then every cell counts as a name.
What it does not see: a name that is not on the list, a nickname or a misspelling, an amount written in words without a
currency, text inside images and details that identify the customer only when they are put together.
Exit codes: 0 publishable, 1 not publishable, 2 a file could not be read or the list is empty.

Draft: Markdown with a line "version: <id>" near the top.
Consent JSON: {"version": "<id>", "places": [...], "named": false, "reply_stored_at": "<path>"}

Usage: story_check.py draft.md [--never list.txt] [--consent consent.json]
"""
import argparse
import csv
import json
import pathlib
import re
import sys
import unicodedata

RE_MAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
RE_PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().\u2010-\u2013-]{7,}\d(?!\w)")
# Dates and spans of years are no phone numbers. They are blanked before the phone search.
RE_DATE = re.compile(r"\b(?:(?:19|20)\d\d-\d\d-\d\d(?:[T ]\d\d:\d\d)?|\d{1,2}[./-]\d{1,2}[./-](?:19|20)\d\d|"
                     r"(?:19|20)\d\d\s?[\u2010-\u2013-]\s?(?:19|20)\d\d)\b")
NUM = r"\d(?:[\d.,'\u2019]|[ \u00a0\u202f](?=\d{3}\b))*"
SCALE = r"(?:\s?(?:k|m|bn|thousand|million|billion|lakh|lakhs|crore|crores)\b)?"
SIGN = "[$\u20ac\u00a3\u00a5\u20b9\u20a9\u20bd\u20ba\u20aa\u20ab\u0e3f\u20a6\u20b1]"
CODES = ("AUD|CAD|NZD|SGD|HKD|JPY|CNY|RMB|AED|SAR|QAR|SEK|NOK|DKK|PLN|CZK|HUF|TRY|ZAR|BRL|MXN|KRW|THB|IDR|MYR|VND|NGN|KES|"
         "EGP|ILS|PKR|BDT|LKR")
RE_MONEY = re.compile(
    rf"(?:{SIGN}\s?{NUM}{SCALE}|(?<!\w)(?:usd|eur|gbp|inr|chf|rs\.?|(?-i:{CODES}))\s?{NUM}{SCALE}|"
    rf"(?<![\w.,]){NUM}{SCALE}\s?(?:{SIGN}|(?:usd|eur|gbp|inr|chf|dollars?|euros?|pounds?|rupees?|francs?|yen|(?-i:{CODES}))\b)|"
    r"\b(?:hundred|thousand|million|billion|lakh|crore)s?\s+(?:dollars|euros|pounds|rupees|francs|yen)\b)", re.I)
RE_PENDING = re.compile(r"\[\s*PENDING[^\]]*\]?", re.I)
RE_VERSION = re.compile(r"^version:\s*(\S+)", re.I | re.M)


HEADERS = {"name", "names", "value", "email", "e-mail", "address", "company", "customer", "client", "person", "place", "term"}
LEGAL_FORMS = {"inc", "ltd", "llc", "llp", "plc", "gmbh", "corp", "limited", "pvt ltd", "pty ltd", "company", "and co"}
SAME = {0x2019: "'", 0x2018: "'", 0x2010: "-", 0x2011: "-", 0x2012: "-", 0x2013: "-",
        **dict.fromkeys((0xAD, 0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF))}


def plain(text):
    """One spelling for comparing names: no case, no accents, plain quotes and hyphens."""
    text = unicodedata.normalize("NFD", text.translate(SAME)).casefold()
    return unicodedata.normalize("NFC", re.sub(r"[\u0300-\u036f]", "", text))


def name_pattern(term):
    """The name with any white space, line end, quote mark or emphasis between its words."""
    words = plain(term).split()
    left = r"(?<!\w)" if words[0][0] < "\u2e80" else ""
    right = r"(?!\w)" if words[-1][-1] < "\u2e80" else ""
    return re.compile(left + r"[\s*_>]+".join(re.escape(w) for w in words) + right)


def read_text(path):
    """Text of a UTF-8 file (with or without a mark) or a UTF-16 file with a mark."""
    raw = pathlib.Path(path).read_bytes()
    text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    if "\0" in text:
        raise ValueError(f"{path} is not UTF-8 text")
    return text


def read_never(path):
    """The names of the list. A line with several cells counts as a whole and cell by cell."""
    names, first = [], True
    for line in read_text(path).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        delim = next((d for d in "\t;," if d in line), None)
        cells = [c.strip() for c in next(csv.reader([line], delimiter=delim))] if delim else [line.strip('"')]
        if first and all(c.lower() in HEADERS or not c for c in cells):
            first = False
            continue
        first = False
        names.append(line.strip('"'))
        if len(cells) > 1:
            names += [c for c in cells if len(c) > 2 and re.search(r"[^\W\d_]", c) and c.lower().strip(" .") not in LEGAL_FORMS]
    names = [n for n in dict.fromkeys(names) if plain(n).split()]
    if not names:
        raise ValueError(f"the never-print list {path} holds no name")
    return names


def check(text, never=None, consent=None):
    issues = []
    low = plain(text)
    for term in never or ():
        if plain(term).split() and name_pattern(term).search(low):
            issues.append(("name", term.strip()))
    issues += [("email", m.group(0)) for m in RE_MAIL.finditer(text)]
    issues += [("phone", m.group(0).strip()) for m in RE_PHONE.finditer(RE_DATE.sub("x", text))]
    issues += [("amount", m.group(0).strip()) for m in RE_MONEY.finditer(text)]
    issues += [("pending", m.group(0)) for m in RE_PENDING.finditer(text)]
    m = RE_VERSION.search(text)
    version = m.group(1) if m else None
    if not version:
        consent_state = "no version line in draft"
    elif not consent:
        consent_state = "no consent record"
    elif str(consent.get("version")) != version:
        consent_state = f"consent covers version {consent.get('version')}, draft is {version}"
    elif not consent.get("reply_stored_at"):
        consent_state = "consent record has no stored reply"
    else:
        consent_state = "ok"
    publishable = not issues and consent_state == "ok" and never is not None
    return {"names_checked": never is not None, "issues": issues, "version": version, "consent": consent_state, "publishable": publishable}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--never")
    ap.add_argument("--consent")
    a = ap.parse_args(argv)
    try:
        text = read_text(a.draft)
        if not text.strip():
            raise ValueError(f"the draft {a.draft} is empty")
        never = read_never(a.never) if a.never else None
        consent = json.loads(read_text(a.consent)) if a.consent else None
        if consent is not None and not isinstance(consent, dict):
            raise ValueError(f"{a.consent} is not one consent record")
    except (OSError, ValueError) as exc:
        print(f"nothing was checked: {exc}", file=sys.stderr)
        return 2
    r = check(text, never, consent)
    for kind, value in r["issues"]:
        shown = value if kind in ("pending", "amount") else "*" * min(len(value), 8)
        print(f"{kind:<8} {shown}")
    if never is None:
        print("names were NOT checked: no list given (--never)")
    else:
        print(f"names checked: {len(never)}")
    print(f"consent: {r['consent']}")
    print("publishable" if r["publishable"] else "not publishable")
    return 0 if r["publishable"] else 1


if __name__ == "__main__":
    sys.exit(main())
