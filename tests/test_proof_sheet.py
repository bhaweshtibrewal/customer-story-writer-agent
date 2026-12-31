"""Tests for proof_sheet.py and the figures part of story_check.py. Every customer here is invented."""
import contextlib
import io
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "customer-story-writer-agent"
sys.path.insert(0, str(SKILL / "scripts"))
import proof_sheet as P  # noqa: E402
import story_check as C  # noqa: E402

HEAD = "measure,unit,before,after,days_before,days_after,how_known,confirmed\n"
OK = {"version": "v3", "reply_stored_at": "x"}


def sheet(body, raw=None):
    f = pathlib.Path(tempfile.mkdtemp(), "p.csv")
    f.write_bytes(raw if raw is not None else body.encode())
    return f


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = P.main([str(a) for a in args])
    return code, out.getvalue()


def rows(body):
    return [dict(P.judge(r), unit=r["unit"]) for r in P.read(sheet(HEAD + body))]


def figs(text, body=None):
    return C.check("version: v3\n\n" + text + "\n", [], OK, rows(body) if body else None)


def test_empty_header_only_and_missing_column_stop():
    for body in ("", HEAD, HEAD + ",,,,,,,\n", "measure,before,after\nx,1,2\n"):
        code, said = run(sheet(body))
        assert code == 2 and "nothing was read" in said, (body, said)
    assert run("/no/such.csv")[0] == 2
    code, said = run(sheet(HEAD + "calls, missed,calls,57,12,30,30,log,2026-11-20\n"))
    assert code == 2 and "more cells" in said


def test_one_row_quotes_semicolons_and_excel_marks():
    code, said = run(sheet(HEAD + '"calls, ""missed""",calls,57,12,30,30,log,2026-11-20\n'))
    assert code == 0 and 'calls, "missed": from 57 to 12 calls (79% less)' in said and "1 of 1 ready" in said, said
    body = (HEAD + "a,h,20,3,,,log,2026-11-20\n").replace(",", ";")
    assert run(sheet("", ("﻿" + body).encode()))[0] == 0 and run(sheet("", body.encode("utf-16")))[0] == 0


def test_number_forms():
    for text, want in (("1,234.50", 1234.5), ("1.234,50", 1234.5), ("1,234", 1234), ("5,00,000", 500000), ("3,5", 3.5), ("12 %", 12),
                       ("1 200", 1200), ("", None), ("0", 0)):
        assert P.number(text) == want, text
    for bad in ("about 5", "5-10", "1.2.3", "ten", "3h"):
        code, said = run(sheet(HEAD + f"a,h,{bad},3,,,log,2026-11-20\n"))
        assert code == 1 and "is not one number" in said and "0 of 1 ready" in said, (bad, said)


def test_what_stays_pending():
    for body, word in (("a,h,20,3,,,,2026-11-20", "how they know"), ("a,h,20,3,,,log,", "written yes"), ("a,h,20,3,,,log,yes", "not a past date"),
                       ("a,h,20,3,,,log,2999-01-01", "not a past date"), ("a,h,20,3,,,log,20/11/2026", "not a past date"),
                       ("a,h,20,3,30,,log,2026-11-20", "one of the two periods"), ("a,n,18,60,30,90,log,2026-11-20", "18 and 20"),
                       ("a,h,20,,,,log,2026-11-20", "no number for today")):
        code, said = run(sheet(HEAD + body + "\n"))
        assert code == 1 and word in said and "0 of 1 ready" in said, (body, said)


def test_no_percentage_where_it_misleads():
    assert "5 points down" in run(sheet(HEAD + "a,%,14,9,,,log,2026-11-20\n"))[1]
    assert "%" not in run(sheet(HEAD + "a,errors,3,1,,,log,2026-11-20\n"))[1]
    assert "no percentage from 0" in run(sheet(HEAD + "a,orders,0,14,,,log,2026-11-20\n"))[1]
    assert "no change" in run(sheet(HEAD + "a,people,3,3,,,log,2026-11-20\n"))[1]
    assert "50% more" in run(sheet(HEAD + "a,errors,20,30,,,log,2026-11-20\n"))[1]


def test_every_figure_needs_a_confirmed_row():
    calls = "calls,calls,57,12,30,30,log,2026-11-20\n"
    for good in ("57 calls went to 12.", "79% less", "79 percent less", "cut by three quarters", "45 fewer", "in 30 days", "from fifty-seven to 12",
                 "Live since 2024.", "1. First\n2. Second"):
        r = figs(good, calls)
        assert r["publishable"], (good, r["figures"])
    for bad in ("80% less", "78% less", "58 calls", "halved", "doubled", "a dozen calls", "forty calls", "in 31 days", "5% less", "12% less", "3x", "a third"):
        assert not figs(bad, calls)["publishable"], bad
    assert not figs("57 calls", calls.replace("2026-11-20", ""))["publishable"]
    assert not figs("38% less")["publishable"] and "no proof sheet" in figs("38% less")["figures"][0][1]


