"""Stage bodies that run inside Modal containers (never imported by `--stage none`).

Each `*_body(cfg, ...)` returns a small status dict. `cfg` is the JSON-able dict built by
repro_lynx.py. Heavy libraries (vllm, torch, transformers, datasets) are imported inside functions.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import cues as C
import grading as G
import numpy as np
import protocol as P
import remote_common as R
import subsets as S

DEER_DIR = Path("/opt/DEER")
DEER_ANSWER_PROMPT = "\n**Final Answer**\n\\boxed"  # DEER's answer_prompt_str (trial answers)


# ---------------------------------------------------------------------------------------------
def prefetch_body(cfg: dict[str, Any]) -> dict[str, Any]:
    from huggingface_hub import snapshot_download

    R.VOL.mkdir(parents=True, exist_ok=True)
    snapshot_download(P.MODEL_ID, revision=P.MODEL_REVISION, local_dir=str(R.MODEL_DIR))
    done = {}
    for repo, rev in ((P.GSM8K_ID, P.GSM8K_REVISION), (P.MATH_ID, P.MATH_REVISION), (P.MATH500_ID, P.MATH500_REVISION)):
        snapshot_download(repo, revision=rev, repo_type="dataset", cache_dir=str(R.VOL / "hf"))
        done[repo] = rev
    (R.run_dir(cfg["run_id"]) / "prefetch.json").write_text(
        json.dumps({"model": [P.MODEL_ID, P.MODEL_REVISION], "datasets": done}, indent=2), encoding="utf-8"
    )
    return {"status": "ok"}


# ---------------------------------------------------------------------------------------------
def _math_items(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Global ordered item list (category order, train then calib) for the requested build."""
    from datasets import load_dataset

    which = cfg["subset"] if cfg["subset"] in ("minimal", "full-rest") else "minimal"
    items: list[dict[str, Any]] = []
    for cat in P.MATH_CATEGORIES:
        ds = load_dataset(P.MATH_ID, cat, split="train", revision=P.MATH_REVISION, cache_dir=str(R.VOL / "hf"))
        sel = S.draw_smoke(len(ds), cat, P.SUBSET_SEED) if cfg["smoke"] else S.draw(len(ds), cat, which, P.SUBSET_SEED)
        for split in ("train", "calib"):
            for row in sel[split]:
                gold = G.math_gold(ds[row]["solution"])
                if gold is None:
                    continue
                items.append(
                    {"id": f"{cat}-train-{row}", "cat": cat, "split": split, "problem": ds[row]["problem"], "gold": gold}
                )
    return items


def build_math_body(cfg: dict[str, Any], shard: int, budget: R.Budget) -> dict[str, Any]:
    sub = cfg["build_subset"]
    out_dir = R.VOL / "data" / "build" / R.tag_for(sub, cfg["seed"], cfg["smoke"])
    out_dir.mkdir(parents=True, exist_ok=True)
    items = _math_items({**cfg, "subset": sub})
    n_chunks = (len(items) + R.CHUNK_ITEMS - 1) // R.CHUNK_ITEMS
    mine = [c for c in range(n_chunks) if c % cfg["shards"] == shard and not (out_dir / f"chunk-{c:05d}.npz").exists()]
    if not mine:
        return {"status": "ok", "chunks_done": 0}
    tok = R.load_tokenizer()
    llm = R.make_llm(cfg["seed"], 0.70)
    hf = R.load_hf_model()
    last_s, done = 0.0, 0
    for c in mine:
        if not budget.ok(1.2 * last_s):
            return {"status": "cap_reached", "chunks_done": done}
        t0 = time.time()
        chunk = items[c * R.CHUNK_ITEMS : (c + 1) * R.CHUNK_ITEMS]
        prompts = [R.prompt_ids(tok, it["problem"]) for it in chunk]
        seeds = [cfg["seed"] * 1_000_003 + c * R.CHUNK_ITEMS + i for i in range(len(chunk))]
        outs = R.generate(llm, prompts, R.thinking_params(P.ROLLOUT_TEMPERATURE, seeds))
        meta, feats, rows = [], [], []
        prefixes, owner = [], []
        for i, (it, pid, o) in enumerate(zip(chunk, prompts, outs, strict=True)):
            think, natural = R.split_thinking(tok, o)
            ev = C.cue_events(R.pieces_of(tok, think), cfg["events"])
            meta.append(
                {
                    "id": it["id"],
                    "cat": it["cat"],
                    "split": it["split"],
                    "n_think": len(think),
                    "natural_end": natural,
                    "n_events": len(ev),
                }
            )
            if not ev:
                continue
            feats.append(R.hidden_at(hf, pid + think, [len(pid) + e.token_idx for e in ev]))
            for e in ev:
                prefixes.append(pid + think[: e.token_idx])
                owner.append((i, e))
        answers = R.forced_answers(llm, tok, prefixes)
        for (i, e), a in zip(owner, answers, strict=True):
            lab = int(a["closed"] and G.is_correct(f"\\boxed{{{a['answer']}}}", chunk[i]["gold"], timeout=True))
            rows.append(
                (
                    i,
                    e.event,
                    e.token_idx,
                    e.exit_think_tokens,
                    a["cue_tokens"] + a["ans_tokens"],
                    lab,
                    int(chunk[i]["split"] == "calib"),
                )
            )
        arr = np.array(rows, dtype=np.int32).reshape(-1, 7)
        np.savez(
            out_dir / f"chunk-{c:05d}.npz",
            feats=np.concatenate(feats) if feats else np.zeros((0, P.FEATURE_DIM), np.float32),
            item_local=arr[:, 0], event=arr[:, 1], token_idx=arr[:, 2], exit_think_tokens=arr[:, 3],
            exit_answer_tokens=arr[:, 4], label=arr[:, 5], is_calib=arr[:, 6],
            group=np.array([c * R.CHUNK_ITEMS + int(i) for i in arr[:, 0]], dtype=np.int64),
        )  # fmt: skip
        (out_dir / f"chunk-{c:05d}.json").write_text(json.dumps(meta), encoding="utf-8")
        last_s = time.time() - t0
        done += 1
    return {"status": "ok", "chunks_done": done}


