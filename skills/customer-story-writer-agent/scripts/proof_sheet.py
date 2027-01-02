#!/usr/bin/env python3
"""Turn before and after numbers from a customer into sentences you can stand behind. Standard library only, no network.

  python3 proof_sheet.py proof.csv          per row: the honest sentence, the one without exact numbers and what to avoid
  python3 proof_sheet.py --new proof.csv    write an empty sheet to fill (never over a file that exists)

Columns: measure, unit, before, after, days_before, days_after, how_known, confirmed
  measure      what was counted, in the customer's words ("unanswered calls")
  before       empty for a plain fact about the customer ("clinics", after = 2)
  days_...     how long each count ran. Leave both empty for an average ("minutes per invoice")
  how_known    where the customer read it ("phone provider's log"). Empty means pending
  confirmed    the date of their written yes to this number, as 2026-12-31. Empty means pending

What it does not see: whether a number is true, whether your product was the reason and which currency is meant. It reads
1,234.50 and 1.234,50. It treats 1,234 as one thousand and 1.234 as one and a bit. It asks when 1,234 stands beside a number
with a decimal comma and when a number such as 0,250 can only be a decimal. A % in a cell counts as the unit. Exit codes: 0 every row is confirmed,
1 at least one row is pending or cannot be used, 2 nothing could be read.
"""
import argparse
import csv
import datetime as dt
import io
import os
import re
import sys
import unicodedata

COLUMNS = ["measure", "unit", "before", "after", "days_before", "days_after", "how_known", "confirmed"]
MUST = {"measure", "before", "after", "how_known", "confirmed"}
SHARES = [(90, "nine tenths"), (75, "three quarters"), (66.7, "two thirds"), (50, "half"), (33.4, "a third"), (25, "a quarter"),
          (10, "a tenth")]
MONEY = re.compile(r"[$\u20ac\u00a3\u00a5\u20b9]|\b(?:usd|eur|gbp|inr|chf|aud|cad|dollars?|euros?|pounds?|rupees?|francs?)\b", re.I)


def number(text):
    """The number in a cell, None for an empty cell. Raises ValueError for anything else."""
    t = re.sub(r"[\s\u00a0\u202f'\u2019%]", "", text or "")
    if not t:
        return None
    if re.fullmatch(r"-?0+,\d{3}(,\d{3})*", t):
        raise ValueError(f"{text.strip()!r}: is that a decimal comma? Then write {t.replace(',', '.', 1).replace(',', '')}")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+,\d+", t):
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d+,\d{1,2}", t):
        t = t.replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(,\d{2,3})*,\d{3}(\.\d+)?", t):
        t = t.replace(",", "")
    if not re.fullmatch(r"-?\d+(\.\d+)?", t):
        raise ValueError(f"{text.strip()!r} is not one number")
    return float(t)


def mixed(row):
    """A cell such as 3,500 in a row where another cell has a decimal comma: nobody can say whether it is 3.5 or 3500."""
    cells = [re.sub(r"[\s\u00a0\u202f'\u2019%]", "", row.get(k) or "") for k in ("before", "after", "days_before", "days_after")]
    unclear = [c for c in cells if re.fullmatch(r"-?\d{1,3},\d{3}", c)]
    if unclear and any(re.fullmatch(r"-?\d+,\d{1,2}|-?0+,\d+|-?\d{1,3}(\.\d{3})+,\d+", c) for c in cells):
        raise ValueError(f"{unclear[0]!r} stands beside a number with a decimal comma: write {unclear[0].replace(',', '.')} or {unclear[0].replace(',', '')}")


def tidy(text):
    """A cell on one line, without control codes and invisible characters."""
    text = re.sub(r"\s+", " ", text or "")
    return "".join(c for c in text if unicodedata.category(c) not in ("Cc", "Cf", "Cs")).strip()


def short(v):
    return f"{v:,.2f}".rstrip("0").rstrip(".")


def exact(v):
    """A number from the sheet as it stands there: three decimals stay three decimals."""
    return f"{v:,.6f}".rstrip("0").rstrip(".")


def day(text):
    try:
        d = dt.date.fromisoformat((text or "").strip())
    except ValueError:
        return None
    return d if d <= dt.date.today() else None


