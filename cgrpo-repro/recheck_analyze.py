"""Local analysis of the greedy re-check: per-config accuracy and truncation, the stop-token finding, paired contrasts
between configs and against our published eval and the independent ML Intern run, and the gap attribution chains.

    uv run --no-project --with pyarrow python -I cgrpo-repro/recheck_analyze.py \
        --run results/recheck/full/recheck-full --ours results/recheck/inputs/ours \
        --mli results/recheck/inputs/mli --smoke-dir results/recheck/smoke \
        --out results/recheck/full/analysis.json --summary-out cgrpo-repro/recheck_summary.json

Needs pyarrow only to read the ML Intern per-item parquet, and numpy (via verdict.py) for the bootstrap. No network,
no Modal. `--out` is the large local analysis; `--summary-out` is the compact, committed file the results page reads.

Scoring view: `full` (generation stops only on 151645, as in our eval) is the primary view for every accuracy and
contrast; `stop2` (cut at the first 151645 or 151643, as the independent re-check's default generation_config does)
is reported as a sensitivity check. All paired intervals are 95% percentile bootstrap intervals over items with the
page's B (verdict.DEFAULT_B); p-values are exact McNemar.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "upstream"))

import recheck_helpers as H  # noqa: E402
import verdict as V  # noqa: E402

VIEW = "full"
BOOT_SEED = 1
SUMMARY_SCHEMA = 1

# (id, label, base, other, subset). delta = accuracy(other) - accuracy(base). subset "all" = the 1319 test items,
# "r896" = the 896 items config R finished (test indices 0..895).
CONTRASTS: List[Tuple[str, str, str, str, str]] = [
    ("ours_to_a", "batch 4 two shards pad 151643 (our eval) vs batch 16 test order pad 151645, same prompt, rep 1.0",
     "OURS", "A", "all"),
    ("a_to_p", "prompt: our prompt (newline after Answer:) to the re-check prompt (none), rep 1.0", "A", "P", "all"),
    ("a_to_b", "repetition penalty: 1.0 to 1.05, our prompt", "A", "B", "all"),
    ("p_to_q", "repetition penalty: 1.0 to 1.05, re-check prompt", "P", "Q", "all"),
    ("b_to_q", "prompt: our prompt to the re-check prompt, rep 1.05", "B", "Q", "all"),
    ("a_to_q", "prompt and repetition penalty together", "A", "Q", "all"),
    ("p_vs_mli", "P against the independent re-check", "P", "MLI", "all"),
    ("q_vs_mli", "Q against the independent re-check", "Q", "MLI", "all"),
    ("a_vs_mli", "A against the independent re-check", "A", "MLI", "all"),
    ("ours_to_mli", "our published eval to the independent re-check (the gap)", "OURS", "MLI", "all"),
    ("r_ours_to_a", "as ours_to_a on the 896 items", "OURS", "A", "r896"),
    ("r_a_to_p", "as a_to_p on the 896 items", "A", "P", "r896"),
    ("r_p_to_q", "as p_to_q on the 896 items", "P", "Q", "r896"),
    ("r_a_to_b", "as a_to_b on the 896 items", "A", "B", "r896"),
    ("r_b_to_q", "as b_to_q on the 896 items", "B", "Q", "r896"),
    ("q_to_r", "LoRA merged (Q) to unmerged (R), re-check prompt, rep 1.05", "Q", "R", "r896"),
    ("r_to_mli", "R against the independent re-check (unexplained residual)", "R", "MLI", "r896"),
    ("r_ours_to_mli", "our published eval to the independent re-check, 896 items", "OURS", "MLI", "r896"),
    ("r_p_vs_mli", "P against the independent re-check, 896 items", "P", "MLI", "r896"),
    ("r_q_vs_mli", "Q against the independent re-check, 896 items", "Q", "MLI", "r896"),
]

# Telescoping paths from our published eval to the independent re-check on the 896 shared items. The steps are
# contrast ids; two orders because the prompt and repetition-penalty effects interact.
CHAINS: Dict[str, List[str]] = {
    "prompt_first": ["r_ours_to_a", "r_a_to_p", "r_p_to_q", "q_to_r", "r_to_mli"],
    "penalty_first": ["r_ours_to_a", "r_a_to_b", "r_b_to_q", "q_to_r", "r_to_mli"],
}


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_ours(d: Path) -> Dict[str, Dict[int, Any]]:
    """Our published greedy results, keyed by test_index (positions mapped through results_eval.json)."""
    res = json.loads((d / "eval/cgrpo/results_eval.json").read_text(encoding="utf-8"))
    hit = {int(r["test_index"]): int(r["greedy"]) for r in res["items"]}
    pos2t = {int(r["pos"]): int(r["test_index"]) for r in res["items"]}
    text = {pos2t[int(r["pos"])]: r["greedy_text"] for r in read_jsonl(d / "eval/cgrpo/outputs.jsonl")}
    trunc = {int(r["test_index"]): bool(r["greedy_trunc"]) for r in res["items"]}
    return {"hit": hit, "text": text, "trunc": trunc}


def load_mli(d: Path) -> Dict[str, Dict[int, Any]]:
    import pyarrow.parquet as pq

    rows = pq.read_table(str(d / "data/train-00000-of-00001.parquet")).to_pylist()
    return {
        "hit": {int(r["index"]): int(r["correct"]) for r in rows},
        "text": {int(r["index"]): r["completion"] for r in rows},
        "trunc": {int(r["index"]): bool(r["truncated"]) for r in rows},
    }


def restrict(m: Dict[int, Any], keys: Iterable[int]) -> Dict[int, Any]:
    ks = set(keys)
    return {k: v for k, v in m.items() if k in ks}


def run_contrast(maps: Dict[str, Dict[int, int]], base: str, other: str, subset_keys: Optional[Iterable[int]],
                 b: int, seed: int = BOOT_SEED) -> Dict[str, Any]:
    """Paired comparison of two named correctness maps, optionally restricted to a subset of test indices."""
    x, y = maps[base], maps[other]
    if subset_keys is not None:
        x, y = restrict(x, subset_keys), restrict(y, subset_keys)
    return H.paired_compare(x, y, b=b, seed=seed)


def chain_table(contrasts: Dict[str, Dict[str, Any]], steps: List[str]) -> Dict[str, Any]:
    """Step deltas of a chain plus their sum; the sum telescopes to last accuracy minus first accuracy."""
    keys = ("acc_base_pct", "acc_other_pct", "delta_pp", "delta_lo", "delta_hi", "only_base", "only_other", "mcnemar_p")
    rows = [{"id": s, **{k: contrasts[s][k] for k in keys}} for s in steps]
    return {"steps": rows, "sum_delta_pp": sum(r["delta_pp"] for r in rows),
            "start_pct": rows[0]["acc_base_pct"], "end_pct": rows[-1]["acc_other_pct"]}


def prefix_match_share(a: Dict[int, str], b: Dict[int, str], n_chars: int = 100) -> Dict[str, Any]:
    keys = sorted(set(a) & set(b))
    same = sum(1 for k in keys if a[k].strip()[:n_chars] == b[k].strip()[:n_chars])
    return {"n_common": len(keys), "n_chars": n_chars, "n_match": same, "share": (same / len(keys)) if keys else None}


def stop_token_finding(
    run_items: Dict[str, List[Dict[str, Any]]], ours: Dict[str, Any], mli: Dict[str, Any],
) -> Dict[str, Any]:
    """The 151645 / 151643 finding, from the raw generated ids."""
    per_cfg: Dict[str, Any] = {}
    for name, its in sorted(run_items.items()):
        n = len(its)
        flips = [(r["hit_full"], r["hit_stop2"]) for r in its if r["hit_full"] != r["hit_stop2"]]
        per_cfg[name] = {
            "n_items": n,
            "n_with_im_end": sum(1 for r in its if H.IM_END in r["ids"]),
            "n_with_endoftext": sum(1 for r in its if H.ENDOFTEXT in r["ids"]),
            "n_new_equals_cap": sum(1 for r in its if r["n_new"] == H.MAX_NEW_TOKENS),
            "n_no_stop": sum(1 for r in its if r["no_stop"]),
            "n_via_endoftext": sum(1 for r in its if r["via_endoftext"]),
            "n_hit_differs_full_vs_stop2": len(flips),
            "n_full_correct_stop2_wrong": sum(1 for a, b in flips if a and not b),
            "n_stop2_correct_full_wrong": sum(1 for a, b in flips if b and not a),
            "median_first_stop_pos": sorted(r["first_stop_pos"] for r in its if r["first_stop_pos"] is not None)[
                sum(1 for r in its if r["first_stop_pos"] is not None) // 2],
        }
    a = {int(r["test_index"]): r for r in run_items["A"]}
    ours_vs_a = sum(1 for k, r in a.items() if ours["trunc"][k] == bool(r["no_stop"]))
    r_items = {int(r["test_index"]): r for r in run_items["R"]} if "R" in run_items else {}
    mli_vs_r = sum(1 for k, r in r_items.items() if mli["trunc"][k] == bool(r["no_stop"]))
    return {
        "per_config": per_cfg,
        "ours_trunc_vs_a_no_stop": {"n_common": len(a), "n_agree": ours_vs_a,
                                    "ours_n_trunc": sum(1 for k in a if ours["trunc"][k]),
                                    "a_n_no_stop": sum(1 for r in a.values() if r["no_stop"])},
        "mli_trunc_vs_r_no_stop": {"n_common": len(r_items), "n_agree": mli_vs_r,
                                   "mli_n_trunc": sum(1 for k in r_items if mli["trunc"][k]),
                                   "r_n_no_stop": sum(1 for r in r_items.values() if r["no_stop"])},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--mli", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--summary-out", default=None)
    ap.add_argument("--smoke-dir", default=None, help="folder with the smoke run folders (for the cost total)")
    ap.add_argument("--boot", type=int, default=V.DEFAULT_B)
    a = ap.parse_args()
    run_dir, ours_dir, mli_dir = Path(a.run), Path(a.ours), Path(a.mli)
    ours, mli = load_ours(ours_dir), load_mli(mli_dir)

    run_items: Dict[str, List[Dict[str, Any]]] = {}
    for p in sorted(run_dir.glob("items_*.jsonl")):
        run_items[p.stem.split("_", 1)[1]] = read_jsonl(p)
    by_idx = {n: {int(r["test_index"]): r for r in its} for n, its in run_items.items()}

    maps: Dict[str, Dict[int, int]] = {"OURS": ours["hit"], "MLI": mli["hit"]}
    for n, d in by_idx.items():
        maps[n] = {k: int(r[f"hit_{VIEW}"]) for k, r in d.items()}
    r_keys = sorted(by_idx["R"]) if "R" in by_idx else []

    configs: Dict[str, Any] = {}
    spec_path = run_dir / "summary.json"
    meta = json.loads(spec_path.read_text(encoding="utf-8"))
    for n, its in sorted(run_items.items()):
        s = H.summarize_items(its)
        m, lo, hi = V.bootstrap_mean_ci([int(r[f"hit_{VIEW}"]) for r in its], b=a.boot, seed=2)
        s.update({"acc_full_ci_pct": [100 * lo, 100 * hi], "spec": meta["configs"][n]["spec"],
                  "status": meta["configs"][n]["status"]})
        if n in ("R",):
            s["note"] = "partial: first 896 items in test order, ledger cap reached"
        s["text_vs_mli_stop2"] = H.text_identity({k: r["text_stop2"] for k, r in by_idx[n].items()}, mli["text"])
        s["first100_vs_mli_stop2"] = prefix_match_share({k: r["text_stop2"] for k, r in by_idx[n].items()}, mli["text"])
        if r_keys:  # the same two measures on the 896 items every config shares, for a like-for-like ranking
            sub = {k: r["text_stop2"] for k, r in by_idx[n].items() if k in set(r_keys)}
            s["text_vs_mli_stop2_r896"] = H.text_identity(sub, mli["text"])
            s["first100_vs_mli_stop2_r896"] = prefix_match_share(sub, mli["text"])
        s["text_vs_ours_full"] = H.text_identity({k: r["text_full"] for k, r in by_idx[n].items()}, ours["text"])
        configs[n] = s

    contrasts: Dict[str, Dict[str, Any]] = {}
    for cid, label, base, other, subset in CONTRASTS:
        if (subset == "r896" and not r_keys) or base not in maps or other not in maps:
            continue
        res = run_contrast(maps, base, other, r_keys if subset == "r896" else None, a.boot)
        res.update({"label": label, "base": base, "other": other, "subset": subset})
        contrasts[cid] = res
    chains = {name: chain_table(contrasts, steps) for name, steps in CHAINS.items()
              if all(s in contrasts for s in steps)}

    # sensitivity: the same two key contrasts with the stop2 view
    maps2 = {n: {k: int(r["hit_stop2"]) for k, r in d.items()} for n, d in by_idx.items()}
    maps2.update({"OURS": ours["hit"], "MLI": mli["hit"]})
    sens_ids = ("ours_to_a", "a_to_p", "p_to_q", "q_to_r", "r_to_mli")
    sens = {cid: run_contrast(maps2, base, other, r_keys if subset == "r896" else None, a.boot)
            for cid, _, base, other, subset in CONTRASTS
            if cid in sens_ids and base in maps2 and other in maps2 and (subset == "all" or r_keys)}

    stops = stop_token_finding(run_items, ours, mli)
    ours_pub = {"n_correct": sum(ours["hit"].values()), "n": len(ours["hit"]),
                "acc_pct": 100 * sum(ours["hit"].values()) / len(ours["hit"]),
                "trunc_pct": 100 * H.share(ours["trunc"].values())}
    mli_pub = {"n_correct": sum(mli["hit"].values()), "n": len(mli["hit"]),
               "acc_pct": 100 * sum(mli["hit"].values()) / len(mli["hit"]),
               "trunc_pct": 100 * H.share(mli["trunc"].values()),
               "n_correct_r896": sum(restrict(mli["hit"], r_keys).values()), "n_r896": len(r_keys)}
    cost = {"full_usd": meta["ledger_usd"], "full_cap_usd": meta["cap_usd"], "full_status": meta["status"],
            "full_elapsed_s": meta["elapsed_s"], "smoke_usd": []}
    if a.smoke_dir:
        for p in sorted(Path(a.smoke_dir).glob("*/summary.json")):
            cost["smoke_usd"].append(json.loads(p.read_text(encoding="utf-8"))["ledger_usd"])
    cost["total_usd"] = cost["full_usd"] + sum(cost["smoke_usd"])

    result = {
        "schema": SUMMARY_SCHEMA, "view": VIEW, "boot_b": a.boot, "boot_seed": BOOT_SEED,
        "n_items": 1319, "n_items_r": len(r_keys),
        "gpu": meta.get("gpu"), "torch": meta.get("torch"), "transformers": meta.get("transformers"),
        "generation_config": meta.get("generation_config"),
        "ours_published": ours_pub, "mli_published": mli_pub, "configs": configs, "contrasts": contrasts,
        "chains": chains, "stop2_sensitivity": sens, "stop_token": stops, "cost": cost,
        "mli_protocol": json.loads((mli_dir / "summary.json").read_text(encoding="utf-8")).get("protocol"),
    }
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    if a.summary_out:
        Path(a.summary_out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print("ours", ours_pub, "\nmli", mli_pub)
    for n, s in configs.items():
        print(n, s["n_items"], f"{100 * s['acc_full']:.2f}", [round(x, 2) for x in s["acc_full_ci_pct"]],
              f"stop2 {100 * s['acc_stop2']:.2f}", f"no_stop {100 * s['trunc_no_stop']:.1f}",
              f"idtext_mli {s['text_vs_mli_stop2']['n_identical']}/{s['text_vs_mli_stop2']['n_common']}",
              f"r896 ident {s['text_vs_mli_stop2_r896']['n_identical']}/{s['text_vs_mli_stop2_r896']['n_common']} "
              f"first100 {s['first100_vs_mli_stop2_r896']['n_match']}")
    for cid, c in contrasts.items():
        print(f"{cid:14s} n={c['n_common']} {c['acc_base_pct']:.2f} -> {c['acc_other_pct']:.2f} "
              f"d={c['delta_pp']:+.2f} [{c['delta_lo']:+.2f},{c['delta_hi']:+.2f}] "
              f"disc {c['only_base']}/{c['only_other']} p={c['mcnemar_p']:.3g}")
    for name, ch in chains.items():
        print(name, f"{ch['start_pct']:.2f} -> {ch['end_pct']:.2f} sum {ch['sum_delta_pp']:+.2f}")
    print(json.dumps(stops["ours_trunc_vs_a_no_stop"]), json.dumps(stops["mli_trunc_vs_r_no_stop"]))
    print(json.dumps(cost))


if __name__ == "__main__":
    main()
