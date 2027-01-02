#!/usr/bin/env python3
"""Check a customer story draft before it goes out for consent or to publication.

Flags names from a private never-print list, email addresses, phone numbers, exact money amounts and [PENDING]
markers. It reports "publishable" only when nothing is flagged, the names were checked against a list and a consent record
names this draft's version.

It also looks at every figure: digits, percentages, "forty", "doubled", "two thirds". Each one must stand in a proof sheet
(--proof, made with proof_sheet.py) in a row the customer confirmed. A percentage must be the one the two numbers give.
A figure without that is "unproven" and the draft is not publishable. Dates and years are left out.

Never-print list: one name per line (a # line is a note), or a CSV: then every cell counts as a name.
What it does not see: a name that is not on the list, a nickname or a misspelling, an amount written in words without a
currency, one to twelve written as words, whether a figure stands next to the right noun, text inside images and details that identify the customer only when they are put together.
Exit codes: 0 publishable, 1 not publishable, 2 a file could not be read or the list is empty.

Draft: Markdown with a line "version: <id>" near the top.
Consent JSON: {"version": "<id>", "places": [...], "named": false, "reply_stored_at": "<path>"}

Usage: story_check.py draft.md [--never list.txt] [--proof proof.csv] [--consent consent.json]
"""
import argparse
import csv
import json
import os
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proof_sheet  # noqa: E402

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


def read_never(path, short=None):
    """The names of the list. A line with several cells counts as a whole and cell by cell.

    A cell of one or two letters is no name to search for (DE, Li): it goes into the list `short`. Two signs of Chinese are a name."""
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
            words = [c for c in cells if re.search(r"[^\W\d_]", c) and c.lower().strip(" .") not in LEGAL_FORMS]
            names += [c for c in words if len(c) > 2 or len(c) == 2 and c[0] >= "\u2e80"]
            if short is not None:
                short += [c for c in words if c not in names]
    names = [n for n in dict.fromkeys(names) if plain(n).split()]
    if not names:
        raise ValueError(f"the never-print list {path} holds no name")
    return names


