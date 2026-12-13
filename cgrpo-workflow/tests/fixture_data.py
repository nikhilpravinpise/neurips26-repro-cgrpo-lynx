"""Synthetic stand-ins for the Seed 0 run outputs, used ONLY by tests and QA (never shipped as a result).

Writes the same files cgrpo-repro produces (per-arm outputs.jsonl, train JSONs, eval JSONs) for a tiny made-up
GSM8K-like set, so build_replay.py and the app can be exercised end to end before the real runs finish.
"""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List

import build_replay as BR

QHATS = {"2": 1.0, "4": 0.9, "8": 0.85, "16": 0.8, "32": 0.75}


def synthetic_rows(n: int) -> List[Dict[str, str]]:
    rows = []
    for i in range(n):
        a, b = 3 + i, 7 + 2 * i
        rows.append({
            "question": f"SYNTHETIC {i}: Mia has {a} boxes with {b} pencils in each box and gives away 5. "
                        "How many pencils does she have left?",
            "answer": f"Mia has {a} * {b} = <<{a}*{b}={a * b}>>{a * b} pencils.\n"
                      f"After giving away 5 she has {a * b} - 5 = <<{a * b}-5={a * b - 5}>>{a * b - 5}.\n"
                      f"#### {a * b - 5}",
        })
    return rows


def _completion(gold: int, shown: int, tag: str) -> str:
    return (f"[{tag}] Multiply the boxes by the pencils per box, then subtract the 5 given away.\n"
            f"Step 1: total pencils.\nStep 2: subtract 5.\n#### {shown}")


def write_fixture(root: Path, n_items: int = 12, seed: int = 0, with_text: bool = True) -> Dict[str, Any]:
    rng = random.Random(seed)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    rows = synthetic_rows(n_items)
    # test_index = a shuffled position into a larger "test set" so the join by test_index is exercised
    order = list(range(n_items))
    rng.shuffle(order)
    gsm = [None] * n_items
    for pos, ti in enumerate(order):
        gsm[ti] = rows[pos]
    difficulty = [rng.choice([0.97, 0.9, 0.7, 0.5, 0.3, 0.1]) for _ in range(n_items)]
    lines: Dict[str, List[str]] = {"base": [], "g32": [], "cgrpo": []}
    skill = {"base": -0.1, "g32": 0.0, "cgrpo": 0.03}
    for pos in range(n_items):
        q = gsm[order[pos]]["question"]
        gold = int(gsm[order[pos]]["answer"].split("####")[1])
        item_id = BR.make_item_id(pos, q)
        for arm in lines:
            p = min(0.99, max(0.01, difficulty[pos] + skill[arm]))
            samples, hits = [], []
            for _ in range(32):
                ok = rng.random() < p
                shown = gold if ok else gold + rng.choice([1, 2, 3, 10])
                samples.append(_completion(gold, shown, arm))
                hits.append(int(ok))
            g_ok = int(p >= 0.5)
            g_text = _completion(gold, gold if g_ok else gold + 1, arm)
            rec: Dict[str, Any] = {
                "pos": pos, "item_id": item_id, "test_index": order[pos], "gold": str(gold), "greedy": g_ok,
                "greedy_trunc": False, "ave": sum(hits) / 32, "ave_correct": hits, "n_sampled": 32,
                "n_trunc_sampled": 0,
            }
            if with_text:
                rec.update(greedy_text=g_text, samples=samples)
            lines[arm].append(json.dumps(rec, sort_keys=True))
    paths: Dict[str, Any] = {"gsm8k_rows": gsm, "n_items": n_items}
    for arm, ls in lines.items():
        p = root / f"outputs_{arm}.jsonl"
        p.write_text("\n".join(ls) + "\n", encoding="utf-8")
        paths[f"{arm}_outputs"] = p

    def train(arm: str, steps: int, run_id: str, usd: float) -> Path:
        tm = []
        for s in range(1, steps + 1):
            kg = [rng.choice([2, 32]) for _ in range(4)] if arm == "cgrpo" else [32] * 4
            tm.append({"step": s, "arm": arm, "k_generated": kg, "k_consumed": kg})
        rec = {"arm": arm, "run_id": run_id, "smoke": False, "status": "complete", "steps_done": steps,
               "final_qhats": QHATS if arm == "cgrpo" else {}, "final_delta": 0.05, "ledger_usd": usd,
               "train_metrics": tm, "upstream_sha": "u" * 40, "repo_commit": "r" * 40, "lock_sha256": "l" * 64,
               "protocol": {"eval_temperature": 1.0, "eval_top_p": 1.0, "k_max": 32, "reward_set": [1.0, 0.0, -1.0]},
               "workspace": "SHOULD-NOT-LEAK", "adapter_dir": "/vol/runs/x/adapter", "model_path": "/vol/models/x"}
        p = root / f"train_{arm}.json"
        p.write_text(json.dumps(rec), encoding="utf-8")
        return p

    paths["cgrpo_train"] = train("cgrpo", 300, "fixture-train-cgrpo", 30.0)
    paths["g32_train"] = train("g32", 300, "fixture-train-g32", 25.0)
    for arm, usd in (("base", 14.0), ("g32", 15.0), ("cgrpo", 16.0)):
        p = root / f"eval_{arm}.json"
        rec = {"arm": arm, "run_id": f"fixture-eval-{arm}", "smoke": False, "status": "complete",
               "eval_rung": "a", "ledger_usd": usd, "workspace": "SHOULD-NOT-LEAK"}
        p.write_text(json.dumps(rec), encoding="utf-8")
        paths[f"{arm}_eval"] = p
    return paths


def build_fixture_replay(root: Path, n_items: int = 12, seed: int = 0) -> Dict[str, Any]:
    f = write_fixture(root, n_items, seed)
    return BR.build_replay(
        outputs={a: f[f"{a}_outputs"] for a in BR.ARMS}, cgrpo_train=f["cgrpo_train"], g32_train=f["g32_train"],
        evals={a: f[f"{a}_eval"] for a in BR.ARMS}, n_items=n_items, gsm8k_rows=f["gsm8k_rows"],
    )


def write_seed_dir(root: Path, run_id: str, verdict: str, usd: Dict[str, float], d_pp: float = -1.0,
                   k_bar: float = 9.0) -> Path:
    """A results/<seed> folder: verdict.json plus the run records that carry the ledger (only those named in usd)."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    (root / "verdict.json").write_text(json.dumps({
        "verdict": verdict,
        "primary": {"metric": "ave", "reason": "synthetic",
                    "D": {"D_pp": d_pp, "L_D": d_pp - 0.5, "U_D": d_pp + 0.5, "n_items": 1319},
                    "k": {"k_bar": k_bar, "L_k": k_bar - 1, "U_k": k_bar + 1, "n_prompts": 200}},
        "secondary_greedy": {"verdict": "INCONCLUSIVE"},
    }), encoding="utf-8")
    for name, value in usd.items():
        (root / f"{name}.json").write_text(json.dumps({"run_id": run_id, "ledger_usd": value}), encoding="utf-8")
    return root
