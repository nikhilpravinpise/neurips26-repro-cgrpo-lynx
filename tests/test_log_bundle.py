"""tools/log_bundle.py: the deterministic log scrub, the manifest and the published logs/ folder.

Fixture strings that look like private paths or URLs are assembled at run time, so this file itself carries no home
path, no modal.com/apps URL and no workspace name (the bundle and Space hygiene checks stay quiet about the tests)."""
import json

import pytest

import e1_common as C
import log_bundle as LB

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
    out, n = LB.scrub_text(f"Initialized. View run at \n{url()}\nnext")
    assert out == "Initialized. View run at \n<modal-app-url>\nnext"
    assert n == {"modal-app-url": 1}


def test_modal_docs_links_are_not_touched():
    s = "see https://modal." + "com/docs/guide/timeouts"
    assert LB.scrub_text(s) == (s, {})


def test_home_and_repo_paths():
    s = f"File \"{win('Users', 'Someone', 'AppData', 'x.py')}\", line 3\n{win('Dev', 'Proj', '.claude', 'worktrees', 'branch-x', 'pkg', 'run.py')}"
    out, n = LB.scrub_text(s)
    assert out == f"File \"<home>{BS}AppData{BS}x.py\", line 3\n<repo>{BS}pkg{BS}run.py"
    assert n == {"home-path": 1, "repo-path": 1}


def test_path_wrapped_by_a_rich_table_keeps_the_tail_line():
    s = f"\u2502   {win('Dev', 'P', 'worktrees', 'b', 'pkg', 're')}\n\u2502   pro_x.py\n"
    out, _ = LB.scrub_text(s)
    assert out == f"\u2502   <repo>{BS}pkg{BS}re\n\u2502   pro_x.py\n"


def test_case_and_slash_variants():
    s = "d:/users/Bob/file.py and " + "/Users/alice/x and /home/carol/y and /home/runner/ok"
    out, _ = LB.scrub_text(s)
    assert out == "<home>/file.py and <home>/x and <home>/y and /home/runner/ok"


def test_email_becomes_a_token():
    assert LB.scrub_text("mail a.b+c@example.org now")[0] == "mail <email> now"


def test_idempotent_and_clean_text_unchanged():
    raw = f"{url()} {win('Users', 'Z', 'f')} q@x.io\r\nplain\r\n"
    once, _ = LB.scrub_text(raw)
    assert LB.scrub_text(once) == (once, {})
    assert LB.scrub_text("nothing here\n") == ("nothing here\n", {})


def test_bytes_keep_crlf_cr_and_line_count():
    raw = f"a {url()}\r\nbar 10%\rbar 20%\rdone\r\n".encode()
    out, _ = LB.scrub_bytes(raw)
    assert out == b"a <modal-app-url>\r\nbar 10%\rbar 20%\rdone\r\n"
    assert out.count(b"\r") == raw.count(b"\r") and out.count(b"\n") == raw.count(b"\n")


def test_non_utf8_is_refused():
    with pytest.raises(LB.LogError):
        LB.scrub_bytes(b"\xff\xfe")


# ---------------------------------------------------------------------------------------
# residue (fail-closed check)
# ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("line,what", [
    (win("Temp", "x"), "local path"),
    ("/home/alice/x", "local path"),
    (f"{BS}Users{BS}bob", "local path"),
    (url(), "modal.com/apps URL"),
    ("a@b.io", "e-mail address"),
    ("hf_" + "A" * 30, "token-like string"),
    ("x " + C.EM_DASH + " y", "em dash"),
    (f"has {DENY.upper()} inside", "denylist entry #1"),
])
def test_residue_finds_each_category(line, what):
    found = LB.residue("logs/x.log", "ok\n" + line + "\n", [DENY])
    assert found == [f"logs/x.log:2: {what}"]


def test_residue_never_echoes_the_match():
    assert DENY not in " ".join(LB.residue("f", f"the {DENY} here", [DENY]))


def test_residue_accepts_scrubbed_output_and_container_paths():
    assert LB.residue("f", "<repo>/x <home>/y /root/lynx_repro_src /vol/hf /home/runner/z\n", [DENY]) == []


