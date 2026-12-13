#!/usr/bin/env python3
"""Turn saved C-GRPO run outputs into the replay files the workflow app reads ($0, CPU, no network
unless the GSM8K questions have to be fetched).

Inputs (all produced by cgrpo-repro, nothing is generated here):
  per arm (base, g32, cgrpo)  outputs.jsonl   one line per eval item with greedy_text, samples, ave_correct ...
                              (written by cgrpo_loops.merge_eval to <volume>/eval/<eval_key>/outputs.jsonl;
                              NOT the verdict-input results_eval.json, which drops all text)
  per arm (optional)          results_eval.json   run record + aggregates (ledger_usd, status)
  C-GRPO and G=32 training    train_cgrpo.json / train_g32.json   per-step k logs, final_qhats, ledger_usd

Output: replay.json (meta + items), replay.jsonl (items only, one per line).

Fail-closed: every arm must contain exactly positions 0..N-1 with identical item ids, the GSM8K question
fetched for each test_index must hash to the saved item id, and correctness recomputed from the saved text
with the eval's own expression must equal the saved flags. Only allowlisted fields are copied.

The conformal budget is a replay of the training stopping rule (cgrpo_loops.train_arm + upstream
train.choose_k_and_sets) on the C-GRPO policy's 32 saved eval samples with the final calibrated qhats.
It is NOT measured training spend: training sampled at T=0.7 / top_p 0.9, eval at T=1.0 (labelled in the app).

Usage:
  python build_replay.py --base-outputs B.jsonl --g32-outputs G.jsonl --cgrpo-outputs C.jsonl \
      --cgrpo-train train_cgrpo.json --g32-train train_g32.json \
      [--base-eval ..] [--g32-eval ..] [--cgrpo-eval ..] [--n-items 200] [--out-dir .]
      [--seed-dir ../results/seed0 --seed-dir ../results/seed1]   # one verdict + ledger row per seed
  python build_replay.py --add-seeds replay.json --seed-dir ../results/seed0 --seed-dir ../results/seed1
      # adds the per-seed verdict and cost summary to an existing replay.json (items are not touched)
  python build_replay.py --smoke-sample --results-dir ../results   # writes replay.sample.json

The per-item outputs (completions, samples) come from one run only; every other seed contributes its verdict.json
and the ledger_usd of its four verdict-input run records (train_cgrpo, train_g32, eval_cgrpo, eval_g32). The
base-model eval ledger (eval_base), when present, is recorded separately and is not part of the cost per verdict.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tempfile
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

HERE = Path(__file__).resolve().parent
DEFAULT_REPRO_DIR = HERE.parent / "cgrpo-repro"

SCHEMA = "cgrpo-workflow-replay/1"
DATASET_NAME = "openai/gsm8k"
DATASET_REVISION = "740312add88f781978c0658806c59bc2815b9866"
ARMS = ("base", "g32", "cgrpo")
ARM_LABELS = {
    "base": "Base (Qwen2.5-7B-Instruct, no training)",
    "g32": "Static GRPO (G=32)",
    "cgrpo": "C-GRPO (conformal rollout budget)",
}
EVAL_AVE_K = 32
N_ITEMS_DEFAULT = 200
REPLAY_LABEL = "Replay of saved Modal outputs"
SMOKE_LABEL = "Smoke data, illustrative"
STOP_RULE_NOTE = (
    "The stopping rule of the C-GRPO training loop is replayed on the 32 saved eval samples (T=1.0) of the "
    "C-GRPO policy with the final calibrated qhats (step-250 recalibration; the final-step recalibration is "
    "skipped). Training sampled at T=0.7, top_p 0.9, so this shows what the rule would spend on this prompt. "
    "It is not measured training spend."
)
TOKENS_PROXY = "proxy: ceil(characters / 4) (the eval keeps text, not token ids)"

# Fields copied from a saved run record into meta.sources (allowlist: no workspace, paths or model_path).
SOURCE_FIELDS = ("run_id", "status", "smoke", "upstream_sha", "repo_commit", "lock_sha256", "eval_rung", "steps_done")


class ReplayError(ValueError):
    """The saved outputs do not satisfy the replay contract (the build fails closed)."""


# --------------------------------------------------------------------------------------
# upstream helpers (importable without torch)
# --------------------------------------------------------------------------------------
class Repro:
    """Handles on the cgrpo-repro modules the replay reuses so that nothing is re-implemented."""

    def __init__(self, repro_dir: Path = DEFAULT_REPRO_DIR):
        repro_dir = Path(repro_dir).resolve()
        for p in (repro_dir, repro_dir / "upstream"):
            if not p.is_dir():
                raise ReplayError(f"cgrpo-repro directory not found: {p}")
            if str(p) not in sys.path:
                sys.path.insert(0, str(p))
        import cgrpo_reward  # cgrpo-repro/cgrpo_reward.py
        import conformal  # upstream/conformal.py (numpy only)
        import verdict  # cgrpo-repro/verdict.py (numpy only)
        import verifier  # upstream/verifier.py (stdlib only)

        self.conformal, self.verdict, self.verifier, self.reward = conformal, verdict, verifier, cgrpo_reward
        self.conformal.set_conformal_seed(0)  # tie order inside the APS set never changes its size; pinned anyway

    def canon(self, text: Optional[str]) -> str:
        return self.verifier.canonicalize_answer(text or "", DATASET_NAME)

    def is_correct(self, completion: str, gold_canon: str) -> int:
        """The eval's own expression (cgrpo_loops.eval_shard)."""
        return int(self.verifier.verify_answer(f"#### {self.canon(completion)}", f"#### {gold_canon}", DATASET_NAME))

    def reward_for(self, completion: str, correct: int) -> float:
        """Binary reward {1, 0, -1}: the degenerate rule of cgrpo_reward.binary_reward, else correctness."""
        return -1.0 if self.reward.is_degenerate(completion) else float(correct)