TENS = {w: n for n, w in zip(range(20, 100, 10), "twenty thirty forty fifty sixty seventy eighty ninety".split())}
TEENS = {w: n for n, w in enumerate("thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), 13)}
ONES = {w: n for n, w in enumerate("one two three four five six seven eight nine".split(), 1)}
# A share in words is right when the change is at least that share and not far above it.
SHARE_WORDS = {"three quarters": 75, "three-quarters": 75, "two thirds": 66.7, "two-thirds": 66.7, "a third": 33.3, "a quarter": 25,
               "half": 50, "halved": 50, "halving": 50, "nine tenths": 90, "a tenth": 10}
GROWTH_WORDS = {"doubled": 2, "doubling": 2, "twice": 2, "tripled": 3, "tripling": 3,
                **{f"{w}{sep}": n for n, w in enumerate("two three four five six seven eight nine ten eleven twelve".split(), 2)
                   for sep in (" times", "fold", "-fold")}}
MONTH = ("(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|"
         "Dec(?:ember)?)")
DAY = "(?:3[01]|[12]\\d|0?[1-9])"
RE_MONTH_DAY = re.compile(rf"\b{DAY}(?:st|nd|rd|th)?\s{MONTH}\b|\b{MONTH}\s{DAY}(?:st|nd|rd|th)?\b(?!\s?%)")
RE_UP = re.compile(r"\b(?:more|up|grew|grow|growth|rose|rise|risen|gained?|increased?|higher|climbed)\b", re.I)
RE_DOWN = re.compile(r"\b(?:less|fewer|down|fell|fall|fallen|dropped|drop|cut|lost|decreased?|lower|shrank|reduced|reduction)\b", re.I)
RE_FIGURE = re.compile(
    r"(?P<num>(?<![\w.,])(?<![^\W\d_]-)(?!(?<=(?:19|20)\d\d-)\d\d(?!\d))\d(?:[\d.,]*\d)?)(?P<unit>\s?(?:%|per ?cent\b|x\b|times\b))?"
    rf"|\b(?P<word>(?:{'|'.join(TENS)})(?:[- ](?:{'|'.join(ONES)}))?|{'|'.join(TEENS)}|(?:a )?hundreds?|(?:a )?thousands?|millions?|billions?|(?:a )?dozens?)\b(?P<wunit>\s(?:%|per ?cent\b))?"
    rf"|\b(?P<share>{'|'.join([*SHARE_WORDS, *GROWTH_WORDS])})\b", re.I)
RE_YEAR = re.compile(r"(?:19|20)\d\d")
# "2000 invoices" is a count, "the 2024 results" and "in 2024 sales rose" are years.
RE_COUNTED = re.compile(r"\s(?:new |more )?(?!(?:was|is|has|brings|sees|starts|begins|ends)\b)(?:people|staff|[a-z]+s)\b")
RE_BEFORE_YEAR = re.compile(rf"\b(?:in|since|the|our|their|its|this|during|until|early|late|mid|(?-i:By)|{MONTH})\s$", re.I)
SHORT_FORMS = {"k": 1e3, "m": 1e6, "bn": 1e9, "lakh": 1e5, "lakhs": 1e5, "crore": 1e7, "crores": 1e7}
RE_SHORT_FORM = re.compile(r"\s?([kK]|M|bn|lakhs?|crores?)\b")


def is_year(text, m):
    """A number such as 2024 that no counted thing follows."""
    if not RE_YEAR.fullmatch(m["num"]):
        return False
    return not RE_COUNTED.match(text[m.end():m.end() + 30]) or bool(RE_BEFORE_YEAR.search(text[max(0, m.start() - 12):m.start()]))


def short_form(m):
    """The k of 40k or the lakh of 3 lakh, as it stands in the text. Empty when there is none."""
    found = None if m["unit"] or not m["num"] else RE_SHORT_FORM.match(m.string[m.end():m.end() + 8])
    return found.group(0) if found else ""


def value_of(m):
    """(number, is a percentage) of a figure in the text. None when it is a word such as "dozens"."""
    if m["num"]:
        try:
            return round(proof_sheet.number(m["num"]) * SHORT_FORMS.get(short_form(m).strip().lower(), 1), 6), bool(m["unit"] and re.search(r"%|cent", m["unit"], re.I))
        except ValueError:
            return None, False
    words = re.split(r"[- ]", m["word"].lower())
    if words[0] in TENS or words[0] in TEENS:
        return TENS.get(words[0], TEENS.get(words[0], 0)) + (ONES[words[1]] if len(words) > 1 else 0), bool(m["wunit"])
    return None, False


def fits(m, row):
    """How a figure follows from one row of the proof sheet, or ""."""
    b, a, pct = row["before"], row["after"], row["change"]
    if m["share"]:
        w = m["share"].lower()
        if w in GROWTH_WORDS:
            ok = b and a and any(GROWTH_WORDS[w] <= v < GROWTH_WORDS[w] + 1 for v in ((a / b,) if w[:3] in ("dou", "tri") else (a / b, b / a)))
        else:
            ok = pct is not None and SHARE_WORDS[w] - 1 <= abs(pct) < SHARE_WORDS[w] + 15 and (pct < 0 or w[:4] != "halv")
        return "follows from the change" if ok else ""
    v, percent = value_of(m)
    if v is None or a is None:
        return ""
    if percent and row["unit"] != "%":
        if pct is not None and -100 < pct <= -99.5 and v in (99, 100):
            return "the change" if v == 99 else ""  # something is left, so it is not all gone
        return "the change" if pct is not None and v in (round(abs(pct)), round(abs(pct), 1)) else ""
    if percent and not re.match(r"[\s-]?points?\b", m.string[m.end():m.end() + 8]):
        return "before" if v == b else "after" if v == a else ""  # a difference between two percentages is points
    if m["unit"] and not percent:
        return "the ratio" if b and a and any(v in (round(q), round(q, 1)) for q in (a / b, b / a)) else ""
    return "before" if v == b else "after" if v == a else "the difference" if b is not None and v == abs(round(a - b, 6)) else ""


def figures(text, rows):
    """[(the figure, what it is or why not, proven)] for every figure that is no date, amount, contact or pending item."""
    for rx in (RE_VERSION, RE_PENDING, RE_DATE, RE_MONTH_DAY, RE_MAIL, RE_MONEY, RE_PHONE, re.compile(r"^\s*\d+[.)]\s", re.M)):
        text = rx.sub(lambda m: " " * len(m.group(0)), text)
    out = []
    for m in RE_FIGURE.finditer(text):
        if m["num"] and not m["unit"] and is_year(text, m):
            continue
        hits = [(r, fits(m, r)) for r in rows or ()]
        if m["num"] and not m["unit"] and re.match(r"[\s-]days?\b", text[m.end():]):
            hits += [(r, "the days counted") for r in rows or () if value_of(m)[0] in r["days"]]
        # The sheet says up, the sentence says only down (or the other way round): the figure does not follow.
        near = re.split(r"[.!?;\n]", text[max(0, m.start() - 40):m.start()])[-1] + " " + re.split(r"[.!?;,\n]", text[m.end():m.end() + 25])[0]
        sign = re.search(r"(?<!\d)[+\u2212-]$", text[max(0, m.start() - 2):m.start()])
        up, down = bool(RE_UP.search(near)), bool(RE_DOWN.search(near))
        if sign:
            up, down = sign.group(0) == "+", sign.group(0) != "+"
        wrong = [r for r, how in hits if how in ("the change", "follows from the change") and r["change"] and up != down and up != (r["change"] > 0)]
        hits = sorted((h for h in hits if h[1] and h[0] not in wrong), key=lambda h: h[0]["status"] != "ready")
        shown = " ".join((m.group(0) + short_form(m)).split())
        if not hits and wrong:
            out.append((shown, f"the sheet says {'up' if wrong[0]['change'] > 0 else 'down'}: {wrong[0]['name']}", False))
        elif not hits:
            out.append((shown, "not in the proof sheet" if rows is not None else "no proof sheet given (--proof)", False))
        elif hits[0][0]["status"] != "ready":
            out.append((shown, f"in the sheet but not confirmed: {hits[0][0]['name']}", False))
        else:
            out.append((shown, f"{hits[0][1]}, {hits[0][0]['name']}", True))
    return out


def check(text, never=None, consent=None, proof=None):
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
    figs = figures(text, proof)
    publishable = not issues and all(ok for _, _, ok in figs) and consent_state == "ok" and never is not None
    return {"names_checked": never is not None, "issues": issues, "figures": figs, "version": version, "consent": consent_state, "publishable": publishable}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--never")
    ap.add_argument("--proof", help="proof sheet with the customer's confirmed numbers")
    ap.add_argument("--consent")
    a = ap.parse_args(argv)
    short = []
    try:
        text = read_text(a.draft)
        if not text.strip():
            raise ValueError(f"the draft {a.draft} is empty")
        never = read_never(a.never, short) if a.never else None
        proof = [proof_sheet.judge(r) for r in proof_sheet.read(a.proof)] if a.proof else None
        consent = json.loads(read_text(a.consent)) if a.consent else None
        if consent is not None and not isinstance(consent, dict):
            raise ValueError(f"{a.consent} is not one consent record")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"nothing was checked: {exc}", file=sys.stderr)
        return 2
    r = check(text, never, consent, proof)
    for kind, value in r["issues"]:
        shown = value if kind in ("pending", "amount") else "*" * min(len(value), 8)
        print(f"{kind:<8} {shown}")
    for shown, why, ok in r["figures"]:
        print(f"{'figure' if ok else 'unproven':<8} {shown}: {why}")
    if never is None:
        print("names were NOT checked: no list given (--never)")
    else:
        print(f"names checked: {len(never)}")
        if short:
            print(f"{len(short)} cell(s) of the list are too short to search for (one or two letters): look for them yourself")
    print(f"consent: {r['consent']}")
    print("publishable" if r["publishable"] else "not publishable")
    return 0 if r["publishable"] else 1


if __name__ == "__main__":
    sys.exit(main())
