"""T8 tests: trace export, scrub and verify, on synthetic fixtures with planted FAKE secrets.

Every fake secret is assembled at runtime from fragments so this file never contains a
literal that a secret scanner (or the repo hook) would flag. The real denylist and workspace
files are never read; synthetic ones are written to ``tmp_path``.
"""

import csv
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

TRACES = Path(__file__).resolve().parents[1] / "tools" / "traces"
if str(TRACES) not in sys.path:
    sys.path.insert(0, str(TRACES))

import export_traces  # noqa: E402
import scrub  # noqa: E402
import verify  # noqa: E402

# -- planted fake values (assembled, never literal) -----------------------------------------
HF = "hf_" + "Zq8" * 11
MODAL_ID = "ak-" + "Xy7Qw2Er5Ty8Ui1Op4As9d"
MODAL_SECRET = "as-" + "Lk3Jh5Gf7Dc9Vb1Nm2Zx4q"
GITHUB = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
SK = "sk-" + "ant-api03-" + "Qw1Er2Ty3Ui4Op5As6Df7Gh8"
AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
GOOGLE = "AIza" + "Sy" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q"
SLACK = "xoxb-" + "1234567890-abcdefghij"
JWT = ".".join(["eyJ" + "hbGciOiJIUzI1NiJ9", "eyJ" + "zdWIiOiJ4eXoifQ1", "abcDEFghi" + "JKL1234mnop"])
PEM = "-----BEGIN RSA PRIVATE" + " KEY-----\nMIIBOgIBAAJBAKj34GkxFhD90vcNLYLInFEX6Ppy1tPf9Cnzj4p4WGeKLs1Pt8Qu\n-----END RSA PRIVATE" + " KEY-----"
BEARER_VALUE = "Tq9Wm4Xc7Vb2Nz5Lk8Jh1Gf3"
ASSIGN_VALUE = "q1w2e3r4t5y6u7i8o9p0"
URL_PASS = "s3cr3tpassw0rd"
EMAIL = "jane.doe" + "@" + "example.com"
USER = "Fakeuser"  # synthetic home-folder name
DRV = "C" + ":"  # drive prefix assembled so this file holds no literal home path
DENY_LONG = "Zorblax Quimby"
DENY_SHORT = "Zorblax"
DENY_PLAIN = "frobnitz99"
WS = {"W1": "fakespace1", "W2": "fakeprof2", "W2b": "fakespace2", "W3": "fake-three"}


@pytest.fixture
def env(tmp_path):
    """Synthetic denylist, workspaces file, staging root and Scrubber."""
    deny = tmp_path / "denylist.txt"
    deny.write_text(
        f"# comment line is skipped\n{DENY_SHORT}\n{DENY_LONG}\n{DENY_PLAIN}\n\n", encoding="utf-8"
    )
    ws = tmp_path / "workspaces.txt"
    ws.write_text(
        "Header line is ignored\n\n"
        f"W1 = profile {WS['W1']}, workspace {WS['W1']}, $130\n"
        f"W2 = profile {WS['W2']}, workspace {WS['W2b']}, $130\n"
        f"W3 = profile {WS['W3']}, workspace {WS['W3']}, $130\n"
        "W4 = fourth account, profile name pending, $130\n",
        encoding="utf-8",
    )
    staging = tmp_path / "staging"
    staging.mkdir()
    sc = scrub.Scrubber(scrub.load_denylist(deny), scrub.load_workspaces(ws))
    return {"tmp": tmp_path, "deny": deny, "ws": ws, "staging": staging, "sc": sc}


def planted_text() -> str:
    return "\n".join(
        [
            f"hf {HF}",
            f"modal {MODAL_ID} / {MODAL_SECRET}",
            f"gh {GITHUB}",
            f"sk {SK}",
            f"aws {AWS}",
            f"google {GOOGLE}",
            f"slack {SLACK}",
            f"jwt {JWT}",
            PEM,
            f"Authorization: Bearer {BEARER_VALUE}",
            f'api_key = "{ASSIGN_VALUE}"',
            f"clone https://bob:{URL_PASS}@example.org/x.git",
            f"mail {EMAIL}",
            f"win {DRV}\\Users\\{USER}\\proj",
            f"win2 {DRV}\\\\Users\\\\{USER}\\\\proj",
            f"winfwd {DRV}/Users/{USER}/proj",
            f"msys /c/Users/{USER}/proj",
            f"mac /Users/{USER}/proj",
            f"linux /home/{USER.lower()}/work",
            f"dash C--Users-{USER}-AppData-Local-Temp",
            f"url https://modal.com/apps/{WS['W1']}/main/ap-AbCdEf123456",
            f"sub https://{WS['W3']}--app.modal.run/predict",
            f"prof modal profile activate {WS['W2']}",
            f"name {DENY_LONG} and {DENY_SHORT} and {DENY_PLAIN.upper()} and zorblax_quimby",
        ]
    )


ALL_SECRETS = [
    HF, MODAL_ID, MODAL_SECRET, GITHUB, SK, AWS, GOOGLE, SLACK, JWT, BEARER_VALUE, ASSIGN_VALUE,
    URL_PASS, EMAIL, USER, USER.lower(), *WS.values(), DENY_LONG, DENY_SHORT, DENY_PLAIN, "MIIBOgIBAAJB",
]  # fmt: skip


# -- scrub: rules -----------------------------------------------------------------------------
def test_every_planted_secret_is_removed(env):
    out = env["sc"].scrub(planted_text())
    for secret in ALL_SECRETS:
        assert secret.lower() not in out.lower(), "a planted value survived"
    for placeholder in ("[TOKEN]", "[EMAIL]", "[HOME]", "[PII]", "[WORKSPACE:W1]", "[WORKSPACE:W2]", "[WORKSPACE:W3]"):
        assert placeholder in out


def test_each_rule_is_counted(env):
    env["sc"].scrub(planted_text())
    c = env["sc"].counts
    for sub in ("hf", "modal", "github", "sk", "aws", "google", "slack", "jwt", "pem", "bearer", "url-credentials", "assignment"):
        assert c[f"TOKEN:{sub}"] >= 1, sub
    for sub in ("windows", "msys", "macos", "linux", "dash-encoded"):
        assert c[f"HOME:{sub}"] >= 1, sub
    assert c["EMAIL"] == 1 and c["WORKSPACE"] >= 3 and c["DENYLIST"] >= 4


def test_double_backslash_and_forward_slash_windows_paths(env):
    sc = env["sc"]
    assert sc.scrub(f"{DRV}\\\\Users\\\\{USER}\\\\x") == "[HOME]\\\\x"
    assert sc.scrub(f"{DRV.lower()}/Users/{USER}/x") == "[HOME]/x"


def test_dash_encoded_project_dir(env):
    assert env["sc"].scrub(f"C--Users-{USER}-AppData-Local") == "[HOME]-AppData-Local"


def test_modal_subdomain_and_url_use_labels(env):
    sc = env["sc"]
    assert sc.scrub(f"https://{WS['W3']}--app.modal.run/x") == "https://[WORKSPACE:W3]/x"  # the glued host tail is absorbed
    assert "modal.com/apps/[WORKSPACE:W1]/main/ap-AbCdEf123456" in sc.scrub(f"modal.com/apps/{WS['W1']}/main/ap-AbCdEf123456")
    assert sc.scrub(f"profile {WS['W2']}") == "profile [WORKSPACE:W2]"
    assert sc.scrub(f"ws {WS['W2b']}") == "ws [WORKSPACE:W2]"


def test_workspace_parser_tolerates_pending_w4(env):
    assert set(env["sc"].workspaces.values()) == {"W1", "W2", "W3"}
    assert "name" not in env["sc"].workspaces and "pending" not in env["sc"].workspaces


def test_denylist_longest_first_and_flexible_separators(env):
    sc = env["sc"]
    assert sc.scrub(f"hi {DENY_LONG}!") == "hi [PII]!"
    assert sc.scrub("zorblax-quimby / ZORBLAX.QUIMBY / zorblax quimby") == "[PII] / [PII] / [PII]"
    assert sc.scrub(f"{DENY_SHORT} only") == "[PII] only"


def test_denylist_entry_inside_workspace_does_not_break_mapping(tmp_path):
    sc = scrub.Scrubber(["fake"], {"fakespace1": "W1"})
    assert sc.scrub("modal.com/apps/fakespace1/x") == "modal.com/apps/[WORKSPACE:W1]/x"


def test_scrub_is_idempotent(env):
    once = env["sc"].scrub(planted_text())
    assert env["sc"].scrub(once) == once


def test_no_overredaction_of_science_content(env):
    sc = env["sc"]
    keep = [
        "as-is, task-queue-with-a-very-long-name-12345 and risk-adjusted-return-metric-1234567890",
        "tokenizer=Qwen/Qwen2.5-7B-Instruct max_tokens=12740 learning_rate=1e-3",
        "commit 4bcf8b3d9933b88de0d757cc00ba8bc242746f8a5b8c3fb1 numpy@1.2.3",
        "https://modal.com/apps/[WORKSPACE:W2]/main/ap-DxgEVOU7MBjqadzSqUpQKw",
        "  LLM Tokens:\r\n    claude-sonnet-4-5-20250929:   \r\n      Prompt: 12",
        "TRAIN step 40 loss=0.3125 reward=0.71 | wall 12m",
    ]
    for line in keep:
        assert sc.scrub(line) == line


def test_lone_surrogate_does_not_crash(env):
    assert env["sc"].scrub("a\ud83db") == "a\ufffdb"


def test_ensure_under_blocks_writes_outside_staging(env):
    with pytest.raises(SystemExit):
        scrub.ensure_under(env["staging"], env["tmp"] / "elsewhere" / "x")
    with pytest.raises(SystemExit):
        scrub.scrub_dir(env["tmp"], env["staging"], env["sc"], staging_root=env["staging"])


