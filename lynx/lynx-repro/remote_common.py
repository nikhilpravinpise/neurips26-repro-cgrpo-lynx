"""Container-side helpers shared by the stage bodies (heavy libraries are imported lazily).

Volume layout (mounted at /vol):
  /vol/models/dsr1-1.5b                       pinned model snapshot
  /vol/hf                                     HF_HOME (datasets cache)
  /vol/data/build/<tag>/chunk-XXXXX.{npz,json}  MATH rollouts + cue events (shared across run ids)
  /vol/data/cot/<tag>/chunk-XXXXX.{npz,json}    GSM8K base-CoT traces + cue features
  /vol/data/deer/<arm>/rows.jsonl             DEER rows
  /vol/runs/<run_id>/                         ledger.json, entries/, results, probe artifacts
"""

from __future__ import annotations

import json
import os
import time
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cues as C
import numpy as np
import protocol as P
from ledger import Ledger, Resources

VOL = Path(os.environ.get("LYNX_VOL", "/vol"))
MODEL_DIR = VOL / "models" / "dsr1-1.5b"
CHUNK_ITEMS = 128


def tag_for(kind_subset: str, seed: int, smoke: bool) -> str:
    return f"{kind_subset}-seed{seed}" + ("-smoke" if smoke else "")


def run_dir(run_id: str) -> Path:
    d = VOL / "runs" / run_id
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---- ledger I/O (one small file per charge, so parallel shards never race) ---------------------
def load_ledger(run_id: str) -> Ledger:
    d = run_dir(run_id)
    led = Ledger.loads((d / "ledger.json").read_text(encoding="utf-8"))
    led.entries = []
    for f in sorted((d / "entries").glob("*.json")) if (d / "entries").exists() else []:
        led.entries.append(json.loads(f.read_text(encoding="utf-8")))
    return led


def save_ledger_header(led: Ledger) -> None:
    d = run_dir(led.run_id)
    head = led.to_dict()
    head["entries"] = []
    (d / "ledger.json").write_text(json.dumps(head, indent=2, sort_keys=True), encoding="utf-8")


def append_entry(run_id: str, entry: dict[str, Any]) -> None:
    d = run_dir(run_id) / "entries"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{int(time.time() * 1000)}-{uuid.uuid4().hex[:8]}.json").write_text(json.dumps(entry), encoding="utf-8")


class Budget:
    """Wall-clock guard for one stage body: `ok(projected_s)` is False when the next unit would pass the cap."""

    def __init__(self, seconds: float):
        self.t0 = time.time()
        self.seconds = seconds

    def elapsed(self) -> float:
        return time.time() - self.t0

    def ok(self, projected_s: float = 0.0) -> bool:
        return self.elapsed() + projected_s <= self.seconds


def run_stage_body(
    cfg: dict[str, Any], stage: str, res: Resources, body: Callable[[Budget], dict[str, Any]], volume
) -> dict[str, Any]:
    """Run `body` under the ledger: budget = affordable seconds / shards; charge wall time afterwards."""
    volume.reload()
    led = load_ledger(cfg["run_id"])
    share = max(1, int(cfg.get("shards", 1)))
    from ledger import seconds_affordable

    budget = Budget(seconds_affordable(led.remaining_usd, res) / share)
    t0 = time.time()
    status: dict[str, Any] = {"status": "error"}
    try:
        status = body(budget)
    finally:
        secs = time.time() - t0
        led2 = Ledger(led.run_id, led.cap_usd)
        usd = led2.charge(stage, secs, res, int(cfg.get("attempt", 1)))
        append_entry(cfg["run_id"], led2.entries[-1])
        volume.commit()
        status = {**status, "seconds": secs, "usd": usd}
    return status


# ---- tokenizer / prompt helpers --------------------------------------------------------------
def load_tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(str(MODEL_DIR))


def prompt_ids(tok, question: str) -> list[int]:
    """`zst`: user-only message, chat template with add_generation_prompt=True (template suffix kept)."""
    text = tok.apply_chat_template(
        [{"role": "user", "content": f"{question} {P.PROMPT_SUFFIX}"}], tokenize=False, add_generation_prompt=True
    )
    return list(tok.encode(text, add_special_tokens=False))


