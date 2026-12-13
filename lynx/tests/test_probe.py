import exit_rule as X
import numpy as np
import protocol as P
import pytest

torch = pytest.importorskip("torch")

from probe import train_probe  # noqa: E402


def _data(n_groups=120, per=6, dim=48, seed=0, pos_rate=0.3):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=dim)
    feats, labels, groups = [], [], []
    for g in range(n_groups):
        base = rng.normal(size=dim) * 0.3
        for _ in range(per):
            x = base + rng.normal(size=dim)
            feats.append(x)
            labels.append(int(x @ w / np.sqrt(dim) + rng.normal(scale=0.3) > np.quantile(rng.normal(size=1000), 1 - pos_rate)))
            groups.append(g)
    return np.array(feats, dtype=np.float32), np.array(labels), np.array(groups)


def _auc(score, y):
    order = np.argsort(score)
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    n1, n0 = y.sum(), (1 - y).sum()
    return (ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def test_probe_learns_stops_early_and_is_deterministic():
    x, y, g = _data()
    p = train_probe(x[:480], y[:480], g[:480], seed=0)
    assert 1 < len(p.history) <= P.PROBE_MAX_EPOCHS
    assert min(h["val_loss"] for h in p.history) < p.history[0]["val_loss"]
    lg = p.logits(x[480:])
    assert lg.shape == (len(x) - 480,) and lg.dtype == np.float32
    assert _auc(lg, y[480:]) > 0.9
    p2 = train_probe(x[:480], y[:480], g[:480], seed=0)
    assert np.array_equal(p.logits(x[480:]), p2.logits(x[480:]))
    p3 = train_probe(x[:480], y[:480], g[:480], seed=1)
    assert not np.array_equal(p.logits(x[480:]), p3.logits(x[480:]))


def test_early_stopping_triggers_with_patience_5():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(400, 16)).astype(np.float32)
    y = rng.integers(0, 2, size=400)  # pure noise: validation loss cannot keep improving
    g = np.repeat(np.arange(80), 5)
    p = train_probe(x, y, g, seed=0)
    assert len(p.history) < P.PROBE_MAX_EPOCHS
    best = int(np.argmin([h["val_loss"] for h in p.history]))
    assert len(p.history) == best + 1 + P.PROBE_PATIENCE or len(p.history) == P.PROBE_MAX_EPOCHS


def test_architecture_is_256_64_gelu_with_logit_output():
    x, y, g = _data(n_groups=20)
    p = train_probe(x, y, g, seed=0, max_epochs=1)
    keys = list(p.state)
    assert [tuple(p.state[k].shape) for k in keys if k.endswith("weight")] == [(256, 48), (64, 256), (1, 64)]
    relu = train_probe(x, y, g, seed=0, max_epochs=1, activation="relu")
    assert relu.activation == "relu"


def test_calibrated_exit_rate_on_held_out_incorrect_is_bounded():
    """Probe + conformal threshold: P(exit | incorrect cue) <= 1 - c on exchangeable held-out cues.

    Calibration and test come from separate problem groups drawn from the same distribution as training; sizes are large
    enough that the sampling error of the empirical exit rate (about 0.01) sits well inside the 0.04 tolerance."""
    x, y, g = _data(n_groups=100, seed=3, pos_rate=0.4)
    p = train_probe(x, y, g, seed=0)
    xc, yc, _ = _data(n_groups=1000, seed=4, pos_rate=0.4)
    xt, yt, _ = _data(n_groups=1000, seed=5, pos_rate=0.4)
    wrong_cal = p.logits(xc)[yc == 0]
    wrong_test = p.logits(xt)[yt == 0]
    assert len(wrong_cal) > 3000
    for c in (0.95, 0.9, 0.8, 0.7):
        thr = X.threshold(wrong_cal, c)
        rate = (wrong_test > thr).mean()
        assert abs(rate - (1 - c)) < 0.04, (c, rate)
