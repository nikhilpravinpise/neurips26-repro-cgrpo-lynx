"""Tests for the P2 page pipeline (tools/build_p2.py and its helpers). $0, CPU, no network.

These tests import tools/, which is not part of the public code bundle, so they are not bundled either.
"""

import copy
import json
import shlex
import shutil
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_p2 as B  # noqa: E402
import p2_common as C  # noqa: E402
import p2_diag as D  # noqa: E402
import p2_figures as F  # noqa: E402
import screenshot_p2 as S  # noqa: E402

FINAL = ROOT / "spaces" / "P2-final"
DATA = FINAL / "data"
PREREG = C.PREREG_README

needs_data = pytest.mark.skipif(not (DATA / "results.json").exists(), reason="spaces/P2-final/data not built")


@pytest.fixture(scope="module")
def doc():
    return B.build_doc(DATA, PREREG).to_json()


@pytest.fixture()
def data_copy(tmp_path):
    dst = tmp_path / "data"
    shutil.copytree(DATA, dst)
    return dst


def test_ckey():
    assert [C.ckey(c) for c in (0.97, 0.9, 0.7)] == ["c097", "c090", "c070"]


def test_doc_put_missing_and_formats():
    d = C.Doc()
    d.put("a.b", 3.14159, "f2")
    d.put("a.c", None, missing="pending")
    d.put("a.t", 3764.8226, "f2c")
    j = d.to_json()
    assert j["display"]["a.b"] == "3.14" and j["status"]["a.c"] == "pending" and j["display"]["a.t"] == "3,764.82"
    assert j["a"]["b"] == 3.14159


def test_parse_paper_reads_prereg_table():
    p = B.parse_paper(C.prereg_body(PREREG))
    assert (p["lynx_acc_pp"], p["lynx_tokens"], p["savings_pp"], p["cot_tokens"]) == (78.70, 792.24, 54.8, 1751.23)
    assert (p["deer_acc_pp"], p["cot_acc_pp"], p["gap_deer_pp"], p["gap_cot_pp"]) == (69.14, 75.97, 9.56, 2.73)
    assert p["claim_text"].startswith("at a matched operating point")


def test_parse_paper_refuses_changed_table():
    text = C.prereg_body(PREREG).replace("78.70%", "x")
    with pytest.raises(B.BuildError):
        B.parse_paper(text)


@needs_data
def test_doc_headline_facts(doc):
    d = doc["display"]
    assert doc["verdict"]["value"] == "INCONCLUSIVE" and doc["verdict"]["rule"] == "1"
    assert doc["verdict"]["c_star"] is None and d["verdict.c_star"] == "none"
    assert d["verdict.reason"] == "no c with savings in 50-60%"
    assert d["checks.verdict_recomputed_matches"] == "yes" and d["checks.pins_match"] == "yes"
    assert d["checks.prereg_code_identical"] == "yes"
    assert d["run.scale_pct"] == "35" and d["run.probe_problems"] == "1,470" and d["run.paper_probe_problems"] == "4,200"
    assert d["ours.seed0.c090.acc_pp"] == "77.94" and d["ours.cot.n_too_long"] == "151"
    assert d["ours.seed1.band_cs"] == "0.97" and d["ours.seed0.band_cs"] == "none"
    assert d["cost.total_usd"] == "6.41" and d["cost.per_verdict_usd"] == "6.01"
    assert doc["posthoc"]["cot"]["n_cap_hit"] == 290 and doc["posthoc"]["repeat"]["cap_hit"]["n_loop_like"] == 290


@needs_data
def test_deer_and_paper_values_come_from_the_right_place(doc):
    d = doc["display"]
    assert d["paper.deer_tokens"] == "not in the pre-registration"
    assert d["paper.lynx_acc_pp"] == "78.70" and d["paper.cot_tokens"] == "1,751.23"
    assert d["ours.deer_cm.n_rows_at_cap"] == "52" and d["ours.deer_arms.legitimate"] == "yes"


