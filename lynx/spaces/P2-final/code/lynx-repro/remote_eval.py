"""train-calib-eval stage body: probes, calibration, GSM8K replay, grading, verdict (inside the container)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import exit_rule as X
import numpy as np
import protocol as P
import remote_common as R
import remote_stages as RS
import replay as RP
import verdict as V
from probe import train_probe


def _load_chunks(d: Path, keys: list[str]) -> tuple[dict[str, np.ndarray], list[Any]]:
    """Concatenate chunk files in order. `item_local` (index inside a chunk) becomes a global item index;
    other keys (including the already-global `group`) are concatenated unchanged."""
    arrs: dict[str, list[np.ndarray]] = {k: [] for k in keys}
    meta: list[Any] = []
    for f in sorted(d.glob("chunk-*.npz")):
        with np.load(f) as z:
            for k in keys:
                arrs[k].append(z[k] + len(meta) if k == "item_local" else z[k])
        meta.extend(json.loads(f.with_suffix(".json").read_text(encoding="utf-8")))
    return {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in arrs.items()}, meta


def load_build(cfg: dict[str, Any]) -> dict[str, np.ndarray]:
    subs = ["minimal"] + (["full-rest"] if cfg["subset"] == "full-rest" else [])
    parts = []
    for i, s in enumerate(subs):
        d = R.VOL / "data" / "build" / R.tag_for(s, cfg["seed"], cfg["smoke"])
        z, _ = _load_chunks(d, ["feats", "label", "is_calib", "group"])
        z["group"] = z["group"] + i * 10_000_000
        parts.append(z)
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def train_calibrate(cfg: dict[str, Any], build: dict[str, np.ndarray], rd: Path) -> dict[int, dict[str, Any]]:
    import torch

    tr = build["is_calib"] == 0
    ca = ~tr
    probes: dict[int, dict[str, Any]] = {}
    for seed in P.PROBE_SEEDS:
        pr = train_probe(build["feats"][tr], build["label"][tr], build["group"][tr], seed, device=R.default_device())
        calib_logits = pr.logits(build["feats"][ca], device=R.default_device())
        wrong = calib_logits[build["label"][ca] == 0]
        thr = X.thresholds_for_grid(wrong, cfg["c_values"])
        m0 = int(len(wrong))
        info = {"m0": m0, "n_calib_cues": int(ca.sum()), "positive_rate_calib": float(build["label"][ca].mean()),
                "k": {str(c): X.exit_k(m0, c) for c in cfg["c_values"]},
                "thr": {str(c): float(t) for c, t in thr.items()}, "epochs": len(pr.history),
                "best_val_loss": min(h["val_loss"] for h in pr.history)}  # fmt: skip
        torch.save({"state": pr.state, "mean": pr.mean, "std": pr.std, "activation": pr.activation}, rd / f"probe-seed{seed}.pt")
        np.savez(rd / f"calib-seed{seed}.npz", logits=calib_logits, labels=build["label"][ca])
        probes[seed] = {"probe": pr, "thr": thr, "info": info}
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return probes


def train_calib_eval_body(cfg: dict[str, Any], budget: R.Budget) -> dict[str, Any]:
    rd = R.run_dir(cfg["run_id"])
    build = load_build(cfg)
    probes = train_calibrate(cfg, build, rd)

    cot_dir = R.VOL / "data" / "cot" / R.tag_for("gsm8k", 0, cfg["smoke"])
    ev, rows = _load_chunks(cot_dir, ["feats", "item_local", "event", "token_idx", "exit_think_tokens"])
    n_items = len(rows)
    cot_correct = np.array([r["correct"] for r in rows])
    cot_tokens = np.array([r["tokens"] for r in rows])
    cot_too_long = np.array([r["too_long"] for r in rows])
    item_idx = ev["item_local"].astype(np.int64)

    # forced answers for every distinct exiting event over seeds and c
    exits: dict[tuple[int, float], np.ndarray] = {}
    for seed, pk in probes.items():
        lg = pk["probe"].logits(ev["feats"], device=R.default_device())
        pk["event_logits"] = lg
        for c in cfg["c_values"]:
            er = RP.first_exit_rows(item_idx, lg, pk["thr"][c], n_items)
            exits[(seed, c)] = er
    # label EVERY saved cot event (not only the exiting ones) so that falsify_lynx.py can replay any
    # alternative rule at $0 from saved data (also gives GSM8K-side calibration diagnostics)
    n_ev_all = len(item_idx)
    rows_needed = list(range(n_ev_all))
    tok = R.load_tokenizer()
    llm = R.make_llm(cfg["seed"], 0.85)
    prefixes = [
        rows[int(item_idx[r])]["prompt_ids"] + rows[int(item_idx[r])]["think_ids"][: int(ev["token_idx"][r])] for r in rows_needed
    ]
    answers = R.forced_answers(llm, tok, prefixes) if prefixes else []
    n_ev = len(item_idx)
    ex_correct = np.zeros(n_ev, dtype=bool)
    ex_ans = np.zeros(n_ev, dtype=np.int64)
    ex_cue = np.zeros(n_ev, dtype=np.int64)
    import grading as G

    for r, a in zip(rows_needed, answers, strict=True):
        gold = rows[int(item_idx[r])]["gold"]
        ex_correct[r] = bool(a["closed"] and G.is_correct(f"\\boxed{{{a['answer']}}}", gold, timeout=True))
        ex_ans[r], ex_cue[r] = a["ans_tokens"], a["cue_tokens"]

    lynx_by_seed: dict[int, dict[float, dict[str, Any]]] = {}
    for seed in probes:
        lynx_by_seed[seed] = {
            c: RP.lynx_arm(
                exits[(seed, c)], cot_correct, cot_tokens, ev["exit_think_tokens"].astype(np.int64), ex_cue, ex_ans, ex_correct
            )
            for c in cfg["c_values"]
        }

    ids = [r["id"] for r in rows]
    gold_by_id = {r["id"]: r["gold"] for r in rows}
    deer: dict[str, Any] = {"ran": False, "cap_matched": True}
    deer_repo_summary = None
    deer_stats: dict[str, dict[str, Any]] = {}
    for arm in ("cm", "repo"):
        rf = R.VOL / "data" / "deer" / (arm + ("-smoke" if cfg["smoke"] else "")) / "rows.jsonl"
        if not rf.exists():
            continue
        per = RS.grade_deer_rows(rf, tok, gold_by_id)
        cap = P.deer_think_cap(P.DEER_THINK_RATIO_CAP_MATCHED if arm == "cm" else P.DEER_THINK_RATIO_REPO)
        think = [v["think_tokens"] for v in per.values()]
        deer_stats[arm] = {
            "rows_file": str(rf.relative_to(R.VOL)), "rows_sha256": hashlib.sha256(rf.read_bytes()).hexdigest(),
            "n_rows": len(per), "think_cap_tokens": cap, "max_think_tokens": max(think, default=0),
            "n_rows_at_cap": sum(t >= cap for t in think),
        }  # fmt: skip
        if arm == "cm" and all(i in per for i in ids):
            deer = {"ran": True, "cap_matched": True, "correct": [per[i]["correct"] for i in ids],
                    "tokens": [per[i]["tokens"] for i in ids], "too_long": [per[i]["too_long"] for i in ids],
                    "trial_tokens": [per[i]["trial_tokens"] for i in ids]}  # fmt: skip
        elif arm == "repo":
            sub = [i for i in ids if i in per]

            def mean_of(key: str, sub: list[str] = sub, per: dict = per) -> float | None:
                return float(np.mean([per[i][key] for i in sub])) if sub else None

            deer_repo_summary = {
                "n": len(sub), "acc": mean_of("correct"), "mean_tokens": mean_of("tokens"),
                "mean_trial_tokens": mean_of("trial_tokens"),
            }  # fmt: skip

    per_item = {
        "ids": ids,
        "cot": {"correct": cot_correct.tolist(), "tokens": cot_tokens.tolist(), "too_long": cot_too_long.tolist()},
        "deer": deer,
        "lynx": {str(c): {"correct": a["correct"].tolist(), "tokens": a["tokens"].tolist()} for c, a in lynx_by_seed[0].items()},
    }
    verdict = V.compute_from_results(per_item)
    full_grid = sorted(cfg["c_values"]) == sorted(P.C_GRID)
    if not full_grid and verdict["verdict"] != V.INCONCLUSIVE:
        verdict.update(verdict=V.INCONCLUSIVE, rule="1", reasons=["c grid incomplete (--c subset)"])
    seeds_summary = {
        str(s): {
            str(c): {"acc": float(a["correct"].mean()), "mean_tokens": float(a["tokens"].mean()),
                     "savings_pp": V.savings_pp(a["tokens"], cot_tokens), "exit_rate": float(a["exited"].mean())}
            for c, a in arms.items()
        } for s, arms in lynx_by_seed.items()
    }  # fmt: skip
    results = {
        "protocol": cfg["protocol"], "run_id": cfg["run_id"], "attempts": cfg.get("attempt"),
        "n_items": n_items, "cot": {"acc": float(cot_correct.mean()), "mean_tokens": float(cot_tokens.mean()),
                                    "too_long": float(cot_too_long.mean())},
        "probes": {str(s): pk["info"] for s, pk in probes.items()}, "lynx_by_seed": seeds_summary,
        "deer_cap_matched": None
        if not deer["ran"]
        else {
            "acc": float(np.mean(deer["correct"])),
            "mean_tokens": float(np.mean(deer["tokens"])),
            "mean_trial_tokens": float(np.mean(deer["trial_tokens"])),
            **deer_stats["cm"],
        },
        "deer_repo_setting": None if deer_repo_summary is None else {**deer_repo_summary, **deer_stats["repo"]},
        "deer_arms_check": V.compare_deer_arms(deer_stats.get("cm"), deer_stats.get("repo")),
        "verdict": verdict,
    }  # fmt: skip
    (rd / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (rd / "per_item.json").write_text(json.dumps(per_item), encoding="utf-8")
    np.savez(
        rd / "cot_events.npz", item=item_idx, event=ev["event"], token_idx=ev["token_idx"],
        exit_think_tokens=ev["exit_think_tokens"], exit_correct=ex_correct, exit_ans_tokens=ex_ans, exit_cue_tokens=ex_cue,
        **{f"logits_seed{s}": pk["event_logits"] for s, pk in probes.items()},
    )  # fmt: skip
    return {"status": "ok", "verdict": verdict["verdict"]}
