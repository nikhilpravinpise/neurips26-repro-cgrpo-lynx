"""tools/check_consistency.py: the T7 gate. Every mutation of a clean page set must exit nonzero (mutation tests).

Uses a fixture denylist, never the real .local-denylist.txt."""
import json
import re
import shutil
from pathlib import Path

import pytest

import build_results as B
import check_consistency as CC
import e1_common as C
import e1_fixtures as FX

DENY_WORD = "zq-fixture-secret-term"


@pytest.fixture(scope="module")
def clean(tmp_path_factory):
    base = tmp_path_factory.mktemp("cc")
    FX.make_run(base / "results", "v", "low", 0.02)
    out = base / "out"
    assert B.main(["--run-id", "v", "--results-dir", str(base / "results"), "--out", str(out)]) == 0
    (base / "deny.txt").write_text(f"# fixture\n{DENY_WORD}\n", encoding="utf-8")
    return out, base / "deny.txt"


@pytest.fixture()
def work(clean, tmp_path):
    out, deny = clean
    dst = tmp_path / "out"
    shutil.copytree(out, dst)
    return dst, deny


def run_check(d: Path, deny: Path, **kw):
    return CC.check_dir(d, denylist_path=deny, **kw)


def rerender_html(d: Path):
    B.render_html_pages(d)  # what build_results does after a HUMAN block is filled and the page re-rendered


def edit(path: Path, fn):
    text = path.read_text(encoding="utf-8")
    new = fn(text)
    assert new != text, "mutation did not change the file"
    path.write_text(new, encoding="utf-8", newline="\n")


def test_clean_set_passes_via_the_cli(clean, capsys):
    out, deny = clean
    assert CC.main(["--dir", str(out), "--denylist", str(deny)]) == 0
    assert "check_consistency: OK" in capsys.readouterr().out


def test_missing_directory_is_a_usage_error(tmp_path):
    assert CC.main(["--dir", str(tmp_path / "nope")]) == 2


def test_changed_table_cell_fails(work):
    d, deny = work
    edit(d / "README.md", lambda t: t.replace("| 10.4 | 9.50 ", "| 10.4 | 9.51 ", 1))
    errs = run_check(d, deny).errors
    assert any("9.51" in e or "fresh render" in e for e in errs)


def test_changed_table_cell_fails_even_with_a_number_that_exists_elsewhere(work):
    d, deny = work
    # 32 is a legitimate number on the page, so only the re-render equality can catch this swap
    edit(d / "README.md", lambda t: t.replace("| 10.4 | 9.50 ", "| 10.4 | 32 ", 1))
    assert any("fresh render" in e for e in run_check(d, deny).errors)
    # the token check alone would have missed it (only the stale index.html is left to report)
    assert [e for e in run_check(d, deny, rerender=False).errors if not e.startswith("index.html")] == []


def test_hand_typed_number_in_prose_fails(work):
    d, deny = work
    edit(d / "README.md", lambda t: t.replace("## Seeds\n", "## Seeds\n\nThe gain was 99.9 percent.\n", 1))
    assert any("99.9" in e for e in run_check(d, deny, rerender=False).errors)


def test_trackio_value_mismatch_fails(work):
    d, deny = work
    p = d / "trackio_metrics.json"
    tm = json.loads(p.read_text(encoding="utf-8"))
    key = "runs.v.verdict.k_bar"
    tm["summary"][key] += 0.001
    p.write_text(json.dumps(tm), encoding="utf-8")
    assert any("trackio_metrics.json summary differs" in e for e in run_check(d, deny).errors)


def test_trackio_series_mismatch_fails(work):
    d, deny = work
    p = d / "trackio_metrics.json"
    tm = json.loads(p.read_text(encoding="utf-8"))
    tm["series"]["v"]["cgrpo/loss"][0][1] += 1.0
    p.write_text(json.dumps(tm), encoding="utf-8")
    assert any("series differ" in e for e in run_check(d, deny).errors)


def test_raw_value_changed_without_display_fails(work):
    d, deny = work
    p = d / "paper_vs_ours.json"
    paper = json.loads(p.read_text(encoding="utf-8"))
    paper["runs"]["v"]["arms"]["cgrpo"]["eval"]["ave32_pct"] += 5
    p.write_text(json.dumps(paper), encoding="utf-8")
    errs = run_check(d, deny).errors
    assert any("does not match raw value" in e for e in errs)