@needs_data
def test_build_is_deterministic(doc):
    again = B.build_doc(DATA, PREREG).to_json()
    assert json.loads(json.dumps(again)) == json.loads(json.dumps(doc))


@needs_data
def test_committed_paper_vs_ours_equals_rebuild(doc):
    saved = json.loads((FINAL / "paper_vs_ours.json").read_text(encoding="utf-8"))
    assert saved == json.loads(json.dumps(doc))


def test_tampered_verdict_is_caught(data_copy):
    p = data_copy / "results.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    r["verdict"]["verdict"] = "VERIFIED"
    p.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(B.BuildError, match="verdict recomputed"):
        B.build_doc(data_copy, PREREG)


def test_tampered_seed_summary_is_caught(data_copy):
    p = data_copy / "results.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    r["lynx_by_seed"]["1"]["0.9"]["acc"] += 0.01
    p.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(B.BuildError, match="replay of seed 1"):
        B.build_doc(data_copy, PREREG)


def test_ledger_mismatch_is_caught(data_copy):
    p = data_copy / "ledger.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    r["spent_usd"] += 1.0
    p.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(B.BuildError, match="ledger entries"):
        B.build_doc(data_copy, PREREG)


def test_prereg_code_drift_is_caught(tmp_path, data_copy):
    d = tmp_path / "prereg"
    shutil.copytree(PREREG.parent, d)
    (d / "verdict.py").write_bytes((d / "verdict.py").read_bytes() + b"\n# drift\n")
    with pytest.raises(B.BuildError, match="pre-registration Space"):
        B.build_doc(data_copy, d / "README.md", d)


def test_ngram_repeat_rate():
    assert D.ngram_repeat_rate(list(range(200))) == 0.0
    assert D.ngram_repeat_rate([1, 2, 3, 4] * 100, n=4) > 0.95
    assert D.ngram_repeat_rate([1, 2, 3], n=16) == 0.0


def test_cot_length_diagnosis_synthetic():
    n = 10
    tokens = [100] * 7 + [13000] * 3
    per_item = {
        "ids": [f"i{i}" for i in range(n)],
        "cot": {"tokens": tokens, "correct": [True] * 7 + [False] * 3, "too_long": [False] * 7 + [True] * 3},
    }
    diag = {
        "ids": per_item["ids"], "n_think": [90] * 7 + [12740] * 3, "natural_end": [True] * 7 + [False] * 3, "tokens": tokens,
        "too_long": per_item["cot"]["too_long"],
        "repeat_rate_all": [0.0] * 7 + [0.9] * 3, "repeat_rate_tail": [0.0] * 7 + [0.9] * 3,
        "repeat_n": 16, "tail_tokens": 4000,
    }  # fmt: skip
    r = D.cot_length_diagnosis(per_item, diag)
    assert r["n_cap_hit"] == 3 and r["n_cap_hit_too_long"] == 3 and r["n_at_total_cap"] == 3
    assert r["mean_tokens_excl_too_long"] == 100 and r["repeat"]["cap_hit"]["n_loop_like"] == 3
    assert r["repeat"]["not_cap_hit"]["n_loop_like"] == 0
    bad = {**diag, "tokens": [1] * n}
    with pytest.raises(ValueError):
        D.cot_length_diagnosis(per_item, bad)


def test_wrong_cue_rates_synthetic():
    ev = {"exit_correct": np.array([0, 0, 1, 1]), "logits_seed0": np.array([5.0, -5.0, 5.0, -5.0], dtype=np.float32)}
    cal = (np.array([0.0, 1.0, 2.0, 3.0]), np.array([0, 0, 0, 0]))
    r = D.wrong_cue_rates(ev, cal, 0, 1.5)
    assert r["gsm8k_pct"] == 50.0 and r["calib_pct"] == 50.0 and r["gsm8k_n_incorrect_cues"] == 2


