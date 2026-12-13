"""verdict.py: boundaries (16, -3.0, ties), determinism, end-to-end on synthetic data (T3, T7)."""
import copy
import json

import numpy as np
import pytest

import verdict as V


# --- decide(): exact boundaries ---------------------------------------------------------
def test_verified_basic():
    v, _ = V.decide(10.4, 9.0, 11.8, 0.5, 4.0)
    assert v == V.VERIFIED


def test_k_bar_exactly_16_passes_cost_clause():
    v, _ = V.decide(16.0, 15.0, 17.0, 0.0, 5.0)
    assert v == V.VERIFIED


def test_k_bar_just_above_16_with_straddling_ci_is_inconclusive():
    v, reason = V.decide(16.0001, 15.0, 17.0, 0.0, 5.0)
    assert v == V.INCONCLUSIVE and "straddles" in reason


def test_l_k_exactly_16_does_not_falsify():
    v, _ = V.decide(17.0, 16.0, 18.0, 0.0, 5.0)
    assert v == V.INCONCLUSIVE


def test_l_k_just_above_16_falsifies():
    v, reason = V.decide(17.0, 16.0001, 18.0, 0.0, 5.0)
    assert v == V.FALSIFIED and "rollout-cost" in reason


def test_l_d_exactly_minus_3_is_not_verified():
    v, reason = V.decide(10.0, 9.0, 11.0, -3.0, 2.0)
    assert v == V.INCONCLUSIVE and "includes the margin" in reason


def test_l_d_just_above_minus_3_is_verified():
    v, _ = V.decide(10.0, 9.0, 11.0, -2.9999, 2.0)
    assert v == V.VERIFIED


def test_u_d_exactly_minus_3_does_not_falsify():
    v, _ = V.decide(10.0, 9.0, 11.0, -6.0, -3.0)
    assert v == V.INCONCLUSIVE


def test_u_d_just_below_minus_3_falsifies():
    v, reason = V.decide(10.0, 9.0, 11.0, -6.0, -3.0001)
    assert v == V.FALSIFIED and "accuracy clause" in reason


def test_both_falsifying_clauses_are_reported():
    v, reason = V.decide(20.0, 18.0, 22.0, -9.0, -5.0)
    assert v == V.FALSIFIED and "L_k" in reason and "U_D" in reason


def test_falsified_takes_precedence_over_verified():
    # pathological interval that excludes its own point estimate: VERIFIED conditions hold on
    # k_bar and L_D, but U_D < -3 falsifies. FALSIFIED must win.
    v, _ = V.decide(10.0, 9.0, 11.0, -2.0, -3.5)
    assert v == V.FALSIFIED


# --- bootstrap ---------------------------------------------------------------------------
def test_bootstrap_is_deterministic_and_seed_sensitive():
    x = np.random.RandomState(1).rand(200)
    a = V.bootstrap_mean_ci(x, b=500, seed=7)
    b = V.bootstrap_mean_ci(x, b=500, seed=7)
    c = V.bootstrap_mean_ci(x, b=500, seed=8)
    assert a == b and a != c
    assert a[1] <= a[0] <= a[2]


def test_bootstrap_chunking_does_not_change_result():
    x = np.random.RandomState(2).rand(50)
    assert V.bootstrap_mean_ci(x, b=1000, seed=3, chunk=1000) == V.bootstrap_mean_ci(x, b=1000, seed=3, chunk=137)


def test_constant_sample_has_degenerate_ci():
    m, lo, hi = V.bootstrap_mean_ci([2.0] * 40, b=200, seed=0)
    assert m == lo == hi == 2.0


def test_empty_sample_rejected():
    with pytest.raises(V.VerdictInputError):
        V.bootstrap_mean_ci([], b=10)


def test_paired_d_in_percentage_points():
    a = [1.0, 1.0, 0.0, 1.0]
    b = [1.0, 0.0, 0.0, 0.0]
    d = V.paired_d_stats(a, b, b=300, seed=0)
    assert d["D_pp"] == pytest.approx(50.0)
    assert d["n_items"] == 4


def test_magnitude_line_contains_flags():
    m = V.magnitude_line(9.0, 12.0, 1.0, 4.0)
    assert m["k_bar_ci_contains_10.4"] is True and m["D_ci_contains_+2.4pp"] is True
    m = V.magnitude_line(11.0, 12.0, 3.0, 4.0)
    assert m["k_bar_ci_contains_10.4"] is False and m["D_ci_contains_+2.4pp"] is False


# --- end-to-end on synthetic inputs ------------------------------------------------------
def _train_metrics(k_hard_rate: float, n_steps: int = 300):
    rs = np.random.RandomState(0)
    out = []
    for s in range(1, n_steps + 1):
        hard = (rs.rand(4) < k_hard_rate).astype(int)
        out.append({"step": s, "k_generated": [32 if h else 2 for h in hard],
                    "k_consumed": [8 if h else 2 for h in hard]})
    return out


def _eval(n: int, p: float, seed: int, with_ave: bool = True, status: str = "complete", smoke: bool = False):
    rs = np.random.RandomState(seed)
    items = []
    for i in range(n):
        items.append({"item_id": f"i{i:04d}", "pos": i,
                      "greedy": int(rs.rand() < p),
                      "ave": float(rs.binomial(32, p) / 32) if with_ave else None})
    return {"status": status, "smoke": smoke, "items": items}


