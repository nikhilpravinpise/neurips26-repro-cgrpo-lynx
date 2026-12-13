"""Probe data utilities that do not need torch: grouped stratified split and class weights."""

from __future__ import annotations

import numpy as np
import protocol as P


def grouped_stratified_split(
    groups: np.ndarray, labels: np.ndarray, val_frac: float = P.PROBE_VAL_FRAC, seed: int = 0
) -> tuple[np.ndarray, np.ndarray]:
    """Boolean masks (train, val). Whole problems go to one side (no leakage across cues of a problem).

    Stratification (ours): each problem is typed by whether it has any positive cue; ~val_frac of the
    problems of each type go to validation, so the positive-problem share is preserved.
    """
    groups = np.asarray(groups)
    labels = np.asarray(labels).astype(int)
    rng = np.random.default_rng(seed)
    uniq = np.unique(groups)
    has_pos = np.array([labels[groups == g].max() > 0 for g in uniq])
    val_groups: list = []
    for typ in (True, False):
        members = uniq[has_pos == typ]
        if len(members) == 0:
            continue
        k = int(round(val_frac * len(members)))
        if len(members) >= 2:
            k = min(max(k, 1), len(members) - 1)
        else:
            k = 0
        val_groups.extend(rng.permutation(members)[:k].tolist())
    val = np.isin(groups, np.array(val_groups))
    return ~val, val


def class_weights(labels: np.ndarray) -> tuple[float, float]:
    """(w0, w1) = (n / (2 n0), n / (2 n1)) from paper Sec. 3.3; a missing class gets weight 1."""
    y = np.asarray(labels).astype(int)
    n = len(y)
    n1 = int(y.sum())
    n0 = n - n1
    w1 = n / (2 * n1) if n1 else 1.0
    w0 = n / (2 * n0) if n0 else 1.0
    return w0, w1