PREREG_BLOCK_WITH_OPENERS = "<!-- PREREG:BEGIN full -->\nbody\n<!-- HUMAN: why -->\nstuff\n<!-- PREREG:END full -->"


def test_human_slots_survive_rerender_and_prereg_openers_are_never_touched():
    new = "x\n<!-- HUMAN: why -->\n[pending]\n<!-- /HUMAN: why -->\n" + PREREG_BLOCK_WITH_OPENERS + "\n"
    old = "x\n<!-- HUMAN: why -->\nMY TEXT\n<!-- /HUMAN: why -->\n" + PREREG_BLOCK_WITH_OPENERS + "\n"
    merged = C.merge_human_blocks(new, old)
    assert "MY TEXT" in merged and "[pending]" not in merged
    assert merged.endswith(PREREG_BLOCK_WITH_OPENERS + "\n")  # the pre-registration region is byte-identical
    assert set(C.human_blocks(old)) == {"why"}  # the unclosed opener inside the region is not a slot
    assert C.mask_human_blocks(old).count("<!-- HUMAN: why -->") == 2


def test_prereg_regions_and_sections():
    body = C.prereg_body(PREREG)
    assert "\r" not in body
    full = C.wrap_prereg("full", PREREG)
    assert C.prereg_regions("pre\n" + full + "\npost")["full"] == body
    s9 = C.prereg_section(body, 9)
    assert s9.startswith("## 9. Disclosed deviations") and "Single probe seed decides (seed 0)" in s9 and "## 10." not in s9


def test_templates_have_no_typed_numbers():
    for name in ("P2-README.md.tmpl", "P2-REPORT.md.tmpl"):
        text = (ROOT / "tools" / "templates" / name).read_text(encoding="utf-8")
        assert C.template_number_findings(text) == []
    assert C.template_number_findings("we saw 12 things {{x}}") == ["template line 1: typed number 12"]


@needs_data
def test_every_runner_command_in_the_readme_parses():
    sys.path.insert(0, str(ROOT / "lynx-repro"))
    import repro_lynx as R

    text = (FINAL / "README.md").read_text(encoding="utf-8")
    seen = 0
    for fence in text.split("```")[1::2]:
        for line in fence.splitlines():
            for seg in line.split("&&"):
                argv = shlex.split(seg)
                if len(argv) > 2 and argv[0] == "python" and argv[1].endswith("repro_lynx.py"):
                    R.validate(R.build_parser().parse_args(argv[2:]))
                    seen += 1
    assert seen >= 4


@needs_data
def test_readme_rebuild_matches_committed_pages(tmp_path):
    out = tmp_path / "out"
    shutil.copytree(DATA, out / "data")
    for name in ("README.md", "REPORT.md"):  # a rebuild runs over the live pages, whose HUMAN slots it keeps
        shutil.copyfile(FINAL / name, out / name)
    rc = B.main(["--out", str(out), "--no-figures", "--no-code", "--no-logs"])
    assert rc == 0
    names = ("README.md", "REPORT.md", "index.html", "REPORT.html", "paper_vs_ours.json", "results.json", "run.sh")
    for name in (*names, "uv.lock", "pyproject.toml", "deer-env/uv.lock"):
        assert (out / name).read_bytes() == (FINAL / name).read_bytes(), name


