#!/usr/bin/env python3
"""C-GRPO verdict rule (docs/PLAN.md s3.1, operationalising docs/08 s3.7). Local, $0, CPU.

    k-bar : mean GENERATED rollouts per prompt over steps 251-300, prompt-level bootstrap
            95% CI [L_k, U_k]. (Labelled deviation from the paper's consumed count; the literal
            step-300 value is reported as secondary.)
    D     : pass@1(C-GRPO) - pass@1(G=32) on the same items, paired item-level bootstrap
            95% CI [L_D, U_D], in percentage points. pass@1 = per-item Ave@32 at T=1.
    VERIFIED     iff k-bar <= 16 AND L_D > -3.0 pp
    FALSIFIED    iff L_k > 16 OR U_D < -3.0 pp
    INCONCLUSIVE otherwise (reason written)

VERIFIED and FALSIFIED cannot both hold for a percentile interval that contains its point
estimate; `decide` still checks FALSIFIED first and the tests pin that precedence.

The bootstrap is deterministic: numpy RandomState (a frozen stream) seeded from --seed.
Usage:
    python verdict.py --cgrpo-train train_cgrpo.json --cgrpo-eval eval_cgrpo.json \
        --g32-eval eval_g32.json [--out verdict.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

K_THRESHOLD = 16.0
D_MARGIN_PP = -3.0
PAPER_K_BAR = 10.4
PAPER_D_PP = 2.4
WINDOW = (251, 300)
DEFAULT_B = 10000
DEFAULT_SEED = 0
CI_LEVEL = 0.95

VERIFIED = "VERIFIED"
FALSIFIED = "FALSIFIED"
INCONCLUSIVE = "INCONCLUSIVE"


class VerdictInputError(ValueError):
    """Inputs are malformed, mismatched, or are smoke results."""


# ---------------------------------------------------------------------------------------
# decision rule (pure; boundary-tested)
# ---------------------------------------------------------------------------------------
def decide(
    k_bar: float, l_k: float, u_k: float, l_d_pp: float, u_d_pp: float,
    k_threshold: float = K_THRESHOLD, d_margin_pp: float = D_MARGIN_PP,
) -> Tuple[str, str]:
    """Return (verdict, reason). Strict comparisons exactly as pre-registered.

    Ties: k_bar == 16 passes the cost clause; L_D == -3.0 does NOT pass (needs > -3.0);
    L_k == 16 does NOT falsify (needs > 16); U_D == -3.0 does NOT falsify (needs < -3.0).
    FALSIFIED is checked first so a (pathological) interval that excludes its point estimate
    cannot be reported as VERIFIED.
    """
    reasons_f: List[str] = []
    if l_k > k_threshold:
        reasons_f.append(f"L_k={l_k:.3f} > {k_threshold:g} (rollout-cost clause fails)")
    if u_d_pp < d_margin_pp:
        reasons_f.append(f"U_D={u_d_pp:.3f} pp < {d_margin_pp:g} pp (accuracy clause fails)")
    if reasons_f:
        return FALSIFIED, "; ".join(reasons_f)
    cost_ok = k_bar <= k_threshold
    acc_ok = l_d_pp > d_margin_pp
    if cost_ok and acc_ok:
        return VERIFIED, (
            f"k-bar={k_bar:.3f} <= {k_threshold:g} and L_D={l_d_pp:.3f} pp > {d_margin_pp:g} pp"
        )
    why: List[str] = []
    if not cost_ok:
        why.append(
            f"k-bar={k_bar:.3f} > {k_threshold:g} but L_k={l_k:.3f} <= {k_threshold:g} "
            "(cost CI straddles the threshold)"
        )
    if not acc_ok:
        why.append(
            f"L_D={l_d_pp:.3f} pp <= {d_margin_pp:g} pp while U_D={u_d_pp:.3f} pp >= {d_margin_pp:g} pp "
            "(D CI includes the margin)"
        )
    return INCONCLUSIVE, "; ".join(why)


# ---------------------------------------------------------------------------------------
# bootstrap
# ---------------------------------------------------------------------------------------
def bootstrap_mean_ci(
    values: Sequence[float], b: int = DEFAULT_B, seed: int = DEFAULT_SEED,
    level: float = CI_LEVEL, chunk: int = 500,
) -> Tuple[float, float, float]:
    """(mean, lo, hi) percentile bootstrap of the mean over units (prompts or items)."""
    arr = np.asarray(values, dtype=np.float64)
    n = arr.size
    if n == 0:
        raise VerdictInputError("cannot bootstrap an empty sample")
    rs = np.random.RandomState(seed)
    means = np.empty(b, dtype=np.float64)
    done = 0
    while done < b:
        m = min(chunk, b - done)
        idx = rs.randint(0, n, size=(m, n))
        means[done:done + m] = arr[idx].mean(axis=1)
        done += m
    alpha = (1.0 - level) / 2.0
    lo, hi = np.percentile(means, [100.0 * alpha, 100.0 * (1.0 - alpha)])
    return float(arr.mean()), float(lo), float(hi)


def k_bar_stats(per_prompt: Sequence[float], b: int = DEFAULT_B, seed: int = DEFAULT_SEED) -> Dict[str, float]:
    mean, lo, hi = bootstrap_mean_ci(per_prompt, b=b, seed=seed)
    return {"k_bar": mean, "L_k": lo, "U_k": hi, "n_prompts": len(per_prompt)}


def paired_d_stats(
    a: Sequence[float], b_arm: Sequence[float], b: int = DEFAULT_B, seed: int = DEFAULT_SEED + 1,
) -> Dict[str, float]:
    """D = mean(a - b_arm) in percentage points with a paired item-level bootstrap CI."""
    if len(a) != len(b_arm):
        raise VerdictInputError("paired samples must have equal length")
    diff = 100.0 * (np.asarray(a, dtype=np.float64) - np.asarray(b_arm, dtype=np.float64))
    mean, lo, hi = bootstrap_mean_ci(diff, b=b, seed=seed)
    return {"D_pp": mean, "L_D": lo, "U_D": hi, "n_items": int(diff.size)}


def magnitude_line(k_lo: float, k_hi: float, d_lo: float, d_hi: float) -> Dict[str, object]:
    kin = k_lo <= PAPER_K_BAR <= k_hi
    din = d_lo <= PAPER_D_PP <= d_hi
    return {
        "k_bar_ci_contains_10.4": kin,
        "D_ci_contains_+2.4pp": din,
        "text": (
            f"k-bar CI [{k_lo:.2f}, {k_hi:.2f}] {'contains' if kin else 'does not contain'} the paper's 10.4; "
            f"D CI [{d_lo:.2f}, {d_hi:.2f}] pp {'contains' if din else 'does not contain'} the paper's +2.4 pp"
        ),
    }


# ---------------------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------------------
def window_per_prompt(train_metrics: Sequence[dict], key: str = "k_generated",
                      window: Tuple[int, int] = WINDOW) -> Tuple[List[float], int]:
    """Per-prompt counts over the inclusive step window and the number of steps found."""
    out: List[float] = []
    steps = 0
    for rec in train_metrics:
        s = int(rec["step"])
        if window[0] <= s <= window[1]:
            steps += 1
            out.extend(float(x) for x in rec[key])
    return out, steps


def step_value(train_metrics: Sequence[dict], step: int, key: str = "k_generated") -> Optional[float]:
    for rec in train_metrics:
        if int(rec["step"]) == step:
            v = rec[key]
            return float(sum(v)) / len(v)
    return None


def _refuse_smoke(*objs: dict) -> None:
    for o in objs:
        if o.get("smoke"):
            raise VerdictInputError("smoke results are never a verdict input")


def _items_by_id(ev: dict) -> Dict[str, dict]:
    items = ev.get("items", [])
    ids = [it["item_id"] for it in items]
    if len(set(ids)) != len(ids):
        raise VerdictInputError("duplicate item ids in eval results")
    return {it["item_id"]: it for it in items}


def paired_vectors(ev_a: dict, ev_b: dict, metric: str) -> Tuple[List[float], List[float], List[str]]:
    """Aligned per-item vectors on the items both arms have for `metric` ('ave' or 'greedy')."""
    ia, ib = _items_by_id(ev_a), _items_by_id(ev_b)
    if set(ia) != set(ib):
        raise VerdictInputError("the two eval files do not cover the same item ids")
    ids = sorted(ia)
    xa, xb, used = [], [], []
    for i in ids:
        va, vb = ia[i].get(metric), ib[i].get(metric)
        if va is None or vb is None:
            if (va is None) != (vb is None):
                raise VerdictInputError(f"item {i}: metric {metric!r} present in only one arm")
            continue
        xa.append(float(va))
        xb.append(float(vb))
        used.append(i)
    return xa, xb, used


def _one_verdict(train_metrics, ev_c, ev_g, metric, b, seed) -> Dict[str, object]:
    per_prompt, n_steps = window_per_prompt(train_metrics)
    need = WINDOW[1] - WINDOW[0] + 1
    if n_steps != need:
        return {"verdict": INCONCLUSIVE,
                "reason": f"k-bar window steps {WINDOW[0]}-{WINDOW[1]} incomplete ({n_steps}/{need} steps logged)"}
    xa, xb, used = paired_vectors(ev_c, ev_g, metric)
    if not used:
        return {"verdict": INCONCLUSIVE, "reason": f"no items carry metric {metric!r}"}
    k = k_bar_stats(per_prompt, b=b, seed=seed)
    d = paired_d_stats(xa, xb, b=b, seed=seed + 1)
    verdict, reason = decide(k["k_bar"], k["L_k"], k["U_k"], d["L_D"], d["U_D"])
    return {
        "verdict": verdict,
        "reason": reason,
        "metric": metric,
        "k": k,
        "D": d,
        "magnitude": magnitude_line(k["L_k"], k["U_k"], d["L_D"], d["U_D"]),
        "secondary": {
            "k_step_300_generated": step_value(train_metrics, 300, "k_generated"),
            "k_bar_consumed_251_300": (
                float(np.mean(window_per_prompt(train_metrics, "k_consumed")[0]))
            ),
        },
    }


def compute_verdict(
    train_metrics: Sequence[dict], ev_cgrpo: dict, ev_g32: dict,
    b: int = DEFAULT_B, seed: int = DEFAULT_SEED,
) -> Dict[str, object]:
    """Full verdict. Primary metric Ave@32 (T=1); greedy is secondary and labelled."""
    _refuse_smoke(ev_cgrpo, ev_g32)
    for ev in (ev_cgrpo, ev_g32):
        if ev.get("status", "complete") != "complete":
            primary_ok = False
            break
    else:
        primary_ok = True
    has_ave = any(it.get("ave") is not None for it in ev_cgrpo.get("items", []))
    out: Dict[str, object] = {
        "rule": "docs/PLAN.md s3.1: VERIFIED iff k-bar<=16 and L_D>-3.0pp; FALSIFIED iff L_k>16 or U_D<-3.0pp",
        "bootstrap": {"B": b, "seed": seed, "level": CI_LEVEL, "numpy": np.__version__,
                      "generator": "numpy.random.RandomState"},
        "window": list(WINDOW),
    }
    if primary_ok and has_ave:
        out["primary"] = _one_verdict(train_metrics, ev_cgrpo, ev_g32, "ave", b, seed)
    else:
        why = "eval incomplete (ladder rung d: halt)" if not primary_ok else (
            "Ave@32 not evaluated (ladder rung c: greedy only)")
        out["primary"] = {"verdict": INCONCLUSIVE, "reason": why}
    if any(it.get("greedy") is not None for it in ev_cgrpo.get("items", [])):
        sec = _one_verdict(train_metrics, ev_cgrpo, ev_g32, "greedy", b, seed)
        sec["label"] = "secondary: greedy T=0 metric, not the pre-registered primary"
        out["secondary_greedy"] = sec
    # report only: how often completions hit max_new_tokens (not part of the decision rule)
    out["truncation"] = {
        name: {k: ev.get(k) for k in ("trunc_rate_sampled", "trunc_rate_greedy")}
        for name, ev in (("cgrpo", ev_cgrpo), ("g32", ev_g32))
    }
    out["verdict"] = out["primary"]["verdict"]  # type: ignore[index]
    return out


def format_report(res: Dict[str, object]) -> str:
    p = res["primary"]
    lines = [f"VERDICT: {p['verdict']}  ({p['reason']})"]  # type: ignore[index]
    if "k" in p:  # type: ignore[operator]
        k, d = p["k"], p["D"]  # type: ignore[index]
        lines.append(f"k-bar (generated, steps {WINDOW[0]}-{WINDOW[1]}): {k['k_bar']:.3f} "
                     f"95% CI [{k['L_k']:.3f}, {k['U_k']:.3f}] over {k['n_prompts']} prompts")
        lines.append(f"D (Ave@32, T=1): {d['D_pp']:+.3f} pp 95% CI [{d['L_D']:+.3f}, {d['U_D']:+.3f}] "
                     f"over {d['n_items']} items")
        lines.append("magnitude: " + p["magnitude"]["text"])  # type: ignore[index]
    sg = res.get("secondary_greedy")
    if sg:
        lines.append(f"secondary (greedy): {sg['verdict']} ({sg['reason']})")  # type: ignore[index]
    trunc = res.get("truncation") or {}
    if any(v is not None for t in trunc.values() for v in t.values()):
        def fmt(x):
            return "n/a" if x is None else f"{100 * x:.1f}%"
        lines.append("max_new_tokens hit (report only): " + "; ".join(
            f"{n} sampled {fmt(t.get('trunc_rate_sampled'))} greedy {fmt(t.get('trunc_rate_greedy'))}"
            for n, t in trunc.items()))
    return "\n".join(lines)


def _load(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cgrpo-train", required=True, help="results JSON of the C-GRPO train stage")
    ap.add_argument("--cgrpo-eval", required=True, help="results JSON of the C-GRPO eval stage")
    ap.add_argument("--g32-eval", required=True, help="results JSON of the G=32 eval stage")
    ap.add_argument("--out", default=None, help="write the verdict JSON here")
    ap.add_argument("--bootstrap", type=int, default=DEFAULT_B)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = ap.parse_args(argv)
    try:
        tr = _load(args.cgrpo_train)
        _refuse_smoke(tr)
        res = compute_verdict(tr["train_metrics"], _load(args.cgrpo_eval), _load(args.g32_eval),
                              b=args.bootstrap, seed=args.seed)
    except VerdictInputError as exc:
        print(f"verdict.py: refusing: {exc}", file=sys.stderr)
        return 2
    print(format_report(res))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
