#!/usr/bin/env python3
"""E6-C falsification probes over SAVED outputs. $0, CPU only, no Modal (PLAN s3.1, s5).

    python falsify_cgrpo.py --from-saved results/<run_id> [--out probes.json]

Reads `train_cgrpo.json`, `eval_cgrpo.json`, `eval_g32.json` (written by repro_cgrpo.py) and reports:
  1. which verdict clause fails (cost clause, accuracy clause, or neither) with the CI numbers;
  2. the k-bar trajectory in 50-step blocks (generated and consumed) and the hard-prompt rate;
  3. D under the primary Ave@32 metric versus the greedy metric (does the conclusion depend on the metric);
  4. the accuracy gap by C-GRPO-versus-G=32 item agreement (where the arms differ).
These are probes, never the verdict.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

import verdict as V


def clause_report(res: Dict[str, Any]) -> Dict[str, Any]:
    p = res["primary"]
    if "k" not in p:
        return {"failed_clause": "unknown", "why": p.get("reason")}
    k, d = p["k"], p["D"]
    cost_fail = k["L_k"] > V.K_THRESHOLD
    acc_fail = d["U_D"] < V.D_MARGIN_PP
    return {
        "cost_clause_falsified": bool(cost_fail),
        "accuracy_clause_falsified": bool(acc_fail),
        "failed_clause": ("cost+accuracy" if cost_fail and acc_fail else "cost" if cost_fail
                          else "accuracy" if acc_fail else "none"),
        "k_bar": k, "D": d,
    }


def trajectory(train_metrics: Sequence[dict], block: int = 50) -> List[Dict[str, Any]]:
    out = []
    steps = sorted({int(r["step"]) for r in train_metrics})
    if not steps:
        return out
    top = max(steps)
    for lo in range(1, top + 1, block):
        hi = min(lo + block - 1, top)
        recs = [r for r in train_metrics if lo <= int(r["step"]) <= hi]
        gen = [x for r in recs for x in r["k_generated"]]
        con = [x for r in recs for x in r["k_consumed"]]
        hard = [r["hard_rate"] for r in recs if r.get("hard_rate") is not None]
        out.append({
            "steps": [lo, hi],
            "k_generated_mean": float(np.mean(gen)) if gen else None,
            "k_consumed_mean": float(np.mean(con)) if con else None,
            "hard_rate_mean": float(np.mean(hard)) if hard else None,
            "avg_reward_mean": float(np.mean([r["avg_reward"] for r in recs])) if recs else None,
        })
    return out


def metric_sensitivity(ev_c: dict, ev_g: dict, b: int, seed: int) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for metric in ("ave", "greedy"):
        try:
            xa, xb, used = V.paired_vectors(ev_c, ev_g, metric)
        except V.VerdictInputError as exc:
            out[metric] = {"error": str(exc)}
            continue
        if not used:
            out[metric] = {"error": "metric not evaluated"}
            continue
        out[metric] = V.paired_d_stats(xa, xb, b=b, seed=seed + 1)
    return out


def disagreement(ev_c: dict, ev_g: dict) -> Dict[str, Any]:
    xa, xb, used = V.paired_vectors(ev_c, ev_g, "greedy")
    a, g = np.asarray(xa), np.asarray(xb)
    return {
        "n_items": int(a.size),
        "both_correct": int(((a == 1) & (g == 1)).sum()),
        "only_cgrpo_correct": int(((a == 1) & (g == 0)).sum()),
        "only_g32_correct": int(((a == 0) & (g == 1)).sum()),
        "both_wrong": int(((a == 0) & (g == 0)).sum()),
    }


def run_probes(d: Path, b: int = V.DEFAULT_B, seed: int = V.DEFAULT_SEED) -> Dict[str, Any]:
    def load(name: str) -> dict:
        p = d / name
        if not p.is_file():
            raise FileNotFoundError(f"missing saved output {p}")
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)

    tr, ec, eg = load("train_cgrpo.json"), load("eval_cgrpo.json"), load("eval_g32.json")
    if tr.get("smoke") or ec.get("smoke") or eg.get("smoke"):
        raise V.VerdictInputError("smoke results are never probe inputs")
    res = V.compute_verdict(tr["train_metrics"], ec, eg, b=b, seed=seed)
    return {
        "verdict": res["verdict"],
        "clauses": clause_report(res),
        "k_trajectory": trajectory(tr["train_metrics"]),
        "metric_sensitivity_D_pp": metric_sensitivity(ec, eg, b, seed),
        "greedy_item_agreement": disagreement(ec, eg),
        "note": "probes from saved outputs; the verdict is verdict.py's, not this script's",
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from-saved", required=True, metavar="DIR", help="directory with the saved result JSONs")
    ap.add_argument("--out", default=None)
    ap.add_argument("--bootstrap", type=int, default=V.DEFAULT_B)
    ap.add_argument("--seed", type=int, default=V.DEFAULT_SEED)
    args = ap.parse_args(argv)
    rep = run_probes(Path(args.from_saved), b=args.bootstrap, seed=args.seed)
    print(json.dumps(rep, indent=2, sort_keys=True))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