def pieces_of(tok, ids: Sequence[int]) -> list[str]:
    return tok.batch_decode([[int(i)] for i in ids], skip_special_tokens=False) if len(ids) else []


def make_llm(seed: int, gpu_util: float):
    from vllm import LLM

    return LLM(
        model=str(MODEL_DIR),
        dtype="bfloat16",
        max_model_len=P.TOTAL_CAP + 1536,
        gpu_memory_utilization=gpu_util,
        enable_prefix_caching=True,
        seed=seed,
    )


@dataclass(frozen=True)
class SamplingSpec:
    """Engine-independent sampling request. vLLM gets SamplingParams built from it; local CPU backends read it directly."""

    temperature: float
    max_tokens: int
    stop: tuple[str, ...] = ()
    seed: int | None = None


def _to_vllm(spec: SamplingSpec):
    from vllm import SamplingParams

    return SamplingParams(temperature=spec.temperature, max_tokens=spec.max_tokens, stop=list(spec.stop) or None, seed=spec.seed)


def generate(llm, prompts: list[list[int]], specs) -> list:
    """Offline generate on pre-tokenised prompts; `specs` is one SamplingSpec or one per prompt.

    Local backends (see local_backend.py) expose `generate_specs`; vLLM gets TokensPrompt dicts."""
    if hasattr(llm, "generate_specs"):
        return llm.generate_specs(prompts, specs)
    reqs = [{"prompt_token_ids": p} for p in prompts]
    params = [_to_vllm(x) for x in specs] if isinstance(specs, list) else _to_vllm(specs)
    return llm.generate(reqs, params, use_tqdm=False)


def thinking_params(temperature: float, seeds: list[int] | None):
    if seeds is None:
        return SamplingSpec(temperature, P.THINK_CAP, (P.THINK_END,))
    return [SamplingSpec(temperature, P.THINK_CAP, (P.THINK_END,), seed=s) for s in seeds]


def split_thinking(tok, out) -> tuple[list[int], bool]:
    """(thinking ids without the stop token, natural_end). natural = stopped by </think> or EOS (not the cap)."""
    comp = out.outputs[0]
    ids = [int(i) for i in comp.token_ids]
    end_id = tok.convert_tokens_to_ids(P.THINK_END)
    while ids and ids[-1] in (end_id, tok.eos_token_id):
        ids.pop()
    return ids, comp.finish_reason == "stop"


def forced_answers(llm, tok, prefixes: list[list[int]]) -> list[dict[str, Any]]:
    """Forced exits: prefix ids + answer cue ids, greedy, <= 32 tokens; parse at the brace closing \\boxed{."""
    cue_ids = list(tok.encode(P.ANSWER_CUE, add_special_tokens=False))
    sp = SamplingSpec(0.0, P.FORCED_ANSWER_MAX_TOKENS)
    outs = generate(llm, [p + cue_ids for p in prefixes], sp)
    res = []
    for o in outs:
        ids = [int(i) for i in o.outputs[0].token_ids]
        n_tok, answer, closed = C.forced_answer_token_count(pieces_of(tok, ids))
        res.append({"answer": answer, "closed": closed, "ans_tokens": n_tok, "cue_tokens": len(cue_ids)})
    return res


def load_hf_model():
    import torch
    from transformers import AutoModelForCausalLM

    m = AutoModelForCausalLM.from_pretrained(str(MODEL_DIR), dtype=torch.bfloat16, attn_implementation="sdpa")
    return m.to("cuda").eval()


def default_device() -> str:
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


def model_device(model):
    return next(model.parameters()).device


def hidden_at(model, ids: Sequence[int], positions: Sequence[int]) -> np.ndarray:
    """HF re-forward of the saved ids in bf16; features at `positions` (indices into ids), fp32, layers 9/16/28."""
    import torch

    if not positions:
        return np.zeros((0, P.FEATURE_DIM), dtype=np.float32)
    with torch.no_grad():
        dev = model_device(model)
        x = torch.tensor([list(ids)], device=dev)
        hs = model(input_ids=x, output_hidden_states=True, use_cache=False).hidden_states
        assert len(hs) == P.NUM_LAYERS + 1, len(hs)
        pos = torch.tensor(list(positions), device=dev)
        feats = torch.cat([hs[layer][0, pos, :] for layer in P.FEATURE_LAYERS], dim=-1)
        return feats.float().cpu().numpy()
