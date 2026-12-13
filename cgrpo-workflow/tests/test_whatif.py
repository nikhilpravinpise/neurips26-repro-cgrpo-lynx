"""The what-if alpha recompute: faithful to the upstream conformal code, deterministic, honestly labelled."""
from __future__ import annotations

import json
import random
import time
from pathlib import Path

import pytest

import build_replay as BR
import replay_view as RV
import whatif as WI

ROOT = Path(__file__).resolve().parents[1]
KS = [2, 4, 8, 16, 32]
EM_DASH = "—"


def fixture(n_items: int = 60, seed: int = 3):
    """Made-up eval samples: items of mixed difficulty, some gold answers never sampled, some empty answers."""
    rng = random.Random(seed)
    golds, samples = [], []
    for i in range(n_items):
        gold = str(10 + i)
        p_right = rng.choice([0.0, 0.2, 0.5, 0.8, 0.95, 1.0])
        wrong = [str(100 + j) for j in range(rng.randint(1, 5))]
        row = []
        for _ in range(32):
            r = rng.random()
            row.append("" if r < 0.03 else gold if r < 0.03 + p_right else rng.choice(wrong))
        golds.append(gold)
        samples.append(row)
    return golds, samples


@pytest.fixture(scope="module")
def upstream():
    return BR.Repro().conformal  # the real cgrpo-repro/upstream/conformal.py


@pytest.mark.parametrize("alpha", [0.01, 0.065, 0.2, 0.5, 0.9])
def test_qhats_equal_upstream_calibrate_qhats(upstream, alpha, capsys):
    golds, samples = fixture()
    upstream.set_conformal_seed(WI.SEED)
    want = upstream.calibrate_qhats(golds, samples, tuple(KS), alpha)
    capsys.readouterr()  # upstream prints diagnostics
    got = WI.Calibration(golds, samples, KS).qhats(alpha)
    assert got == pytest.approx(want, abs=0) and set(got) == set(KS)


def test_quantile_matches_upstream_including_edges(upstream):
    import numpy as np

    rng = random.Random(1)
    for n in (0, 1, 2, 7, 50, 199):
        scores = [rng.random() for _ in range(n)]
        for alpha in (0.001, 0.065, 0.3, 0.999):
            assert WI.conformal_quantile(scores, alpha) == upstream.conformal_quantile(np.array(scores), alpha)


def test_set_size_matches_upstream_for_any_tie_order(upstream):
    rng = random.Random(5)
    for _ in range(300):
        k = rng.choice(KS)
        answers = [str(rng.randint(0, 3)) if rng.random() > 0.1 else "" for _ in range(k)]
        qhat = rng.choice([0.3, 0.5, 0.75, 0.9, 1.0, rng.random()])
        freqs = WI.answer_freqs(answers)
        assert WI.conformal_set_size(freqs, k, qhat) == len(upstream.conformal_set_from_freqs(freqs, k, qhat))


def test_stop_rule_matches_the_replay_builders_rule():
    repro = BR.Repro()
    golds, samples = fixture()
    cal = WI.Calibration(golds, samples, KS)
    for alpha in (0.05, 0.3, 0.6):
        for i in range(0, 60, 3):
            q = cal.qhats(alpha, exclude=i)
            want = BR.stop_rule(repro, samples[i], q, KS)
            got = WI.stop_rule(samples[i], q, KS)
            assert (got["k_generated"], got["k_consumed"]) == (want["k_generated"], want["k_consumed"])
            assert [(t["k"], t["distinct"], t["set_size"], t["stop"]) for t in got["trace"]] == \
                   [(t["k"], t["distinct"], t["set_size"], t["stop"]) for t in want["trace"]]


def test_leave_one_out_drops_exactly_that_items_score():
    golds, samples = fixture(30)
    cal = WI.Calibration(golds, samples, KS)
    for i in (0, 7, 29):
        for k in KS:
            rest = cal.scores[k][:i] + cal.scores[k][i + 1:]
            assert cal.qhats(0.2, exclude=i)[k] == WI.conformal_quantile(rest, 0.2)


