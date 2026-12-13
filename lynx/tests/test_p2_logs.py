"""tools/p2_logs.py: the deterministic log scrub, the manifest and the published logs/ folder. $0, CPU.

Fixture strings that look like private paths or URLs are assembled at run time, so this file itself carries no home
path, no modal.com/apps URL and no workspace name. Imports tools/, so it is not part of the public code bundle."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import p2_common as C  # noqa: E402
import p2_logs as LG  # noqa: E402

BS = chr(92)
DENY = "zq-fixture-ws-name"


def win(*parts: str, drive: str = "C") -> str:
    return drive + ":" + BS + BS.join(parts)


def url(ws: str = "someone", app: str = "ap-AbCd1234") -> str:
    return "https://modal." + f"com/apps/{ws}/main/{app}"


# ---------------------------------------------------------------------------------------
# scrub_text
# ---------------------------------------------------------------------------------------
def test_modal_url_becomes_a_token():
    out, n = LG.scrub_text(f"Initialized. View run at \n{url()}\nnext")
    assert out == "Initialized. View run at \n<modal-app-url>\nnext"
    assert n == {"modal-app-url": 1}


def test_modal_docs_links_are_not_touched():
    s = "see https://modal." + "com/docs/guide/timeouts"
    assert LG.scrub_text(s) == (s, {})


def test_home_and_repo_paths():
    path = win("Users", "Someone", "AppData", "x.py")
    s = f'File "{path}", line 3\n' + win("Dev", "Proj", ".claude", "worktrees", "branch-x", "pkg", "run.py")
    out, n = LG.scrub_text(s)
    assert out == f'File "<home>{BS}AppData{BS}x.py", line 3\n<repo>{BS}pkg{BS}run.py'
    assert n == {"home-path": 1, "repo-path": 1}


def test_path_wrapped_by_a_rich_table_keeps_the_tail_line():
    s = f"\u2502   {win('Dev', 'P', 'worktrees', 'b', 'pkg', 're')}\n\u2502   pro_x.py\n"
    assert LG.scrub_text(s)[0] == f"\u2502   <repo>{BS}pkg{BS}re\n\u2502   pro_x.py\n"


def test_case_slash_and_email_variants():
    s = "d:/users/Bob/file.py and /" + "Users/alice/x and /home/carol/y and /home/runner/ok and a.b+c@example.org"
    assert LG.scrub_text(s)[0] == "<home>/file.py and <home>/x and <home>/y and /home/runner/ok and <email>"


def test_idempotent_and_clean_text_unchanged():
    raw = f"{url()} {win('Users', 'Z', 'f')} q@x.io\r\nplain\r\n"
    once, _ = LG.scrub_text(raw)
    assert LG.scrub_text(once) == (once, {})
    assert LG.scrub_text("nothing here\n") == ("nothing here\n", {})


def test_bytes_keep_crlf_cr_and_line_count():
    raw = f"a {url()}\r\nbar 10%\rbar 20%\rdone\r\n".encode()
    out, _ = LG.scrub_bytes(raw)
    assert out == b"a <modal-app-url>\r\nbar 10%\rbar 20%\rdone\r\n"
    assert out.count(b"\r") == raw.count(b"\r") and out.count(b"\n") == raw.count(b"\n")


def test_non_utf8_is_refused():
    with pytest.raises(LG.LogError):
        LG.scrub_bytes(b"\xff\xfe")


@pytest.mark.parametrize(
    "line,what",
    [
        (win("Temp", "x"), "local path"),
        ("/home/alice/x", "local path"),
        (f"{BS}Users{BS}bob", "local path"),
        (url(), "modal.com/apps URL"),
        ("a@b.io", "e-mail address"),
        ("hf_" + "A" * 30, "token-like string"),
        ("x " + C.EM_DASH + " y", "em dash"),
        (f"has {DENY.upper()} inside", "denylist entry #1"),
    ],
)
def test_residue_finds_each_category(line, what):
    assert LG.residue("logs/x.log", "ok\n" + line + "\n", [DENY]) == [f"logs/x.log:2: {what}"]


def test_residue_never_echoes_the_match_and_accepts_clean_output():
    assert DENY not in " ".join(LG.residue("f", f"the {DENY} here", [DENY]))
    assert LG.residue("f", "<repo>/x <home>/y /root/lynx_repro_src /vol/hf /home/runner/z\n", [DENY]) == []


# ---------------------------------------------------------------------------------------
# build_logs / verify_logs on a small fixture
# ---------------------------------------------------------------------------------------
SPECS = (
    LG.LogSpec("a-ok.log", "run-a", "stage a", "W2", "ok", "COMPLETE: done"),
    LG.LogSpec("b-fail.log", "run-b", "stage b", "W2", "failed", "FAILED: image error"),
)


@pytest.fixture()
def src(tmp_path):
    d = tmp_path / "raw"
    d.mkdir()
    (d / "a-ok.log").write_bytes(f"start {url()}\r\nline\r\nWARNING: Logs may not be continuous\r\n".encode())
    (d / "b-fail.log").write_bytes(f"{win('Users', 'Q', 'f.py')} boom\nerror\n".encode())
    (d / "unrelated.log").write_text("other work\n", encoding="utf-8")
    return d


def build(src, out, **kw):
    return LG.build_logs(out, src, kw.pop("specs", SPECS), [DENY])


def verify(out, src=None):
    return LG.verify_logs(out, SPECS, [DENY], src)


def test_build_publishes_scrubbed_logs_and_a_one_to_one_index(src, tmp_path):
    out = tmp_path / "out"
    assert build(src, out) == ["a-ok.log", "b-fail.log"]
    assert (out / "logs" / "a-ok.log").read_bytes() == b"start <modal-app-url>\r\nline\r\nWARNING: Logs may not be continuous\r\n"
    assert (out / "logs" / "b-fail.log").read_text(encoding="utf-8").startswith("<home>")
    assert not (out / "logs" / "unrelated.log").exists()  # only manifest entries are published
    idx = (out / "logs" / "INDEX.md").read_text(encoding="utf-8")
    assert "[a-ok.log](a-ok.log) | run-a | stage a | W2 | COMPLETE: done | 1 / 0 |" in idx
    assert "FAILED: image error" in idx
    assert verify(out, src) == [] and verify(out) == []


def test_build_is_deterministic(src, tmp_path):
    build(src, tmp_path / "o1")
    build(src, tmp_path / "o2")
    for n in ("a-ok.log", "b-fail.log", "INDEX.md"):
        assert (tmp_path / "o1" / "logs" / n).read_bytes() == (tmp_path / "o2" / "logs" / n).read_bytes()


def test_rebuild_without_raw_logs_keeps_the_index_and_counts(src, tmp_path):
    out = tmp_path / "out"
    build(src, out)
    before = (out / "logs" / "INDEX.md").read_bytes()
    LG.rebuild_index(out, SPECS)
    assert (out / "logs" / "INDEX.md").read_bytes() == before


def test_build_refuses_a_missing_source_log(src, tmp_path):
    (src / "a-ok.log").unlink()
    with pytest.raises(LG.LogError, match="a-ok.log: in the manifest but not"):
        build(src, tmp_path / "out")


def test_build_fails_closed_on_a_denylisted_string_and_leaves_nothing(src, tmp_path):
    (src / "a-ok.log").write_text(f"workspace {DENY} here\n", encoding="utf-8")
    out = tmp_path / "out"
    with pytest.raises(LG.LogError) as e:
        build(src, out)
    assert "denylist entry #1" in str(e.value) and DENY not in str(e.value)
    assert not (out / "logs").exists()


def test_build_fails_closed_on_an_unrecognised_local_path(src, tmp_path):
    (src / "a-ok.log").write_text(win("Elsewhere", "dir", drive="D") + "\n", encoding="utf-8")
    with pytest.raises(LG.LogError, match="local path"):
        build(src, tmp_path / "out")


@pytest.fixture()
def built(src, tmp_path):
    out = tmp_path / "out"
    build(src, out)
    return out


def test_verify_flags_missing_extra_and_unindexed_logs(built, src):
    (built / "logs" / "b-fail.log").unlink()
    assert any("b-fail.log: missing" in p for p in verify(built, src))
    (built / "logs" / "extra.log").write_text("x\n", encoding="utf-8")
    probs = verify(built, src)
    assert any("extra.log: not in the manifest" in p for p in probs) and any("need a 1:1 match" in p for p in probs)


def test_verify_flags_a_failed_run_without_a_row_and_an_edited_outcome(built, src):
    idx = built / "logs" / "INDEX.md"
    text = idx.read_text(encoding="utf-8")
    idx.write_text(text.replace("FAILED: image error", "COMPLETE: fine"), encoding="utf-8")
    assert any("outcome of b-fail.log differs from the manifest" in p for p in verify(built, src))
    idx.write_text("\n".join(ln for ln in text.split("\n") if "b-fail.log" not in ln), encoding="utf-8")
    assert any("failed run b-fail.log has no row" in p for p in verify(built, src))


def test_verify_flags_a_leak_an_edited_log_and_a_missing_folder(built, src, tmp_path):
    p = built / "logs" / "a-ok.log"
    p.write_bytes(p.read_bytes() + f"{url()}\n".encode())
    probs = verify(built, src)
    assert any("modal.com/apps URL" in x for x in probs) and any("still contains scrubbable" in x for x in probs)
    p.write_bytes(b"a rewritten log\n")
    assert any("a-ok.log: differs from a fresh scrub of the raw log" in x for x in verify(built, src))
    assert verify(tmp_path / "nope") == ["logs/: missing"]
    (built / "logs" / "INDEX.md").unlink()
    assert any("INDEX.md: missing" in x for x in verify(built, src))


def test_the_manifest_covers_failed_and_gate_failed_runs():
    names = [s.file for s in LG.P2_LOGS]
    assert len(names) == len(set(names)) == 7
    failed = {s.file for s in LG.P2_LOGS if s.is_failure}
    assert {"w2-t2-smoke-01.log", "w2-t2-smoke-02.log", "w2-t4l-01.log"} <= failed
    assert "w2-lynx-minimal-seed0.log" in names and not any(s.is_failure for s in LG.P2_LOGS if "minimal" in s.file)
    assert not any(C.EM_DASH in s.outcome for s in LG.P2_LOGS)  # plain dashes only