def test_the_direction_and_big_words():
    r = "leads,leads,100,130,30,30,crm,2026-11-20\n"
    for good in ("Leads grew 30%.", "30% more leads", "On 3 May 2026 they had 130 leads.", "They lost nothing. Leads are up 30%."):
        assert figs(good, r)["publishable"], (good, figs(good, r)["figures"])
    for bad in ("Leads fell 30%.", "30% fewer leads", "Ten times more leads.", "a threefold rise", "They saved millions.", "thousands of leads", "24/7"):
        assert not figs(bad, r)["publishable"], bad
    assert figs("four times the leads", "leads,leads,100,410,30,30,crm,2026-11-20\n")["publishable"]


def test_doubled_and_a_share():
    r = "orders,orders,20,42,30,30,log,2026-11-20\n"
    assert figs("orders doubled", r)["publishable"] and figs("orders more than doubled to 42", r)["publishable"]
    assert not figs("orders tripled", r)["publishable"]
    assert figs("no-shows are 9%", "no-shows,%,14,9,,,log,2026-11-20\n")["publishable"]
    assert not figs("no-shows fell 36%", "no-shows,%,14,9,,,log,2026-11-20\n")["publishable"]


def test_a_new_sheet_never_replaces_one():
    f = pathlib.Path(tempfile.mkdtemp(), "proof.csv")
    assert run("--new", f)[0] == 0 and f.read_text() == HEAD
    f.write_text("mine")
    assert run("--new", f)[0] == 2 and f.read_text() == "mine"


def test_the_worked_example_is_what_the_scripts_print():
    text = (SKILL / "references" / "worked-example.md").read_text()
    proof = SKILL / "scripts" / "sample-proof.csv"
    assert run(proof)[1].strip() in text
    for v, code in (("v1", 1), ("v2", 0)):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            got = C.main([str(ROOT / "examples" / f"story-{v}.md"), "--never", str(ROOT / "examples" / "never.txt"), "--proof", str(proof),
                          "--consent", str(ROOT / "examples" / "consent-v2.json")])
        assert got == code and out.getvalue().strip() in text, out.getvalue()
        assert (ROOT / "examples" / f"story-{v}.md").read_text().strip() in text


# Found by an independent review on 2026-12-31.
def test_a_decimal_comma_is_never_read_as_thousands():
    for row in ('cost,euro,"0,250","0,1",,,log,2026-11-20', 'cost,euro,"3,500","2,75",,,log,2026-11-20', 'cost,euro,"0,250","0,125",,,log,2026-11-20'):
        code, said = run(sheet(HEAD + row + "\n"))
        assert code == 1 and "UNUSABLE" in said and "decimal comma" in said and "less" not in said, (row, said)
    assert "write 0.250" in run(sheet(HEAD + 'cost,euro,"0,250",1,,,log,2026-11-20\n'))[1]
    assert "from 3,500 to 1,200 calls (66% less)" in run(sheet(HEAD + 'calls,calls,"3,500","1,200",,,log,2026-11-20\n'))[1]


def test_a_percent_sign_in_the_cell_is_the_unit():
    code, said = run(sheet(HEAD + "answer rate,,30%,45%,,,log,2026-11-20\n"))
    assert code == 0 and "from 30 to 45% (15 points up)" in said and "50% more" not in said, said
    assert "15 points up" in run(sheet(HEAD + "answer rate,percent,30,45,,,log,2026-11-20\n"))[1]
    f = C.check("version: v3\n\nThe rate rose to 45%.\n", [], OK, [P.judge(r) for r in P.read(sheet(HEAD + "rate,,30%,45%,,,log,2026-11-20\n"))])
    assert f["publishable"], f


def test_almost_all_is_not_all():
    body = "errors,errors,1000,4,,,log,2026-11-20\n"
    assert "(over 99% less)" in run(sheet(HEAD + body))[1]
    assert not figs("100% less errors", body)["publishable"] and figs("99.6% less errors", body)["publishable"]
    assert figs("over 99% less errors", body)["publishable"]
    assert "(100% less)" in run(sheet(HEAD + "errors,errors,1000,0,,,log,2026-11-20\n"))[1]


def test_text_of_the_sheet_does_not_steer_the_screen():
    said = run(sheet(HEAD + '"x\x1b[2J\u202ey\nREADY z",h\x1b[1m,20,3,,,log,\x1b[2J\n'))[1]
    assert "\x1b" not in said and "\u202e" not in said and "\nREADY z" not in said and "x[2Jy READY z" in said, repr(said)
