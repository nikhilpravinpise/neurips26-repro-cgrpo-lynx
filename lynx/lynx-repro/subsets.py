"""Deterministic nested data subsets (pure, numpy only).

Per MATH category one seed-0 permutation of the train-split row indices is drawn:
  full train  = perm[:400],  full calib = perm[400:600]
  minimal train = full train[:140],  minimal calib = full calib[:70]
so minimal is a strict subset of full (same seed, same order) and train/calib never overlap.
"""

from __future__ import annotations

import numpy as np
import protocol as P


def category_permutation(n_rows: int, category: str, seed: int = P.SUBSET_SEED) -> list[int]:
    cat_idx = P.MATH_CATEGORIES.index(category)
    rng = np.random.default_rng([seed, cat_idx])
    return [int(x) for x in rng.permutation(n_rows)]


def draw(n_rows: int, category: str, which: str, seed: int = P.SUBSET_SEED) -> dict[str, list[int]]:
    """which in {"minimal", "full", "full-rest"}; returns {"train": [...], "calib": [...]} row indices."""
    full = P.SUBSETS["full"]
    need = full["train_per_cat"] + full["calib_per_cat"]
    if n_rows < need:
        raise ValueError(f"category {category} has {n_rows} rows < {need} required for the full subset")
    perm = category_permutation(n_rows, category, seed)
    ftr = perm[: full["train_per_cat"]]
    fca = perm[full["train_per_cat"] : need]
    mini = P.SUBSETS["minimal"]
    mtr, mca = ftr[: mini["train_per_cat"]], fca[: mini["calib_per_cat"]]
    if which == "minimal":
        return {"train": mtr, "calib": mca}
    if which == "full":
        return {"train": ftr, "calib": fca}
    if which == "full-rest":
        return {"train": ftr[len(mtr) :], "calib": fca[len(mca) :]}
    raise ValueError(which)


def draw_smoke(n_rows: int, category: str, seed: int = P.SUBSET_SEED) -> dict[str, list[int]]:
    perm = category_permutation(n_rows, category, seed)
    a, b = P.SMOKE["train_per_cat"], P.SMOKE["calib_per_cat"]
    return {"train": perm[:a], "calib": perm[a : a + b]}