def item_hash(question: str) -> str:
    """cgrpo_loops.item_id_for: sha1 of the question, first 12 hex chars."""
    return hashlib.sha1(question.encode("utf-8")).hexdigest()[:12]


def make_item_id(pos: int, question: str) -> str:
    """cgrpo_loops.make_item_id."""
    return f"{pos:04d}-{item_hash(question)[:8]}"


# --------------------------------------------------------------------------------------
# tokens
# --------------------------------------------------------------------------------------
def make_token_counter(tokenizer: Optional[str]) -> tuple[Callable[[str], int], str]:
    """Return (counter, source label). Default is a labelled proxy; pass a HF tokenizer id for exact counts."""
    if not tokenizer:
        return (lambda t: math.ceil(len(t) / 4) if t else 0), TOKENS_PROXY
    from tokenizers import Tokenizer  # optional dependency, only for exact counts

    tk = Tokenizer.from_pretrained(tokenizer)
    return (lambda t: len(tk.encode(t or "", add_special_tokens=False).ids)), f"tokenizer: {tokenizer}"


# --------------------------------------------------------------------------------------
# GSM8K questions
# --------------------------------------------------------------------------------------
def load_gsm8k_test(path: Optional[Path] = None) -> List[Dict[str, str]]:
    """GSM8K test rows [{question, answer}] in dataset order. `path` is a JSON list or JSONL; without it the rows
    are fetched from the Hub datasets-server (it cannot pin a revision; item hashes are checked against the saved
    item ids, which fails closed on any difference) and cached in the system temp directory."""
    if path is None:
        cache = Path(tempfile.gettempdir()) / f"gsm8k_test_{DATASET_REVISION[:8]}.json"
        if cache.is_file():
            path = cache
        else:
            rows: List[Dict[str, str]] = []
            offset = 0
            while True:
                url = (
                    "https://datasets-server.huggingface.co/rows?dataset=openai/gsm8k&config=main&split=test"
                    f"&offset={offset}&length=100"
                )
                with urllib.request.urlopen(url, timeout=60) as r:  # noqa: S310 (fixed https URL)
                    page = json.load(r)
                rows += [{"question": x["row"]["question"], "answer": x["row"]["answer"]} for x in page["rows"]]
                offset += 100
                if offset >= page["num_rows_total"]:
                    break
            cache.write_text(json.dumps(rows), encoding="utf-8")
            path = cache
    text = Path(path).read_text(encoding="utf-8").strip()
    if text.startswith("["):
        rows = json.loads(text)
    else:
        rows = [json.loads(ln) for ln in text.splitlines() if ln.strip()]
    for r in rows:
        if "question" not in r or "answer" not in r:
            raise ReplayError("GSM8K rows need 'question' and 'answer'")
    return rows


