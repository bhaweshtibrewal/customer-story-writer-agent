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


# Found by running the scripts on ordinary drafts on 2027-01-02.
def test_a_number_with_three_decimals_is_printed_as_it_stands():
    said = run(sheet(HEAD + "a,%,0.125,0.004,,,log,2026-11-20\nb,hours,1234.5678,12.5,,,log,2026-11-20\nc,hours,,0.375,,,log,2026-11-20\n"))[1]
    assert "from 0.125 to 0.004% (0.121 points down)" in said and "from 1,234.5678 to 12.5 hours" in said and "0.375 hours" in said, said


def test_a_new_sheet_in_a_folder_that_is_not_there():
    code, said = run("--new", pathlib.Path(tempfile.mkdtemp(), "no", "proof.csv"))
    assert code == 2 and "nothing written" in said


def test_a_figure_after_a_minus_sign_or_in_a_range_is_checked():
    calls = "calls,calls,57,12,30,30,log,2026-11-20\n"
    for bad in ("Missed calls: -40%", "Missed calls: −40%", "Missed calls: +79%", "12-40 calls", "calls (-40%)"):
        assert not figs(bad, calls)["publishable"], bad
    for good in ("Missed calls: -79%", "Missed calls: −79%", "since COVID-19 we had 57 calls", "ISO-27001"):
        assert figs(good, calls)["publishable"], (good, figs(good, calls)["figures"])


def test_only_a_real_month_makes_a_date():
    for bad in ("Saved 40 Marketing hours", "Decreased 40 hours", "Separate 40 lists", "On March 40 calls came", "40 Decisions"):
        assert not figs(bad, "calls,calls,57,12,30,30,log,2026-11-20\n")["publishable"], bad
    for good in ("On 3 May", "on 21st Sept", "Since December 31", "Jan 5", "5 January"):
        assert figs(good, "calls,calls,57,12,30,30,log,2026-11-20\n")["publishable"], good


def test_points_are_not_percent():
    rate = "answer rate,%,30,45,,,log,2026-11-20\n"
    assert not figs("The answer rate is up 15%.", rate)["publishable"]
    for good in ("up 15 points", "up 15 percentage points", "up 15 %-points", "from 30% to 45%"):
        assert figs(good, rate)["publishable"], (good, figs(good, rate)["figures"])


def test_doubled_and_halved_have_a_direction():
    down, up = "calls,calls,40,20,,,log,2026-11-20\n", "calls,calls,20,30,,,log,2026-11-20\n"
    assert not figs("Calls doubled.", down)["publishable"] and not figs("Calls halved.", up)["publishable"]
    assert figs("Calls halved.", down)["publishable"] and figs("Calls doubled.", "calls,calls,20,40,,,log,2026-11-20\n")["publishable"]


def test_a_short_form_of_thousand_counts():
    small, big = "calls,calls,57,40,,,log,2026-11-20\n", "calls,calls,57000,40000,,,log,2026-11-20\n"
    for text in ("40k calls", "40 K calls", "40 lakh calls", "40M calls"):
        assert not figs(text, small)["publishable"], text
    assert figs("40k calls", big)["publishable"] and figs("down to 40 kg", small)["publishable"]


def test_a_count_that_looks_like_a_year():
    calls = "calls,calls,57,12,,,log,2026-11-20\n"
    for bad in ("They send 2000 invoices a month.", "from 1950 patients to more", "Calls fell by 2000 calls.", "It took 2000 hours."):
        assert not figs(bad, calls)["publishable"], bad
    for good in ("In 2024 sales rose.", "Since 2019 clinics use it.", "the 2024 results", "May 2024 was slow", "Live since 2024.", "2024 was hard",
                 "By 2025 calls were rare.", "Our 2023 numbers", "2024 has passed"):
        assert figs(good, calls)["publishable"], (good, figs(good, calls)["figures"])
    assert figs("They send 2000 invoices.", "invoices,invoices,2000,1000,,,log,2026-11-20\n")["publishable"]


def test_a_two_sign_name_in_a_list_with_columns():
    import pathlib as pl
    f = pl.Path(tempfile.mkdtemp(), "n.csv")
    f.write_text("name,city\n李伟,北京\nLi,DE\n", encoding="utf-8")
    short = []
    assert "李伟" in C.read_never(f, short) and short == ["Li", "DE"]
    out, d = io.StringIO(), f.with_name("d.md")
    d.write_text("version: v3\n\nHello\n")
    with contextlib.redirect_stdout(out):
        C.main([str(d), "--never", str(f)])
    assert "2 cell(s) of the list are too short" in out.getvalue()


def test_a_financial_year_is_a_year():
    for good in ("In the 2024-25 season", "FY 2024-25 was calm", "Between 2023-2024 they grew"):
        assert C.figures(good, []) == [], good
    assert [f[0] for f in C.figures("12-40 calls", [])] == ["12", "40"]