# ---------------------------------------------------------------------------------------------
def _gsm8k_items(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    from datasets import load_dataset

    ds = load_dataset(P.GSM8K_ID, "main", split="test", revision=P.GSM8K_REVISION, cache_dir=str(R.VOL / "hf"))
    n = P.SMOKE["gsm8k_n"] if cfg["smoke"] else len(ds)
    return [{"id": f"gsm8k-test-{i}", "problem": ds[i]["question"], "gold": G.gsm8k_gold(ds[i]["answer"])} for i in range(n)]


def cot_eval_body(cfg: dict[str, Any], shard: int, budget: R.Budget) -> dict[str, Any]:
    out_dir = R.VOL / "data" / "cot" / R.tag_for("gsm8k", 0, cfg["smoke"])
    out_dir.mkdir(parents=True, exist_ok=True)
    items = _gsm8k_items(cfg)
    chunk_n = 200
    n_chunks = (len(items) + chunk_n - 1) // chunk_n
    mine = [c for c in range(n_chunks) if c % cfg["shards"] == shard and not (out_dir / f"chunk-{c:05d}.npz").exists()]
    if not mine:
        return {"status": "ok", "chunks_done": 0}
    tok = R.load_tokenizer()
    llm = R.make_llm(cfg["seed"], 0.70)
    hf = R.load_hf_model()
    ins_ids = list(tok.encode(P.NATURAL_END_INSERT, add_special_tokens=False))
    last_s, done = 0.0, 0
    for c in mine:
        if not budget.ok(1.2 * last_s):
            return {"status": "cap_reached", "chunks_done": done}
        t0 = time.time()
        chunk = items[c * chunk_n : (c + 1) * chunk_n]
        prompts = [R.prompt_ids(tok, it["problem"]) for it in chunk]
        outs = R.generate(llm, prompts, R.thinking_params(P.EVAL_TEMPERATURE, None))
        thinks = [R.split_thinking(tok, o) for o in outs]
        ans_prompts = [p + t + ins_ids for p, (t, _) in zip(prompts, thinks, strict=True)]
        sps = [R.SamplingSpec(0.0, max(1, P.TOTAL_CAP - len(t) - len(ins_ids))) for t, _ in thinks]
        ans_outs = R.generate(llm, ans_prompts, sps)
        rows, feats, ev_rows = [], [], []
        for i, (it, pid, (think, natural), ao) in enumerate(zip(chunk, prompts, thinks, ans_outs, strict=True)):
            a_ids = [int(x) for x in ao.outputs[0].token_ids]
            think_text = "".join(R.pieces_of(tok, think))
            answer_text = tok.decode(a_ids)
            full_text = think_text + P.NATURAL_END_INSERT + answer_text
            correct, has_box = G.grade_response(full_text, it["gold"], timeout=True)
            rows.append({
                "id": it["id"], "gold": it["gold"], "natural_end": natural, "n_think": len(think),
                "tokens": len(think) + len(ins_ids) + len(a_ids), "correct": bool(correct),
                "too_long": not has_box, "think_text": think_text, "answer_text": answer_text,
                "text_len": len(full_text),
            })  # fmt: skip
            ev = C.cue_events(R.pieces_of(tok, think), cfg["events"])
            if ev:
                feats.append(R.hidden_at(hf, pid + think, [len(pid) + e.token_idx for e in ev]))
            for e in ev:
                ev_rows.append((i, e.event, e.token_idx, e.exit_think_tokens))
            rows[-1]["think_ids"] = think
            rows[-1]["prompt_ids"] = pid
        arr = np.array(ev_rows, dtype=np.int32).reshape(-1, 4)
        np.savez(
            out_dir / f"chunk-{c:05d}.npz",
            feats=np.concatenate(feats) if feats else np.zeros((0, P.FEATURE_DIM), np.float32),
            item_local=arr[:, 0], event=arr[:, 1], token_idx=arr[:, 2], exit_think_tokens=arr[:, 3],
        )  # fmt: skip
        (out_dir / f"chunk-{c:05d}.json").write_text(json.dumps(rows), encoding="utf-8")
        last_s = time.time() - t0
        done += 1
    return {"status": "ok", "chunks_done": done}


# ---------------------------------------------------------------------------------------------
def deer_eval_body(cfg: dict[str, Any], arm: str, budget: R.Budget) -> dict[str, Any]:
    """Run the patched DEER script (separate image). arm: 'cm' (think_ratio 0.98) or 'repo' (0.6)."""
    ratio = P.DEER_THINK_RATIO_CAP_MATCHED if arm == "cm" else P.DEER_THINK_RATIO_REPO
    out_root = R.VOL / "data" / "deer" / (arm + ("-smoke" if cfg["smoke"] else ""))
    rows_file = out_root / "rows.jsonl"
    if rows_file.exists():
        return {"status": "ok", "skipped": True}
    items = _gsm8k_items(cfg)
    data_dir = Path("/tmp/deer_data/gsm8k")
    data_dir.mkdir(parents=True, exist_ok=True)
    with open(data_dir / "test.jsonl", "w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps({"problem": it["problem"], "answer": it["gold"], "id": it["id"]}) + "\n")
    cmd = [
        sys.executable, str(DEER_DIR / "vllm-deer.py"),
        "--model_name_or_path", str(R.MODEL_DIR), "--dataset_dir", "/tmp/deer_data", "--output_path", str(out_root),
        "--dataset", "gsm8k", "--threshold", str(P.DEER_THRESHOLD), "--max_generated_tokens", str(P.TOTAL_CAP),
        "--policy", P.DEER_POLICY, "--think_ratio", str(ratio), "--batch_size", "2000", "--dtype", "bfloat16",
        "--gpu-memory-utilization", "0.9", "--points", str(P.DEER_POINTS), "--max_judge_steps", str(P.DEER_MAX_JUDGE_STEPS),
        "--prob_check_max_tokens", str(P.DEER_PROB_CHECK_MAX_TOKENS), "--temperature", str(P.DEER_TEMPERATURE),
    ]  # fmt: skip
    env = {**os.environ, "CUDA_VISIBLE_DEVICES": "0"}
    try:
        subprocess.run(cmd, check=True, env=env, timeout=max(60.0, budget.seconds - budget.elapsed()))
    except subprocess.TimeoutExpired:
        return {"status": "cap_reached"}
    produced = sorted(out_root.glob("*/gsm8k/*.jsonl"))
    if len(produced) != 1:
        raise RuntimeError(f"expected one DEER output file, found {produced}")
    rows_file.write_text(produced[0].read_text(encoding="utf-8"), encoding="utf-8")
    # which DEER output (its name encodes ratio and length) became this arm, and the ratio we asked for
    (out_root / "meta.json").write_text(
        json.dumps(
            {"arm": arm, "think_ratio": ratio, "think_cap_tokens": P.deer_think_cap(ratio), "deer_output": produced[0].name}
        ),
        encoding="utf-8",
    )
    return {"status": "ok", "rows": sum(1 for _ in open(rows_file, encoding="utf-8"))}


def grade_deer_rows(rows_file: Path, tok, gold_by_id: dict[str, str]) -> dict[str, dict[str, Any]]:
    """Per-item DEER results from saved text. Error rows count wrong. Tokens = one tokenizer over the saved
    text plus every trial answer (inserted answer prompt + generated trial tokens)."""
    per: dict[str, dict[str, Any]] = {}
    ap_tokens = len(tok.encode(DEER_ANSWER_PROMPT, add_special_tokens=False))
    for line in open(rows_file, encoding="utf-8"):
        r = json.loads(line)
        text = r["generated_responses"][0]
        trials = r.get("trial_answers", [])
        trial_tokens = sum(ap_tokens + int(t["n_tokens"]) for t in trials)
        is_err = r.get("final_state") == "error"
        correct, has_box = G.grade_response(text, gold_by_id[r["id"]], timeout=True)
        per[r["id"]] = {
            "correct": (not is_err) and correct,
            "tokens": len(tok.encode(text, add_special_tokens=False)) + trial_tokens,
            "trial_tokens": trial_tokens, "n_trials": len(trials), "too_long": not has_box, "error": is_err,
            "think_tokens": len(tok.encode(text.split(P.THINK_END, 1)[0], add_special_tokens=False)),
        }  # fmt: skip
    return per