# --------------------------------------------------------------------------------------
# reading run outputs
# --------------------------------------------------------------------------------------
def read_records(path: Path) -> List[Dict[str, Any]]:
    text = Path(path).read_text(encoding="utf-8").strip()
    if not text:
        return []
    if text.startswith("["):
        return json.loads(text)
    return [json.loads(ln) for ln in text.splitlines() if ln.strip()]


def read_json(path: Optional[Path]) -> Optional[Dict[str, Any]]:
    return json.loads(Path(path).read_text(encoding="utf-8")) if path else None


def source_record(rec: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if rec is None:
        return None
    out = {k: rec[k] for k in SOURCE_FIELDS if k in rec}
    if "ledger_usd" in rec:
        out["ledger_usd"] = rec["ledger_usd"]
    return out


def arm_items(path: Path, n_items: int, arm: str) -> Dict[int, Dict[str, Any]]:
    by_pos: Dict[int, Dict[str, Any]] = {}
    for r in read_records(path):
        pos = int(r["pos"])
        if pos in by_pos:
            raise ReplayError(f"{arm}: duplicate pos {pos}")
        by_pos[pos] = r
    missing = [p for p in range(n_items) if p not in by_pos]
    if missing:
        more = "..." if len(missing) > 5 else ""
        raise ReplayError(f"{arm}: missing positions {missing[:5]}{more} of 0..{n_items - 1}")
    return {p: by_pos[p] for p in range(n_items)}


# --------------------------------------------------------------------------------------
# the stopping rule (replay of cgrpo_loops.train_arm + upstream train.choose_k_and_sets)
# --------------------------------------------------------------------------------------
def stop_rule(
    repro: Repro, answers: Sequence[str], qhats: Dict[int, float], k_values: Sequence[int],
) -> Dict[str, Any]:
    """k_generated is 2 unless the k=2 conformal set is not a singleton (then k_max); k_consumed is the first k in
    the grid whose conformal set over the first k answers has size 1, else k_max. Same rule as training."""
    cf = repro.conformal
    ks = sorted(int(k) for k in k_values)
    k_max = max(ks)
    if len(answers) < k_max:
        raise ReplayError(f"stopping rule needs {k_max} samples, got {len(answers)}")
    c2 = cf.conformal_set_from_freqs(cf.answer_freqs(list(answers[:2])), 2, qhats[2])
    k_generated = k_max if len(c2) != 1 else 2
    avail = list(answers[:k_generated])
    trace: List[Dict[str, Any]] = []
    k_consumed = k_max
    for k in ks:
        if k > len(avail):
            break
        freqs = cf.answer_freqs(avail[:k])
        ck = cf.conformal_set_from_freqs(freqs, k, qhats[k])
        stop = len(ck) == 1
        trace.append({
            "k": k, "qhat": qhats[k], "distinct": len(freqs), "set_size": len(ck),
            "top_answer": freqs.most_common(1)[0][0] if freqs else "", "stop": stop,
        })
        if stop:
            k_consumed = k
            break
    return {
        "k_generated": k_generated, "k_consumed": k_consumed, "trace": trace,
        "saved_vs_static": 1.0 - k_consumed / k_max,
    }


def parse_qhats(rec: Dict[str, Any]) -> Dict[int, float]:
    q = {int(k): float(v) for k, v in (rec.get("final_qhats") or {}).items()}
    if not q:
        raise ReplayError("the C-GRPO train record has no final_qhats")
    return q


# --------------------------------------------------------------------------------------
# training summary and cost
# --------------------------------------------------------------------------------------
def training_summary(repro: Repro, rec: Dict[str, Any]) -> Dict[str, Any]:
    tm = rec.get("train_metrics") or []
    per_prompt = [float(x) for m in tm for x in m["k_generated"]]
    out: Dict[str, Any] = {
        "arm": rec.get("arm"), "steps_logged": len(tm), "steps_done": rec.get("steps_done"),
        "k_generated_mean_all_steps": (sum(per_prompt) / len(per_prompt)) if per_prompt else None,
        "final_delta": rec.get("final_delta"), "k_bar_window": None,
        "k_bar_window_note": None,
    }
    window, n_steps = repro.verdict.window_per_prompt(tm)
    lo, hi = repro.verdict.WINDOW
    if n_steps == hi - lo + 1:
        stats = repro.verdict.k_bar_stats(window)
        out["k_bar_window"] = {k: stats[k] for k in ("k_bar", "L_k", "U_k", "n_prompts")}
    else:
        out["k_bar_window_note"] = f"steps {lo}-{hi} not fully logged ({n_steps} of {hi - lo + 1} steps found)"
    return out


# Cost per verdict is the four runs the verdict is computed from. The base-model eval is reported next to it
# and is not part of the verdict (the results page defines it the same way).
VERDICT_STAGES = ("train_cgrpo", "train_g32", "eval_g32", "eval_cgrpo")
BASE_EVAL_STAGE = "eval_base"
COST_NOTE = ("Cost per verdict = sum of the run ledgers (Modal GPU seconds x rate) of the four runs the verdict is "
             "computed from: train and eval of static GRPO (G=32) and of C-GRPO. The base-model eval is listed "
             "separately and is not part of the verdict.")


def cost_block(sources: Dict[str, Optional[Dict[str, Any]]]) -> Dict[str, Any]:
    wanted = [*VERDICT_STAGES, BASE_EVAL_STAGE]
    ledgers = {k: float(sources[k]["ledger_usd"]) for k in wanted if sources.get(k) and "ledger_usd" in sources[k]}
    missing = [k for k in VERDICT_STAGES if k not in ledgers]
    total = sum(v for k, v in ledgers.items() if k in VERDICT_STAGES)
    return {
        "ledger_usd": ledgers, "missing_ledgers": missing, "total_usd": total, "verdicts": 1,
        "usd_per_verdict": total if not missing else None,
        "base_eval_usd": ledgers.get(BASE_EVAL_STAGE),
        "note": COST_NOTE + (" Partial while a ledger is missing." if missing else ""),
    }


SEED_LEDGER_FILES = (*VERDICT_STAGES, BASE_EVAL_STAGE)


def seed_summary(seed_dir: Path) -> Dict[str, Any]:
    """Verdict, CI and cost of one seed from its saved records (<seed_dir>/verdict.json and the run records).

    cost_usd is the sum of the ledger_usd of the four verdict-input runs (same definition for every seed); the
    base-model eval ledger, when the folder has one, is kept apart as base_eval_usd and is not in cost_usd."""
    seed_dir = Path(seed_dir)
    verdict = read_json(seed_dir / "verdict.json")
    prim = verdict["primary"]
    ledgers: Dict[str, float] = {}
    run_id = None
    for name in SEED_LEDGER_FILES:
        f = seed_dir / f"{name}.json"
        if not f.is_file():
            continue
        rec = read_json(f)
        ledgers[name] = float(rec["ledger_usd"])
        run_id = run_id or rec.get("run_id")
    absent = [k for k in VERDICT_STAGES if k not in ledgers]
    if absent:
        raise ReplayError(f"{seed_dir}: no run record for {', '.join(absent)}, cannot total the cost per verdict")
    digits = "".join(ch for ch in str(run_id) if ch.isdigit())
    return {
        "run_id": run_id, "label": f"Seed {digits}" if digits else str(run_id),
        "verdict": verdict["verdict"], "metric": prim["metric"], "reason": prim["reason"],
        "D_pp": prim["D"]["D_pp"], "L_D": prim["D"]["L_D"], "U_D": prim["D"]["U_D"], "n_items": prim["D"]["n_items"],
        "k_bar": prim["k"]["k_bar"], "L_k": prim["k"]["L_k"], "U_k": prim["k"]["U_k"],
        "greedy_verdict": (verdict.get("secondary_greedy") or {}).get("verdict"),
        "ledger_usd": ledgers, "n_ledgers": len(VERDICT_STAGES),
        "cost_usd": sum(ledgers[k] for k in VERDICT_STAGES), "base_eval_usd": ledgers.get(BASE_EVAL_STAGE),
    }


def add_seed_summaries(replay: Dict[str, Any], seed_dirs: Sequence[Path]) -> Dict[str, Any]:
    """Record every seed's verdict and cost in replay['meta'] (items are not touched)."""
    seeds = [seed_summary(d) for d in seed_dirs]
    ids = [sd["run_id"] for sd in seeds]
    if len(set(ids)) != len(ids):
        raise ReplayError(f"seed folders repeat a run id: {ids}")
    meta = replay["meta"]
    own = (meta.get("sources", {}).get("train_cgrpo") or {}).get("run_id")
    if own is not None and own not in ids:
        raise ReplayError(f"the replay's own run {own!r} is not among the seed folders {ids}")
    total = sum(sd["cost_usd"] for sd in seeds)
    meta["seeds"] = seeds
    meta["cost_seeds"] = {"verdicts": len(seeds), "total_usd": total, "usd_per_verdict": total / len(seeds)}
    if meta.get("sources"):
        meta["cost"] = cost_block(meta["sources"])  # same definition as the per-seed totals
    meta["per_item_run"] = own
    return replay


# --------------------------------------------------------------------------------------
# the build
# --------------------------------------------------------------------------------------
def arm_record(
    repro: Repro, raw: Dict[str, Any], gold_canon: str, count_tokens: Callable[[str], int], arm: str, pos: int,
) -> Dict[str, Any]:
    text = raw.get("greedy_text")
    if text is None:
        raise ReplayError(f"{arm} pos {pos}: no greedy_text (use outputs.jsonl, not results_eval.json)")
    correct = repro.is_correct(text, gold_canon)
    if int(raw["greedy"]) != correct:
        raise ReplayError(f"{arm} pos {pos}: saved greedy={raw['greedy']} but the saved text scores {correct}")
    samples = raw.get("samples")
    rec: Dict[str, Any] = {
        "completion": text, "answer": repro.canon(text), "correct": correct,
        "reward": repro.reward_for(text, correct), "tokens": count_tokens(text),
        "truncated": raw.get("greedy_trunc"), "ave": raw.get("ave"), "n_sampled": raw.get("n_sampled"),
        "n_trunc_sampled": raw.get("n_trunc_sampled"),
    }
    if samples is not None:
        if len(samples) != EVAL_AVE_K:
            raise ReplayError(f"{arm} pos {pos}: expected {EVAL_AVE_K} samples, got {len(samples)}")
        hits = [repro.is_correct(s, gold_canon) for s in samples]
        if raw.get("ave_correct") is not None and [int(h) for h in raw["ave_correct"]] != hits:
            raise ReplayError(f"{arm} pos {pos}: saved ave_correct differs from the saved sample text")
        rec["sample_tokens"] = [count_tokens(s) for s in samples]
        rec["n_correct_sampled"] = sum(hits)
        rec["_answers"] = [repro.canon(s) for s in samples]
    return rec


def build_replay(
    *,
    outputs: Dict[str, Path],
    cgrpo_train: Path,
    g32_train: Optional[Path] = None,
    evals: Optional[Dict[str, Path]] = None,
    n_items: int = N_ITEMS_DEFAULT,
    gsm8k_rows: Optional[List[Dict[str, str]]] = None,
    repro_dir: Path = DEFAULT_REPRO_DIR,
    tokenizer: Optional[str] = None,
    seed_dirs: Optional[Sequence[Path]] = None,
) -> Dict[str, Any]:
    repro = Repro(repro_dir)
    count_tokens, tokens_source = make_token_counter(tokenizer)
    rows = gsm8k_rows if gsm8k_rows is not None else load_gsm8k_test()
    evals = evals or {}

    train_c = read_json(cgrpo_train)
    train_g = read_json(g32_train)
    qhats = parse_qhats(train_c)
    k_values = sorted(qhats)
    if sorted(k_values) != [2, 4, 8, 16, 32]:
        raise ReplayError(f"unexpected k grid {k_values}")
    smoke = bool(train_c.get("smoke"))

    raw: Dict[str, Dict[int, Dict[str, Any]]] = {a: arm_items(outputs[a], n_items, a) for a in ARMS}
    items: List[Dict[str, Any]] = []
    for pos in range(n_items):
        ids = {a: raw[a][pos]["item_id"] for a in ARMS}
        if len(set(ids.values())) != 1:
            raise ReplayError(f"pos {pos}: item ids differ across arms {ids}")
        ref = raw["cgrpo"][pos]
        ti = ref["test_index"]
        if ti is None or not 0 <= int(ti) < len(rows):
            raise ReplayError(f"pos {pos}: test_index {ti!r} outside the GSM8K test set")
        question = rows[int(ti)]["question"]
        if make_item_id(pos, question) != ids["cgrpo"]:
            got = make_item_id(pos, question)
            raise ReplayError(f"pos {pos}: GSM8K question {ti} hashes to {got}, saved item id is {ids['cgrpo']}")
        gold_canon = repro.canon(rows[int(ti)]["answer"])
        if raw["cgrpo"][pos].get("gold") not in (None, gold_canon):
            raise ReplayError(f"pos {pos}: saved gold {raw['cgrpo'][pos].get('gold')!r} != dataset gold {gold_canon!r}")
        arms = {a: arm_record(repro, raw[a][pos], gold_canon, count_tokens, a, pos) for a in ARMS}
        answers = arms["cgrpo"].pop("_answers", None)
        for a in ("base", "g32"):
            arms[a].pop("_answers", None)
        budget = None
        if answers is not None:
            budget = stop_rule(repro, answers, qhats, k_values)
            tok = arms["cgrpo"]["sample_tokens"]
            budget["tokens_used"] = sum(tok[: budget["k_consumed"]])
            budget["tokens_static"] = sum(arms["g32"].get("sample_tokens") or [])
            budget["sample_answers"] = answers
        items.append({
            "pos": pos, "item_id": ids["cgrpo"], "test_index": int(ti), "question": question,
            "gold": gold_canon, "arms": arms, "budget": budget,
        })

    sources = {
        "train_cgrpo": source_record(train_c), "train_g32": source_record(train_g),
        **{f"eval_{a}": source_record(read_json(evals.get(a))) for a in ARMS},
    }
    pins = (train_c.get("protocol") or {})
    meta = {
        "schema": SCHEMA, "label": REPLAY_LABEL + (" (" + SMOKE_LABEL.lower() + ")" if smoke else ""),
        "illustrative": smoke, "n_items": n_items,
        "gsm8k": {"dataset": DATASET_NAME, "revision": DATASET_REVISION, "split": "test"},
        "arms": {a: {"label": ARM_LABELS[a], "available": True} for a in ARMS},
        "protocol": {k: pins.get(k) for k in (
            "eval_temperature", "eval_top_p", "eval_max_new_tokens", "eval_ave_k", "train_temperature",
            "train_top_p", "k_max", "reward_set", "epsilon", "delta_mode") if k in pins},
        "qhats": {str(k): qhats[k] for k in k_values}, "delta": train_c.get("final_delta"),
        "k_values": k_values, "stop_rule_note": STOP_RULE_NOTE, "tokens_source": tokens_source,
        "sources": sources, "training": {"cgrpo": training_summary(repro, train_c)},
        "cost": cost_block(sources),
    }
    if train_g:
        meta["training"]["g32"] = training_summary(repro, train_g)
    replay = {"meta": meta, "items": items}
    if seed_dirs:
        add_seed_summaries(replay, seed_dirs)
    return replay


# --------------------------------------------------------------------------------------
# smoke sample: only fields the smoke runs really saved (no completion text, no G=32 eval)
# --------------------------------------------------------------------------------------
def build_smoke_sample(
    results_dir: Path, gsm8k_rows: Optional[List[Dict[str, str]]], repro_dir: Path,
) -> Dict[str, Any]:
    repro = Repro(repro_dir)
    rows = gsm8k_rows if gsm8k_rows is not None else load_gsm8k_test()
    rd = Path(results_dir)
    base = read_json(rd / "t1-w3-01" / "eval_base.json")
    cg = read_json(rd / "t1-w3-01" / "eval_cgrpo.json")
    train_c = read_json(rd / "t1-w3-01" / "train_cgrpo.json")
    train_g = read_json(rd / "t1b-w3-01" / "train_g32.json")
    for name, rec in (("eval_base", base), ("eval_cgrpo", cg), ("train_cgrpo", train_c), ("train_g32", train_g)):
        if not rec.get("smoke"):
            raise ReplayError(f"{name} is not a smoke record; refusing to label it illustrative")
    bi = {r["pos"]: r for r in base["items"]}
    ci = {r["pos"]: r for r in cg["items"]}
    if set(bi) != set(ci) or [bi[p]["item_id"] for p in sorted(bi)] != [ci[p]["item_id"] for p in sorted(ci)]:
        raise ReplayError("smoke base and C-GRPO evals do not cover the same items")
    qhats = parse_qhats(train_c)
    items = []
    for pos in sorted(ci):
        r = ci[pos]
        ti = int(r["test_index"])
        question = rows[ti]["question"]
        if make_item_id(pos, question) != r["item_id"]:
            raise ReplayError(f"pos {pos}: question hash mismatch")
        arms = {}
        for a, src in (("base", bi[pos]), ("cgrpo", r)):
            arms[a] = {"correct": int(src["greedy"]), "ave": src["ave"], "completion": None, "answer": None,
                       "reward": None, "tokens": None, "truncated": src.get("greedy_trunc")}
        items.append({"pos": pos, "item_id": r["item_id"], "test_index": ti, "question": question,
                      "gold": repro.canon(rows[ti]["answer"]), "arms": arms, "budget": None})
    sources = {"train_cgrpo": source_record(train_c), "train_g32": source_record(train_g),
               "eval_base": source_record(base), "eval_cgrpo": source_record(cg), "eval_g32": None}
    pins = train_c.get("protocol") or {}
    meta = {
        "schema": SCHEMA, "label": f"{SMOKE_LABEL}: {REPLAY_LABEL} from the 20-step smoke runs",
        "illustrative": True, "n_items": len(items),
        "gsm8k": {"dataset": DATASET_NAME, "revision": DATASET_REVISION, "split": "test"},
        "arms": {
            "base": {"label": ARM_LABELS["base"], "available": True},
            "g32": {"label": ARM_LABELS["g32"], "available": False, "note": "no G=32 eval in the smoke runs"},
            "cgrpo": {"label": ARM_LABELS["cgrpo"], "available": True},
        },
        "protocol": {k: pins.get(k) for k in (
            "eval_temperature", "eval_top_p", "eval_max_new_tokens", "eval_ave_k", "train_temperature",
            "train_top_p", "k_max", "reward_set", "epsilon", "delta_mode") if k in pins},
        "qhats": {str(k): qhats[k] for k in sorted(qhats)}, "delta": train_c.get("final_delta"),
        "k_values": sorted(qhats), "stop_rule_note": STOP_RULE_NOTE, "tokens_source": None,
        "sources": sources,
        "training": {"cgrpo": training_summary(repro, train_c), "g32": training_summary(repro, train_g)},
        "cost": cost_block(sources),
        "missing_fields": [
            "completion text (the smoke evals predate greedy_text/samples being kept in the result JSON)",
            "G=32 eval (smoke ran the G=32 training arm only)",
            "per-sample answers, so the per-prompt conformal budget cannot be replayed",
        ],
    }
    return {"meta": meta, "items": items}


# --------------------------------------------------------------------------------------
# writing and CLI
# --------------------------------------------------------------------------------------
def write_replay(replay: Dict[str, Any], out_dir: Path) -> List[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    full = out_dir / "replay.json"
    full.write_text(json.dumps(replay, sort_keys=True, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lines = out_dir / "replay.jsonl"
    lines.write_text(
        "".join(json.dumps(it, sort_keys=True, ensure_ascii=False) + "\n" for it in replay["items"]), encoding="utf-8"
    )
    return [full, lines]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-outputs", type=Path)
    ap.add_argument("--g32-outputs", type=Path)
    ap.add_argument("--cgrpo-outputs", type=Path)
    ap.add_argument("--cgrpo-train", type=Path)
    ap.add_argument("--g32-train", type=Path)
    ap.add_argument("--base-eval", type=Path)
    ap.add_argument("--g32-eval", type=Path)
    ap.add_argument("--cgrpo-eval", type=Path)
    ap.add_argument("--n-items", type=int, default=N_ITEMS_DEFAULT)
    ap.add_argument("--gsm8k-test", type=Path, help="local GSM8K test rows (JSON list or JSONL); default: fetch")
    ap.add_argument("--tokenizer", help="HF tokenizer id for exact token counts (needs `tokenizers`); default: proxy")
    ap.add_argument("--repro-dir", type=Path, default=DEFAULT_REPRO_DIR)
    ap.add_argument("--out-dir", type=Path, default=HERE)
    ap.add_argument("--seed-dir", type=Path, action="append", default=[],
                    help="results folder of one seed (verdict.json + run records); repeat for every seed")
    ap.add_argument("--add-seeds", type=Path, metavar="REPLAY_JSON",
                    help="add the --seed-dir summaries to this existing replay.json (and its .jsonl) in place")
    ap.add_argument("--smoke-sample", action="store_true", help="write replay.sample.json from the smoke runs")
    ap.add_argument("--results-dir", type=Path, default=HERE.parent / "results")
    ns = ap.parse_args(argv)

    if ns.add_seeds:
        if not ns.seed_dir:
            ap.error("--add-seeds needs at least one --seed-dir")
        replay = add_seed_summaries(json.loads(ns.add_seeds.read_text(encoding="utf-8")), ns.seed_dir)
        for p in write_replay(replay, ns.add_seeds.resolve().parent):
            print(f"wrote {p}")
        return 0
    rows = load_gsm8k_test(ns.gsm8k_test)
    if ns.smoke_sample:
        sample = build_smoke_sample(ns.results_dir, rows, ns.repro_dir)
        out = ns.out_dir / "replay.sample.json"
        out.write_text(json.dumps(sample, sort_keys=True, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {out} ({len(sample['items'])} items, {SMOKE_LABEL.lower()})")
        return 0
    need = {"--base-outputs": ns.base_outputs, "--g32-outputs": ns.g32_outputs,
            "--cgrpo-outputs": ns.cgrpo_outputs, "--cgrpo-train": ns.cgrpo_train}
    absent = [k for k, v in need.items() if v is None]
    if absent:
        ap.error("required: " + ", ".join(absent))
    replay = build_replay(
        outputs={"base": ns.base_outputs, "g32": ns.g32_outputs, "cgrpo": ns.cgrpo_outputs},
        cgrpo_train=ns.cgrpo_train, g32_train=ns.g32_train,
        evals={"base": ns.base_eval, "g32": ns.g32_eval, "cgrpo": ns.cgrpo_eval},
        n_items=ns.n_items, gsm8k_rows=rows, repro_dir=ns.repro_dir, tokenizer=ns.tokenizer,
        seed_dirs=ns.seed_dir,
    )
    for p in write_replay(replay, ns.out_dir):
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
