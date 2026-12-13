import math

import numpy as np
import pytest
import verdict as V


def base(**kw):
    d = dict(
        c_star=0.9, savings_lynx_pp=54.8, savings_deer_pp=55.0, savings_nonincreasing=True, deer_ok=True, cot_ok=True,
        cap_matched_run=True, too_long_deer_pp=3.0, too_long_cot_pp=3.0, g_deer=5.0, l_deer=1.0, u_deer=9.0,
        g_cot=1.0, l_cot=-1.0, u_cot=3.0,
    )  # fmt: skip
    d.update(kw)
    return V.VerdictInputs(**d)


@pytest.mark.parametrize(
    ("s", "inside"),
    [(49.999, False), (50.0, True), (54.8, True), (60.0, True), (60.001, False)],
)
def test_band_is_inclusive(s, inside):
    assert V.in_band(s) is inside


def test_c_star_prefers_090_when_in_band():
    s = {0.97: 30.0, 0.95: 45.0, 0.90: 50.0, 0.80: 58.0, 0.70: 70.0}
    assert V.select_c_star(s) == 0.90


def test_c_star_closest_to_target_then_larger_c():
    s = {0.97: 30.0, 0.95: 52.0, 0.90: 65.0, 0.80: 57.6, 0.70: 70.0}  # 0.90 out of band
    assert V.select_c_star(s) == 0.95  # |52-54.8| = 2.8 vs |57.6-54.8| = 2.8 -> tie -> larger c
    s2 = {0.97: 30.0, 0.95: 51.0, 0.90: 65.0, 0.80: 56.0, 0.70: 70.0}
    assert V.select_c_star(s2) == 0.80
    assert V.select_c_star({0.97: 30.0, 0.95: 40.0, 0.90: 65.0, 0.80: 66.0, 0.70: 70.0}) is None


def test_nonincreasing_allows_ties():
    assert V.nonincreasing_in_c({0.97: 10, 0.95: 20, 0.90: 20, 0.80: 30, 0.70: 31})
    assert not V.nonincreasing_in_c({0.97: 10, 0.95: 20, 0.90: 19, 0.80: 30, 0.70: 31})  # 0.95 saves more than 0.90
    assert V.nonincreasing_in_c({0.97: 30, 0.95: 30, 0.90: 30})


def test_savings_parity_boundary_10pp():
    ok = V.partition(base(savings_lynx_pp=60.0, savings_deer_pp=50.0))  # exactly 10 pp passes rule 1
    assert ok.verdict == V.VERIFIED
    bad = V.partition(base(savings_lynx_pp=60.0, savings_deer_pp=49.9))
    assert bad.verdict == V.INCONCLUSIVE
    assert bad.rule == "1"


def test_g_deer_3pp_boundary():
    assert V.partition(base(g_deer=3.0, l_deer=0.1, u_deer=6.0)).verdict == V.VERIFIED
    assert V.partition(base(g_deer=2.999, l_deer=0.1, u_deer=6.0)).verdict == V.INCONCLUSIVE
    # float noise must not move the boundary
    assert V.partition(base(g_deer=3.0000000000000004 - 4e-16, l_deer=0.1, u_deer=6.0)).verdict == V.VERIFIED


def test_u_deer_3pp_boundary_for_falsified():
    assert V.partition(base(g_deer=1.0, l_deer=-1.0, u_deer=2.999)).verdict == V.FALSIFIED
    # U_deer == 3.0 is NOT falsified
    r = V.partition(base(g_deer=1.0, l_deer=-1.0, u_deer=3.0))
    assert r.verdict == V.INCONCLUSIVE and r.rule == "4"


def test_l_deer_zero_does_not_verify():
    assert V.partition(base(g_deer=4.0, l_deer=0.0, u_deer=8.0)).verdict == V.INCONCLUSIVE
    assert V.partition(base(g_deer=4.0, l_deer=1e-9, u_deer=8.0)).verdict == V.VERIFIED


def test_cot_hurts_falsifies_and_blocks_verified():
    hurt = base(g_cot=-0.5, u_cot=-0.1)
    assert V.partition(hurt).verdict == V.FALSIFIED
    # g_cot < 0 but CI straddles 0: not hurt
    assert V.partition(base(g_cot=-0.5, u_cot=0.5)).verdict == V.VERIFIED
    # g_cot == 0 is not < 0
    assert V.partition(base(g_cot=0.0, u_cot=-0.1)).verdict == V.VERIFIED


@pytest.mark.parametrize(
    "kw",
    [
        dict(c_star=None), dict(deer_ok=False), dict(cot_ok=False), dict(savings_nonincreasing=False),
        dict(cap_matched_run=False), dict(too_long_deer_pp=8.1, too_long_cot_pp=3.0),
    ],
)  # fmt: skip
def test_rule1_inconclusive_beats_falsified(kw):
    inp = base(g_deer=-10.0, l_deer=-12.0, u_deer=-8.0, **kw)  # would be FALSIFIED by rule 2
    r = V.partition(inp)
    assert r.verdict == V.INCONCLUSIVE and r.rule == "1"


