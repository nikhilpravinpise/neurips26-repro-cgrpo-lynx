"""CPU stand-ins for vLLM and the GPU HF model, so the stage bodies can run on a laptop ($0).

The stage bodies only touch the engine through `remote_common.generate` (SamplingSpec in, vLLM-like outputs out),
`remote_common.hidden_at` / `online_decode` (a torch HF model, any device) and the tokenizer. These backends
implement the same interface:

- HFBackend: real `model.generate` on CPU (greedy or sampled) for any request.
- ScriptedBackend: thinking traces are scripted text (with cues), so cue positions are known; forced answers
  come either from real HF generate (`forced="hf"`) or from a scripted rule (`forced="scripted"`).
- tiny_qwen2: a random-weights Qwen2 with the real model's layer count (28) and a vocabulary large enough for the
  real tokenizer, so hidden_states has 29 entries and the layer-index logic is exercised.
- ForcedModel: wraps a model and replaces its next-token logits by a script while keeping the real hidden states and
  KV cache, to compare the online decision loop with the replay on saved traces.
"""

from __future__ import annotations

import hashlib
import random
import re
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

import protocol as P
import remote_common as R

CUES = ("Hmm", "Wait", "Alternatively")


def _out(ids: list[int], finish: str, stop_reason: Any = None):
    return SimpleNamespace(outputs=[SimpleNamespace(token_ids=ids, finish_reason=finish, stop_reason=stop_reason)])


def tiny_qwen2(seed: int = 0, hidden: int = 32):
    """Random Qwen2 with 28 layers (29 hidden_states) and the real vocabulary size; bf16, eval, CPU."""
    import torch
    from transformers import AutoConfig, AutoModelForCausalLM

    cfg = AutoConfig.for_model(
        "qwen2",
        vocab_size=151936,
        hidden_size=hidden,
        intermediate_size=2 * hidden,
        num_hidden_layers=P.NUM_LAYERS,
        num_attention_heads=2,
        num_key_value_heads=2,
        max_position_embeddings=4096,
    )
    torch.manual_seed(seed)
    model = AutoModelForCausalLM.from_config(cfg, dtype=torch.bfloat16)
    return model.eval()


class HFBackend:
    """Real HF generate, one request at a time. `max_new_cap` clamps max_tokens for CPU practicality."""

    def __init__(self, model, tok, max_new_cap: int | None = None):
        self.model, self.tok, self.cap = model, tok, max_new_cap
        self.think_end = tok.convert_tokens_to_ids(P.THINK_END)

    def _stop_ids(self, spec) -> list[int]:
        ids = [self.tok.eos_token_id]
        for s in spec.stop:
            tid = self.tok.convert_tokens_to_ids(s)
            if isinstance(tid, int) and tid >= 0:
                ids.append(tid)
        return ids

    def one(self, prompt: list[int], spec):
        import torch

        n = min(spec.max_tokens, self.cap or spec.max_tokens)
        if spec.seed is not None:
            torch.manual_seed(spec.seed)
        stop = self._stop_ids(spec)
        x = torch.tensor([prompt], device=R.model_device(self.model))
        kw: dict[str, Any] = {
            "do_sample": spec.temperature > 0,
            "max_new_tokens": n,
            "eos_token_id": stop,
            "pad_token_id": stop[0],
        }
        if spec.temperature > 0:
            kw["temperature"] = spec.temperature
        with torch.no_grad():
            y = self.model.generate(x, **kw)[0, len(prompt) :].tolist()
        stopped = bool(y) and y[-1] in stop
        return _out(y, "stop" if stopped else "length")

    def generate_specs(self, prompts, specs):
        specs = specs if isinstance(specs, list) else [specs] * len(prompts)
        return [self.one(p, s) for p, s in zip(prompts, specs, strict=True)]


def _problem_of(tok, prompt: list[int]) -> str:
    text = tok.decode(prompt)
    m = re.search(r"<｜User｜>(.*?) Please reason step by step", text, re.S)
    return m.group(1) if m else text