# -- export: schema, whitelist, truncation ------------------------------------------------------
def rec(type_, content, **extra):
    base = {"type": type_, "timestamp": "2026-12-09T10:00:00.000Z", "message": {"role": type_, "content": content}}
    if type_ == "assistant":
        base["message"]["model"] = "model-x"
    base.update(extra)
    return base


def make_session(src: Path, sid="11111111-1111-1111-1111-111111111111"):
    long_out = "word " * 3000
    main = [
        rec("user", f"<system-reminder>private global rules {DENY_SHORT}</system-reminder>Please run it. {EMAIL}"),
        rec("user", "meta injected", isMeta=True),
        rec("assistant", [{"type": "thinking", "thinking": "hidden chain of thought"}]),
        rec("assistant", [{"type": "text", "text": f"Running with key {HF}"}]),
        rec(
            "assistant",
            [{"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": f"echo {DRV}\\Users\\{USER}\\x " + "y " * 2000}}],
        ),
        rec("user", [{"type": "tool_result", "tool_use_id": "toolu_1", "content": long_out}]),
        rec("user", [{"type": "tool_result", "tool_use_id": "toolu_1", "content": [{"type": "image", "source": {"data": "AAAA"}}]}]),
        rec("assistant", [{"type": "server_tool_use", "id": "srv_1", "name": "advisor", "input": {}}]),
        rec("assistant", [{"type": "advisor_tool_result", "tool_use_id": "srv_1", "content": {"type": "advisor_result", "text": "looks fine"}}]),
        {"type": "attachment", "attachment": {"type": "hook", "content": "system prompt " + DENY_SHORT}},
        {"type": "api-request-blob", "message": {"role": "user", "content": "raw api body"}},
        {"type": "queue-operation", "operation": "enqueue"},
    ]
    sub = [rec("user", "subagent task"), rec("assistant", [{"type": "text", "text": "subagent answer"}], attributionAgent="explorer")]
    src.mkdir(parents=True, exist_ok=True)
    (src / f"{sid}.jsonl").write_text("\n".join(json.dumps(r) for r in main) + "\nnot json at all\n", encoding="utf-8")
    sdir = src / sid / "subagents"
    (sdir / "model-calls").mkdir(parents=True, exist_ok=True)
    (sdir / "agent-abc123.jsonl").write_text("\n".join(json.dumps(r) for r in sub) + "\n", encoding="utf-8")
    (sdir / "model-calls" / "calls.jsonl.record").write_text(json.dumps({"system": "full system prompt " + DENY_SHORT}), encoding="utf-8")
    # an identical copy under another session id must be skipped as a duplicate
    dup = "22222222-2222-2222-2222-222222222222"
    shutil.copy(src / f"{sid}.jsonl", src / f"{dup}.jsonl")
    return sid


def run_export(env, result_max=500):
    src = env["tmp"] / "claude" / "proj"
    sid = make_session(src)
    logs = env["tmp"] / "logs"
    logs.mkdir(exist_ok=True)
    (logs / "run.log").write_text(
        f"\x1b[32mstart\x1b[0m https://modal.com/apps/{WS['W2b']}/main/ap-AbC\nprogress 10%\rprogress 20%\r\ndone {HF}\n",
        encoding="utf-8",
    )
    raw, out = env["staging"] / "raw", env["staging"] / "traces"
    summary, stats = export_traces.export([src], logs, raw, result_max, "Test traces: with a colon", staging_root=env["staging"])
    res = scrub.scrub_dir(raw, out, env["sc"], dict(stats), staging_root=env["staging"])
    return sid, src, raw, out, summary, stats, res


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_export_schema_and_whitelist(env):
    sid, _src, _raw, out, summary, stats, _res = run_export(env)
    rows = read_rows(out / "sessions" / sid / "main.jsonl")
    assert all(set(r) == set(export_traces.SCHEMA) for r in rows)
    assert [r["seq"] for r in rows] == list(range(len(rows)))
    assert all(r["agent_role"] == "main" and r["agent_id"] is None and r["session_id"] == sid for r in rows)
    kinds = [(r["role"], r["kind"]) for r in rows]
    assert ("assistant", "tool_call") in kinds and ("tool", "tool_result") in kinds
    blob = "\n".join(json.dumps(r) for r in rows)
    for dropped in ("hidden chain of thought", "meta injected", "raw api body", "private global rules", "system prompt"):
        assert dropped not in blob
    assert stats["thinking blocks dropped"] == 1
    assert stats["meta rows dropped"] == 1
    assert stats["system-reminder spans stripped"] == 1
    assert stats["unparseable lines dropped"] == 1
    assert stats["images replaced"] == 1
    assert stats["duplicate transcript files skipped"] == 1
    assert summary["sessions"] == 1 and summary["main_files"] == 1 and summary["subagent_files"] == 1
    assert "[IMAGE]" in blob and "looks fine" in blob
    result_rows = [r for r in rows if r["kind"] == "tool_result"]
    assert result_rows[0]["tool_name"] == "Bash" and result_rows[0]["tool_use_id"] == "toolu_1"
    sub = read_rows(out / "sessions" / sid / "subagent-abc123.jsonl")
    assert sub[0]["agent_role"] == "subagent" and sub[0]["agent_id"] == "abc123"
    assert any(r["agent_type"] == "explorer" for r in sub)
    assert not (out / "sessions" / sid / "model-calls").exists()


def test_tool_result_truncated_at_whitespace(env):
    sid, *_ = run_export(env, result_max=500)
    rows = read_rows(env["staging"] / "traces" / "sessions" / sid / "main.jsonl")
    big = next(r for r in rows if r["kind"] == "tool_result" and r["truncated"])
    assert big["tool_result_chars"] == 15000 - 1
    assert len(big["tool_result"]) < 560 and big["tool_result"].rstrip().endswith("chars]")
    assert "[TRUNCATED " in big["tool_result"]
    call = next(r for r in rows if r["kind"] == "tool_call")
    assert len(call["tool_input"]) <= export_traces.INPUT_TOTAL_MAX + 40


def test_truncation_never_leaves_a_token_prefix():
    text = ("x " * 240) + HF + " tail words"
    shown, cut = export_traces.truncate(text, 487)  # limit falls inside the token
    assert cut and not re.search(r"hf_[A-Za-z0-9]{3,}", shown)


def test_log_cleanup_and_scrub(env):
    _sid, _src, _raw, out, *_ = run_export(env)
    log = (out / "logs" / "run.log").read_text(encoding="utf-8")
    assert "\x1b" not in log and "\r" not in log
    assert "modal.com/apps/[WORKSPACE:W2]/main/ap-AbC" in log and HF not in log and "[TOKEN]" in log


def test_full_pipeline_output_is_clean_and_verifies(env):
    _sid, _src, _raw, out, *_ = run_export(env)
    blob = "".join(p.read_text(encoding="utf-8") for p in sorted(out.rglob("*")) if p.is_file())
    for secret in ALL_SECRETS:
        assert secret.lower() not in blob.lower(), "a planted value survived in the output"
    msgs: list[str] = []
    repo = env["tmp"] / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    ok = verify.verify(out, env["sc"], repo_root=repo, staging_root=env["staging"], run_leaks=False, check_overlap=False, emit=msgs.append)
    assert ok, msgs


def test_manifest_and_redactions_contain_counts_not_values(env):
    _sid, _src, _raw, out, *_ = run_export(env)
    with open(out / "MANIFEST.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0]) == ["file", "sha256", "rows", *scrub.RULES]
    by = {r["file"]: r for r in rows}
    assert "sessions/11111111-1111-1111-1111-111111111111/main.jsonl" in by and "logs/run.log" in by
    assert "README.md" in by and "REDACTIONS.md" in by and "MANIFEST.csv" not in by
    assert all(re.fullmatch(r"[0-9a-f]{64}", r["sha256"]) for r in rows)
    assert int(by["logs/run.log"]["TOKEN"]) >= 1 and int(by["logs/run.log"]["WORKSPACE"]) >= 1
    text = (out / "MANIFEST.csv").read_text(encoding="utf-8") + (out / "REDACTIONS.md").read_text(encoding="utf-8")
    for secret in ALL_SECRETS:
        assert secret.lower() not in text.lower()
    red = (out / "REDACTIONS.md").read_text(encoding="utf-8")
    assert "| TOKEN |" in red and "thinking blocks dropped" in red and "false positives" in red
    card = (out / "README.md").read_text(encoding="utf-8")
    assert "Excluded, and why" in card
    yaml = pytest.importorskip("yaml")
    meta = yaml.safe_load(card.split("---")[1])  # front matter must be valid YAML (title has a colon)
    assert meta["license"] == "mit" and meta["pretty_name"] == "Test traces: with a colon"
    assert meta["configs"] == [{"config_name": "sessions", "data_files": "sessions/**/*.jsonl"}]
    feats = {f["name"]: f["dtype"] for f in meta["dataset_info"][0]["features"]}
    assert list(feats) == list(export_traces.SCHEMA)
    assert feats["seq"] == "int64" and feats["truncated"] == "bool" and feats["agent_id"] == "string"


def test_pipeline_is_deterministic(env):
    run_export(env)
    out = env["staging"] / "traces"
    first = {p.relative_to(out).as_posix(): scrub.sha256_file(p) for p in out.rglob("*") if p.is_file()}
    run_export(env)
    second = {p.relative_to(out).as_posix(): scrub.sha256_file(p) for p in out.rglob("*") if p.is_file()}
    assert first == second and first


# -- verify: must fail on anything left behind --------------------------------------------------
def test_content_scan_catches_every_rule_on_unscrubbed_input(env, tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "raw.log").write_text(planted_text(), encoding="utf-8")
    counts, lines = verify.check_content(bad, env["sc"])
    for rule in ("TOKEN", "EMAIL", "HOME", "WORKSPACE", "DENYLIST"):
        assert counts[rule] >= 1, rule
    assert lines and not any(s.lower() in "\n".join(lines).lower() for s in (HF, EMAIL, USER, DENY_LONG))


def test_content_scan_catches_escaped_and_decoded_forms(env, tmp_path):
    bad = tmp_path / "bad2"
    bad.mkdir()
    row = {"text": f"{DRV}\\Users\\{USER}\\x and {DENY_PLAIN}"}
    (bad / "a.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")  # JSON-escaped on disk
    counts, _ = verify.check_content(bad, env["sc"])
    assert counts["HOME"] >= 1 and counts["DENYLIST"] >= 1


def test_verify_fails_on_injected_leak_and_on_manifest_drift(env):
    _sid, _src, _raw, out, *_ = run_export(env)
    repo = env["tmp"] / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    kw = {"repo_root": repo, "staging_root": env["staging"], "run_leaks": False, "check_overlap": False}
    leak = out / "logs" / "run.log"
    leak.write_text(leak.read_text(encoding="utf-8") + f"\ncontact {EMAIL}\n", encoding="utf-8")
    msgs: list[str] = []
    assert not verify.verify(out, env["sc"], emit=msgs.append, **kw)
    assert any(m.startswith("FAIL content scan") for m in msgs) and any(m.startswith("FAIL manifest") for m in msgs)
    assert not any(EMAIL in m for m in msgs)


def test_verify_requires_denylist(env):
    empty = env["tmp"] / "empty.txt"
    empty.write_text("# nothing\n", encoding="utf-8")
    assert verify.main(["--dir", str(env["staging"]), "--denylist", str(empty), "--skip-gitleaks", "--skip-overlap"]) == 1


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="gitleaks not installed")
def test_gitleaks_passes_clean_output_and_fails_on_a_planted_key(env):
    _sid, _src, _raw, out, *_ = run_export(env)
    clean, detail = verify.run_gitleaks(out, env["staging"] / "_verify", env["staging"])
    assert clean, detail
    (out / "logs" / "leak.txt").write_text("hf_token = " + "hf_" + "abcdefghij" * 3 + "klmn\n", encoding="utf-8")
    clean, detail = verify.run_gitleaks(out, env["staging"] / "_verify", env["staging"])
    assert not clean and "finding" in detail[0]