def test_em_dash_fails(work):
    d, deny = work
    (d / "notes.md").write_text(f"a {C.EM_DASH} b\n", encoding="utf-8")
    errs = run_check(d, deny).errors
    assert any("notes.md:1: em dash" in e for e in errs)
    edit(d / "README.md", lambda t: t.replace("Why I built this", f"Why I built {C.EM_DASH} this", 1))
    assert any(e.startswith("README.md") and "em dash" in e for e in run_check(d, deny).errors)


def test_denylist_hit_fails_and_never_prints_the_entry(work, capsys):
    d, deny = work
    (d / "notes.md").write_text(f"ok\nsee {DENY_WORD.upper()} here\n", encoding="utf-8")
    assert CC.main(["--dir", str(d), "--denylist", str(deny)]) == 1
    out = capsys.readouterr()
    assert "notes.md:2: denylist entry #1" in out.out
    assert DENY_WORD not in (out.out + out.err).lower()


def test_modal_apps_url_fails(work):
    d, deny = work
    (d / "log.txt").write_text("https://modal." + "com/apps/ws/main/ap-1\n", encoding="utf-8")
    assert any("modal.com/apps" in e for e in run_check(d, deny).errors)


def test_the_real_denylist_is_not_needed_and_missing_file_means_empty(work, tmp_path):
    d, _ = work
    assert run_check(d, tmp_path / "does-not-exist.txt").errors == []


def test_prereg_block_edit_fails(work):
    d, deny = work
    edit(d / "README.md", lambda t: t.replace("`M = -3.0`", "`M = -2.0`", 1) if "`M = -3.0`" in t
         else t.replace("-3.0 percentage", "-2.0 percentage", 1))
    assert any("pre-registration block 'full' is not identical" in e for e in run_check(d, deny).errors)


def test_prereg_block_removed_fails(work):
    d, deny = work
    edit(d / "REPORT.md", lambda t: t.replace("<!-- PREREG:BEGIN 7 -->", "", 1))
    assert any("pre-registration block '7' is missing" in e for e in run_check(d, deny).errors)


def test_prereg_deviation_block_in_report_matches_the_prereg_section_seven(work):
    d, deny = work
    text = (d / "REPORT.md").read_text(encoding="utf-8")
    assert C.prereg_regions(text)["7"] == C.prereg_block("7")
    assert C.prereg_block("7").startswith("## 7. Disclosed deviations")


def test_human_block_text_is_free_and_numbers_in_it_are_listed(work):
    d, deny = work
    edit(d / "README.md", lambda t: t.replace("[Authors' takeaway pending]",
                                              "I think the result is interesting.", 1))
    assert any("index.html: not a render" in e for e in run_check(d, deny).errors)  # html must follow the edit
    rerender_html(d)
    assert run_check(d, deny).errors == [] and run_check(d, deny).warnings == []
    edit(d / "README.md", lambda t: t.replace("I think the result is interesting.",
                                              "I think the 77.7 figure is interesting.", 1))
    rerender_html(d)
    res = run_check(d, deny)
    assert res.errors == [] and any("HUMAN block 'takeaway' contains number 77.7" in w for w in res.warnings)
    strict = run_check(d, deny, strict_human=True)
    assert any("HUMAN block 'takeaway' contains number 77.7" in e for e in strict.errors)
    # a number that IS in paper_vs_ours.json is fine inside a HUMAN block
    edit(d / "README.md", lambda t: t.replace("77.7", "10.4", 1))
    rerender_html(d)
    assert run_check(d, deny, strict_human=True).errors == []


def test_figure_sidecar_mismatch_and_missing_png_fail(work):
    d, deny = work
    p = d / "figures" / "accuracy.data.json"
    side = json.loads(p.read_text(encoding="utf-8"))
    path = next(k for k in side["values"] if k.endswith("ave32_pct"))
    side["values"][path] += 1
    p.write_text(json.dumps(side), encoding="utf-8")
    assert any("accuracy.data.json" in e for e in run_check(d, deny).errors)
    (d / "figures" / "cost.png").unlink()
    assert any("figures/cost.png: missing" in e for e in run_check(d, deny).errors)