@needs_data
def test_results_json_is_derived_from_paper_vs_ours_only(tmp_path):
    paper = json.loads((FINAL / "paper_vs_ours.json").read_text(encoding="utf-8"))
    r = B.build_results_json(paper)
    assert r["claim_id"] == "2512.05325/table-2" and r["entrypoint"] == "run.sh"
    assert r["hardware"] == "1x A100-80GB (Modal)"  # the pinned GPU of protocol.py, not H100
    assert r["reported"] == paper["paper"]["savings_pp"]
    assert r["measured"] == pytest.approx(paper["ours"]["seed0"]["c090"]["savings_pp"], abs=1e-3)
    assert r["verdict"] == paper["verdict"]["value"].lower()
    assert r["runtime_min"] == pytest.approx(60 * paper["run"]["wall_hours"], abs=0.05)
    assert [m["name"] for m in r["metrics"]][:2] == ["lynx_savings_vs_cot", "lynx_accuracy"]
    assert all(m["reported"] is not None and m["measured"] is not None for m in r["metrics"])
    assert len(json.dumps(r)) < 10_000  # no per-item or per-step series
    # a changed paper value flows through; nothing in the file is typed
    paper["paper"]["savings_pp"] = 51.0
    paper["status"]["paper.savings_pp"] = "ok"
    assert B.build_results_json(paper)["reported"] == 51.0


def test_render_template_unknown_key_raises():
    with pytest.raises(KeyError):
        C.render_template("{{nope}}", {"display": {}})
    assert C.render_template("{{a}}", {"display": {"a": "1"}}) == "1"


def test_html_is_self_contained_and_rewrites_md_links():
    h = C.render_html_text("---\ntitle: T\n---\n# H\n\n[r](REPORT.md) | a |\n", rewrite_md_links=True)
    assert 'href="REPORT.html"' in h and "<script" not in h and "http" not in h.split("<style>")[0]


def test_md_links_rewrite_only_pages_with_an_html_twin():
    h = C.render_html_text("# H\n\n[a](README.md) [b](REPORT.md#x) [c](logs/INDEX.md)\n", rewrite_md_links=True)
    assert 'href="index.html"' in h and 'href="REPORT.html#x"' in h and 'href="logs/INDEX.md"' in h
    assert "README.html" not in h and "INDEX.html" not in h


def test_copy_of_results_is_not_mutated_by_build(data_copy):
    before = copy.deepcopy(json.loads((data_copy / "results.json").read_text(encoding="utf-8")))
    B.build_doc(data_copy, PREREG)
    assert json.loads((data_copy / "results.json").read_text(encoding="utf-8")) == before


def test_unverbatim_paper_quote_is_refused(data_copy):
    p = data_copy / "paper_text_check.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    r["paper"]["quotes"][0]["found_exact"] = False
    p.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(B.BuildError, match="not found verbatim"):
        B.build_doc(data_copy, PREREG)


def test_hub_prereg_mismatch_is_refused(data_copy):
    p = data_copy / "paper_text_check.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    r["hub_prereg"]["hub_sha256_lf"] = "0" * 64
    p.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(B.BuildError, match="Hub copy of the pre-registration"):
        B.build_doc(data_copy, PREREG)


def test_build_script_runs_as_an_entry_point():
    """Import-order regressions (a module imported before sys.path is set up) only show when run as a script."""
    import subprocess

    out = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "build_p2.py"), "--help"], capture_output=True, text=True, check=False
    )
    assert out.returncode == 0, out.stderr
    assert "--denylist" in out.stdout


# ---------------------------------------------------------------------------------------
# page top: "What we found", Rule output, key numbers, collapsible pre-registration, phone figures
# ---------------------------------------------------------------------------------------
def found_text(page_md: str) -> str:
    return page_md.split('<div class="found">', 1)[1].split("</div>", 1)[0].strip()


@needs_data
def test_what_we_found_is_generated_from_display_strings(doc):
    text = found_text(B.block_findings(doc))
    d = doc["display"]
    h = "ours.seed0.c090"
    assert text.startswith("**What we found.**")
    for must in (
        d[f"{h}.acc_pp"],
        d["paper.lynx_acc_pp"],
        d[f"{h}.mean_tokens"],
        d["paper.lynx_tokens"],
        d[f"{h}.savings_pp"],
        d["paper.savings_pp"],
        d["ours.cot.mean_tokens"],
        d["paper.cot_tokens"],
        d["ours.cot.tokens_ratio_to_paper"],
        d["desc.savings_min_pp"],
        d["desc.savings_max_pp"],
        d["verdict.value"],
        d["posthoc.cot.n_cap_hit"],
    ):
        assert must in text, must
    assert "no matched operating point c* exists" in text and f"the verdict is {d['verdict.value']}" in text
    for opinion in ("we conclude", "this shows", "surprising", "unfortunately", "good news", "takeaway"):
        assert opinion not in text.lower()