# -- overlap check ------------------------------------------------------------------------------
@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo2"
    r.mkdir()
    subprocess.run(["git", "init", "-q", str(r)], check=True)
    (r / "logs").mkdir()
    (r / "logs" / "live.log").write_text("line 1\n", encoding="utf-8")
    (r / "code.py").write_text("print(1)\n", encoding="utf-8")
    staging = r / "staging"
    staging.mkdir()
    return r, staging


def test_overlap_check_allows_appends_and_staging_writes(repo):
    r, staging = repo
    before = verify.take_snapshot(r, staging)
    (staging / "traces").mkdir()
    (staging / "traces" / "x.txt").write_text("new", encoding="utf-8")
    with open(r / "logs" / "live.log", "a", encoding="utf-8") as f:
        f.write("line 2\n")
    res = verify.compare_snapshot(before, r, staging)
    assert res["appended"] == ["logs/live.log"] and not (res["changed"] or res["created"] or res["deleted"])
    assert set(before) == {"logs/live.log", "code.py"}


def test_overlap_check_fails_on_edit_create_delete(repo):
    r, staging = repo
    before = verify.take_snapshot(r, staging)
    (r / "code.py").write_text("print(2)\n", encoding="utf-8")
    (r / "new.py").write_text("x\n", encoding="utf-8")
    (r / "logs" / "live.log").unlink()
    res = verify.compare_snapshot(before, r, staging)
    assert res["changed"] == ["code.py"] and res["created"] == ["new.py"] and res["deleted"] == ["logs/live.log"]


def test_verify_overlap_end_to_end(env, repo):
    r, staging = repo
    sc = env["sc"]
    out = staging / "traces"
    out.mkdir()
    (out / "a.txt").write_text("clean\n", encoding="utf-8")
    scrub.write_manifest(out, [{"file": "a.txt", "sha256": scrub.sha256_file(out / "a.txt"), "rows": 1, "counts": {}}])
    verify.save_snapshot(verify.take_snapshot(r, staging), staging)
    msgs: list[str] = []
    assert verify.verify(out, sc, repo_root=r, staging_root=staging, run_leaks=False, emit=msgs.append), msgs
    (r / "code.py").write_text("print(3)\n", encoding="utf-8")
    msgs.clear()
    assert not verify.verify(out, sc, repo_root=r, staging_root=staging, run_leaks=False, emit=msgs.append)
    assert any("FAIL overlap check" in m for m in msgs)


def test_verify_fails_without_baseline(env, repo):
    r, staging = repo
    out = staging / "traces"
    out.mkdir()
    (out / "a.txt").write_text("clean\n", encoding="utf-8")
    scrub.write_manifest(out, [{"file": "a.txt", "sha256": scrub.sha256_file(out / "a.txt"), "rows": 1, "counts": {}}])
    msgs: list[str] = []
    assert not verify.verify(out, env["sc"], repo_root=r, staging_root=staging, run_leaks=False, emit=msgs.append)
    assert any("no baseline" in m for m in msgs)


# -- raw mode: native session files with redactions only ----------------------------------------
IDENT_NAME = "Quentin Fakename"
IDENT_EMAIL = "qfakename" + "@" + "example.org"
B64 = "QUJD" * 2000  # 8000 chars of base64