def test_smoke_flag_in_the_data_fails_unless_allowed(work):
    d, deny = work
    p = d / "paper_vs_ours.json"
    paper = json.loads(p.read_text(encoding="utf-8"))
    paper["smoke_data_used"] = True
    p.write_text(json.dumps(paper), encoding="utf-8")
    tm = C.build_trackio_metrics(paper)
    (d / "trackio_metrics.json").write_text(json.dumps(tm), encoding="utf-8")
    assert any("smoke data is present" in e for e in run_check(d, deny).errors)
    assert not any("smoke data is present" in e for e in run_check(d, deny, allow_smoke=True).errors)


def test_stale_html_fails(work):
    d, deny = work
    edit(d / "index.html", lambda t: t.replace("reproduction results", "reproduction RESULTS", 1))
    assert any("index.html: not a render of README.md" in e for e in run_check(d, deny).errors)


def test_protocol_mismatch_recorded_in_the_json_fails(work):
    d, deny = work
    p = d / "paper_vs_ours.json"
    paper = json.loads(p.read_text(encoding="utf-8"))
    paper["runs"]["v"]["protocol_mismatches"] = ["lr: differs"]
    p.write_text(json.dumps(paper), encoding="utf-8")
    assert any("protocol differs from the pre-registered pins" in e for e in run_check(d, deny).errors)


def test_token_rules():
    toks = lambda s: [t for _, t in C.numeric_tokens(C.strip_non_prose(s))]  # noqa: E731
    assert toks("n = 1,319 and 57.2%") == ["1319", "57.2"]
    assert toks("`seed0` E1 T7 s3.1 k_max W2 Qwen2.5-7B") == []
    assert toks("G=32 Ave@32 pass@1 at T=1 or T=0 under Apache-2.0") == []
    assert toks("T=1.0 and T=0.7") == ["0.7"] or toks("T=1.0 and T=0.7") == ["1.0", "0.7"]
    assert toks("see https://huggingface.co/spaces/x/commit/7ed29e31 and `7ed29e31`") == []
    assert toks("```\npython x.py --seed 5\n```\n") == []
    assert toks("[a](https://x.org/12) <!-- 77 -->") == []
    assert re.fullmatch(r"\d+", "".join(toks("pp 2")))


def test_missing_or_mismatched_narrow_figure_fails(work):
    d, deny = work
    (d / "figures" / "kbar_steps-narrow.png").unlink()
    assert any("figures/kbar_steps-narrow.png: missing" in e for e in run_check(d, deny).errors)
    p = d / "figures" / "cost-narrow.data.json"
    side = json.loads(p.read_text(encoding="utf-8"))
    side["values"][next(iter(side["values"]))] = "tampered"
    p.write_text(json.dumps(side), encoding="utf-8")
    assert any("cost-narrow.data.json" in e for e in run_check(d, deny).errors)


def test_what_we_found_number_edit_fails_even_inside_the_box(work):
    d, deny = work
    edit(d / "README.md", lambda t: t.replace("**What we found.** ", "**What we found.** Accuracy rose by 91.7 points. ", 1))
    rerender_html(d)
    errs = run_check(d, deny).errors
    assert any("number 91.7 is not in paper_vs_ours.json" in e for e in errs)
    assert any("differs from a fresh render" in e for e in errs)


def test_collapsed_prereg_block_edit_still_fails(work):
    d, deny = work
    edit(d / "README.md", lambda t: t.replace("<!-- PREREG:END full -->", "An extra sentence.\n<!-- PREREG:END full -->", 1))
    rerender_html(d)
    assert any("pre-registration block 'full' is not identical" in e for e in run_check(d, deny).errors)


# ---------------------------------------------------------------------------------------
# results.json, run.sh, logs/ and the local-path hygiene rule
# ---------------------------------------------------------------------------------------
def load_results(d: Path) -> dict:
    return json.loads((d / "results.json").read_text(encoding="utf-8"))


