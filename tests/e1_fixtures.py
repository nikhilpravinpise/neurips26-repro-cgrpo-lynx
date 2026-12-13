"""Synthetic, non-smoke results in the exact shape cgrpo_loops writes (results_train.json, results_eval.json).

Used by the build_results, check_consistency, log_trackio and package_e3 tests. Never reads results/."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

import cgrpo_protocol as P

PATTERNS = {"low": [2, 2, 2, 32], "high": [32, 32, 32, 32]}  # mean 9.5 and 32 rollouts per prompt


def _protocol(smoke: bool, seed: int, workspace: str, scale_steps: Optional[int] = None) -> dict:
    run = P.build_run_config(stage="none", smoke=smoke, run_id="fixture", seed=seed, workspace=workspace,
                             steps=scale_steps, scale_deviation=scale_steps is not None)
    return P.protocol_record(run)


def _train_record(rid: str, arm: str, pattern: List[int], smoke: bool, steps: int, workspace: str, usd: float,
                  seed: int, status: str = "complete", scale_deviation: bool = False) -> dict:
    metrics = []
    for s in range(1, steps + 1):
        step_k = pattern if arm == "cgrpo" else [32] * 4
        q = {str(k): round(0.9 + 0.001 * (s // 50), 4) for k in (2, 4, 8, 16, 32)} if arm == "cgrpo" else {}
        metrics.append({
            "step": s, "arm": arm, "k_generated": step_k, "k_consumed": step_k,
            "k_generated_mean": sum(step_k) / 4, "k_consumed_mean": sum(step_k) / 4,
            "hard_rate": 0.25 if arm == "cgrpo" else None, "avg_reward": 0.5 + 0.0001 * s, "loss": 1.0 / s,
            "loss_ema": 1.0 / s, "kl": 0.001 * s, "token_cost": 1000, "step_seconds": 60.0 + (s % 7),
            "qhats": q, "delta": 0.05, "ledger_usd": usd * s / steps,
        })
    return {
        "arm": arm, "stage": f"train-{arm}", "run_id": rid, "run_key": f"{rid}-train-{arm}", "status": status,
        "steps_done": steps, "attempts": 1, "workspace": workspace, "smoke": smoke, "ledger_usd": usd,
        "calibration_seconds": 550.0 if arm == "cgrpo" else 0.0, "final_qhats": metrics[-1]["qhats"],
        "final_delta": 0.05, "adapter_dir": f"/vol/runs/{rid}-train-{arm}/adapter", "repo_commit": "abc1234def",
        "lock_sha256": "4b0eb16968aeb298fc3da870df38b3b96ee25d59801fb4412973050b966bd348",
        "protocol": _protocol(smoke, seed, workspace, steps if scale_deviation else None), "train_metrics": metrics,
        "upstream_sha": P.UPSTREAM_SHA, "reward_set_used": [1.0, 0.0, -1.0], "final_recalibration": False,
    }


def _items(n: int, delta: float, seed: int, arm: str) -> List[dict]:
    rng = np.random.RandomState(100 + seed)
    p = rng.beta(2.0, 1.3, n)
    g32 = rng.binomial(32, p) / 32.0
    noise = rng.normal(0, 0.05, n)
    ave = g32 if arm == "g32" else np.clip(g32 + delta + noise, 0, 1)
    greedy = (np.random.RandomState(7 + seed + (arm == "g32")).rand(n) < p).astype(int)
    out = []
    for i in range(n):
        out.append({
            "item_id": f"{i:04d}-{i * 2654435761 % 16 ** 8:08x}", "pos": i, "test_index": i,
            "greedy": int(greedy[i]), "ave": float(ave[i]), "n_sampled": 32,
            "n_trunc_sampled": int(i % 17 == 0), "greedy_trunc": bool(i % 29 == 0),
        })
    return out


def _eval_record(rid: str, arm: str, delta: float, smoke: bool, n: int, usd: float, seed: int,
                 workspace: str) -> dict:
    items = _items(n, delta, seed, arm)
    aves = [it["ave"] for it in items]
    return {
        "arm": arm, "run_id": rid, "run_key": f"{rid}-eval-{arm}", "status": "complete", "smoke": smoke,
        "workspace": workspace, "n_items": n, "n_items_expected": n, "n_ave_items": n, "n_ave_expected": n,
        "ave32_mean": sum(aves) / n, "greedy_acc": sum(it["greedy"] for it in items) / n,
        "trunc_rate_sampled": sum(it["n_trunc_sampled"] for it in items) / (32 * n),
        "trunc_rate_greedy": sum(it["greedy_trunc"] for it in items) / n,
        "ledger_usd": usd, "eval_rung": "a", "protocol": _protocol(smoke, seed, workspace),
        "repo_commit": "abc1234def", "lock_sha256": "00" * 32, "items": items,
    }


def make_run(results_dir: Path, rid: str, pattern: str = "low", delta: float = 0.02, smoke: bool = False,
             steps: int = 300, n_items: int = 300, with_g32: bool = True, with_base: bool = True,
             seed: int = 0, cgrpo_status: str = "complete", scale_deviation: bool = False) -> Path:
    """Write results/<rid>/*.json. pattern low -> k-bar 9.5, high -> 32; delta is C-GRPO minus G=32 (fraction)."""
    d = results_dir / rid
    d.mkdir(parents=True, exist_ok=True)

    def dump(name: str, obj: dict) -> None:
        (d / f"{name}.json").write_text(json.dumps(obj, indent=2, sort_keys=True), encoding="utf-8")

    dump("train_cgrpo", _train_record(rid, "cgrpo", PATTERNS[pattern], smoke, steps, "W2", 30.0, seed, cgrpo_status,
                                      scale_deviation))
    dump("eval_cgrpo", _eval_record(rid, "cgrpo", delta, smoke, n_items, 15.0, seed, "W2"))
    if with_g32:
        dump("train_g32", _train_record(rid, "g32", PATTERNS["high"], smoke, steps, "W3", 25.0, seed,
                                        scale_deviation=scale_deviation))
        dump("eval_g32", _eval_record(rid, "g32", delta, smoke, n_items, 16.0, seed, "W3"))
    if with_base:
        dump("eval_base", _eval_record(rid, "base", -0.01, smoke, n_items, 14.0, seed, "W3"))
    return d


def make_volume(root: Path, rid: str, arms: Optional[Dict[str, bool]] = None, smoke: bool = False,
                capped: bool = False, steps: int = 60, n_items: int = 40) -> Path:
    """A Volume root laid out like cgrpo_loops writes it (runs/<key>/..., eval/<key>/...)."""
    arms = arms or {"cgrpo": True, "g32": True}
    for arm, present in arms.items():
        if not present:
            continue
        tk, ek = f"{rid}-train-{arm}", f"{rid}-eval-{arm}"
        rec = _train_record(rid, arm, PATTERNS["low"], smoke, steps, "W2", 30.0, 0)
        tdir = root / "runs" / tk
        adapter = tdir / ("adapter_capped" if capped else "adapter")
        adapter.mkdir(parents=True, exist_ok=True)
        (adapter / "adapter_config.json").write_text(json.dumps({
            "base_model_name_or_path": "/vol/models/models--Qwen--Qwen2.5-7B-Instruct/snapshots/abc",
            "peft_type": "LORA", "r": 16, "lora_alpha": 32, "revision": None}), encoding="utf-8")
        (adapter / "adapter_model.safetensors").write_bytes(b"\x00" * 64)
        (adapter / "README.md").write_text("peft stub\n", encoding="utf-8")
        (tdir / "results_train.json").write_text(json.dumps(rec), encoding="utf-8")
        with open(tdir / "metrics.jsonl", "w", encoding="utf-8") as f:
            for m in rec["train_metrics"]:
                f.write(json.dumps(m) + "\n")
        ev = _eval_record(rid, arm, 0.02, smoke, n_items, 15.0, 0, "W2")
        edir = root / "eval" / ek
        edir.mkdir(parents=True, exist_ok=True)
        (edir / "results_eval.json").write_text(json.dumps(ev), encoding="utf-8")
        with open(edir / "outputs.jsonl", "w", encoding="utf-8") as f:
            for it in ev["items"]:
                f.write(json.dumps(dict(it, gold="1", greedy_text="x", samples=["a"] * 32,
                                        ave_correct=[1] * 32)) + "\n")
        (root / "ledger" / tk).mkdir(parents=True, exist_ok=True)
        (root / "ledger" / tk / "c1.json").write_text(json.dumps({"cost_usd": 30.0}), encoding="utf-8")
    return root