@pytest.fixture
def raw_env(env):
    """Raw-style scrubber with a synthetic git identity, plus a synthetic source tree."""
    sc = scrub.Scrubber(
        env["sc"].denylist,
        env["sc"].workspaces,
        style="raw",
        identity=scrub.identity_literals(IDENT_NAME, IDENT_EMAIL),
    )
    src = env["tmp"] / "claude" / "proj-x"
    sid = "33333333-3333-3333-3333-333333333333"
    big = "word " * 3000
    main = [
        {"type": "user", "uuid": "u1", "message": {"role": "user", "content": f"run it, mail {EMAIL} from {DRV}\\Users\\{USER}\\proj"}},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "thinking", "thinking": f"hmm {DENY_SHORT}", "signature": "sig=="}]}},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": f"key {HF} and {IDENT_NAME} / {IDENT_EMAIL}"}]}},
        {
            "type": "assistant",
            "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "echo " + "y " * 2500, "cwd": f"/c/Users/{USER}/x"}}]},
        },
        {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": big}]}},
        {"type": "user", "message": {"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": B64}}]}},
        {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t2", "content": [{"type": "image", "data": B64, "mimeType": "image/jpeg"}]}]}},
        {"type": "file-history-snapshot", "snapshot": {"trackedFileBackups": {f"{DRV}\\Users\\{USER}\\a.py": {"version": 1, "ok": True, "n": None, "f": 1.5}}}},
        {"type": "system", "content": f"see https://modal.com/apps/unknownspace/main/ap-X and https://modal.com/apps/{WS['W1']}/main/ap-Y and https://zzspace--app.modal.run/z"},
        {"type": "user", "message": {"role": "user", "content": "plain \u00e9\u4e2d line, nothing to redact", "n": [1, 2, {"a": "b"}]}},
    ]
    lines = [json.dumps(r, ensure_ascii=False) for r in main]
    lines.insert(3, "")  # blank lines are dropped
    lines.append(r'{"type":"user","message":{"content":"lone \ud83d surrogate"}}')
    src.mkdir(parents=True)
    (src / f"{sid}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sub = src / sid / "subagents"
    (sub / "model-calls").mkdir(parents=True)
    (sub / "agent-abc.jsonl").write_text(json.dumps({"type": "user", "message": {"content": f"sub {DENY_PLAIN}"}}) + "\n", encoding="utf-8")
    (sub / "model-calls" / "x.jsonl").write_text('{"system":"never read"}\n', encoding="utf-8")
    (src / f"{sid}-empty.jsonl").write_text("\n", encoding="utf-8")
    out = env["staging"] / "traces-raw"
    return {**env, "rsc": sc, "src": src, "sid": sid, "out": out, "lines": lines}


def run_raw(raw_env):
    return export_traces.export_raw([raw_env["src"]], raw_env["out"], raw_env["rsc"], "Raw: test", staging_root=raw_env["staging"])


RAW_SECRETS = [*ALL_SECRETS, IDENT_NAME, "Quentin", "Fakename", IDENT_EMAIL, "qfakename", "unknownspace", "zzspace", B64]


def raw_verify(raw_env, **kw):
    msgs: list[str] = []
    repo = raw_env["tmp"] / "repo-raw"
    repo.mkdir(exist_ok=True)
    ok = verify.verify(
        raw_env["out"], raw_env["rsc"], repo_root=repo, staging_root=raw_env["staging"], run_leaks=False, check_overlap=False,
        emit=msgs.append, raw_src=[raw_env["src"]], **kw,
    )  # fmt: skip
    return ok, msgs


def test_raw_export_layout_counts_and_structure(raw_env):
    res = run_raw(raw_env)
    out, sid = raw_env["out"], raw_env["sid"]
    main = out / "raw" / "proj-x" / f"{sid}.jsonl"
    sub = out / "raw" / "proj-x" / sid / "subagents" / "agent-abc.jsonl"
    assert main.is_file() and sub.is_file()
    assert not list(out.rglob("model-calls")) and not (out / "raw" / "proj-x" / f"{sid}-empty.jsonl").exists()
    assert res["files"] == 2 and res["main_files"] == 1 and res["subagent_files"] == 1
    src_lines = [ln for ln in raw_env["lines"] if ln.strip()]
    got = main.read_text(encoding="utf-8").splitlines()
    assert len(got) == len(src_lines) == res["lines"] - 1
    assert res["stats"]["blank lines dropped"] == 2  # the inserted blank line and the empty file
    # untouched lines are byte-for-byte the source line; key order survives re-serialisation
    assert got[-2] == src_lines[-2]
    parsed = [json.loads(ln) for ln in got]
    assert list(parsed[0]) == ["type", "uuid", "message"] and list(parsed[0]["message"]) == ["role", "content"]
    # nothing summarised or truncated: the long tool input and result are intact
    cmd = parsed[3]["message"]["content"][0]["input"]["command"]
    assert cmd.count("y ") == 2500
    assert parsed[4]["message"]["content"][0]["content"] == "word " * 3000
    assert parsed[1]["message"]["content"][0]["signature"] == "sig==" and parsed[1]["message"]["content"][0]["type"] == "thinking"
    # nested scalars and unicode untouched
    assert parsed[-2]["message"]["n"] == [1, 2, {"a": "b"}] and "\u00e9\u4e2d" in got[-2]
    snap = parsed[7]["snapshot"]["trackedFileBackups"]
    assert list(snap.values())[0] == {"version": 1, "ok": True, "n": None, "f": 1.5}


def test_raw_export_redacts_everything_with_stable_placeholders(raw_env):
    run_raw(raw_env)
    out, sid = raw_env["out"], raw_env["sid"]
    blob = "".join(p.read_text(encoding="utf-8") for p in sorted(out.rglob("*")) if p.is_file())
    for secret in RAW_SECRETS:
        assert secret.lower() not in blob.lower(), "a planted value survived in the raw output"
    parsed = [json.loads(ln) for ln in (out / "raw" / "proj-x" / f"{sid}.jsonl").read_text(encoding="utf-8").splitlines()]
    assert parsed[0]["message"]["content"] == f"run it, mail <redacted:email> from {DRV}\\Users\\<redacted:user>\\proj"
    assert parsed[1]["message"]["content"][0]["thinking"] == "hmm <redacted:denylist>"
    assert parsed[2]["message"]["content"][0]["text"] == "key <redacted:token> and <redacted:name> / <redacted:email>"
    assert parsed[3]["message"]["content"][0]["input"]["cwd"] == "/c/Users/<redacted:user>/x"
    img = parsed[5]["message"]["content"][0]["source"]
    assert img == {"type": "base64", "media_type": "image/png", "data": "<redacted:image>"}
    mcp = parsed[6]["message"]["content"][0]["content"][0]
    assert mcp == {"type": "image", "data": "<redacted:image>", "mimeType": "image/jpeg"}
    assert list(parsed[7]["snapshot"]["trackedFileBackups"]) == [f"{DRV}\\Users\\<redacted:user>\\a.py"]
    url = parsed[8]["content"]
    assert "modal.com/apps/<redacted:workspace>/main/ap-X" in url
    assert "modal.com/apps/<redacted:workspace:W1>/main/ap-Y" in url and "https://<redacted:workspace>/z" in url
    assert "\ufffd" in json.dumps(parsed[-1], ensure_ascii=False)
    sub = (out / "raw" / "proj-x" / sid / "subagents" / "agent-abc.jsonl").read_text(encoding="utf-8")
    assert "sub <redacted:denylist>" in sub


def test_raw_manifest_redactions_and_card(raw_env):
    run_raw(raw_env)
    out = raw_env["out"]
    with open(out / "MANIFEST.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0]) == ["file", "lines", "sha256", *scrub.RULES_RAW, *export_traces.RAW_EXTRA_COLUMNS]
    by = {r["file"]: r for r in rows}
    key = f"raw/proj-x/{raw_env['sid']}.jsonl"
    assert key in by and "README.md" in by and "REDACTIONS.md" in by and "MANIFEST.csv" not in by
    assert int(by[key]["lines"]) == 11 and int(by[key]["IMAGE"]) == 2 and int(by[key]["IDENTITY"]) >= 1
    assert int(by[key]["TOKEN"]) >= 1 and int(by[key]["EMAIL"]) >= 2 and int(by[key]["HOME"]) >= 3
    assert all(re.fullmatch(r"[0-9a-f]{64}", r["sha256"]) and r["sha256"] == scrub.sha256_file(out / r["file"]) for r in rows)
    text = (out / "MANIFEST.csv").read_text(encoding="utf-8") + (out / "REDACTIONS.md").read_text(encoding="utf-8")
    assert "| IMAGE |" in text and "`IMAGE:image` | 2" in text
    for secret in RAW_SECRETS:
        assert secret.lower() not in text.lower()
    card = (out / "README.md").read_text(encoding="utf-8")
    assert "nothing else was changed" in card.lower() and "format:agent-traces" in card
    yaml = pytest.importorskip("yaml")
    meta = yaml.safe_load(card.split("---")[1])
    assert {"format:agent-traces", "agent-traces", "claude-code"} <= set(meta["tags"])
    assert meta["pretty_name"] == "Raw: test"


def test_raw_export_is_deterministic_and_verifies(raw_env):
    run_raw(raw_env)
    first = {p.relative_to(raw_env["out"]).as_posix(): scrub.sha256_file(p) for p in raw_env["out"].rglob("*") if p.is_file()}
    run_raw(raw_env)
    second = {p.relative_to(raw_env["out"]).as_posix(): scrub.sha256_file(p) for p in raw_env["out"].rglob("*") if p.is_file()}
    assert first == second and first
    ok, msgs = raw_verify(raw_env)
    assert ok, msgs
    assert any(m.startswith("PASS raw check") for m in msgs)
    ok, msgs = raw_verify(raw_env, sample=3)
    assert ok, msgs


def test_raw_verify_catches_tampering(raw_env):
    run_raw(raw_env)
    f = raw_env["out"] / "raw" / "proj-x" / f"{raw_env['sid']}.jsonl"
    lines = f.read_text(encoding="utf-8").splitlines()

    def rewrite(new: list[str]) -> None:
        f.write_text("\n".join(new) + "\n", encoding="utf-8")

    # a changed word (not a placeholder substitution), a dropped line, a leak, a non-JSON line
    rewrite([lines[0].replace("run it", "run that"), *lines[1:]])
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("differs from source beyond placeholders" in m for m in msgs)
    rewrite(lines[:-1])
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("line count differs" in m for m in msgs)
    rewrite([*lines[:-1], lines[-1].replace("lone", f"lone {EMAIL}")])
    ok, msgs = raw_verify(raw_env)
    assert not ok and any(m.startswith("FAIL content scan") for m in msgs) and not any(EMAIL in m for m in msgs)
    rewrite([*lines[:-1], "{not json"])
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("INVALID_JSON" in m for m in msgs)
    rewrite([lines[1], lines[0], *lines[2:]])  # reordered lines
    ok, msgs = raw_verify(raw_env)
    assert not ok


def test_raw_verify_flags_reordered_keys(raw_env):
    run_raw(raw_env)
    f = raw_env["out"] / "raw" / "proj-x" / f"{raw_env['sid']}.jsonl"
    lines = f.read_text(encoding="utf-8").splitlines()
    obj = json.loads(lines[-2])
    lines[-2] = json.dumps({k: obj[k] for k in reversed(list(obj))}, ensure_ascii=False)
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("beyond placeholders" in m for m in msgs)


def test_matches_with_placeholders():
    m = verify.matches_with_placeholders
    assert m("same", "same") and m("a <redacted:email> b", "a x@y.z b") and m("<redacted:image>", "AAAA")
    assert m(f"{DRV}\\Users\\<redacted:user>\\p", f"{DRV}\\Users\\Joe\\p") and m("<redacted:a><redacted:b>", "xy")
    assert not m("a <redacted:email> b", "a  b") and not m("a <redacted:email> b", "a x c")
    assert not m("a <redacted:email>", "b x@y.z") and not m("different", "same")
    assert not m("x <redacted:token> y <redacted:token> z", "x t y z")


def test_raw_home_placeholders_keep_the_prefix(raw_env):
    sc = raw_env["rsc"]
    cases = {
        f"{DRV}\\\\Users\\\\{USER}\\\\x": f"{DRV}\\\\Users\\\\<redacted:user>\\\\x",
        f"{DRV.lower()}/Users/{USER}/x": f"{DRV.lower()}/Users/<redacted:user>/x",
        f"/mnt/c/Users/{USER}/x": "/mnt/c/Users/<redacted:user>/x",
        f"/home/{USER.lower()}/x": "/home/<redacted:user>/x",
        f"C--Users-{USER}-AppData": "C--Users-<redacted:user>-AppData",
    }
    for src, want in cases.items():
        assert sc.scrub(src) == want, src
        assert sc.scrub(want) == want  # idempotent
    assert verify.scan_file  # patterns do not re-match the placeholder form
    hits: set[tuple[int, str]] = set()
    verify.scan_text("\n".join(cases.values()), verify._patterns(sc), hits)
    assert not hits


def test_generic_modal_urls_in_flat_mode_too(env):
    sc = env["sc"]
    assert sc.scrub("modal.com/apps/otherspace/main/x") == "modal.com/apps/[WORKSPACE]/main/x"
    assert sc.scrub("https://otherspace-dev--app-fn.modal.run/p") == "https://[WORKSPACE]/p"
    assert sc.scrub("modal.com/apps/[WORKSPACE:W1]/main") == "modal.com/apps/[WORKSPACE:W1]/main"


def test_base64_fallback_and_block_without_media_type():
    sc = scrub.Scrubber(style="raw")
    out = sc.scrub_json({"a": B64, "b": {"type": "base64", "data": "AAAA", "media_type": "application/pdf"}, "c": "short QUJD"})
    assert out == {"a": "<redacted:binary>", "b": {"type": "base64", "data": "<redacted:binary>", "media_type": "application/pdf"}, "c": "short QUJD"}
    assert sc.counts["IMAGE"] == 2 and sc.counts["IMAGE:binary"] == 2


def test_identity_literals_and_git_identity(monkeypatch, tmp_path):
    assert scrub.identity_literals(IDENT_NAME, IDENT_EMAIL) == [IDENT_NAME, "Quentin", "Fakename", "qfakename"]
    assert scrub.identity_literals("Al Bo", "ab" + "@" + "x.io") == ["Al Bo"]  # short parts and local parts are skipped
    assert scrub.identity_literals(None, None) == []
    cfg = tmp_path / "gitconfig"
    cfg.write_text(f"[user]\n\tname = {IDENT_NAME}\n\temail = {IDENT_EMAIL}\n", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(cfg))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.chdir(tmp_path)  # not a repository, so no local config overrides the global one
    assert scrub.git_identity() == scrub.identity_literals(IDENT_NAME, IDENT_EMAIL)
    sc = scrub.Scrubber(style="raw", identity=scrub.git_identity())
    assert sc.scrub(f"by {IDENT_NAME.lower()}, {IDENT_NAME.split()[1]}") == "by <redacted:name>, <redacted:name>"
    assert sc.scrub("plain words stay, names and entries too") == "plain words stay, names and entries too"


def test_flat_mode_unchanged_by_raw_options(env):
    sc = env["sc"]
    assert sc.style == "flat" and sc._ident == []
    assert sc.scrub(f"{DRV}\\Users\\{USER}\\x {EMAIL}") == "[HOME]\\x [EMAIL]"



# -- raw mode: live sources (snapshot semantics) ------------------------------------------------
def test_manifest_records_source_lines_and_mtime(raw_env):
    run_raw(raw_env)
    with open(raw_env["out"] / "MANIFEST.csv", encoding="utf-8", newline="") as f:
        by = {r["file"]: r for r in csv.DictReader(f)}
    r = by[f"raw/proj-x/{raw_env['sid']}.jsonl"]
    assert r["source_lines"] == r["lines"] == "11"
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", r["source_mtime"])
    assert by["README.md"]["source_lines"] == "" and by["REDACTIONS.md"]["source_mtime"] == ""


def test_incomplete_trailing_line_is_skipped_at_export(raw_env):
    src = raw_env["src"] / f"{raw_env['sid']}.jsonl"
    with open(src, "a", encoding="utf-8") as f:
        f.write('{"type":"user","message":{"content":"half writ')  # no terminator: still being written
    res = run_raw(raw_env)
    assert res["stats"]["incomplete trailing lines skipped (live session)"] == 1
    ok, msgs = raw_verify(raw_env)
    assert ok, msgs
    with open(src, "a", encoding="utf-8") as f:  # the writer finishes the line later: still passes
        f.write('ten"}}\n')
    ok, msgs = raw_verify(raw_env)
    assert ok and any(m.startswith("INFO source grew since export") for m in msgs), msgs


def test_verify_allows_a_source_that_grew_and_reports_it_as_info(raw_env):
    run_raw(raw_env)
    src = raw_env["src"] / f"{raw_env['sid']}.jsonl"
    extra = [json.dumps({"type": "user", "message": {"content": f"later {EMAIL}"}}) for _ in range(3)]
    with open(src, "a", encoding="utf-8") as f:
        f.write("\n".join(extra) + "\n")
    new = raw_env["src"] / f"{raw_env['sid']}-new.jsonl"  # a session file that first got content after export
    new.write_text(json.dumps({"type": "user", "message": {"content": "x"}}) + "\n", encoding="utf-8")
    later = (raw_env["out"] / "MANIFEST.csv").stat().st_mtime + 60
    os.utime(new, (later, later))
    ok, msgs = raw_verify(raw_env)
    assert ok, msgs
    assert any(m.startswith("INFO source grew since export: 1 file(s), +3 line(s)") for m in msgs)
    assert any(m.startswith("INFO 1 source file(s) created or first written after export") for m in msgs)
    assert not any(m.startswith("FAIL") for m in msgs) and any(m.startswith("PASS raw check") for m in msgs)


def test_verify_still_fails_on_shrunk_source_short_output_or_changed_line(raw_env):
    run_raw(raw_env)
    src = raw_env["src"] / f"{raw_env['sid']}.jsonl"
    out = raw_env["out"] / "raw" / "proj-x" / f"{raw_env['sid']}.jsonl"
    src_text, out_text = src.read_text(encoding="utf-8"), out.read_text(encoding="utf-8")
    with open(src, "a", encoding="utf-8") as f:
        f.write(json.dumps({"type": "user"}) + "\n")
    # output has fewer lines than the recorded snapshot although the source only grew
    out.write_text("\n".join(out_text.splitlines()[:-1]) + "\n", encoding="utf-8")
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("line count differs" in m and "recorded snapshot" in m for m in msgs)
    out.write_text(out_text, encoding="utf-8")
    # the source lost lines since the export
    src.write_text("\n".join(src_text.splitlines()[:-2]) + "\n", encoding="utf-8")
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("source" in m and "now, recorded snapshot" in m for m in msgs)
    # an early source line was rewritten while the file also grew
    lines = src_text.splitlines()
    lines[0] = lines[0].replace("run it", "run that")
    src.write_text("\n".join(lines) + "\n" + json.dumps({"type": "user"}) + "\n", encoding="utf-8")
    ok, msgs = raw_verify(raw_env)
    assert not ok and any("differs from source beyond placeholders" in m for m in msgs)


# -- gitleaks allowlist for the reviewed false positives ------------------------------------------
BETA_FLAGS = ["claude-code-20250219", "oauth-2025-04-20", "interleaved-thinking-2025-05-14", "context-management-2025-06-27"]
REAL_LOOKING = "Kq9ZxT4mWc7VbN2LpR8sYd3FgH6JaE1u"


def _allowed(value: str) -> bool:
    return any(re.search(rx, value) for rx, _ in scrub.GITLEAKS_ALLOW)


def _allowed_match(value: str) -> bool:
    return any(re.search(rx, value) for rx, _ in scrub.GITLEAKS_ALLOW_MATCH)


def test_allowlist_patterns_are_narrow():
    for flag in BETA_FLAGS:
        assert _allowed(flag), flag
    assert _allowed("e1-w2-3-grpo-s1") and _allowed("e3b-w1-03-qwen7b-s2") and _allowed("Mistral-7B-Instruct-v0.3")
    for value in (REAL_LOOKING, "oauth-2025-04-20" + REAL_LOOKING, REAL_LOOKING + "-2025-04-20x", "Oauth-2025-04-20", "token-2025-13", "a" * 40):
        assert not _allowed(value), value
    pair = '","'.join(BETA_FLAGS[1:3])
    assert _allowed_match(pair) and _allowed_match(pair.replace('"', '\\"')) and _allowed_match('","'.join(BETA_FLAGS))
    assert _allowed_match(BETA_FLAGS[1]) and not _allowed(pair)
    for cut in ("interleaved-", "interleaved-thinking-", "interleaved-thinking-2", "interleaved-thinking-2025-0", "context-management-2025"):
        assert _allowed_match(BETA_FLAGS[1] + '","' + cut), cut
    for value in (
        pair + '","' + REAL_LOOKING,
        REAL_LOOKING + '","' + pair,
        BETA_FLAGS[1] + '","' + "sk-" + "a1b2c3d4e5f6" * 3,
        BETA_FLAGS[1] + '","' + "abcdef0123456789abcdef",
        pair + '", "' + BETA_FLAGS[0] + "x",
        pair + '",' + BETA_FLAGS[0],
        BETA_FLAGS[1] + '","' + "Interleaved-thinking-2",
    ):
        assert not _allowed_match(value), value


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="gitleaks not installed")
def test_gitleaks_allowlist_passes_reviewed_patterns_and_still_catches_a_key_next_to_them(env):
    d = env["tmp"] / "leakscan"
    d.mkdir()
    betas = json.dumps({"request": {"betas": BETA_FLAGS}})
    betas += "\n" + json.dumps({"request": {"betas": [BETA_FLAGS[1], BETA_FLAGS[2]], "keys": 1}}, separators=(",", ":"))
    prose = json.dumps({"t": "we use a 4096-token sliding-window mask with Mistral-7B-Instruct-v0.3 here"})
    run_key = json.dumps({"c": "{'run_key': 'e1-w1-3-grpo-s1', 'other': 1} {'run_key': 'e3b-w2-3-x-y1'}"})
    (d / "ok.jsonl").write_text("\n".join([betas, prose, run_key]) + "\n", encoding="utf-8")
    clean, detail = verify.run_gitleaks(d, env["staging"] / "_verify", env["staging"])
    assert clean, detail
    bad = json.dumps({"request": {"betas": ["oauth-2025-04-20", REAL_LOOKING]}})  # "oauth" is the keyword gitleaks keys on
    (d / "bad.jsonl").write_text(bad + "\n", encoding="utf-8")
    clean, detail = verify.run_gitleaks(d, env["staging"] / "_verify", env["staging"])
    assert not clean and "finding" in detail[0] and "bad.jsonl" in "\n".join(detail)


# -- token-level identity redaction: residue around literal redactions --------------------------------
J_NAME = "Jordan Q Example"
J_LOCAL = "jordanexample42"
J_EMAIL = J_LOCAL + "@" + "example.org"
J_DENY = ["Jordan Example", "zyxwvut9"]
J_WS = {"jordanexample-lab": "W1"}
J_HUB = "jordanhub"  # the public Hub user name: allowed although it shares the 5-character stem "jorda"
J_OTHER_LOCAL = "smithcarol77"  # an address seen elsewhere in the run, here typed without its domain


def jsc(style="raw", **kw):
    args = {"identity": scrub.identity_literals(J_NAME, J_EMAIL), "allow": [J_HUB], "email_locals": [J_OTHER_LOCAL]}
    args.update(kw)
    return scrub.Scrubber(J_DENY, J_WS, style=style, **args)


def test_derive_stems_prefix_and_suffix_only_for_long_alphanumeric_parts():
    assert scrub.derive_stems(["Jordan Q Example"]) == ["ample", "examp", "jorda", "ordan"]
    assert scrub.derive_stems(["ab cd", "12345678", "zyxwvut9"]) == ["wvut9", "zyxwv"]  # short parts and digit stems skipped
    assert scrub.derive_stems(["abcde"]) == ["abcde"]
    assert jsc().stems == ["ample", "examp", "jorda", "ordan", "ple42", "wvut9", "zyxwv"]


def test_suffix_and_prefix_residue_next_to_a_denylisted_literal_is_absorbed():
    sc = jsc()
    assert sc.scrub("zyxwvut9alt") == "<redacted:denylist>"  # literal hit leaves a tail behind
    assert sc.scrub("old-zyxwvut92006!") == "<redacted:denylist>!"
    assert sc.scrub("pre.zyxwvut9.post and Jordan-Example.x") == "<redacted:denylist> and <redacted:denylist>"
    assert sc.scrub("(zyxwvut9)") == "(<redacted:denylist>)"
    assert sc.counts["IDENTITY:glued"] >= 3


def test_variant_spellings_sharing_a_five_character_stem_are_redacted():
    sc = jsc()
    assert sc.scrub("jordanne wrote; xordan too; Exampel said") == "<redacted:name> wrote; <redacted:name> too; <redacted:name> said"
    assert sc.scrub("zyxwv-tools and tools-wvut9") == "<redacted:name> and <redacted:name>"
    assert sc.counts["IDENTITY:stem"] == 5


def test_email_local_part_without_the_domain_is_redacted():
    sc = jsc()
    assert sc.scrub(J_LOCAL) == "<redacted:denylist>"  # the git identity's own local part, no @ (the literal hit leaves "42")
    assert sc.scrub(f"cc: {J_OTHER_LOCAL}, notes-{J_OTHER_LOCAL}.txt and {J_OTHER_LOCAL.upper()}") == (
        "cc: <redacted:name>, <redacted:name> and <redacted:name>"
    )
    assert sc.counts["IDENTITY:localpart"] == 3
    assert sc.scrub(f"mail {J_EMAIL}") == "mail <redacted:email>"


def test_collect_email_locals_from_jsonl(tmp_path):
    f = tmp_path / "s.jsonl"
    rows = [
        {"a": ["x " + J_OTHER_LOCAL + "@" + "mail.test", {"b": "noreply" + "@" + "x.test, ab" + "@" + "x.test"}]},
        {"c": "first_lastname+tag" + "@" + "x.test"},
        {"no": "email here"},
    ]
    f.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json @\n", encoding="utf-8")
    assert scrub.collect_email_locals([f]) == {J_OTHER_LOCAL, "first_lastname+tag", "lastname"}


def test_placeholders_glued_to_letters_and_digits_are_absorbed():
    sc = jsc()
    assert sc._glued("ab<redacted:token>cd and e<redacted:email>.") == "<redacted:token> and <redacted:email>."
    assert sc.scrub("aazyxwvut9bb_cc dd") == "<redacted:denylist> dd"  # "_" is a token character
    assert sc.scrub("jordanexample-lab-v2 / jordanexample-lab.ext") == "<redacted:workspace:W1> / <redacted:workspace:W1>"
    out = sc.scrub("a/zyxwvut9/b")
    assert out == "a/<redacted:denylist>/b" and sc.scrub(out) == out  # "/" ends the token


def test_allowed_public_hub_name_survives_but_variants_do_not():
    sc = jsc()
    assert sc.scrub(f"https://huggingface.co/spaces/{J_HUB}/demo and {J_HUB}.") == f"https://huggingface.co/spaces/{J_HUB}/demo and {J_HUB}."
    assert sc.scrub(f"{J_HUB}42 {J_HUB}-lab") == "<redacted:name> <redacted:name>"
    assert sc.scrub(f"mail {J_HUB}@example.org") == "mail <redacted:email>"  # e-mail rules run before the allowance
    assert sc.scrub(f"home {DRV}\\Users\\{J_HUB}\\x") == f"home {DRV}\\Users\\<redacted:user>\\x"
    assert jsc(allow=[]).scrub(f"spaces/{J_HUB}/demo") == "spaces/<redacted:name>/demo"
    assert jsc().scrub(f"{J_HUB} and zyxwvut9") == f"{J_HUB} and <redacted:denylist>"


def test_common_words_without_a_stem_are_untouched():
    sc = jsc()
    text = "The quick brown fox, a database server and python3.12 tools: key-value pairs 4096-token mask v0.3 - fine."
    assert sc.scrub(text) == text
    keep = ["C--Users-<redacted:user>-AppData", "<redacted:email>", "<redacted:image>", "a.b-c_d%e+f", "https://huggingface.co/x"]
    for k in keep:
        assert sc.scrub(k) == k
    assert sc.events == 0


def test_flat_mode_gets_the_same_token_level_pass():
    sc = jsc(style="flat")
    assert sc.scrub("zyxwvut9alt, jordanne, x-jordanexample-lab and " + J_OTHER_LOCAL) == "[PII], [PII], [WORKSPACE:W1] and [PII]"
    assert sc.scrub(f"spaces/{J_HUB}/demo") == f"spaces/{J_HUB}/demo"


def test_scrub_json_applies_the_token_pass_to_keys_and_values():
    sc = jsc()
    out = sc.scrub_json({"zyxwvut9key": ["jordanne", {"ok": "fine"}]})
    assert out == {"<redacted:denylist>": ["<redacted:name>", {"ok": "fine"}]}


def test_verify_residue_check_flags_stems_local_parts_and_glued_placeholders(env, tmp_path):
    sc = jsc()
    bad = tmp_path / "residue"
    bad.mkdir()
    rows = [
        {"t": "a <redacted:denylist>alt b"},
        {"t": "x jordanne y"},
        {"t": f"see {J_OTHER_LOCAL} here"},
        {"t": "q" + "<redacted:email> z"},
        {"t": "fine\n<redacted:email> and <redacted:name>, spaces/" + J_HUB + "/x"},  # not residue
    ]
    (bad / "a.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    counts, lines = verify.check_content(bad, sc)
    assert counts["RESIDUE"] == 4, counts
    assert not any(":5 " in ln or J_OTHER_LOCAL in ln for ln in lines)
    ok = tmp_path / "ok"
    ok.mkdir()
    (ok / "a.jsonl").write_text(json.dumps(rows[-1]) + "\n", encoding="utf-8")
    counts, _ = verify.check_content(ok, sc)
    assert not counts, counts
    flat = tmp_path / "flat"
    flat.mkdir()
    (flat / "a.txt").write_text("a [PII]alt b\nx[EMAIL]\nfine [PII] [HOME]-x\n", encoding="utf-8")
    counts, _ = verify.check_content(flat, jsc(style="flat"))
    assert counts["RESIDUE"] == 2


def test_hf_username_lookup(monkeypatch):
    import huggingface_hub

    monkeypatch.setattr(huggingface_hub.HfApi, "whoami", lambda self, *a, **k: {"name": J_HUB})
    assert scrub.hf_username() == J_HUB

    def boom(self, *a, **k):
        raise OSError("offline")

    monkeypatch.setattr(huggingface_hub.HfApi, "whoami", boom)
    assert scrub.hf_username() is None


def test_build_scrubber_collects_identity_hub_name_and_email_locals(monkeypatch, tmp_path):
    monkeypatch.setattr(scrub, "hf_username", lambda: J_HUB)
    monkeypatch.setattr(scrub, "hf_user_id", lambda: None)
    monkeypatch.setattr(scrub, "git_identity", lambda: scrub.identity_literals(J_NAME, J_EMAIL))
    src = tmp_path / "proj"
    src.mkdir()
    (src / "44444444-4444-4444-4444-444444444444.jsonl").write_text(
        json.dumps({"m": f"contact {J_OTHER_LOCAL}" + "@" + "mail.test"}) + "\n", encoding="utf-8"
    )
    deny = tmp_path / "d.txt"
    deny.write_text("zyxwvut9\n", encoding="utf-8")
    sc = scrub.build_scrubber(deny, None, "raw", [src], allow=["extra-public"])
    assert sc.allow == sorted([J_HUB, "extra-public"], key=len, reverse=True)
    assert sc.email_locals == {J_OTHER_LOCAL}
    assert sc.scrub(f"{J_OTHER_LOCAL} {J_HUB} jordanne") == f"<redacted:name> {J_HUB} <redacted:name>"
    assert scrub.build_scrubber(deny, None, "flat", [src], use_hf=False).allow == []


def test_stem_exemption_and_hit_counts(tmp_path):
    sc = jsc(stem_exempt=["EXAMP", "ample"])
    assert "examp" not in sc.stems and "ample" not in sc.stems and "jorda" in sc.stems
    assert sc.scrub("jordanne and a rapid exampled samples") == "<redacted:name> and a rapid exampled samples"
    assert sc.stem_hits == {sc.stems.index("jorda"): 1}
    f = tmp_path / "stem-allow.txt"
    f.write_text("# ordinary words\nexamp\n\n", encoding="utf-8")
    deny = tmp_path / "d.txt"
    deny.write_text("Jordan Example\n", encoding="utf-8")
    built = scrub.build_scrubber(deny, None, "raw", [], use_hf=False, stem_allow=f)
    assert "examp" not in built.stems


# -- opaque ids, ordinary-word e-mail local parts, URL-encoded home paths -------------------------------
def test_opaque_ids_are_not_redacted_for_a_stem_that_occurs_in_them_by_chance():
    sc = jsc(identity=["Abcdef Fedcba"])  # stems "abcde", "bcdef", "fedcb", "edcba" are all hex digits
    uuid = "6b7b28ac-1bf1-431e-82ff-901abcdec7a1"
    sha = "0123456789" + "abcdef" + "0123456789abcdef"
    blob = "udbXLrm72+2aPnWO80jjPjh6zZvYNpcQRYxbW7Gdu3owC2IYxcAbCdE" * 1
    text = f'{{"uuid":"{uuid}","h":"sha256:{sha}","parentUuid":"agent-{uuid}.jsonl","b":"{blob}"}}'
    assert sc.scrub(text) == text
    assert sc.events == 0
    # the same characters in an ordinary token are still a stem hit, and a short hex run does not hide one
    assert sc.scrub("see abcdefgh here") == "see <redacted:name> here"
    assert sc.scrub("ab12abcdez") == "<redacted:name>"
    assert sc.scrub("x-" + sha + "q") == "<redacted:name>"  # hex followed by a letter is not an opaque id
    # the verify scan applies the same rule
    hits: set[tuple[int, str]] = set()
    verify.scan_text(text, verify._patterns(sc), hits)
    assert not hits
    verify.scan_text("see abcdefgh here", verify._patterns(sc), hits)
    assert {label for _, label in hits} == {"RESIDUE:stem"}


def test_mask_opaque_keeps_length_and_leaves_short_or_mixed_tokens():
    s = "id 6b7b28ac-1bf1-431e-82ff-901abcdec7a1 and abcdef12 and deadbeefdeadbeef."
    out = scrub.mask_opaque(s)
    assert len(out) == len(s) and out.startswith("id ") and "abcdef12" in out
    assert "6b7b28ac" not in out and "deadbeef" not in out


def test_exempt_words_also_cover_email_local_parts(tmp_path):
    f = tmp_path / "s.jsonl"
    f.write_text(
        json.dumps({"a": f"{J_OTHER_LOCAL}@mail.test and scratchpad@mail.test and somebody@mail.test"}) + "\n", encoding="utf-8"
    )
    found = scrub.collect_email_locals([f])
    assert {J_OTHER_LOCAL, "scratchpad", "somebody"} <= found
    sc = jsc(email_locals=found, stem_exempt=["scratchpad", "SOMEBODY"])
    assert sc.email_locals == {J_OTHER_LOCAL}
    assert sc.scrub("scratchpad, somebody-else and notes-" + J_OTHER_LOCAL) == "scratchpad, somebody-else and <redacted:name>"
    sc2 = jsc(email_locals=found)
    assert sc2.scrub("scratchpad") == "<redacted:name>"  # without the exemption it is redacted


def test_url_encoded_home_paths_keep_everything_but_the_name():
    sc = jsc()
    who = "Qwertyu"  # a name that is in no list: only the home-path rule can catch it
    cases = {
        f"{DRV[0]}%3A%5CUsers%5C{who}%5Cproj%5Cfile.py": f"{DRV[0]}%3A%5CUsers%5C<redacted:user>%5Cproj%5Cfile.py",
        f"file:///{DRV[0]}%3a%5cusers%5c{who}%5cx": f"file:///{DRV[0]}%3a%5cusers%5c<redacted:user>%5cx",
        f"path=%2F{DRV[0].lower()}%2FUsers%2F{who}%2Fx%2Fy": f"path=%2F{DRV[0].lower()}%2FUsers%2F<redacted:user>%2Fx%2Fy",
        f"%2Fmnt%2Fc%2FUsers%2F{who}": "%2Fmnt%2Fc%2FUsers%2F<redacted:user>",
        f"cwd=%2Fhome%2F{who}%2Fwork": "cwd=%2Fhome%2F<redacted:user>%2Fwork",
        f"{DRV}%5CUsers%5C{who}": f"{DRV}%5CUsers%5C<redacted:user>",
        f"{DRV}\\users\\{who}\\x": f"{DRV}\\users\\<redacted:user>\\x",
    }
    for src, want in cases.items():
        assert sc.scrub(src) == want, src
        assert sc.scrub(want) == want  # idempotent
    assert sc.counts["HOME"] == len(cases)
    hits: set[tuple[int, str]] = set()
    verify.scan_text("\n".join(cases), verify._patterns(sc), hits)
    assert {label for _, label in hits} == {"HOME:url-windows", "HOME:url-msys", "HOME:url-posix", "HOME:windows"}
    clean: set[tuple[int, str]] = set()
    verify.scan_text("\n".join(cases.values()), verify._patterns(sc), clean)
    assert not clean
    keep = "https://host.test/users/42 and /api/users/list and %2Fapi%2Fusers%2Fme"
    assert sc.scrub(keep) == keep


def test_four_letter_identity_parts_are_redacted_when_glued_to_letters():
    assert scrub.derive_short_parts(["Avery Zork", "ab cd", "12345", "Q"]) == ["zork"]
    sc = scrub.Scrubber([], {}, style="raw", identity=scrub.identity_literals("Avery Zork", None))
    assert "zork" in sc.stems and "avery" in sc.stems
    assert sc.scrub("Zork wrote; ask zorkalt or `Zorkx` and xzork-notes") == "<redacted:name> wrote; ask <redacted:name> or `<redacted:name>` and <redacted:name>"
    assert sc.scrub("id 6b7b28ac-1bf1-431e-82ff-901abc0c7a1d ok") == "id 6b7b28ac-1bf1-431e-82ff-901abc0c7a1d ok"
    assert scrub.Scrubber([], {}, style="raw", identity=["Avery Zork"], stem_exempt=["zork"]).scrub("zorkalt") == "zorkalt"
    flat = scrub.Scrubber([], {}, style="flat", identity=["Avery Zork"])
    assert flat.scrub("zorkalt") == "[PII]"


def test_url_credentials_rule_ignores_placeholders_but_catches_a_password():
    sc = jsc()
    out = sc.scrub("git clone https://deploy:Sup3rS3cret@host.test/x.git and https://<redacted:token>@host.test/y.git")
    assert out == "git clone https://<redacted:token>@host.test/x.git and https://<redacted:token>@host.test/y.git"
    hits: set[tuple[int, str]] = set()
    verify.scan_text(out, verify._patterns(sc), hits)
    assert not hits
    verify.scan_text("https://deploy:Sup3rS3cret@host.test/x.git", verify._patterns(sc), hits)
    assert "TOKEN:url-credentials" in {label for _, label in hits}


def test_verify_ignores_a_json_escape_after_a_home_path_in_raw_text_but_not_a_real_name(tmp_path):
    sc = jsc()
    d = tmp_path / "o"
    d.mkdir()
    esc = "\\" + DRV + "\\Users\\\n"  # decoded: <drive>:\Users\ + newline (the "n" is not a name)
    ok_line = json.dumps({"t": DRV + "\\Users\\\nname rest"})
    assert "Users" in ok_line and esc
    (d / "ok.jsonl").write_text(ok_line + "\n", encoding="utf-8")
    counts, _ = verify.check_content(d, sc)
    assert not counts, counts
    bad = tmp_path / "b"
    bad.mkdir()
    (bad / "bad.jsonl").write_text(json.dumps({"t": DRV + "\\Users\\Qwertyu\\x"}) + "\n", encoding="utf-8")
    counts, _ = verify.check_content(bad, sc)
    assert counts["HOME"] >= 1


# -- IP addresses, account and organisation ids, opaque signature fields ---------------------------------
V6 = "2001:db8:85a3::8a2e:370:7334"  # a documentation-range address is still an IPv6 address: redacted
V6_FULL = "2001:0db8:85a3:0000:0000:8a2e:0370:7334"
ACC = "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d"
ORG = "f1e2d3c4-b5a6-4978-8695-a4b3c2d1e0f9"
ACC_HASH = "ab" * 32


def test_ipv6_full_and_compressed_forms_are_redacted_and_look_alikes_are_not():
    sc = scrub.Scrubber([], {}, style="raw")
    text = f"We had to rate limit your IP ({V6}) and {V6_FULL}, also [{V6}]:443 and 2606:4700::1111, 2001:db8::8a2e:370:7334."
    out = sc.scrub(text)
    assert out == (
        "We had to rate limit your IP (<redacted:ip>) and <redacted:ip>, also [<redacted:ip>]:443 and <redacted:ip>, <redacted:ip>."
    )
    assert sc.counts["IP:ipv6"] == 5
    keep = [
        "at 12:34:56 and 2026-12-10T08:22:11.123Z, 10:20:30:40",
        "mac aa:bb:cc:dd:ee:ff and sha256:" + "ab" * 32,
        "std::vector::new, a::b, ::1, Foo::bar::baz and 1::2",
        "ratio 3:1:2 and time 01:02:03:04",
    ]
    for k in keep:
        assert sc.scrub(k) == k, k
    assert scrub.Scrubber([], {}, style="flat").scrub(f"ip {V6}") == "ip [IP]"


def test_ipv4_is_redacted_only_when_global_and_in_an_address_context():
    sc = scrub.Scrubber([], {}, style="raw")
    assert sc.scrub("client IP 8.8.4.4 blocked; ssh root@93.184.216.34; GET http://151.101.1.69/x; peer 93.184.216.35:8080") == (
        "client IP <redacted:ip> blocked; ssh root@<redacted:ip>; GET http://<redacted:ip>/x; peer <redacted:ip>:8080"
    )
    assert sc.counts["IP:ipv4"] == 4
    assert sc.scrub("x <redacted:ip>, 9.9.9.9 and [IP] 9.9.9.9") == "x <redacted:ip>, 9.9.9.9 and [IP] 9.9.9.9"  # the word in a placeholder is no context
    cut = "z" * 9 + "<redacted:ip>" + " b" * 22 + " 9.9.9.9"  # a window of 48 characters would start inside the placeholder
    assert sc.scrub(cut) == cut
    chain = "x://" + "a" * 20 + " 8.8.4.4 " + "b" * 20 + " 8.8.8.8"  # redacting the first brings "://" into the second one's window
    once = sc.scrub(chain)
    assert once == "x://" + "a" * 20 + " <redacted:ip> " + "b" * 20 + " <redacted:ip>" and sc.scrub(once) == once
    keep = [
        "nvidia-cublas-cu12==12.1.3.1 and zentorch==5.1.0.0, version 9.1.0.70",
        "strings like `9.1.0.70` and numbers 1.2.3.4.5 and cu12-9.0.0.1",
        "private 10.0.0.5 and 192.168.1.20 and loopback 127.0.0.1, address 169.254.0.1, ip 256.1.1.1",
        "vllm 0.6.1.2 on host 1.2.3",
    ]
    for k in keep:
        assert sc.scrub(k) == k, k


def _account_source(tmp_path):
    rows = [
        {"type": "session-owner", "accountUuid": ACC, "organizationUuid": ORG, "n": 1},
        {"type": "attachment", "attachment": {"type": "credential_org", "organizationUuid": ORG}},
        {"type": "api-request", "account": ACC_HASH, "other": {"account": "short"}},
        {"type": "user", "message": {"content": f"my id {ACC.upper()} / org={ORG} / h={ACC_HASH} / parentUuid {ACC}"}},
        {"type": "user", "accountUuid": "not-a-uuid", "account": "xyz"},
    ]
    f = tmp_path / "a.jsonl"
    f.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json accountUuid\n", encoding="utf-8")
    return f


def test_collect_account_values_reads_exact_ids_by_field(tmp_path):
    found = scrub.collect_account_values([_account_source(tmp_path)])
    assert found == {ACC: "ACCOUNT", ORG: "ORG", ACC_HASH: "ACCOUNT"}


def test_exact_account_and_org_values_are_redacted_everywhere_even_inside_opaque_looking_tokens(tmp_path):
    found = scrub.collect_account_values([_account_source(tmp_path)])
    sc = scrub.Scrubber([], {}, style="raw", exact=found)
    rows = [json.loads(line) for line in _account_source(tmp_path).read_text(encoding="utf-8").splitlines()[:5]]
    out = [sc.scrub_json(r) for r in rows]
    assert out[0] == {"type": "session-owner", "accountUuid": "<redacted:account>", "organizationUuid": "<redacted:org>", "n": 1}
    assert out[1]["attachment"]["organizationUuid"] == "<redacted:org>"
    assert out[2]["account"] == "<redacted:account>" and out[2]["other"] == {"account": "short"}
    assert out[3]["message"]["content"] == "my id <redacted:account> / org=<redacted:org> / h=<redacted:account> / parentUuid <redacted:account>"
    assert out[4] == rows[4]  # not a uuid / not a hash: not collected
    assert sc.counts["ACCOUNT"] == 5 and sc.counts["ORG"] == 3
    # an unrelated uuid with the same shape is untouched, a value glued to letters loses the letters
    other = "11111111-2222-4333-8444-555555555555"
    assert sc.scrub(f"{other} x{ACC}y") == f"{other} <redacted:account>"
    assert scrub.Scrubber([], {}, style="flat", exact=found).scrub(f"a {ORG}") == "a [ORG]"
    hits: set[tuple[int, str]] = set()
    verify.scan_text(f"leftover {ORG.upper()}", verify._patterns(sc), hits)
    assert {label for _, label in hits} == {"ACCOUNT", "ACCOUNT:fragment"}
    clean: set[tuple[int, str]] = set()
    verify.scan_text(sc.scrub(f"leftover {ORG.upper()}"), verify._patterns(sc), clean)
    assert not clean


def test_build_scrubber_collects_account_values_and_the_hub_user_id(monkeypatch, tmp_path):
    monkeypatch.setattr(scrub, "hf_username", lambda: J_HUB)
    monkeypatch.setattr(scrub, "hf_user_id", lambda: "0123456789abcdef01234567")
    monkeypatch.setattr(scrub, "git_identity", lambda: [])
    src = tmp_path / "proj"
    src.mkdir()
    (src / "44444444-4444-4444-4444-444444444444.jsonl").write_text(
        json.dumps({"accountUuid": ACC, "m": "creator 0123456789ABCDEF01234567 and 0123456789abcdef01234568"}) + "\n", encoding="utf-8"
    )
    deny = tmp_path / "d.txt"
    deny.write_text("zyxwvut9\n", encoding="utf-8")
    sc = scrub.build_scrubber(deny, None, "raw", [src])
    assert sc.exact == {ACC: "ACCOUNT", "0123456789abcdef01234567": "ACCOUNT"}
    # a near copy shares a 12-character window with the id, so it is redacted too (fragment rule)
    assert sc.scrub("0123456789abcdef01234567 0123456789abcdef01234568") == "<redacted:account> <redacted:account>"
    assert sc.scrub("fedcba9876543210fedcba98") == "fedcba9876543210fedcba98"
    assert scrub.build_scrubber(deny, None, "raw", [src], use_hf=False).exact == {ACC: "ACCOUNT"}


def test_signature_and_encrypted_content_values_are_never_altered_or_scanned(tmp_path):
    sc = jsc()
    sig = "Zm9vJordanne" + "A" * 40 + "zyxwvut9" + "B" * 5000  # contains an identity stem, a denylisted literal, and is huge
    row = {
        "message": {"content": [{"type": "thinking", "thinking": "jordanne here", "signature": sig}]},
        "x": {"encrypted_content": sig, "signature": 5, "nested": {"signature": [sig]}},
    }
    out = sc.scrub_json(row)
    assert out["message"]["content"][0]["signature"] == sig
    assert out["message"]["content"][0]["thinking"] == "<redacted:name> here"
    assert out["x"]["encrypted_content"] == sig and out["x"]["signature"] == 5
    assert out["x"]["nested"]["signature"] != [sig]  # only a string value is opaque; a list is walked like any value
    d = tmp_path / "o"
    d.mkdir()
    only_sig = {"message": {"content": [{"type": "thinking", "thinking": "fine", "signature": sig}]}, "e": {"encrypted_content": sig}}
    (d / "a.jsonl").write_text(json.dumps(only_sig) + "\n", encoding="utf-8")
    counts, _ = verify.check_content(d, sc)
    assert not counts, counts
    bad = tmp_path / "b"
    bad.mkdir()
    (bad / "a.jsonl").write_text(json.dumps({"message": {"thinking": "jordanne", "signature": sig}}) + "\n", encoding="utf-8")
    counts, _ = verify.check_content(bad, sc)
    assert counts["RESIDUE"] >= 1
    assert verify.blank_opaque_fields('{"signature":"AbC+/=","k":"v"}') == '{"signature":"      ","k":"v"}'


def test_raw_copy_counts_new_rules_and_keeps_signatures(tmp_path):
    src = tmp_path / "s.jsonl"
    sig = "QUJD" * 2000
    rows = [
        {"type": "session-owner", "accountUuid": ACC, "organizationUuid": ORG},
        {"type": "assistant", "message": {"content": [{"type": "thinking", "signature": sig, "thinking": f"ip {V6} org {ORG}"}]}},
    ]
    src.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    sc = scrub.Scrubber([], {}, style="raw", exact=scrub.collect_account_values([src]))
    dst = tmp_path / "o" / "s.jsonl"
    n, delta = export_traces.copy_raw_file(sc, src, dst, Counter())
    assert n == 2 and delta["ACCOUNT"] == 1 and delta["ORG"] == 2 and delta["IP"] == 1 and delta["IMAGE"] == 0
    lines = [json.loads(x) for x in dst.read_text(encoding="utf-8").splitlines()]
    assert lines[1]["message"]["content"][0]["signature"] == sig
    assert lines[1]["message"]["content"][0]["thinking"] == "ip <redacted:ip> org <redacted:org>"
    assert {"IP", "ACCOUNT", "ORG"} <= set(scrub.RULES_RAW)


def test_excluded_audit_agents_are_not_sources(tmp_path):
    import trace_sources as ts

    proj = tmp_path / "proj"
    (proj / "s1" / "subagents").mkdir(parents=True)
    (proj / "s1.jsonl").write_text("{}\n", encoding="utf-8")
    (proj / "s1" / "subagents" / "agent-keep1.jsonl").write_text("{}\n", encoding="utf-8")
    excluded = next(iter(ts.EXCLUDED_AGENT_IDS))
    (proj / "s1" / "subagents" / f"agent-{excluded}.jsonl").write_text("{}\n", encoding="utf-8")
    rels = [rel for _, rel in ts.raw_sources([proj])]
    assert rels == ["proj/s1.jsonl", "proj/s1/subagents/agent-keep1.jsonl"]


def test_partial_copies_of_account_ids_are_redacted(tmp_path):
    found = scrub.collect_account_values([_account_source(tmp_path)])
    sc = scrub.Scrubber([], {}, style="raw", exact=found)
    acc = next(k for k, v in found.items() if v == "ACCOUNT")
    piece = acc.replace("-", "")[5:30]
    sha = "0123456789abcdef0123456789abcdef01234567"
    out = sc.scrub(f"'account': '***{piece}' head {acc[:6]} sha {sha}")
    assert piece not in out and "<redacted:account>" in out
    assert sha in out and acc[:6] in out  # short prefixes and unrelated hex runs stay
    hits: set[tuple[int, str]] = set()
    verify.scan_text(f"x {piece}", verify._patterns(sc), hits)
    assert "ACCOUNT:fragment" in {label for _, label in hits}