def test_results_json_has_the_recommended_shape_and_matches_paper_vs_ours(clean):
    out, _ = clean
    r = load_results(out)
    paper = json.loads((out / "paper_vs_ours.json").read_text(encoding="utf-8"))
    head = paper["runs"][paper["headline_run"]]
    assert r["claim_id"] == "2611.05591/table-7"
    assert r["entrypoint"] == "run.sh" and (out / "run.sh").is_file()
    assert r["hardware"] == "1x H100 (Modal)"  # from the pinned GPU string, not typed
    assert r["reported"] == paper["reference"]["paper"]["d_pp"]
    assert r["measured"] == pytest.approx(head["verdict"]["D_pp"], abs=1e-4)
    assert r["tolerance"] == abs(paper["reference"]["thresholds"]["d_margin_pp"])
    assert r["verdict"] == head["verdict"]["value"].lower()
    assert r["runtime_min"] == pytest.approx(60 * head["cost"]["per_verdict_h100_h"], abs=0.05)
    names = [m["name"] for m in r["metrics"]]
    assert names[0] == "k_bar_cgrpo_rollouts_per_prompt" and "d_cgrpo_minus_g32" in names
    for m in r["metrics"]:
        assert m["reported"] is not None and m["measured"] is not None
    assert [x["run_id"] for x in r["runs"]] == ["v"]
    assert (out / "results.json").stat().st_size < 20_000  # no per-step series


def test_results_json_is_checked_against_paper_vs_ours(work):
    d, deny = work
    assert run_check(d, deny).errors == []
    p = d / "results.json"
    r = load_results(d)
    r["measured"] += 0.5
    p.write_text(json.dumps(r), encoding="utf-8")
    assert any("results.json: differs from a fresh derivation" in e for e in run_check(d, deny).errors)


def test_results_json_missing_or_incomplete_fails(work):
    d, deny = work
    r = load_results(d)
    del r["hardware"]
    (d / "results.json").write_text(json.dumps(r), encoding="utf-8")
    assert any("field 'hardware' is missing" in e for e in run_check(d, deny).errors)
    (d / "results.json").unlink()
    assert any("results.json: missing" in e for e in run_check(d, deny).errors)


def test_results_json_without_named_paper_and_measured_fields_fails(work):
    d, deny = work
    (d / "results.json").write_text(json.dumps({"claim_id": "x", "a": 1, "b": 2, "entrypoint": "run.sh",
                                                 "hardware": "h", "metrics": []}), encoding="utf-8")
    assert any("no clearly named paper and measured fields" in e for e in run_check(d, deny).errors)


def test_entrypoint_must_exist_and_equal_the_template(work):
    d, deny = work
    edit(d / "run.sh", lambda t: t + "echo hi\n")
    assert any("run.sh: differs from tools/templates/E1-run.sh" in e for e in run_check(d, deny).errors)
    (d / "run.sh").unlink()
    assert any("entrypoint 'run.sh' is not in the Space" in e for e in run_check(d, deny).errors)


def test_a_missing_or_edited_published_log_fails(work):
    d, deny = work
    logs = sorted((d / "logs").glob("*.log"))
    assert len(logs) == 27  # 24 verdict-pipeline logs + 3 supplementary re-check logs
    victim = d / "logs" / "w3-seed0-train-g32.log"  # the run that died
    victim.write_bytes(victim.read_bytes() + b"tampered\n")
    assert any("w3-seed0-train-g32.log: differs from a fresh scrub" in e for e in run_check(d, deny).errors)
    victim.unlink()
    assert any("w3-seed0-train-g32.log: missing" in e for e in run_check(d, deny).errors)


def test_log_index_must_list_every_log(work):
    d, deny = work
    idx = d / "logs" / "INDEX.md"
    idx.write_text("\n".join(ln for ln in idx.read_text(encoding="utf-8").split("\n") if "seed1-eval-g32" not in ln),
                   encoding="utf-8")
    assert any("need a 1:1 match" in e for e in run_check(d, deny).errors)


def test_a_leaked_modal_url_or_path_in_a_log_fails(work):
    d, deny = work
    p = d / "logs" / "w2-prefetch-01.log"
    p.write_bytes(p.read_bytes() + ("https://modal." + "com/apps/x/main/ap-1\n").encode())
    errs = run_check(d, deny).errors
    assert any("w2-prefetch-01.log" in e and "modal.com/apps URL" in e for e in errs)


def test_drive_letter_and_home_paths_fail_anywhere_in_the_space(work):
    d, deny = work
    (d / "notes.md").write_text("see " + "C:" + chr(92) + "Temp" + chr(92) + "x\nok\n", encoding="utf-8")
    assert any("notes.md:1: local path" in e for e in run_check(d, deny).errors)
    (d / "notes.md").write_text("/" + "Users" + "/bob/x\n", encoding="utf-8")
    assert any("notes.md:1: local path" in e for e in run_check(d, deny).errors)
