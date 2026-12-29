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