def test_too_long_margin_exactly_5pp_is_allowed():
    assert V.partition(base(too_long_deer_pp=8.0, too_long_cot_pp=3.0)).verdict == V.VERIFIED
    assert V.partition(base(too_long_deer_pp=8.01, too_long_cot_pp=3.0)).verdict == V.INCONCLUSIVE


def test_savings_pp_and_bootstrap():
    assert V.savings_pp([400, 600], [1000, 1000]) == pytest.approx(50.0)
    a = np.ones(200, dtype=int)
    b = np.zeros(200, dtype=int)
    g, lo, hi = V.paired_bootstrap_gap(a, b, b=200)
    assert g == 100.0 and lo == 100.0 and hi == 100.0
    g, lo, hi = V.paired_bootstrap_gap(a, a, b=200)
    assert (g, lo, hi) == (0.0, 0.0, 0.0)
    rng = np.random.default_rng(1)
    x = rng.random(400) < 0.8
    y = rng.random(400) < 0.7
    g, lo, hi = V.paired_bootstrap_gap(x, y, b=1000)
    assert lo < g < hi
    assert V.paired_bootstrap_gap(x, y, b=1000) == (g, lo, hi)  # deterministic under the fixed seed
    with pytest.raises(ValueError):
        V.paired_bootstrap_gap([1, 0], [1])


def _results(n=400, lynx_acc=0.9, deer_acc=0.6, tokens_lynx=450, ran=True):
    rng = np.random.default_rng(0)
    cot_c = (rng.random(n) < 0.8).tolist()
    mk = lambda acc: (rng.random(n) < acc).tolist()  # noqa: E731
    return {
        "ids": list(range(n)),
        "cot": {"correct": cot_c, "tokens": [1000] * n, "too_long": [False] * n},
        "deer": {"ran": ran, "cap_matched": True, "correct": mk(deer_acc), "tokens": [450] * n, "too_long": [False] * n},
        "lynx": {
            "0.97": {"correct": mk(lynx_acc), "tokens": [800] * n},
            "0.95": {"correct": mk(lynx_acc), "tokens": [650] * n},
            "0.9": {"correct": mk(lynx_acc), "tokens": [tokens_lynx] * n},
            "0.8": {"correct": mk(lynx_acc), "tokens": [300] * n},
            "0.7": {"correct": mk(lynx_acc), "tokens": [250] * n},
        },
    }


def test_compute_from_results_end_to_end():
    out = V.compute_from_results(_results())
    assert out["c_star"] == 0.9
    assert out["verdict"] == V.VERIFIED
    out = V.compute_from_results(_results(lynx_acc=0.6, deer_acc=0.9))
    assert out["verdict"] == V.FALSIFIED
    out = V.compute_from_results(_results(ran=False))
    assert out["verdict"] == V.INCONCLUSIVE and "DEER arm failed" in out["reasons"]
    out = V.compute_from_results(_results(tokens_lynx=100))  # savings 90%: no c in band -> none
    assert out["c_star"] is None or out["verdict"] == V.INCONCLUSIVE
    assert not math.isnan(out["savings_pp_by_c"]["0.9"])


def _arm(path, sha, cap, mx, at_cap=0):
    return {"rows_file": path, "rows_sha256": sha, "think_cap_tokens": cap, "max_think_tokens": mx, "n_rows_at_cap": at_cap}


def test_compare_deer_arms_identical_rows_are_legitimate_only_if_the_cap_never_bound():
    from verdict import compare_deer_arms

    cm, repo = _arm("data/deer/cm-smoke/rows.jsonl", "a", 12740, 3000), _arm("data/deer/repo-smoke/rows.jsonl", "a", 7800, 3000)
    ok = compare_deer_arms(cm, repo)
    assert ok["distinct_files"] and ok["rows_identical"] and ok["cap_never_bound"] and ok["legitimate"]
    # a trace that reached the smaller cap while the rows are still identical: suspicious
    bad = compare_deer_arms(cm, _arm("data/deer/repo-smoke/rows.jsonl", "a", 7800, 7800, 1))
    assert not bad["cap_never_bound"] and not bad["legitimate"]
    # the same file read twice is never legitimate
    same = compare_deer_arms(cm, {**cm, "think_cap_tokens": 7800})
    assert not same["distinct_files"] and not same["legitimate"]
    # different rows are fine
    assert compare_deer_arms(cm, _arm("data/deer/repo-smoke/rows.jsonl", "b", 7800, 7800, 3))["legitimate"]
    assert compare_deer_arms(None, repo) == {"checked": False}
