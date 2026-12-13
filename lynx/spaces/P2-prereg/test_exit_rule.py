import math
from fractions import Fraction

import exit_rule as X
import protocol as P
import pytest
import replay as RP


def test_k_is_exact_ceiling():
    assert X.exit_k(9, 0.9) == 9  # 10 * 0.9
    assert X.exit_k(99, 0.95) == 95
    assert X.exit_k(0, 0.9) == 1
    # float ceil(100 * 0.07) gives 8 (7.000000000000001); the exact value is 7
    assert math.ceil(100 * 0.07) == 8
    assert X.exit_k(99, 0.07) == 7
    assert X.exit_k(99, Fraction(7, 100)) == 7


def test_k_matches_float_on_grid_up_to_5000():
    for c in P.C_GRID:
        for m0 in range(0, 5001, 7):
            assert X.exit_k(m0, c) == -(-(m0 + 1) * Fraction(str(c)).numerator // Fraction(str(c)).denominator)


@pytest.mark.parametrize("bad", [0, 1, -0.1, 1.5])
def test_c_must_be_open_unit_interval(bad):
    with pytest.raises(ValueError):
        X.exit_k(10, bad)


def test_threshold_is_kth_order_statistic():
    logits = [5.0, -1.0, 3.0, 0.0, 2.0, 4.0, 1.0, -2.0, 6.0]  # m0 = 9
    ordered = sorted(logits)
    for c in P.C_GRID:
        k = X.exit_k(9, c)
        thr = X.threshold(logits, c)
        if k > 9:
            assert thr == math.inf
        else:
            assert thr == ordered[k - 1]
    # c = 0.7 -> k = ceil(10 * 0.7) = 7 -> 7th smallest
    assert X.threshold(logits, 0.7) == ordered[6]


def test_k_greater_than_m0_never_exits():
    # m0 = 3, c = 0.97 -> k = ceil(4 * 0.97) = 4 > 3
    thr = X.threshold([0.1, 0.2, 0.3], 0.97)
    assert thr == math.inf
    assert not X.should_exit(1e30, thr)
    assert not X.should_exit(math.inf, thr)  # strict: inf > inf is False
    assert X.threshold([], 0.5) == math.inf  # m0 = 0


def test_ties_use_strict_inequality():
    logits = [1.0, 1.0, 1.0, 1.0, 2.0]  # m0 = 5, c = 0.7 -> k = ceil(4.2) = 5 -> 2.0
    assert X.threshold(logits, 0.7) == 2.0
    thr = X.threshold([1.0, 1.0, 1.0, 1.0], 0.5)  # k = ceil(2.5) = 3 -> 1.0
    assert thr == 1.0
    assert not X.should_exit(1.0, thr)  # equal to the order statistic: no exit
    assert X.should_exit(1.0000001, thr)


def test_unsorted_input_and_grid():
    g = X.thresholds_for_grid([3.0, 1.0, 2.0, 5.0, 4.0, 9.0, 8.0, 7.0, 6.0, 0.0], P.C_GRID)
    assert set(g) == set(P.C_GRID)
    assert g[0.7] <= g[0.8] <= g[0.9]  # thresholds rise with c until +inf
    assert g[0.97] == math.inf  # k = ceil(11 * 0.97) = 11 > 10


def test_empirical_exit_rate_on_incorrect_is_bounded_by_one_minus_c():
    import numpy as np

    rng = np.random.default_rng(0)
    m0, trials = 200, 4000
    cal = rng.normal(size=m0)
    for c in (0.95, 0.9, 0.8, 0.7):
        thr = X.threshold(cal, c)
        new = rng.normal(size=trials)
        assert (new > thr).mean() <= (1 - c) + 0.03  # sampling slack


def test_first_exit_event_and_replay():
    import numpy as np

    assert X.first_exit_event([0.0, 1.0, 5.0, 9.0], 4.0) == 2
    assert X.first_exit_event([0.0], math.inf) is None
    item = np.array([0, 0, 0, 1, 1, 3])
    lg = np.array([0.0, 2.0, 3.0, -1.0, -2.0, 5.0])
    out = RP.first_exit_rows(item, lg, 1.0, 4)
    assert out.tolist() == [1, -1, -1, 5]
