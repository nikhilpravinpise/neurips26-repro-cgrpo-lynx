"""build_data.py on a synthetic run directory (illustrative data in the exact on-disk layout of a real run)."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from build_data import build, last_boxed, main, scale_label, write
from make_sample_run import C_GRID, N_ITEMS, make

EM_DASH = "\u2014"


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    root = tmp_path_factory.mktemp("sample")
    return root, make(root)


@pytest.fixture(scope="module")
def data(run):
    root, run_dir = run
    qs = {}
    for line in (root / "questions.jsonl").read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        qs[rec["id"]] = rec["question"]
    return build(run_dir, questions=qs)


def test_schema_and_flags(data):
    assert data["schema"] == 1
    assert data["illustrative"] is True
    assert "illustrative" in data["scale_label"]
    assert data["c_grid"] == sorted(C_GRID)
    assert 4 <= len(data["items"]) <= 12
    assert data["aggregate"]["n_items"] == N_ITEMS


def test_json_is_strict(data, tmp_path):
    out = tmp_path / "d.json"
    write(data, out)
    text = out.read_text(encoding="utf-8")
    assert "Infinity" not in text and "NaN" not in text
    assert EM_DASH not in text
    assert json.loads(text)["schema"] == 1


def test_exits_consistent_with_logits_and_threshold(data):
    thr = data["calib"]["thr_lg"]
    for it in data["items"]:
        for c in data["c_grid"]:
            t = thr[str(c)]
            t = math.inf if t is None else t
            first = next((i for i, e in enumerate(it["events"]) if e["lg"] > t), None)
            assert it["exit"][str(c)] == first
            tokens = it["lynx"][str(c)]["tokens"]
            if first is None:
                assert tokens == it["cot"]["tokens"]
            else:
                assert tokens == it["events"][first]["cost"]


def test_threshold_is_kth_smallest_wrong_logit(data):
    cal = data["calib"]
    assert not cal["subsampled"]
    for c in data["c_grid"]:
        k = cal["k"][str(c)]
        assert k == -((-(cal["m0"] + 1) * round(c * 100)) // 100)
        assert cal["thr_lg"][str(c)] == pytest.approx(cal["wrong_lg"][k - 1], abs=1e-3)


def test_threshold_monotone_in_c(data):
    t = [data["calib"]["thr_lg"][str(c)] for c in data["c_grid"]]
    assert t == sorted(t)


def test_aggregate_matches_run_files(run, data):
    _, run_dir = run
    pi = json.loads((run_dir / "per_item.json").read_text(encoding="utf-8"))
    for c in data["c_grid"]:
        acc = 100 * np.mean(pi["lynx"][str(c)]["correct"])
        assert data["aggregate"]["lynx"][str(c)]["acc"] == pytest.approx(acc, abs=1e-3)
    # more cautious c exits less
    exit_rates = [data["aggregate"]["lynx"][str(c)]["exit_rate"] for c in data["c_grid"]]
    assert exit_rates == sorted(exit_rates, reverse=True)


def test_cues_and_excerpts(data):
    for it in data["items"]:
        assert it["question"]
        for e in it["events"]:
            assert e["word"] in {"hmm", "wait", "alternatively"}
            assert e["ctx"]["w"].lower() == e["word"]
            assert 0 <= e["tok"] <= it["cot"]["n_think"]


def test_corrupted_per_item_is_refused(run, tmp_path):
    _, run_dir = run
    bad = tmp_path / "bad"
    bad.mkdir()
    for f in run_dir.iterdir():
        (bad / f.name).write_bytes(f.read_bytes())
    pi = json.loads((bad / "per_item.json").read_text(encoding="utf-8"))
    pi["lynx"]["0.9"]["tokens"][0] += 1
    (bad / "per_item.json").write_text(json.dumps(pi), encoding="utf-8")
    with pytest.raises(SystemExit):
        build(bad, cot_dir=run_dir.parent.parent / "data" / "cot" / "gsm8k-seed0")


def test_cli(run, tmp_path):
    root, run_dir = run
    out = tmp_path / "cli.json"
    assert main(["--run-dir", str(run_dir), "--questions", str(root / "questions.jsonl"), "--out", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["source"]["run_id"] == "sample-illustrative"


def test_scale_label_derivation():
    sizes = {"train_per_cat": 140, "calib_per_cat": 70}
    minimal = {"protocol": {"subset": "minimal", "smoke": False, "subset_sizes": sizes}}
    assert scale_label(minimal, False) == "reduced probe scale (minimal subset, 35%)"
    assert "smoke" in scale_label({"protocol": {"smoke": True}}, False)
    assert "illustrative" in scale_label({"protocol": {}}, True)


def test_last_boxed():
    assert last_boxed(r"so \boxed{3} then \boxed{\frac{1}{2}}.") == r"\frac{1}{2}"
    assert last_boxed("none") is None
    assert last_boxed(r"\boxed{unclosed") is None
