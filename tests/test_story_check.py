import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "customer-story-writer-agent" / "scripts"))
import story_check as C  # noqa: E402

CLEAN = "version: v3\n\nA mid-sized logistics firm in the north cut its approval time from days to hours.\n"
OK = {"version": "v3", "places": ["website"], "named": False, "reply_stored_at": "consent/v3-reply.pdf"}


def kinds(r):
    return sorted({k for k, _ in r["issues"]})


def test_clean_draft_with_matching_consent_is_publishable():
    assert C.check(CLEAN, [], OK)["publishable"]


def test_no_consent_blocks():
    r = C.check(CLEAN, [], None)
    assert not r["publishable"] and r["consent"] == "no consent record"


def test_consent_for_other_version_blocks():
    r = C.check(CLEAN, [], dict(OK, version="v2"))
    assert not r["publishable"] and "v2" in r["consent"]


def test_never_list_names_are_flagged_case_insensitive():
    r = C.check(CLEAN + "Thanks to Northwind Haulage.\n", ["northwind haulage"], OK)
    assert kinds(r) == ["name"] and not r["publishable"]


def test_amounts_and_pending_are_flagged():
    r = C.check(CLEAN + "They saved $40,000 [PENDING: confirm figure with account owner].\n", [], OK)
    assert kinds(r) == ["amount", "pending"]


def test_contact_details_are_flagged():
    mail = "ops" + "@" + "northwind" + ".example"
    phone = "+44 20 " + "7946 0000"
    r = C.check(CLEAN + f"Reach {mail} or {phone}.\n", [], OK)
    assert kinds(r) == ["email", "phone"]


def test_missing_version_line_blocks():
    r = C.check("A story with no version.\n", [], OK)
    assert r["consent"] == "no version line in draft" and not r["publishable"]


def _in_empty_dir(body):
    import os
    import tempfile
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            assert not os.path.exists(".crew")
            body(tmp)
        finally:
            os.chdir(old)


def test_scripts_run_with_no_crew_folder():
    import os
    import subprocess
    import sys as _sys
    scripts = sorted((pathlib.Path(__file__).resolve().parents[1] / "skills").glob("*/scripts/*.py"))
    assert scripts
    def body(tmp):
        for s in scripts:
            r = subprocess.run([_sys.executable, "-I", str(s), "--help"], capture_output=True, text=True, cwd=tmp,
                               timeout=60)
            assert r.returncode == 0, (s.name, r.stderr)
        assert not os.path.exists(".crew")
    _in_empty_dir(body)


# Mistakes found on 2026-12-31: names and amounts that a reader sees at once were passed as "publishable".
def _cli(draft, never=b"Kim Lee\n", consent=None):
    import contextlib
    import io
    import json
    import tempfile
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "d.md").write_text(draft, encoding="utf-8")
    (d / "c.json").write_text(json.dumps(consent or OK), encoding="utf-8-sig")
    argv = [str(d / "d.md"), "--consent", str(d / "c.json")]
    if never is not None:
        (d / "n.txt").write_bytes(never)
        argv += ["--never", str(d / "n.txt")]
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = C.main(argv)
    return code, out.getvalue()


def test_a_name_is_found_however_it_is_written():
    for text in ("Thanks to Kim\nLee.", "> Kim\n> Lee said", "**Kim** Lee", "KIM\u00a0LEE's team", "Kim  Lee", "Kim\u200b Lee"):
        code, said = _cli(CLEAN + text + "\n")
        assert code == 1 and "name" in said, (text, said)
    for never, text in (("Jos\u00e9 Diaz", "Jose\u0301 Diaz"), ("Jose Diaz", "Jos\u00e9 Diaz"), ("O'Brien", "O\u2019Brien"),
                        ("\u5c71\u7530", "\u5c71\u7530\u3055\u3093"), ("Sam-Lee", "Sam\u2011Lee")):
        assert kinds(C.check(CLEAN + text + "\n", [never], OK)) == ["name"], never
    assert C.check(CLEAN + "Kimberly Lee and Kim Leeds.\n", ["Kim Lee"], OK)["publishable"]


def test_the_list_is_read_however_it_was_saved():
    text = CLEAN + "Thanks to Kim Lee.\n"
    for body in ("\ufeffKim Lee\r\n".encode(), "Kim Lee\r\nX Y\r\n".encode("utf-16"), b"name,email\nKim Lee,k\n",
                 b"id;fullname\n1;Kim Lee\n", b"# people\n  kim lee  \n", b'"Kim Lee"\n', b"Kim Lee, Ltd\n"):
        code, said = _cli(text, body)
        assert code == 1 and "name" in said.replace("names checked", ""), (body, said)
    assert _cli(CLEAN + "Our company grew. Thanks, Ltd.\n", b"company\nKim Lee, Ltd\n")[0] == 0


def test_no_list_or_an_empty_list_is_never_publishable():
    code, said = _cli(CLEAN, None)
    assert code == 1 and "names were NOT checked" in said and "not publishable" in said
    for body in (b"", b"\n# none yet\n", b"name\n", "Kim".encode("utf-16-le"), b"Jos\xe9\n"):
        code, said = _cli(CLEAN, body)
        assert code == 2 and "nothing was checked" in said, (body, said)
    assert _cli("", b"Kim Lee\n")[0] == 2
    assert C.main(["/no/such/draft.md"]) == 2


def test_amounts_are_seen_with_the_currency_on_either_side():
    for amount in ("USD 40,000", "Rs 5,00,000", "Rs. 500", "CHF 900", "INR 5 lakh", "AED 12k", "40.000 \u20ac", "40 000 \u20ac", "US$40k",
                   "\u20b93.5 crore", "5 lakh rupees", "40K USD", "900 francs", "forty thousand dollars", "$40,000"):
        r = C.check(CLEAN + f"It cost {amount} in all.\n", [], OK)
        assert "amount" in kinds(r), (amount, r)
    for text in ("40 million users", "in 2026 they grew 12%", "PHP 8.1 and 3 sites", "30 cars 14 days", "try 3 times"):
        assert kinds(C.check(CLEAN + text + "\n", [], OK)) == [], text


def test_dates_are_no_phone_numbers():
    for text in ("Live since 2026-01-15.", "from 2024-01-15 " "10:30", "on 15.01." "2026", "15/01/2026", "2019 - " "2026",
                 "2019\u20132026"):
        assert C.check(CLEAN + text + "\n", [], OK)["publishable"], text
    assert kinds(C.check(CLEAN + "2026-01-15 +44 20 " + "7946 0000\n", [], OK)) == ["phone"]


def test_pending_in_any_case_and_without_a_closing_bracket():
    for text in ("[pending: figure]", "[ Pending ]", "[PENDING: figure"):
        assert kinds(C.check(CLEAN + text + "\n", [], OK)) == ["pending"], text