@pytest.fixture(scope="module")
def real():
    path = ROOT / "replay.json"
    if not path.is_file():
        pytest.skip("replay.json not present")
    return RV.load_replay(str(path))


def test_saved_qhats_reproduce_the_saved_budget_on_every_replay_item(real):
    """The port, given the run's own saved qhats, must give the stopping k and set sizes stored in the replay."""
    q = {int(k): v for k, v in real.meta["qhats"].items()}
    ks = real.meta["k_values"]
    assert real.n >= 100
    for it in real.items:
        b = it["budget"]
        got = WI.stop_rule(b["sample_answers"], q, ks)
        assert (got["k_generated"], got["k_consumed"]) == (b["k_generated"], b["k_consumed"]), it["pos"]
        assert [(t["k"], t["distinct"], t["set_size"], t["stop"]) for t in got["trace"]] == \
               [(t["k"], t["distinct"], t["set_size"], t["stop"]) for t in b["trace"]], it["pos"]


def test_larger_alpha_never_stops_later_and_qhat_never_rises(real):
    cal, samples = real.calibration(), real.whatif_samples()
    alphas = [0.01, 0.065, 0.2, 0.5, 0.9]
    for i in range(0, real.n, 17):
        qs = [cal.qhats(a, exclude=i) for a in alphas]
        ks = [WI.stop_rule(samples[i], q, real.meta["k_values"])["k_consumed"] for q in qs]
        assert ks == sorted(ks, reverse=True), (i, ks)
        for k in real.meta["k_values"]:
            assert all(qs[j][k] >= qs[j + 1][k] for j in range(len(qs) - 1))


def test_node_is_fast_deterministic_and_pure(real):
    cg = {"i": 5}
    before = json.dumps(real.items[5], sort_keys=True)
    t0 = time.perf_counter()
    first = RV.node_whatif(real, cg, 0.2)
    elapsed = time.perf_counter() - t0
    assert RV.node_whatif(real, cg, 0.2) == first
    assert json.dumps(real.items[5], sort_keys=True) == before
    t0 = time.perf_counter()
    RV.node_whatif(real, {"i": 6}, 0.3)
    assert time.perf_counter() - t0 < 1.0, "must stay fast on cpu-basic once the scores are cached"
    assert elapsed < 10


def test_card_is_labelled_a_what_if_and_never_posing_as_a_verdict(real):
    payload, md = RV.node_whatif(real, {"i": 2}, 0.065)
    assert md.startswith(RV.banner(real))
    assert RV.WHATIF_HEAD in md and "Not a result and not a verdict number" in md
    assert "saved evaluation samples" in md and "Training rollouts (T=0.7)" in md and "not replayed" in md
    assert "qhat at your alpha" in md and "qhat saved from the run" in md
    low = md.lower()
    for word in ("k-bar", "accuracy", "falsified", "inconclusive", "verified", "per verdict", "usd", "$"):
        assert word not in low, word
    assert EM_DASH not in md
    assert payload["what_if"] is True and payload["available"] and payload["alpha"] == 0.065
    assert sum(payload["stop_counts"].values()) == real.n


def test_default_alpha_equals_the_run_delta_and_the_graph_input_matches(real):
    graph = json.loads((ROOT / "workflow.json").read_text(encoding="utf-8"))
    ref = next(n for n in graph["references"] if n["id"] == "ref_alpha")
    assert ref["data"]["out"] == pytest.approx(real.meta["delta"], abs=1e-3)


def test_alpha_is_validated_with_plain_messages(real):
    for bad in (0, 1, -0.1, 1.5, "x", None, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="alpha"):
            RV.node_whatif(real, {"i": 0}, bad)
    assert WI.parse_alpha("0.25") == 0.25


def test_smoke_sample_without_eval_answers_says_so():
    smoke = RV.load_replay(str(ROOT / "replay.sample.json"))
    payload, md = RV.node_whatif(smoke, {"i": 0}, 0.1)
    assert payload["available"] is False and "Not available" in md and "Smoke data, illustrative" in md
