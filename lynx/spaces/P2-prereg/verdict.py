"""Verdict rule of PLAN s3.2 (c* selection, V1/V2, partition) with a paired bootstrap.

All gaps and savings are in percentage points (pp). Comparisons are rounded to 9 decimals so that
float noise (for example 3.0000000000000004) cannot move a boundary case.

CLI: python verdict.py RESULTS.json [--out verdict.json]
where RESULTS.json is the per-item results file written by the runner (see compute_from_results).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field

import numpy as np
import protocol as P

VERIFIED = "VERIFIED"
FALSIFIED = "FALSIFIED"
INCONCLUSIVE = "INCONCLUSIVE"


def _r(x: float) -> float:
    return round(float(x), 9)


def savings_pp(method_tokens: Sequence[float], cot_tokens: Sequence[float]) -> float:
    """Token savings vs CoT in pp: 100 * (1 - mean(method) / mean(cot)). No accuracy labels used."""
    m = float(np.mean(method_tokens))
    b = float(np.mean(cot_tokens))
    if b <= 0:
        raise ValueError("CoT mean tokens must be positive")
    return 100.0 * (1.0 - m / b)


def in_band(savings: float, lo: float = P.SAVINGS_LO_PP, hi: float = P.SAVINGS_HI_PP) -> bool:
    """Inclusive at both ends: 50 <= s <= 60."""
    s = _r(savings)
    return lo <= s <= hi


def select_c_star(
    savings_by_c: Mapping[float, float],
    default_c: float = P.C_DEFAULT,
    target: float = P.SAVINGS_TARGET_PP,
) -> float | None:
    """c = 0.90 if its savings are in 50-60%; else the grid c in the band closest to 54.8 (ties: larger c)."""
    if default_c in savings_by_c and in_band(savings_by_c[default_c]):
        return default_c
    candidates = [c for c, s in savings_by_c.items() if in_band(s)]
    if not candidates:
        return None
    return sorted(candidates, key=lambda c: (abs(_r(savings_by_c[c]) - target), -c))[0]


def nonincreasing_in_c(savings_by_c: Mapping[float, float]) -> bool:
    """Savings must not increase as c increases (ties allowed)."""
    cs = sorted(savings_by_c)
    vals = [_r(savings_by_c[c]) for c in cs]
    return all(b <= a for a, b in zip(vals, vals[1:], strict=False))


def paired_bootstrap_gap(
    correct_a: Sequence[bool | int],
    correct_b: Sequence[bool | int],
    *,
    b: int = P.BOOTSTRAP_B,
    seed: int = P.BOOTSTRAP_SEED,
    alpha: float = P.BOOTSTRAP_ALPHA,
) -> tuple[float, float, float]:
    """(gap, lo, hi) in pp for acc(A) - acc(B); percentile CI over item resamples (paired)."""
    a = np.asarray(correct_a, dtype=np.float64)
    c = np.asarray(correct_b, dtype=np.float64)
    if a.shape != c.shape or a.ndim != 1 or a.size == 0:
        raise ValueError("paired arms must be equal-length non-empty 1-D arrays")
    d = a - c
    n = d.size
    rng = np.random.default_rng(seed)
    means = np.empty(b, dtype=np.float64)
    chunk = 500
    for start in range(0, b, chunk):
        stop = min(b, start + chunk)
        idx = rng.integers(0, n, size=(stop - start, n))
        means[start:stop] = d[idx].mean(axis=1)
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return 100.0 * float(d.mean()), 100.0 * float(lo), 100.0 * float(hi)


@dataclass
class VerdictInputs:
    c_star: float | None
    savings_lynx_pp: float
    savings_deer_pp: float
    savings_nonincreasing: bool
    deer_ok: bool  # primary (cap-matched) DEER arm ran and produced all rows
    cot_ok: bool
    cap_matched_run: bool
    too_long_deer_pp: float  # too_long rate of the primary DEER arm, in %
    too_long_cot_pp: float
    g_deer: float
    l_deer: float
    u_deer: float
    g_cot: float
    l_cot: float
    u_cot: float


@dataclass
class VerdictResult:
    verdict: str
    rule: str
    reasons: list[str] = field(default_factory=list)


def partition(v: VerdictInputs) -> VerdictResult:
    """Rules in order, first match wins (PLAN s3.2)."""
    reasons: list[str] = []
    if v.c_star is None:
        reasons.append("no c with savings in 50-60%")
    if not v.deer_ok:
        reasons.append("DEER arm failed")
    if not v.cot_ok:
        reasons.append("CoT arm failed")
    if v.c_star is not None and v.deer_ok:
        if _r(abs(v.savings_lynx_pp - v.savings_deer_pp)) > P.PARITY_PP:
            reasons.append("savings parity > 10 pp")
    if not v.savings_nonincreasing:
        reasons.append("savings not nonincreasing in c")
    if _r(v.too_long_deer_pp - v.too_long_cot_pp) > P.TOO_LONG_MARGIN_PP:
        reasons.append("DEER too_long exceeds CoT by > 5 pp")
    if not v.cap_matched_run:
        reasons.append("cap-matched DEER arm not run")
    if reasons:
        return VerdictResult(INCONCLUSIVE, "1", reasons)

    cot_hurts = _r(v.g_cot) < 0 and _r(v.u_cot) < 0
    if _r(v.u_deer) < P.G_DEER_MIN_PP or cot_hurts:
        why = []
        if _r(v.u_deer) < P.G_DEER_MIN_PP:
            why.append("U_deer < 3.0 pp")
        if cot_hurts:
            why.append("g_cot < 0 and U_cot < 0")
        return VerdictResult(FALSIFIED, "2", why)

    if _r(v.g_deer) >= P.G_DEER_MIN_PP and _r(v.l_deer) > 0 and not cot_hurts:
        return VerdictResult(VERIFIED, "3", ["g_deer >= 3.0 pp, L_deer > 0, CoT not hurt"])
    return VerdictResult(INCONCLUSIVE, "4", ["no rule 1-3 matched"])


def _arm(results: Mapping, key: str) -> Mapping:
    return results[key]


def compute_from_results(results: Mapping) -> dict:
    """results = {"ids": [...], "cot": {correct,tokens,too_long}, "deer": {..., "ran": bool},
    "lynx": {"0.9": {correct,tokens}, ...}} with all per-item lists aligned to ids."""
    cot = _arm(results, "cot")
    deer = _arm(results, "deer")
    lynx = {float(c): arm for c, arm in _arm(results, "lynx").items()}
    sav_lynx = {c: savings_pp(arm["tokens"], cot["tokens"]) for c, arm in lynx.items()}
    c_star = select_c_star(sav_lynx)
    n = len(results["ids"])
    deer_ok = bool(deer.get("ran", False)) and len(deer["correct"]) == n
    cot_ok = len(cot["correct"]) == n and n > 0
    base = {
        "ids_n": n,
        "savings_pp_by_c": {str(c): sav_lynx[c] for c in sorted(sav_lynx, reverse=True)},
        "c_star": c_star,
        "savings_nonincreasing": nonincreasing_in_c(sav_lynx),
    }
    if c_star is None or not deer_ok or not cot_ok:
        zero = VerdictInputs(
            c_star, 0.0, 0.0, base["savings_nonincreasing"], deer_ok, cot_ok,
            bool(deer.get("cap_matched", False)), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        )  # fmt: skip
        res = partition(zero)
        return {**base, "verdict": res.verdict, "rule": res.rule, "reasons": res.reasons}
    arm = lynx[c_star]
    g_deer, l_deer, u_deer = paired_bootstrap_gap(arm["correct"], deer["correct"])
    g_cot, l_cot, u_cot = paired_bootstrap_gap(arm["correct"], cot["correct"])
    inputs = VerdictInputs(
        c_star=c_star,
        savings_lynx_pp=sav_lynx[c_star],
        savings_deer_pp=savings_pp(deer["tokens"], cot["tokens"]),
        savings_nonincreasing=base["savings_nonincreasing"],
        deer_ok=deer_ok,
        cot_ok=cot_ok,
        cap_matched_run=bool(deer.get("cap_matched", False)),
        too_long_deer_pp=100.0 * float(np.mean(deer["too_long"])),
        too_long_cot_pp=100.0 * float(np.mean(cot["too_long"])),
        g_deer=g_deer, l_deer=l_deer, u_deer=u_deer,
        g_cot=g_cot, l_cot=l_cot, u_cot=u_cot,
    )  # fmt: skip
    res = partition(inputs)
    return {
        **base,
        "verdict": res.verdict,
        "rule": res.rule,
        "reasons": res.reasons,
        "inputs": {k: (None if (isinstance(x, float) and math.isnan(x)) else x) for k, x in asdict(inputs).items()},
        "acc_pp": {
            "lynx": 100.0 * float(np.mean(arm["correct"])),
            "deer": 100.0 * float(np.mean(deer["correct"])),
            "cot": 100.0 * float(np.mean(cot["correct"])),
        },
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", help="per-item results JSON")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    out = compute_from_results(results)
    text = json.dumps(out, indent=2, sort_keys=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())


def compare_deer_arms(cm: dict | None, repo: dict | None) -> dict:
    """Is it legitimate that the two DEER arms agree? Each arm dict has rows_file, rows_sha256, think_cap_tokens,
    max_think_tokens, n_rows_at_cap. Identical raw rows are legitimate only if neither arm ever reached the smaller cap
    (then the cap never bound and temperature-0 decoding is the same); the files must always be distinct."""
    if cm is None or repo is None:
        return {"checked": False}
    distinct_files = cm["rows_file"] != repo["rows_file"]
    identical = cm["rows_sha256"] == repo["rows_sha256"]
    smaller_cap = min(cm["think_cap_tokens"], repo["think_cap_tokens"])
    cap_never_bound = max(cm["max_think_tokens"], repo["max_think_tokens"]) < smaller_cap
    return {
        "checked": True,
        "distinct_files": distinct_files,
        "rows_identical": identical,
        "smaller_think_cap_tokens": smaller_cap,
        "cap_never_bound": cap_never_bound,
        "legitimate": distinct_files and (not identical or cap_never_bound),
    }