class ScriptedBackend(HFBackend):
    """Scripted thinking traces; forced answers from HF generate (`hf`) or a rule (`scripted`).

    `gold_of(problem_text) -> gold` is needed for the scripted rule and for scripted CoT answers.
    Scripted rule: a forced answer is correct iff the prefix already contains at least `min_cues` cue words.
    """

    def __init__(
        self,
        model,
        tok,
        gold_of: Callable[[str], str],
        *,
        forced: str = "scripted",
        min_cues: int = 3,
        cues_range: tuple[int, int] = (3, 12),
        max_new_cap: int | None = None,
        cap_every: int = 0,
    ):
        super().__init__(model, tok, max_new_cap)
        self.gold_of, self.forced, self.min_cues, self.cues_range, self.cap_every = (
            gold_of,
            forced,
            min_cues,
            cues_range,
            cap_every,
        )
        self.count = 0

    def script(self, problem: str) -> str:
        rnd = random.Random(int(hashlib.sha256(problem.encode()).hexdigest(), 16) % 2**32)
        k = rnd.randint(*self.cues_range)
        parts = ["Okay, so I need to solve this problem. "]
        for i in range(k):
            parts.append(f"Step {i} of the computation looks fine. {rnd.choice(CUES)}, let me double check that again. ")
        parts.append("So the result is settled.")
        return "".join(parts)

    def _think(self, prompt, spec):
        self.count += 1
        ids = self.tok.encode(self.script(_problem_of(self.tok, prompt)), add_special_tokens=False)
        if self.cap_every and self.count % self.cap_every == 0:
            return _out(ids[: min(spec.max_tokens, len(ids) // 2)], "length")  # no natural end: the cap case
        ids = ids[: spec.max_tokens - 1]
        return _out([*ids, self.think_end], "stop", "</think>")

    def _scripted_answer(self, prompt, spec):
        text = self.tok.decode(prompt)
        gold = self.gold_of(_problem_of(self.tok, prompt))
        if spec.max_tokens == P.FORCED_ANSWER_MAX_TOKENS:  # forced exit: answer text continues after `\boxed{`
            n_cues = len(re.findall(r"\b(?:hmm|wait|alternatively)\b", text, re.I))
            ans = gold if n_cues >= self.min_cues else "-1"
            return _out(self.tok.encode(ans + "}", add_special_tokens=False), "stop")
        body = f"The final answer is $\\boxed{{{gold}}}$."  # CoT answer part
        return _out(self.tok.encode(body, add_special_tokens=False) + [self.tok.eos_token_id], "stop")

    def generate_specs(self, prompts, specs):
        specs = specs if isinstance(specs, list) else [specs] * len(prompts)
        outs = []
        for p, s in zip(prompts, specs, strict=True):
            if s.stop:
                outs.append(self._think(p, s))
            elif s.max_tokens == P.FORCED_ANSWER_MAX_TOKENS and self.forced == "hf":
                outs.append(self.one(p, s))
            else:
                outs.append(self._scripted_answer(p, s))
        return outs


class ForcedModel:
    """Real model (hidden states, KV cache) whose argmax is forced to follow scripts keyed by the prompt ids."""

    def __init__(self, model, scripts: dict[tuple[int, ...], list[int]]):
        self.model, self.scripts = model, scripts
        self.script: list[int] | None = None
        self.k = 0

    def parameters(self):
        return self.model.parameters()

    def __call__(self, input_ids, past_key_values=None, **kw):
        import torch

        if past_key_values is None:  # new prompt
            self.script = self.scripts[tuple(input_ids[0].tolist())]
            self.k = 0
        out = self.model(input_ids=input_ids, past_key_values=past_key_values, **kw)
        logits = torch.full_like(out.logits, -1e4)
        logits[0, -1, self.script[self.k]] = 1e4
        self.k += 1
        out.logits = logits
        return out