def test_end_to_end_verified_when_cheap_and_equal():
    tm = _train_metrics(0.15)  # generated k ~ 2 + 30*0.15 = 6.5
    res = V.compute_verdict(tm, _eval(1319, 0.57, 1), _eval(1319, 0.57, 2), b=300, seed=0)
    assert res["verdict"] == V.VERIFIED
    assert res["primary"]["k"]["n_prompts"] == 200
    assert "secondary_greedy" in res


def test_end_to_end_falsified_when_expensive():
    tm = _train_metrics(0.9)  # generated k ~ 29
    res = V.compute_verdict(tm, _eval(400, 0.57, 1), _eval(400, 0.57, 2), b=300, seed=0)
    assert res["verdict"] == V.FALSIFIED


def test_end_to_end_falsified_when_much_worse_accuracy():
    tm = _train_metrics(0.15)
    res = V.compute_verdict(tm, _eval(1319, 0.30, 1), _eval(1319, 0.60, 2), b=300, seed=0)
    assert res["verdict"] == V.FALSIFIED and res["primary"]["D"]["U_D"] < -3.0


def test_rung_c_greedy_only_is_inconclusive_with_labelled_secondary():
    tm = _train_metrics(0.15)
    res = V.compute_verdict(tm, _eval(500, 0.57, 1, with_ave=False), _eval(500, 0.57, 2, with_ave=False),
                            b=200, seed=0)
    assert res["verdict"] == V.INCONCLUSIVE and "rung c" in res["primary"]["reason"]
    assert "secondary" in res["secondary_greedy"]["label"]


def test_partial_eval_is_inconclusive():
    tm = _train_metrics(0.15)
    res = V.compute_verdict(tm, _eval(100, 0.57, 1, status="PARTIAL"), _eval(100, 0.57, 2), b=200, seed=0)
    assert res["verdict"] == V.INCONCLUSIVE


def test_incomplete_k_window_is_inconclusive():
    tm = _train_metrics(0.15, n_steps=120)
    res = V.compute_verdict(tm, _eval(100, 0.57, 1), _eval(100, 0.57, 2), b=200, seed=0)
    assert res["primary"]["verdict"] == V.INCONCLUSIVE and "incomplete" in res["primary"]["reason"]


def test_smoke_inputs_are_refused():
    with pytest.raises(V.VerdictInputError):
        V.compute_verdict(_train_metrics(0.1), _eval(10, 0.5, 1, smoke=True), _eval(10, 0.5, 2), b=50)


def test_mismatched_item_ids_are_refused():
    a, b = _eval(20, 0.5, 1), _eval(20, 0.5, 2)
    b2 = copy.deepcopy(b)
    b2["items"][0]["item_id"] = "other"
    with pytest.raises(V.VerdictInputError):
        V.compute_verdict(_train_metrics(0.1), a, b2, b=50)


def test_subset_ave_items_pair_on_common_items():
    # rung b: Ave@32 only on the first 40 items, greedy on all 100
    a, b = _eval(100, 0.5, 1), _eval(100, 0.5, 2)
    for e in (a, b):
        for it in e["items"][40:]:
            it["ave"] = None
    res = V.compute_verdict(_train_metrics(0.1), a, b, b=200, seed=0)
    assert res["primary"]["D"]["n_items"] == 40
    assert res["secondary_greedy"]["D"]["n_items"] == 100


def test_verdict_is_deterministic():
    tm = _train_metrics(0.2)
    a = V.compute_verdict(tm, _eval(300, 0.5, 1), _eval(300, 0.5, 2), b=300, seed=5)
    b = V.compute_verdict(tm, _eval(300, 0.5, 1), _eval(300, 0.5, 2), b=300, seed=5)
    assert a == b


def test_main_refuses_smoke_cleanly(tmp_path, capsys):
    paths = {}
    for name, obj in (("t", {"smoke": True, "train_metrics": []}), ("c", _eval(4, 0.5, 1)), ("g", _eval(4, 0.5, 2))):
        paths[name] = tmp_path / f"{name}.json"
        paths[name].write_text(json.dumps(obj))
    rc = V.main(["--cgrpo-train", str(paths["t"]), "--cgrpo-eval", str(paths["c"]), "--g32-eval", str(paths["g"])])
    assert rc == 2
    assert "refusing" in capsys.readouterr().err


def test_truncation_is_reported_but_never_changes_the_verdict():
    tm = _train_metrics(0.15)
    a, b = _eval(1319, 0.57, 1), _eval(1319, 0.57, 2)
    base = V.compute_verdict(tm, a, b, b=200, seed=0)
    a2 = dict(a, trunc_rate_sampled=0.4, trunc_rate_greedy=0.66)
    withtr = V.compute_verdict(tm, a2, b, b=200, seed=0)
    assert withtr["truncation"]["cgrpo"] == {"trunc_rate_sampled": 0.4, "trunc_rate_greedy": 0.66}
    assert withtr["truncation"]["g32"] == {"trunc_rate_sampled": None, "trunc_rate_greedy": None}
    assert withtr["primary"] == base["primary"] and withtr["verdict"] == base["verdict"]
    assert "max_new_tokens hit" in V.format_report(withtr) and "max_new_tokens hit" not in V.format_report(base)
