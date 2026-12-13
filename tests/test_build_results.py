"""tools/build_results.py: schema, statuses, verdict paths, seeds, determinism, HUMAN-block preservation (T7)."""
import json
import re
import shutil
from pathlib import Path

import pytest

import build_results as B
import e1_common as C
import e1_fixtures as FX
import verdict as V

ROOT = Path(__file__).resolve().parents[1]
FAST = ["--no-figures", "--no-html"]


def build(results: Path, out: Path, *run_ids: str, extra=()):
    args = []
    for r in run_ids:
        args += ["--run-id", r]
    args += ["--results-dir", str(results), "--out", str(out), *extra]
    return B.main(args)


def paper_of(out: Path) -> dict:
    return json.loads((out / "paper_vs_ours.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    r = tmp_path_factory.mktemp("results")
    FX.make_run(r, "v", "low", 0.02)             # VERIFIED
    FX.make_run(r, "f", "high", 0.02)            # FALSIFIED (L_k > 16)
    FX.make_run(r, "i", "low", -0.03)            # INCONCLUSIVE (D CI includes the margin)
    FX.make_run(r, "s1", "low", 0.02, seed=1)    # a second paired seed that agrees with v
    FX.make_run(r, "s1d", "low", -0.03, seed=1)  # a second paired seed that disagrees with v
    FX.make_run(r, "c2", "low", 0.02, seed=2, with_g32=False, with_base=False)  # C-GRPO only (packed seed)
    FX.make_run(r, "smk", "low", 0.02, smoke=True, steps=20, n_items=30)
    return r


@pytest.mark.parametrize("rid,want", [("v", V.VERIFIED), ("f", V.FALSIFIED), ("i", V.INCONCLUSIVE)])
def test_verdict_paths_render(results, tmp_path, rid, want):
    assert build(results, tmp_path, rid, extra=FAST) == 0
    p = paper_of(tmp_path)
    run = p["runs"][rid]
    assert run["verdict"]["value"] == want
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert f'badge-{want.lower()}">{want}</span>' in readme
    assert "against the card's falsification thresholds" in readme
    # the numbers are exactly verdict.py's, not a reimplementation
    tr = json.loads((results / rid / "train_cgrpo.json").read_text(encoding="utf-8"))
    res = V.compute_verdict(tr["train_metrics"], json.loads((results / rid / "eval_cgrpo.json").read_text("utf-8")),
                            json.loads((results / rid / "eval_g32.json").read_text("utf-8")))
    k, d = res["primary"]["k"], res["primary"]["D"]
    assert run["verdict"]["k_bar"] == k["k_bar"] and run["verdict"]["L_k"] == k["L_k"]
    assert run["verdict"]["D_pp"] == d["D_pp"] and run["verdict"]["U_D"] == d["U_D"]
    assert p["display"][f"runs.{rid}.verdict.D_pp"] == f"{d['D_pp']:+.2f}"
    assert run["verdict"]["json_in_sync"] is True


def test_k_bar_and_reduction_and_cost(results, tmp_path):
    build(results, tmp_path, "v", extra=FAST)
    run = paper_of(tmp_path)["runs"]["v"]
    assert run["arms"]["cgrpo"]["train"]["k_bar"] == pytest.approx(9.5)
    assert run["arms"]["g32"]["train"]["k_bar"] == pytest.approx(32.0)
    assert run["reduction"]["pct"] == pytest.approx(100 * (1 - 9.5 / 32))
    assert run["cost"]["per_verdict_usd"] == pytest.approx(30 + 15 + 25 + 16)
    rate = C.L.rate_usd_per_hour()
    assert run["cost"]["per_verdict_h100_h"] == pytest.approx(86 / rate)
    assert run["arms"]["cgrpo"]["total_usd"] == pytest.approx(45)
    assert run["arms"]["cgrpo"]["train"]["h100_h"] == pytest.approx(30 / rate)
    assert run["protocol"]["lora_r"] == 16 and run["protocol"]["steps"] == 300


def test_smoke_is_refused_by_default(results, tmp_path):
    assert build(results, tmp_path, "smk", extra=FAST) == 0
    p = paper_of(tmp_path)
    assert p["smoke_data_used"] is False
    assert p["runs"]["smk"]["verdict"]["value"] == "PENDING"
    assert p["status"]["runs.smk.verdict.value"] == "smoke-refused"
    assert p["status"]["runs.smk.arms.cgrpo.eval.ave32_pct"] == "smoke-refused"
    assert p["display"]["runs.smk.arms.cgrpo.eval.ave32_pct"] == "smoke-refused"
    assert p["runs"]["smk"]["arms"]["cgrpo"]["eval"]["ave32_pct"] is None
    assert "badge-pending" in (tmp_path / "README.md").read_text(encoding="utf-8")


def test_allow_smoke_adds_banner_and_still_no_verdict(results, tmp_path):
    assert build(results, tmp_path, "smk", extra=FAST + ["--allow-smoke"]) == 0
    p = paper_of(tmp_path)
    assert p["smoke_data_used"] is True
    assert p["runs"]["smk"]["verdict"]["value"] == "PENDING"
    assert "smoke results are never a verdict input" in p["runs"]["smk"]["verdict"]["reason"]
    assert p["runs"]["smk"]["arms"]["cgrpo"]["eval"]["ave32_pct"] is not None
    assert "SMOKE RUN: not a result" in (tmp_path / "README.md").read_text(encoding="utf-8")


def test_smoke_never_goes_into_e1_final(results, tmp_path, monkeypatch):
    monkeypatch.setattr(C, "E1_FINAL", tmp_path / "E1-final")
    assert build(results, tmp_path / "E1-final", "smk", extra=FAST + ["--allow-smoke"]) == 2
    assert not (tmp_path / "E1-final" / "README.md").exists()


def test_missing_run_renders_pending_never_fake_values(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = tmp_path / "out"
    assert build(empty, out, "seed0", "seed1", extra=FAST) == 0
    p = paper_of(out)
    ok_runs = [k for k, v in p["status"].items() if k.startswith("runs.") and v == "ok"]
    # only the identity, flags and constants are "ok"; no measured number is
    assert all(not k.endswith(("_pct", "k_bar", "ledger_usd", "D_pp")) for k in ok_runs)
    assert p["display"]["runs.seed0.verdict.D_pp"] == "pending"
    assert p["display"]["seeds.combined_verdict"] == "pending"
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "badge-pending" in readme and "PENDING" in readme
    assert "[Authors' takeaway pending]" in readme and "<!-- HUMAN: takeaway -->" in readme


def test_stale_verdict_json_is_refused(results, tmp_path):
    rd = tmp_path / "results"
    shutil.copytree(results / "v", rd / "v")
    tr = json.loads((rd / "v" / "train_cgrpo.json").read_text("utf-8"))
    res = V.compute_verdict(tr["train_metrics"], json.loads((rd / "v" / "eval_cgrpo.json").read_text("utf-8")),
                            json.loads((rd / "v" / "eval_g32.json").read_text("utf-8")))
    (rd / "v" / "verdict.json").write_text(json.dumps(res), encoding="utf-8")
    assert build(rd, tmp_path / "ok", "v", extra=FAST) == 0
    res["primary"]["k"]["k_bar"] += 1.0
    (rd / "v" / "verdict.json").write_text(json.dumps(res), encoding="utf-8")
    assert build(rd, tmp_path / "bad", "v", extra=FAST) == 2


def test_protocol_mismatch_is_refused(results, tmp_path):
    rd = tmp_path / "results"
    shutil.copytree(results / "v", rd / "v")
    f = rd / "v" / "train_cgrpo.json"
    rec = json.loads(f.read_text("utf-8"))
    rec["protocol"]["trainconfig"]["lr"] = 1e-5
    f.write_text(json.dumps(rec), encoding="utf-8")
    assert build(rd, tmp_path / "out", "v", extra=FAST) == 2


def test_every_record_is_pin_checked(results, tmp_path):
    for name, mutate in (("train_g32", lambda r: r["protocol"]["trainconfig"].update(lora_r=8)),
                         ("eval_g32", lambda r: r["protocol"].update(eval_temperature=0.7)),
                         ("eval_base", lambda r: r["protocol"].update(reward_set=[1.0, 0.1, 0.0, -1.0]))):
        rd = tmp_path / name / "results"
        shutil.copytree(results / "v", rd / "v")
        f = rd / "v" / f"{name}.json"
        rec = json.loads(f.read_text("utf-8"))
        mutate(rec)
        f.write_text(json.dumps(rec), encoding="utf-8")
        assert build(rd, tmp_path / name / "out", "v", extra=FAST) == 2, name


def test_labelled_scale_deviation_run_is_rendered_not_refused(tmp_path):
    rd = tmp_path / "results"
    FX.make_run(rd, "sd", "low", 0.02, steps=100, scale_deviation=True)
    assert build(rd, tmp_path / "out", "sd", extra=FAST) == 0
    p = paper_of(tmp_path / "out")
    run = p["runs"]["sd"]
    assert run["protocol"]["scale_deviation"] is True and run["protocol"]["steps"] == 100
    assert run["arms"]["cgrpo"]["train"]["steps_done"] == 100
    assert run["verdict"]["value"] == V.INCONCLUSIVE and "incomplete" in run["verdict"]["reason"]
    assert run["arms"]["cgrpo"]["train"]["k_bar"] is None  # window 251-300 never ran
    assert "Training steps run: C-GRPO 100, G=32 100" in (tmp_path / "out" / "README.md").read_text(encoding="utf-8")
    # steps below the pin WITHOUT the label is still a protocol violation
    for n in ("train_cgrpo", "train_g32"):
        f = rd / "sd" / f"{n}.json"
        rec = json.loads(f.read_text("utf-8"))
        rec["protocol"]["scale_deviation"] = False
        f.write_text(json.dumps(rec), encoding="utf-8")
    assert build(rd, tmp_path / "out2", "sd", extra=FAST) == 2


def test_seed_combination(results, tmp_path):
    assert build(results, tmp_path / "agree", "v", "s1", extra=FAST) == 0
    pa = paper_of(tmp_path / "agree")
    assert pa["seeds"]["combined_verdict"] == V.VERIFIED and pa["seeds"]["n_paired_verdicts"] == 2
    assert build(results, tmp_path / "dis", "v", "s1d", extra=FAST) == 0
    pd = paper_of(tmp_path / "dis")
    assert pd["runs"]["s1d"]["verdict"]["value"] != pd["runs"]["v"]["verdict"]["value"]
    assert pd["seeds"]["combined_verdict"] == V.INCONCLUSIVE
    assert pd["seeds"]["combined_reason"] == "paired seeds disagree"
    # one paired seed is not enough to combine
    assert build(results, tmp_path / "one", "v", "seed_missing", extra=FAST) == 0
    assert paper_of(tmp_path / "one")["display"]["seeds.combined_verdict"] == "pending"


def test_seed_without_g32_gets_a_labelled_unpaired_greedy_d(results, tmp_path):
    assert build(results, tmp_path, "v", "c2", extra=FAST) == 0
    p = paper_of(tmp_path)
    assert p["runs"]["c2"]["verdict"]["value"] == "PENDING"
    assert p["status"]["runs.c2.verdict.value"] == "pending"
    assert p["runs"]["c2"]["vs_headline_g32"]["D_pp"] is not None
    assert p["status"]["runs.v.vs_headline_g32.D_pp"] == "n/a"
    assert p["seeds"]["n_with_k_bar"] == 2


def test_trackio_metrics_is_the_flattened_source(results, tmp_path):
    build(results, tmp_path, "v", extra=FAST)
    p, tm = paper_of(tmp_path), json.loads((tmp_path / "trackio_metrics.json").read_text("utf-8"))
    assert tm == C.build_trackio_metrics(p)
    assert tm["summary"]["runs.v.verdict.k_bar"] == p["runs"]["v"]["verdict"]["k_bar"]
    assert "cgrpo/k_generated_mean" in tm["series"]["v"]
    assert len(tm["series"]["v"]["cgrpo/k_generated_mean"]) == 300
    assert all(not isinstance(v, bool) for v in tm["summary"].values())


def test_outputs_are_deterministic(results, tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    assert build(results, a, "v") == 0 and build(results, b, "v") == 0
    for rel in ("paper_vs_ours.json", "README.md", "REPORT.md", "index.html", "figures/kbar_steps.svg",
                "figures/accuracy.svg", "figures/cost.svg", "figures/kbar_steps.png", "figures/accuracy.png",
                "figures/cost.png"):
        assert (a / rel).read_bytes() == (b / rel).read_bytes(), rel


def test_human_blocks_survive_a_rerender(results, tmp_path):
    build(results, tmp_path, "v", extra=FAST)
    readme = tmp_path / "README.md"
    text = readme.read_text(encoding="utf-8")
    mine = "My own takeaway, written by me.\n\nSecond paragraph."
    text = text.replace("[Authors' takeaway pending]", mine)
    readme.write_text(text, encoding="utf-8")
    build(results, tmp_path, "v", extra=FAST)  # e.g. seed 1 landed
    again = readme.read_text(encoding="utf-8")
    assert mine in again
    assert C.human_blocks(again)["why"] == "[Authors' note pending]"
    # everything else was regenerated
    build(results, tmp_path, "f", extra=FAST)
    assert mine in readme.read_text(encoding="utf-8") and "badge-falsified" in readme.read_text(encoding="utf-8")


def test_prereg_block_is_verbatim_and_complete(results, tmp_path):
    build(results, tmp_path, "v", extra=FAST)
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    prereg = (ROOT / "spaces" / "E1-prereg" / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    body = prereg.split("\n---\n", 1)[1].strip("\n")
    assert body in readme  # the whole pre-registration, section 9 included, byte for byte
    assert "## 9. Authors' notes" in readme
    assert "Status: PRE-REGISTERED" in readme
    assert C.PREREG_COMMIT in readme and f"/commit/{C.PREREG_COMMIT}" in readme
    assert (tmp_path / "requirements.lock").read_bytes() == (ROOT / "cgrpo-repro" / "requirements.lock").read_bytes()
    for f in ("verdict.py", "test_cgrpo_verdict.py", "LICENSE", "patches/01-binary-reward.patch",
              "patches/02-eval-sampling-t1.patch", "logs/INDEX.md"):
        assert (tmp_path / f).is_file(), f


def test_logs_index_is_linked_and_rendered(results, tmp_path):
    build(results, tmp_path, "v")
    assert "[logs/INDEX.md](logs/INDEX.md)" in (tmp_path / "README.md").read_text(encoding="utf-8")
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert 'href="logs/INDEX.html"' in html and 'href="REPORT.html"' in html
    assert (tmp_path / "logs" / "INDEX.html").is_file() and (tmp_path / "REPORT.html").is_file()
    assert "max-width:100%" in html  # figures must not overflow a 375px viewport


def test_run_id_with_dot_is_rejected(results, tmp_path):
    assert build(results, tmp_path, "a.b", extra=FAST) == 2


def test_templates_have_no_hand_typed_numbers():
    # every number on the page must come from a placeholder: rendering with an empty-valued display map must not
    # leave digits in the prose of either template (front matter, code blocks and URLs excepted)
    for name in ("E1-README.md.tmpl", "E1-REPORT.md.tmpl", "E3-model-root.md.tmpl", "E3-model-adapter.md.tmpl",
                 "E3-dataset.md.tmpl"):
        text = (C.TEMPLATES_DIR / name).read_text(encoding="utf-8")
        assert C.EM_DASH not in text
        prose = C.PLACEHOLDER_RE.sub("", C.strip_non_prose(text))
        assert C.numeric_tokens(prose) == [], (name, C.numeric_tokens(prose))


@pytest.mark.skipif(not (ROOT / "results" / "t1-w3-01" / "train_cgrpo.json").is_file(),
                    reason="local smoke results are not present")
def test_real_local_smoke_results_render_as_pending_and_check_clean(tmp_path):
    import check_consistency as CC

    out = tmp_path / "out"
    assert build(ROOT / "results", out, "t1-w3-01", extra=["--allow-smoke"]) == 0
    p = paper_of(out)
    assert p["runs"]["t1-w3-01"]["verdict"]["value"] == "PENDING"
    assert p["status"]["runs.t1-w3-01.arms.g32.eval.ave32_pct"] == "pending"
    res = CC.check_dir(out, allow_smoke=True)
    assert res.errors == [], res.errors
    # and without the flag the checker refuses it
    assert CC.check_dir(out, allow_smoke=False).errors


# ---------------------------------------------------------------------------------------
# page top: "What we found", Rule output, key numbers, collapsible pre-registration, phone figures
# ---------------------------------------------------------------------------------------
def found_text(out: Path) -> str:
    readme = (out / "README.md").read_text(encoding="utf-8")
    m = readme.split('<div class="found">', 1)[1].split("</div>", 1)[0]
    return m.strip()


@pytest.mark.parametrize("rid,pos,k_word", [("v", "below", "contains"), ("i", "inside", "contains"),
                                           ("f", "below", "does not contain")])
def test_what_we_found_is_generated_from_the_json_for_every_verdict(results, tmp_path, rid, pos, k_word):
    assert build(results, tmp_path, rid, extra=FAST) == 0
    p = paper_of(tmp_path)
    d, run = p["display"], p["runs"][rid]["verdict"]
    h = f"runs.{rid}"
    assert run["magnitude"]["margin_pos"] == pos
    text = found_text(tmp_path)
    assert text.startswith("**What we found.**")
    for must in (d[f"{h}.arms.cgrpo.train.k_bar"], d[f"{h}.arms.cgrpo.train.L_k"], d[f"{h}.arms.cgrpo.train.U_k"],
                 d[f"{h}.verdict.D_pp"], d[f"{h}.verdict.L_D"], d[f"{h}.verdict.U_D"],
                 d["reference.paper.k_bar_rollouts"], d["reference.paper.d_pp"], d["reference.thresholds.d_margin_pp"],
                 d[f"{h}.arms.cgrpo.eval.ave32_pct"], d[f"{h}.arms.g32.eval.ave32_pct"]):
        assert must in text, must
    assert f"our interval {k_word} the paper's value" in text
    assert f"lies {pos} our interval" in text
    assert f"the pre-registered rule outputs {run['value']}" in text
    # facts only: no takeaway words
    for opinion in ("we conclude", "this shows", "surprising", "unfortunately", "good news", "takeaway"):
        assert opinion not in text.lower()


def test_margin_position_follows_the_raw_ci_not_a_hardcoded_word(results, tmp_path):
    for rid in ("v", "f", "i"):
        out = tmp_path / rid
        build(results, out, rid, extra=FAST)
        run = paper_of(out)["runs"][rid]["verdict"]
        lo, hi, m = run["L_D"], run["U_D"], V.D_MARGIN_PP
        want = "inside" if lo <= m <= hi else ("below" if m < lo else "above")
        assert run["magnitude"]["margin_pos"] == want


def test_rule_output_label_sits_below_the_summary_and_above_the_key_numbers(results, tmp_path):
    build(results, tmp_path, "i", extra=FAST)
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    reason = paper_of(tmp_path)["runs"]["i"]["verdict"]["reason"]
    a = readme.index("**What we found.**")
    b = readme.index(f"**Rule output:** {reason}")
    c = readme.index("| Key numbers |")
    assert readme.index("badge-inconclusive") < a < b < c < readme.index("## Figures")
    assert readme.count(reason) == 1  # the machine string appears once, labelled


def test_key_numbers_table_is_paper_beside_ours_from_display_strings(results, tmp_path):
    build(results, tmp_path, "i", extra=FAST)
    p = paper_of(tmp_path)
    d = p["display"]
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    rows = readme[readme.index("| Key numbers |"):].split("\n\n", 1)[0].split("\n")
    assert rows[0].startswith("| Key numbers | Paper (claim card) | Ours (run `i`")
    table = "\n".join(rows)
    k, dd = "runs.i.arms.cgrpo.train", "runs.i.verdict"
    assert f"| {d['reference.paper.k_bar_rollouts']} | {d[k + '.k_bar']} [{d[k + '.L_k']}, {d[k + '.U_k']}] |" in table
    assert f"| {d['reference.paper.d_pp']} | {d[dd + '.D_pp']} [{d[dd + '.L_D']}, {d[dd + '.U_D']}] |" in table
    assert f"| n/a | {d['reference.thresholds.d_margin_pp']} |" in table
    assert len(rows) == 2 + 6


def test_seed_one_pending_and_complete_in_the_summary(results, tmp_path):
    pend = tmp_path / "pend"
    done = tmp_path / "done"
    build(results, pend, "v", "nonexistent", extra=FAST)
    build(results, done, "v", "s1", extra=FAST)
    t_pend, t_done = found_text(pend), found_text(done)
    assert "`nonexistent` is pending and not in any number above" in t_pend
    assert "Seeds with a complete verdict: 1 of 8" in t_pend
    d = paper_of(done)["display"]
    assert "Seeds with a complete verdict: 2 of 8" in t_done
    assert f"`s1` is complete (D {d['runs.s1.verdict.D_pp']} pp, {d['runs.s1.verdict.value']})" in t_done


def test_what_we_found_without_a_verdict_says_so_and_invents_nothing(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = tmp_path / "out"
    build(empty, out, "seed0", extra=FAST)
    text = found_text(out)
    assert text.startswith("**What we found.** Nothing to report yet. Pending")
    assert not re.search(r"\d", text)


def test_prereg_is_collapsed_in_a_details_box_and_still_verbatim(results, tmp_path):
    build(results, tmp_path, "v")
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    begin, end = "<!-- PREREG:BEGIN full -->", "<!-- PREREG:END full -->"
    pre = readme[: readme.index(begin)]
    post = readme[readme.index(end):]
    assert pre.rstrip().endswith("(click to expand)</summary>") and pre.count("<details") == 1
    assert post.split("\n", 2)[2].lstrip().startswith("</details>") or "\n</details>" in post
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    box = html[html.index('<details class="prereg">'): html.index("</details>")]
    assert "<h2>" in box and "&lt;" not in box.split("</summary>")[0]  # headings rendered as markdown inside the box
    assert "open" not in html[html.index('<details class="prereg"'):].split(">", 1)[0]  # collapsed by default
    assert "<details" not in html.split('<details class="prereg">')[0]  # and nothing else is collapsible above it
    report = (tmp_path / "REPORT.html").read_text(encoding="utf-8")
    assert '<details class="prereg" open>' in report and "<h2>7." in report.split('<details class="prereg" open>')[1]


def test_pages_serve_a_narrow_figure_to_phones(results, tmp_path):
    build(results, tmp_path, "v")
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    for n in ("kbar_steps", "accuracy", "cost"):
        assert f'<source media="(max-width: 600px)" srcset="figures/{n}-narrow.png">' in html
        assert f'<img src="figures/{n}.png"' in html
        assert (tmp_path / "figures" / f"{n}-narrow.png").is_file()
    assert "picture{display:block}" in html and "details.prereg" in html


# ---------------------------------------------------------------------------------------
# supplementary greedy re-check (never a verdict input)
# ---------------------------------------------------------------------------------------
def test_recheck_supplement_is_pending_without_its_summary_and_never_moves_the_verdict(results, tmp_path):
    with_dir, without_dir = tmp_path / "with", tmp_path / "without"
    assert build(results, with_dir, "v", extra=FAST) == 0
    assert build(results, without_dir, "v", extra=FAST + ["--recheck-summary", str(tmp_path / "missing.json")]) == 0
    pw, pn = paper_of(with_dir), paper_of(without_dir)
    assert pn["status"]["supp.recheck.available"] == "pending"
    assert "pending" in (without_dir / "README.md").read_text(encoding="utf-8")
    assert pw["status"]["supp.recheck.available"] == "ok"
    # everything outside the supp namespace, results.json included, is byte-identical with and without it
    strip = lambda p: {k: v for k, v in p.items() if k not in ("supp", "display", "status")}  # noqa: E731
    assert strip(pw) == strip(pn)
    keep = lambda m: {k: v for k, v in m.items() if not k.startswith("supp.")}  # noqa: E731
    assert keep(pw["display"]) == keep(pn["display"]) and keep(pw["status"]) == keep(pn["status"])
    assert (with_dir / "results.json").read_bytes() == (without_dir / "results.json").read_bytes()


def test_recheck_supplement_page_is_marked_supplementary_and_consistent(results, tmp_path):
    assert build(results, tmp_path, "v", extra=FAST) == 0
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    report = (tmp_path / "REPORT.md").read_text(encoding="utf-8")
    heading = "## Supplementary: independent greedy re-check"
    assert heading in readme and heading in report
    assert "not a verdict input and cannot change the verdict" in readme
    assert "Every paired contrast" in report and "Every paired contrast" not in readme
    # the re-check dataset is public and linked
    assert f"[{B.RECHECK_DATASET}](https://huggingface.co/datasets/{B.RECHECK_DATASET})" in readme
    assert "private until submission" not in readme