@needs_data
def test_what_we_found_follows_the_json_not_typed_values(doc):
    changed = copy.deepcopy(doc)
    changed["display"]["ours.cot.mean_tokens"] = "9,999.00"
    changed["display"]["verdict.value"] = "VERIFIED"
    changed["status"]["verdict.c_star"] = "ok"
    changed["display"]["verdict.c_star"] = "0.80"
    text = found_text(B.block_findings(changed))
    assert "9,999.00" in text and "the verdict is VERIFIED" in text and "and c* = 0.80" in text
    assert "no matched operating point" not in text


@needs_data
def test_key_numbers_table_is_paper_beside_ours(doc):
    rows = B.table_key_numbers(doc).split("\n")
    d = doc["display"]
    assert rows[0].startswith("| Key numbers (GSM8K, c = 0.90, probe seed 0) | Paper | Ours |") and len(rows) == 2 + 6
    assert f"| {d['paper.lynx_acc_pp']} | {d['ours.seed0.c090.acc_pp']} |" in rows[2]
    assert f"| {d['paper.cot_tokens']} | {d['ours.cot.mean_tokens']} |" in "\n".join(rows)


@needs_data
def test_committed_page_top_order_and_collapsed_prereg():
    md = (FINAL / "README.md").read_text(encoding="utf-8")
    reason = json.loads((FINAL / "paper_vs_ours.json").read_text(encoding="utf-8"))["verdict"]["reason"]
    a, b, c = md.index("**What we found.**"), md.index("**Rule output:**"), md.index("| Key numbers")
    assert md.index("badge-inconclusive") < a < b < c < md.index("## Figures")
    assert md.count(f"fired: {reason}") == 1
    pre = md[: md.index("<!-- PREREG:BEGIN full -->")]
    assert pre.rstrip().endswith("(click to expand)</summary>") and pre.count("<details") == 1
    html = (FINAL / "index.html").read_text(encoding="utf-8")
    box = html[html.index('<details class="prereg">') : html.index("</details>")]
    assert "<h2>" in box and 'class="prereg" open' not in html.split("</summary>")[0]
    report = (FINAL / "REPORT.html").read_text(encoding="utf-8")
    assert '<details class="prereg" open>' in report and "<h2>9." in report.split('<details class="prereg" open>')[1]
    for n in F.BASES:
        assert f'<source media="(max-width: 600px)" srcset="figures/{n}-narrow.png">' in html