# ---------------------------------------------------------------------------------------
# build_logs / verify_logs on a small fixture
# ---------------------------------------------------------------------------------------
SPECS = (
    LB.LogSpec("a-ok.log", "stage a", "ok"),
    LB.LogSpec("b-died.log", "stage b", "died"),
    LB.LogSpec("c-resume.log", "stage c", "resumed"),
)
INDEX = (
    "| run ID | workspace | status | cost | log file |\n|---|---|---|---|---|\n"
    "| run-a | W2 | OK: done | $1.00 | logs/a-ok.log |\n"
    "| run-b | W3 | DIED: expired token | $2.00 | logs/b-died.log |\n"
    "| run-b resumed | W3 | COMPLETE | $3.00 | logs/c-resume.log |\n"
    "| other | W2 | OK | $0 | logs/zz-other.log |\n"
)


@pytest.fixture()
def src(tmp_path):
    d = tmp_path / "src"
    d.mkdir()
    (d / "a-ok.log").write_bytes(f"start {url()}\r\nline\r\n".encode())
    (d / "b-died.log").write_bytes(f"{win('Users', 'Q', 'f.py')} boom\nAuthError\n".encode())
    (d / "c-resume.log").write_bytes(b"resumed\nWARNING: Logs may not be continuous\n" * 3)
    (d / "zz-other.log").write_bytes(b"other space\n")
    (d / "INDEX.md").write_text(INDEX, encoding="utf-8")
    return d


def build(src, out, **kw):
    kw.setdefault("specs", SPECS)
    kw.setdefault("other", ("zz-other.log",))
    return LB.build_logs(out, src, denylist=[DENY], **kw)


def test_build_publishes_scrubbed_logs_and_a_one_to_one_index(src, tmp_path):
    out = tmp_path / "out"
    assert build(src, out) == ["a-ok.log", "b-died.log", "c-resume.log"]
    assert (out / "logs" / "a-ok.log").read_bytes() == b"start <modal-app-url>\r\nline\r\n"
    assert (out / "logs" / "b-died.log").read_text(encoding="utf-8").startswith("<home>")
    assert (out / "logs" / "c-resume.log").read_bytes() == (src / "c-resume.log").read_bytes()  # kept verbatim
    idx = (out / "logs" / "INDEX.md").read_text(encoding="utf-8")
    assert "[a-ok.log](a-ok.log) | run-a | stage a | W2 | OK: done | $1.00 | 1 / 0 |" in idx
    assert "DIED: expired token" in idx and "zz-other" not in idx
    assert LB.verify_logs(out, src, SPECS, [DENY], other=("zz-other.log",)) == []


def test_build_is_deterministic(src, tmp_path):
    build(src, tmp_path / "o1")
    build(src, tmp_path / "o2")
    for n in ("a-ok.log", "b-died.log", "c-resume.log", "INDEX.md"):
        assert (tmp_path / "o1" / "logs" / n).read_bytes() == (tmp_path / "o2" / "logs" / n).read_bytes()


def test_build_refuses_an_unclassified_source_log(src, tmp_path):
    (src / "new-run.log").write_text("x\n", encoding="utf-8")
    with pytest.raises(LB.LogError, match="new-run.log: a source log in no manifest"):
        build(src, tmp_path / "out")


def test_build_refuses_a_missing_source_log_or_index_row(src, tmp_path):
    (src / "a-ok.log").unlink()
    with pytest.raises(LB.LogError, match="a-ok.log: in the manifest but not"):
        build(src, tmp_path / "out")
    (src / "a-ok.log").write_text("x\n", encoding="utf-8")
    (src / "INDEX.md").write_text(INDEX.replace("logs/a-ok.log", "-"), encoding="utf-8")
    with pytest.raises(LB.LogError, match="a-ok.log: no row in the run index"):
        build(src, tmp_path / "out")


def test_build_fails_closed_on_a_denylisted_string_and_leaves_nothing(src, tmp_path):
    (src / "a-ok.log").write_text(f"workspace {DENY} here\n", encoding="utf-8")
    out = tmp_path / "out"
    with pytest.raises(LB.LogError) as e:
        build(src, out)
    assert "denylist entry #1" in str(e.value) and DENY not in str(e.value)
    assert not (out / "logs").exists()


