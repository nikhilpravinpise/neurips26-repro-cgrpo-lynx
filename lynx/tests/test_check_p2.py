"""Tests for tools/check_p2.py: it must pass on the built Space and fail on each kind of tampering. $0, CPU.

Imports tools/, which is not part of the public code bundle, so this file is not bundled either.
"""

import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_p2 as K  # noqa: E402
import p2_common as C  # noqa: E402

FINAL = ROOT / "spaces" / "P2-final"
PREREG = C.PREREG_README
TEMPLATES = C.TEMPLATES_DIR
DENY_ENTRY = "zzdenyzz-private-name"

pytestmark = pytest.mark.skipif(not (FINAL / "paper_vs_ours.json").exists(), reason="spaces/P2-final not built")


@pytest.fixture()
def space(tmp_path):
    dst = tmp_path / "space"
    shutil.copytree(FINAL, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
    return dst


def run(space: Path, deny=(DENY_ENTRY,)) -> K.Result:
    return K.check_dir(space, PREREG, TEMPLATES, list(deny))


def edit(path: Path, fn) -> None:
    path.write_text(fn(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")


def test_built_space_passes(space):
    res = run(space)
    assert res.errors == [], res.errors


def test_flipped_prereg_byte_is_caught(space):
    edit(space / "README.md", lambda t: t.replace("Single probe seed decides (seed 0)", "Single probe seed decides (seed 1)", 1))
    errs = run(space).errors
    assert any("not byte-identical" in e for e in errs)


def test_prereg_block_in_report_is_checked_too(space):
    edit(
        space / "REPORT.md", lambda t: t.replace("Disclosed deviations and our choices", "Disclosed deviations and our choice", 1)
    )
    assert any("REPORT.md" in e and "byte-identical" in e for e in run(space).errors)


def test_hand_typed_number_is_caught(space):
    edit(space / "README.md", lambda t: t.replace("Headline run:", "We got 91.23 percent. Headline run:", 1))
    errs = run(space).errors
    assert any("number 91.23 is not in paper_vs_ours.json" in e for e in errs)
    assert any("differs from a fresh render" in e for e in errs)


def test_em_dash_is_caught(space):
    edit(space / "README.md", lambda t: t.replace("Headline run:", "Headline " + C.EM_DASH + " run:", 1))
    assert any("em dash" in e for e in run(space).errors)


def test_denylist_hit_is_caught_and_never_printed(space):
    edit(space / "data" / "cot_diag.json", lambda t: t.replace('"schema": 1', '"schema": 1, "note": "' + DENY_ENTRY + '"', 1))
    errs = run(space).errors
    assert any("denylist entry #1" in e for e in errs)
    assert all(DENY_ENTRY not in e for e in errs)


@pytest.mark.parametrize(
    ("needle", "label"),
    [
        ("C:" + chr(92) + "Users" + chr(92) + "someone", "home directory path"),
        ("a.person@example.org", "email address"),
        ("hf_" + "A" * 30, "token-like string"),
        ("https://modal.com/apps/x", "modal.com/apps URL"),
    ],
)
def test_hygiene_patterns_are_caught(space, needle, label):
    edit(space / "data" / "ledger.json", lambda t: t.replace('"cap_usd"', '"x": ' + json.dumps(needle) + ', "cap_usd"', 1))
    assert any(label in e for e in run(space).errors)


def test_tampered_paper_vs_ours_is_caught(space):
    p = space / "paper_vs_ours.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["ours"]["cot"]["acc_pp"] += 1.0
    p.write_text(json.dumps(d, indent=2, sort_keys=True), encoding="utf-8")
    errs = run(space).errors
    assert any("fresh rebuild" in e or "does not match raw" in e for e in errs)


def test_tampered_data_breaks_the_rebuild(space):
    edit(space / "data" / "results.json", lambda t: t.replace('"c_star": null', '"c_star": 0.9', 1))
    assert any("rebuild from data/ failed" in e for e in run(space).errors)


def test_figure_sidecar_mismatch_is_caught(space):
    p = space / "figures" / "accuracy_vs_c.data.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["values"]["paper.lynx_acc_pp"] = 1.0
    p.write_text(json.dumps(d), encoding="utf-8")
    assert any("accuracy_vs_c.data.json" in e for e in run(space).errors)


def test_stale_html_and_external_resources_are_caught(space):
    edit(space / "index.html", lambda t: t.replace("<main>", '<main><script src="https://x.example/a.js"></script>', 1))
    errs = run(space).errors
    assert any("not a render of README.md" in e for e in errs) and any("not self-contained" in e for e in errs)


def test_code_bundle_tampering_is_caught(space):
    edit(space / "code" / "lynx-repro" / "verdict.py", lambda t: t + "\n# changed\n")
    assert any("code/lynx-repro/verdict.py" in e for e in run(space).errors)


def test_missing_human_slot_is_caught(space):
    edit(
        space / "README.md",
        lambda t: t.replace("<!-- HUMAN: takeaway -->", "<!-- HUMAN: other -->", 1).replace(
            "<!-- /HUMAN: takeaway -->", "<!-- /HUMAN: other -->", 1
        ),
    )
    assert any("HUMAN slot 'takeaway' is missing" in e for e in run(space).errors)


def test_root_code_must_equal_prereg_copy(space):
    edit(space / "verdict.py", lambda t: t + "\n# x\n")
    assert any(e.startswith("verdict.py") for e in run(space).errors)


def test_cli_requires_a_denylist_or_an_explicit_opt_out(capsys):
    assert K.main(["--dir", str(FINAL)]) == 2
    assert K.main(["--dir", str(FINAL), "--denylist", str(FINAL / "no-such-file")]) == 2


def test_cli_with_a_fixture_denylist_passes(tmp_path):
    f = tmp_path / "deny.txt"
    f.write_text("# comment\n" + DENY_ENTRY + "\n", encoding="utf-8")
    assert K.main(["--dir", str(FINAL), "--denylist", str(f)]) == 0


def test_command_naming_a_missing_script_is_caught(space):
    edit(
        space / "README.md",
        lambda t: t.replace(
            "python code/lynx-repro/repro_lynx.py --stage none", "python lynx-repro/repro_lynx.py --stage none", 1
        ),
    )
    assert any("does not exist from the Space root" in e for e in run(space).errors)


def test_declared_bundle_substitution_is_disclosed_on_the_page(space):
    text = (space / "README.md").read_text(encoding="utf-8")
    assert "tests/test_cli.py" in text and "denylist" in text
    assert "tests/test_cli.py" in (space / "code" / "README.md").read_text(encoding="utf-8")


# ---------------------------------------------------------------------------------------
# results.json, run.sh, logs/, uv.lock and the local-path hygiene rule
# ---------------------------------------------------------------------------------------
def load_results(space: Path) -> dict:
    return json.loads((space / "results.json").read_text(encoding="utf-8"))


def test_results_json_tampering_is_caught(space):
    p = space / "results.json"
    r = load_results(space)
    r["measured"] += 1.0
    p.write_text(json.dumps(r), encoding="utf-8")
    assert any("results.json: differs from a fresh derivation" in e for e in run(space).errors)
    r = load_results(space)
    del r["hardware"]
    p.write_text(json.dumps(r), encoding="utf-8")
    assert any("field 'hardware' is missing" in e for e in run(space).errors)
    p.unlink()
    assert any("results.json: missing" in e for e in run(space).errors)


def test_results_json_needs_paper_and_measured_names(space):
    (space / "results.json").write_text(json.dumps({"claim_id": "x", "a": 1, "b": 2}), encoding="utf-8")
    assert any("no clearly named paper and measured fields" in e for e in run(space).errors)


def test_entrypoint_must_exist_and_equal_the_template(space):
    edit(space / "run.sh", lambda t: t + "echo hi\n")
    assert any("run.sh: differs from tools/templates/P2-run.sh" in e for e in run(space).errors)
    (space / "run.sh").unlink()
    assert any("entrypoint 'run.sh' is not in the Space" in e for e in run(space).errors)


def test_published_logs_are_checked(space):
    logs = sorted((space / "logs").glob("*.log"))
    assert len(logs) == 7
    victim = space / "logs" / "w2-t2-smoke-01.log"  # a failed run
    victim.write_bytes(victim.read_bytes() + ("https://modal." + "com/apps/x/main/ap-1\n").encode())
    errs = run(space).errors
    assert any("w2-t2-smoke-01.log" in e and "modal.com/apps URL" in e for e in errs)
    assert any("still contains scrubbable strings" in e for e in errs)
    victim.unlink()
    assert any("w2-t2-smoke-01.log: missing" in e for e in run(space).errors)


def test_log_index_must_list_every_log(space):
    idx = space / "logs" / "INDEX.md"
    idx.write_text("\n".join(ln for ln in idx.read_text(encoding="utf-8").split("\n") if "t4l-02" not in ln), encoding="utf-8")
    assert any("need a 1:1 match" in e for e in run(space).errors)


def test_a_missing_logs_folder_fails(space):
    shutil.rmtree(space / "logs")
    assert any("logs/: missing" in e for e in run(space).errors)


def test_lockfile_must_match_the_modal_lockfile(space):
    lock = space / "uv.lock"
    text = lock.read_text(encoding="utf-8")
    assert 'name = "vllm"\nversion = "0.34.0"' in text
    lock.write_text(text.replace('name = "vllm"\nversion = "0.34.0"', 'name = "vllm"\nversion = "0.34.1"', 1), encoding="utf-8")
    assert any("uv.lock: vllm: lock has 0.34.1" in e for e in run(space).errors)
    lock.unlink()
    assert any("uv.lock (lynx image): missing" in e for e in run(space).errors)


def test_deer_lockfile_is_checked_too(space):
    (space / "deer-env" / "uv.lock").unlink()
    assert any("deer-env/uv.lock (deer image): missing" in e for e in run(space).errors)


def test_drive_letter_and_home_paths_fail_anywhere_in_the_space(space):
    (space / "notes.md").write_text("see " + "C:" + chr(92) + "Temp" + chr(92) + "x\nok\n", encoding="utf-8")
    assert any("notes.md:1: local path" in e for e in run(space).errors)
    (space / "notes.md").write_text("/" + "Users" + "/bob/x\n", encoding="utf-8")
    assert any("notes.md:1: local path" in e for e in run(space).errors)