def read(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    head = text.splitlines()[0] if text.strip() else ""
    delim = max(",;\t", key=head.count)
    rows = list(csv.DictReader(io.StringIO(text, newline=""), delimiter=delim))
    names = {(n or "").strip().lower() for n in (rows[0] if rows else {})}
    missing = MUST - names
    if not rows:
        raise ValueError("the sheet has no rows")
    if missing:
        raise ValueError("missing column(s): " + ", ".join(sorted(missing)))
    if any(None in r for r in rows):
        raise ValueError("a row has more cells than the header: put quotes round a cell that holds a comma")
    clean = [{(k or "").strip().lower(): tidy(v) for k, v in r.items()} for r in rows]
    clean = [r for r in clean if any(r.values())]
    if not clean:
        raise ValueError("the sheet has no rows")
    return clean


def judge(row):
    """dict(name, status, say, vague, avoid, notes, before, after, change). status is ready, pending or unusable."""
    name, unit = row["measure"] or "(no name)", row.get("unit", "")
    if any("%" in (row.get(k) or "") for k in ("before", "after")) or re.fullmatch(r"per ?cent|pct", unit, re.I):
        unit = "%"
    out = dict(name=name, unit=unit, status="ready", say="", vague="", avoid=[], notes=[], days=[], before=None, after=None, change=None)

    def pend(why, status="pending"):
        out["notes"].append(why)
        out["status"] = status if out["status"] != "unusable" else "unusable"

    try:
        b, a = number(row["before"]), number(row["after"])
        mixed(row)
        db, da = number(row.get("days_before")), number(row.get("days_after"))
    except ValueError as exc:
        pend(str(exc), "unusable")
        return out
    if a is None:
        pend("no number for today: ask for it", "unusable")
        return out
    out.update(before=b, after=a, days=[d for d in (db, da) if d])
    if not row["how_known"]:
        pend("ask how they know: a log, a report, a calendar or a guess")
    if not day(row["confirmed"]):
        pend("no date of a written yes to this number" if not row["confirmed"] else f"{row['confirmed']!r} is not a past date like 2026-12-31")
    if MONEY.search(unit) or MONEY.search(row["after"]):
        out["notes"].append("money: print a share, not the sum, unless they allowed the sum in writing")
    u = f" {unit}" if unit and unit != "%" else unit
    if b is None:
        out["say"] = f"{exact(a)}{u}: {name}"
        return out
    if (db is None) != (da is None):
        pend("one of the two periods is missing")
    elif db is not None and (db <= 0 or da <= 0):
        pend("a period must be longer than 0 days", "unusable")
        return out
    elif db is not None and db != da:
        b30, a30 = b / db * 30, a / da * 30
        pend(f"{short(db)} days against {short(da)} days: compare per 30 days ({short(b30)} and {short(a30)}) or count the same length again")
        return out
    out["say"] = f"{name}: from {exact(b)} to {exact(a)}{u}"
    if b == a:
        out["notes"].append("no change: not a result")
    elif unit == "%":
        out["say"] += f" ({exact(abs(a - b))} points {'up' if a > b else 'down'})"
        out["avoid"].append(f"\"{'up' if a > b else 'down'} {exact(abs(a - b))}%\": the unit is points")
    elif b <= 0 or a < 0:
        out["notes"].append("no percentage from 0 or below: give both numbers")
    else:
        pct = (a - b) / b * 100
        out["change"] = pct
        shown = f"{abs(pct):.0f}%" if abs(pct) >= 1 else "under 1%"
        if a and shown == "100%" and pct < 0:
            shown = "over 99%"  # something is left
        out["say"] += f" ({shown} {'more' if pct > 0 else 'less'})"
        if pct < 0:
            share = next((w for s, w in SHARES if -pct >= s), None)
            out["vague"] = f"cut by {'about' if any(abs(-pct - s) < 1 for s, w in SHARES if w == share) else 'more than'} {share}" if share else "down a little"
            if a and b / a >= 2:
                out["avoid"].append(f"\"{b / a:.0f}x faster\" or \"{(b / a - 1) * 100:.0f}% faster\": readers take it in two ways")
        else:
            out["vague"] = "more than doubled" if a / b > 2 else "doubled" if a / b == 2 else "up by " + next((w for s, w in SHARES if pct >= s), "a little")
        if max(b, a) < 10 and not re.search(r"day|week|hour|minute|month|second", unit, re.I):
            out["notes"].append("fewer than 10 on both sides (our rule of thumb): give both numbers, no percentage")
            out["say"] = out["say"].rsplit(" (", 1)[0]
            out["vague"], out["avoid"] = "", []
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet")
    ap.add_argument("--new", action="store_true", help="write an empty sheet")
    a = ap.parse_args(argv)
    if a.new:
        if os.path.exists(a.sheet):
            print(f"{a.sheet} exists already: nothing written", file=sys.stderr)
            return 2
        try:
            with open(a.sheet, "w", encoding="utf-8", newline="") as fh:
                fh.write(",".join(COLUMNS) + "\n")
        except OSError as exc:
            print(f"nothing written: {exc}", file=sys.stderr)
            return 2
        print(f"{a.sheet}: empty sheet written")
        return 0
    try:
        rows = [judge(r) for r in read(a.sheet)]
    except (OSError, ValueError, csv.Error) as exc:
        print(f"nothing was read: {exc}", file=sys.stderr)
        return 2
    for r in rows:
        print(f"{r['status'].upper():<9} {r['say'] or r['name']}")
        if r["vague"]:
            print(f"          without exact numbers: {r['vague']}")
        for t in r["avoid"]:
            print(f"          avoid {t}")
        for t in r["notes"]:
            print(f"          {t}")
    ready = sum(r["status"] == "ready" for r in rows)
    print(f"{ready} of {len(rows)} ready to print, {len(rows) - ready} to ask about")
    return 0 if ready == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