def test_build_fails_closed_on_an_unrecognised_local_path(src, tmp_path):
    (src / "a-ok.log").write_text(win("Elsewhere", "dir", drive="D") + "\n", encoding="utf-8")
    with pytest.raises(LB.LogError, match="local path"):
        build(src, tmp_path / "out")


def test_stale_logs_from_an_earlier_build_are_removed(src, tmp_path):
    out = tmp_path / "out"
    (out / "logs").mkdir(parents=True)
    (out / "logs" / "old.log").write_text("stale\n", encoding="utf-8")
    build(src, out)
    assert not (out / "logs" / "old.log").exists()


@pytest.fixture()
def built(src, tmp_path):
    out = tmp_path / "out"
    build(src, out)
    return out


def verify(out, src):
    return LB.verify_logs(out, src, SPECS, [DENY], other=("zz-other.log",))


def test_verify_flags_a_missing_log(built, src):
    (built / "logs" / "b-died.log").unlink()
    assert any("b-died.log: missing" in p for p in verify(built, src))


def test_verify_flags_an_extra_log_and_a_table_mismatch(built, src):
    (built / "logs" / "extra.log").write_text("x\n", encoding="utf-8")
    probs = verify(built, src)
    assert any("extra.log: not in the manifest" in p for p in probs)
    assert any("need a 1:1 match" in p for p in probs)


def test_verify_flags_a_missing_table_row_for_a_failed_run(built, src):
    idx = built / "logs" / "INDEX.md"
    idx.write_text("\n".join(ln for ln in idx.read_text(encoding="utf-8").split("\n") if "b-died.log" not in ln),
                   encoding="utf-8")
    probs = verify(built, src)
    assert any("failed run b-died.log has no row" in p for p in probs)


def test_verify_flags_an_edited_log_and_a_leak(built, src):
    p = built / "logs" / "a-ok.log"
    p.write_bytes(p.read_bytes() + b"extra line\n")
    assert any("a-ok.log: differs from a fresh scrub" in x for x in verify(built, src))
    p.write_bytes(p.read_bytes() + f"{url()}\n".encode())
    assert any("modal.com/apps URL" in x for x in verify(built, src))


def test_verify_flags_a_missing_folder_and_index(tmp_path, src):
    assert verify(tmp_path / "nope", src) == ["logs/: missing"]
    out = tmp_path / "o"
    build(src, out)
    (out / "logs" / "INDEX.md").unlink()
    assert any("INDEX.md: missing" in p for p in verify(out, src))


def test_manifest_has_no_duplicates_and_failures_are_marked():
    names = [s.file for s in LB.E1_LOGS]
    assert len(names) == len(set(names)) and not set(names) & set(LB.OTHER_SPACE_LOGS)
    failed = {s.file for s in LB.E1_LOGS if s.is_failure}
    assert {"w3-seed0-train-g32.log", "w1-prefetch-01.log"} <= failed
    assert "w3-seed0-train-g32-resume1.log" in names


# ---------------------------------------------------------------------------------------
# the real logs of this repository
# ---------------------------------------------------------------------------------------
@pytest.mark.skipif(not LB.SRC_LOGS.is_dir(), reason="source logs not present")
def test_real_logs_are_all_classified_indexed_and_scrub_clean(tmp_path):
    assert LB.check_manifest(LB.E1_LOGS, LB.SRC_LOGS) == []
    out = tmp_path / "out"
    LB.build_logs(out, LB.SRC_LOGS, denylist=C.load_denylist())  # raises on any residue
    assert LB.verify_logs(out, LB.SRC_LOGS, denylist=C.load_denylist()) == []
    idx = (out / "logs" / "INDEX.md").read_text(encoding="utf-8")
    for s in LB.E1_LOGS:
        assert f"[{s.file}]({s.file})" in idx
    # the G=32 run that died and its resume are both published
    assert "DIED at step" in idx and "resume 1" in idx
    json.dumps(idx)  # plain text