@needs_data
def test_check_p2_requires_the_narrow_figures_and_their_sidecars(tmp_path):
    import check_p2 as K

    space = tmp_path / "space"
    shutil.copytree(FINAL, space, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
    (space / "figures" / "tokens_vs_c-narrow.png").unlink()
    side = space / "figures" / "seeds_spread-narrow.data.json"
    side.write_text(
        side.read_text(encoding="utf-8").replace('"paper.savings_pp": 54.8', '"paper.savings_pp": 1.0'), encoding="utf-8"
    )
    errs = K.check_dir(space, PREREG, C.TEMPLATES_DIR, ["zzdenyzz"]).errors
    assert any("figures/tokens_vs_c-narrow.png: missing" in e for e in errs)
    assert any("seeds_spread-narrow.data.json" in e for e in errs)


def _text_boxes(fig):
    fig.canvas.draw()
    items = []
    for ax in fig.axes:
        items += [(f"text {t.get_text()!r}", t) for t in ax.texts]
        items += [(f"title {t.get_text()!r}", t) for t in (ax.title, ax._left_title) if t.get_text()]
        items += [(f"label {x.get_text()!r}", x) for x in (ax.xaxis.label, ax.yaxis.label) if x.get_text()]
        items += [(f"tick {t.get_text()!r}", t) for t in ax.get_xticklabels() + ax.get_yticklabels() if t.get_text()]
        leg = ax.get_legend()
        if leg is not None:
            items += [(f"legend {t.get_text()!r}", t) for t in leg.get_texts()]
    return [(n, t.get_window_extent()) for n, t in items if t.get_visible() and t.get_text().strip()]


@needs_data
@pytest.mark.parametrize("narrow", [False, True])
@pytest.mark.parametrize("build", [F.build_accuracy, F.build_tokens, F.build_seeds])
def test_figures_have_no_overlapping_text_and_legends_stay_off_the_data(doc, build, narrow):
    fig, _ = build(doc, narrow)
    try:
        boxes = _text_boxes(fig)
        bad = [
            (a, b)
            for i, (a, ba) in enumerate(boxes)
            for b, bb in boxes[i + 1 :]
            if min(ba.x1, bb.x1) - max(ba.x0, bb.x0) > 1 and min(ba.y1, bb.y1) - max(ba.y0, bb.y0) > 1
        ]
        assert bad == [], bad
        for ax in fig.axes:  # a legend, when there is one, sits below its axes
            leg = ax.get_legend()
            if leg is not None:
                assert leg.get_window_extent().y1 <= ax.get_window_extent().y0 + 1
    finally:
        plt.close(fig)


@needs_data
def test_figure_files_wide_and_narrow_with_same_values_and_deterministic(doc, tmp_path):
    F.make_all(doc, tmp_path / "a")
    F.make_all(doc, tmp_path / "b")
    assert len(F.FIGURES) == 6 and sum(n.endswith("-narrow") for n in F.FIGURES) == 3
    for stem in F.FIGURES:
        for ext in ("png", "svg", "data.json"):
            assert (tmp_path / "a" / f"{stem}.{ext}").is_file()
        assert (tmp_path / "a" / f"{stem}.svg").read_bytes() == (tmp_path / "b" / f"{stem}.svg").read_bytes()
    for base in F.BASES:
        a = json.loads((tmp_path / "a" / f"{base}.data.json").read_text(encoding="utf-8"))["values"]
        b = json.loads((tmp_path / "a" / f"{base}-narrow.data.json").read_text(encoding="utf-8"))["values"]
        assert a == b
    for p in F.sidecar_paths(tmp_path / "a"):
        assert F.check_sidecar(doc, p) is None
    svg = (tmp_path / "a" / "seeds_spread.svg").read_text(encoding="utf-8")
    d = doc["display"]
    assert f"pre-registered band, {d['thresholds.band_lo_pp']} to {d['thresholds.band_hi_pp']}%" in svg


class _Req:
    def __init__(self, url):
        self.url = url


class _Route:
    def __init__(self, url):
        self.request = _Req(url)
        self.fulfilled = None
        self.aborted = False

    def fulfill(self, **kw):
        self.fulfilled = kw

    def abort(self):
        self.aborted = True


def test_screenshot_handler_serves_only_files_of_the_folder(tmp_path):
    (tmp_path / "index.html").write_text("<p>hi</p>", encoding="utf-8")
    (tmp_path.parent / "secret.txt").write_text("x", encoding="utf-8")
    blocked: list = []
    handle = S.make_handler(tmp_path, blocked)
    ok = _Route(f"{S.ORIGIN}/index.html?x=1#top")
    handle(ok)
    assert ok.fulfilled["body"] == b"<p>hi</p>" and ok.fulfilled["content_type"] == "text/html"
    for url in (f"{S.ORIGIN}/../secret.txt", f"{S.ORIGIN}/missing.png", "https://example.com/x.js"):
        r = _Route(url)
        handle(r)
        assert r.aborted and r.fulfilled is None
    assert len(blocked) == 3
