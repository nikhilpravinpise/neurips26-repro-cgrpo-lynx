"""Container-side training and evaluation loops (torch, transformers, peft). Never imported locally.

Why our own loops: upstream `train()` has no per-step hook for the ledger and `vol.commit()`, no
5-step checkpoint with RNG state and no resume, and `eval_pareto.py` saves only aggregates (no
per-item hits for the paired bootstrap). Both loops below import and call upstream functions
(`build_models`, `calibrate_conformal`, `choose_k_and_sets`, `generate_n`, `completion_logprob`,
`grpo_objective`, `load_gsm8k_splits`, `verifier.*`) and mirror the body of upstream `train()`
and `eval_pareto.py` generation and scoring. Differences from upstream are listed in README.md.

This file has not been executed on a GPU at the time of writing; T1 is the first run.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import os
import random
import signal
import sys
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import cgrpo_protocol as P
import cgrpo_reward
import cgrpo_runstate as RS
from cgrpo_ledger import CapReached, Ledger, cost_usd

UPSTREAM_DIR = "/root/cgrpo/upstream"
VOL_ROOT = "/vol"
# Test hook for the local CPU smoke (tests/test_cgrpo_cpu_smoke.py). Never set on the Modal path:
# a GPU function that silently fell back to CPU would bill GPU rates for CPU speed.
ALLOW_CPU = False


def pick_device():
    import torch

    if torch.cuda.is_available():
        assert torch.cuda.device_count() == 1, "exactly one GPU expected"
        return torch.device("cuda:0")
    assert ALLOW_CPU, "CUDA is not available; refusing to run on CPU"
    return torch.device("cpu")


# --------------------------------------------------------------------------------------
# environment, upstream import, startup asserts
# --------------------------------------------------------------------------------------
LOCAL_DATASETS = "/tmp/hf_datasets"


def setup_env(offline: bool = True, root: str = VOL_ROOT) -> None:
    """Environment for upstream code. The dataset cache is copied off the Volume: `datasets` keeps Arrow
    files memory-mapped, and Volume.commit()/reload can fail while files on the Volume are open."""
    import shutil

    local_ds = LOCAL_DATASETS if root == VOL_ROOT else f"{root}/.local_datasets"
    if os.path.isdir(f"{root}/datasets"):
        shutil.copytree(f"{root}/datasets", local_ds, dirs_exist_ok=True)
    os.environ["CGRPO_MODEL_ROOT"] = f"{root}/models"
    os.environ["HF_HOME"] = f"{root}/hf"
    os.environ["HF_DATASETS_CACHE"] = local_ds
    os.environ["CGRPO_DATASETS_ROOT"] = local_ds
    os.environ["WANDB_MODE"] = "disabled"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    if offline:
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["HF_DATASETS_OFFLINE"] = "1"


def import_upstream() -> SimpleNamespace:
    if UPSTREAM_DIR not in sys.path:
        sys.path.insert(0, UPSTREAM_DIR)
    import conformal
    import data
    import generation
    import grpo_loss
    import model_registry
    import train as up_train
    import utils
    import verifier
    from config import TrainConfig

    return SimpleNamespace(
        conformal=conformal, data=data, generation=generation, grpo_loss=grpo_loss,
        model_registry=model_registry, up_train=up_train, utils=utils, verifier=verifier,
        TrainConfig=TrainConfig,
    )


def startup_asserts(
    run: P.RunConfig, up: SimpleNamespace, cfg: Any, arm: str, for_eval: bool = False
) -> Dict[str, Any]:
    """Assert every s3.1 pin on the real objects. Returns facts recorded in the results JSON."""
    sig = inspect.signature(up.conformal.select_delta_auto)
    eps = sig.parameters["safety_margin"].default
    dmin = sig.parameters["delta_min"].default
    dmax = sig.parameters["delta_max"].default
    train_src = Path(UPSTREAM_DIR, "train.py").read_text(encoding="utf-8")
    assert "r = 0.1" not in train_src, "patch 01 not applied: partial credit still present"
    assert "assert r in (0.0, 1.0)" in train_src, "patch 01 not applied"
    eval_src = Path(UPSTREAM_DIR, "eval_pareto.py").read_text(encoding="utf-8")
    assert "EVAL_TEMPERATURE = 1.0" in eval_src and "EVAL_TOP_P = 1.0" in eval_src, "patch 02 not applied"
    gen_src = Path(UPSTREAM_DIR, "generation.py").read_text(encoding="utf-8")
    assert f"_SAMPLE_CHUNK = {P.SAMPLE_CHUNK}" in gen_src, "calibration memory estimate assumes this chunk size"
    assert P.calib_peak_gib(run.calib_batch_size) <= 0.85 * P.GPU_MEM_GIB, "calib batch exceeds the memory budget"
    model_path = up.model_registry.get_model_path(P.MODEL_KEY)
    assert model_path.rstrip("/").endswith(P.MODEL_SNAPSHOT_SHA), f"registry model path {model_path}"
    assert os.path.isdir(model_path), f"model snapshot missing at {model_path}; run --stage prefetch"
    P.check_pins({
        "k_max": run.k_max, "smoke": run.smoke, "epsilon": eps, "delta_min": dmin, "delta_max": dmax,
        "baseline_n_rollouts": P.BASELINE_N_ROLLOUTS, "reward_set": cgrpo_reward.REWARD_SET,
        "eval_temperature": P.EVAL_TEMPERATURE, "eval_top_p": P.EVAL_TOP_P,
        "model_snapshot_sha": model_path.rstrip("/").rsplit("/", 1)[-1],
        "upstream_sha": Path(UPSTREAM_DIR, "UPSTREAM_SHA.txt").read_text().split("commit:")[1].split()[0],
    })
    # eval always uses the fixed eval-split seed, whatever the training seed was
    P.check_trainconfig(cfg, replace(run, seed=P.EVAL_SPLIT_SEED) if for_eval else run)
    return {"epsilon": eps, "delta_min": dmin, "delta_max": dmax, "model_path": model_path}


def build_cfg(run: P.RunConfig, up: SimpleNamespace, for_eval: bool = False) -> Any:
    cfg = up.TrainConfig()
    cfg.model_key = P.MODEL_KEY
    cfg.dataset_name = P.DATASET_NAME
    cfg.dataset_config = P.DATASET_CONFIG
    cfg.n_train = P.TRAINCONFIG_PINS["n_train"]
    cfg.n_cal = run.n_cal
    cfg.steps = run.steps
    cfg.k_values = tuple(run.k_values)
    cfg.recalibrate_every = run.recalibrate_every
    cfg.max_new_tokens = P.TRAINCONFIG_PINS["max_new_tokens"]
    cfg.auto_delta = True
    cfg.seed = P.EVAL_SPLIT_SEED if for_eval else run.seed
    cfg.n_eval = run.n_eval if for_eval else 1
    cfg.use_wandb = False
    cfg.use_tensorboard = False
    cfg.log_dir = "/tmp/cgrpo_logs"
    return cfg


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract(outs: List[str], prompt: str) -> List[str]:
    return [o[len(prompt):] if o.startswith(prompt) else o for o in outs]


def n_new_tokens(tok, completion: str) -> int:
    """Token count of a decoded completion (re-tokenised; generate_n returns text only)."""
    return len(tok(completion, add_special_tokens=False).input_ids)


def is_truncated(tok, completion: str, max_new_tokens: int) -> bool:
    """True if the completion used the whole max_new_tokens budget, i.e. generation was cut off without EOS.

    generate_n decodes with skip_special_tokens, so EOS and padding are not visible; an EOS-terminated
    completion has at most max_new_tokens - 1 text tokens, so >= max_new_tokens means no EOS. Counted from the
    returned text: no extra generation call and no RNG draw. Re-tokenisation may differ from the generated ids
    by a token at rare merge boundaries (a proxy, labelled as such in the README).
    """
    return n_new_tokens(tok, completion) >= max_new_tokens


def trunc_rates(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Per-arm aggregates over merged items (report only). None when no data."""
    n_s = sum(int(r["n_sampled"]) for r in items if r.get("n_sampled"))
    k_s = sum(int(r["n_trunc_sampled"]) for r in items if r.get("n_sampled"))
    g = [bool(r["greedy_trunc"]) for r in items if r.get("greedy_trunc") is not None]
    return {
        "trunc_rate_sampled": (k_s / n_s) if n_s else None,
        "trunc_rate_greedy": (sum(g) / len(g)) if g else None,
    }


# --------------------------------------------------------------------------------------
# checkpoints (LoRA, AdamW, thresholds, counters, RNG)
# --------------------------------------------------------------------------------------
def save_state_checkpoint(root, run_key, step, pi, opt, state: dict, commit_after: bool = False) -> None:
    import numpy as np
    import torch
    from peft import get_peft_model_state_dict

    d = RS.ckpt_dir(root, run_key, step)
    d.mkdir(parents=True, exist_ok=True)
    torch.save({k: v.detach().cpu() for k, v in get_peft_model_state_dict(pi).items()}, d / "lora.pt")
    torch.save(opt.state_dict(), d / "opt.pt")
    import conformal

    torch.save(
        {
            "py": random.getstate(),
            "np": np.random.get_state(),
            "torch_cpu": torch.get_rng_state(),
            "torch_cuda": torch.cuda.get_rng_state_all(),
            "conformal": conformal._RNG.getstate(),
        },
        d / "rng.pt",
    )
    RS.write_json(d / "state.json", state)
    RS.mark_complete(d)
    RS.prune_checkpoints(root, run_key, keep=2)


def load_state_checkpoint(d: Path, pi, opt) -> dict:
    import numpy as np
    import torch
    from peft import set_peft_model_state_dict

    import conformal

    sd = torch.load(d / "lora.pt", map_location="cpu", weights_only=True)
    out = set_peft_model_state_dict(pi, sd)
    unexpected = getattr(out, "unexpected_keys", None)
    assert not unexpected, f"unexpected keys restoring LoRA: {unexpected}"
    opt.load_state_dict(torch.load(d / "opt.pt", map_location="cpu", weights_only=True))
    rng = torch.load(d / "rng.pt", map_location="cpu", weights_only=False)
    random.setstate(rng["py"])
    np.random.set_state(rng["np"])
    torch.set_rng_state(rng["torch_cpu"])
    torch.cuda.set_rng_state_all(rng["torch_cuda"])
    conformal._RNG.setstate(rng["conformal"])
    with open(d / "state.json", "r", encoding="utf-8") as f:
        return json.load(f)


# --------------------------------------------------------------------------------------
# training (both arms)
# --------------------------------------------------------------------------------------
class _TrackioSink:
    """Best-effort Trackio logging; the runner JSON is the source of truth."""

    def __init__(self, name: str, config: dict):
        self.t = None
        try:
            os.environ.setdefault("TRACKIO_DIR", "/tmp/trackio")
            import trackio

            trackio.init(project="cgrpo-repro", name=name, config=config)
            self.t = trackio
        except Exception as exc:  # never let the dashboard kill a paid run
            print(f"[trackio] disabled: {exc!r}", flush=True)

    def log(self, payload: dict, step: int) -> None:
        if self.t is not None:
            try:
                self.t.log(payload, step=step)
            except Exception as exc:
                print(f"[trackio] log failed: {exc!r}", flush=True)
                self.t = None

    def finish(self) -> None:
        if self.t is not None:
            try:
                self.t.finish()
            except Exception:
                pass


def train_arm(
    run: P.RunConfig, arm: str, run_key: str, root: Path, ledger: Ledger,
    marker: RS.AttemptMarker, decision: str, up: SimpleNamespace, cfg: Any,
) -> Dict[str, Any]:
    """Run one training arm ('cgrpo' or 'g32'). Raises CapReached when the ledger cap is hit."""
    import numpy as np
    import torch
    from torch.amp import autocast
    from torch.optim import AdamW

    assert arm in ("cgrpo", "g32")
    d, g, v, cf = up.data, up.generation, up.verifier, up.conformal
    gl, ut = up.grpo_loss, up.utils
    ds_name = cfg.dataset_name

    dev = pick_device()
    ut.set_seed(cfg.seed)
    cf.set_conformal_seed(cfg.seed)
    train_ds, cal_ds, _ = d.load_gsm8k_splits(
        cfg.dataset_name, cfg.dataset_config, cfg.n_train, cfg.n_cal, cfg.n_eval, cfg.seed
    )
    tok, pi, ref, shared_ref = up.up_train.build_models(cfg, dev, dev)
    assert shared_ref and ref is None, "single-GPU shared-reference path expected"
    # Calibration-only generation batch: calibrate_conformal reads cfg.batch_size for nothing but its generate_n
    # loop, so a replaced copy changes only that; training keeps the pinned batch_size (cfg is untouched).
    calib_cfg = replace(cfg, batch_size=run.calib_batch_size)
    assert cfg.batch_size == P.TRAINCONFIG_PINS["batch_size"]
    ledger.step_done(0, "loaded")  # first Volume commit right after the model load: fail early, not after calibration
    opt = AdamW(pi.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay, betas=(0.9, 0.95), eps=1e-8)

    train_pairs = [d.extract_example(ex, ds_name) for ex in train_ds]
    train_prompts = [d.format_prompt(text, ds_name) for text, _ in train_pairs]
    train_answers = [ans for _, ans in train_pairs]

    metrics_path = root / "runs" / run_key / "metrics.jsonl"
    k_values = tuple(sorted(cfg.k_values))
    k_max = max(k_values)
    bs = cfg.batch_size
    amp_dtype = torch.bfloat16
    warmup_steps = min(100, cfg.steps // 5)
    base_lr = cfg.lr

    qhats: Dict[int, float] = {}
    delta = cfg.deltas[0]
    ema_loss: Optional[float] = None
    ema_alpha = 0.05
    step = 0
    calib_seconds = 0.0

    if decision == RS.DECISION_RESUME:
        found = RS.latest_complete_checkpoint(root, run_key)
        assert found is not None
        _, cdir = found
        st = load_state_checkpoint(cdir, pi, opt)
        step = int(st["step"])
        qhats = {int(k): float(x) for k, x in st["qhats"].items()}
        delta = float(st["delta"])
        ema_loss = st["ema_loss"]
        calib_seconds = float(st.get("calib_seconds", 0.0))
        kept = RS.truncate_metrics(metrics_path, step)
        print(f"[resume] restored step {step} from {cdir.name}; metrics truncated to {kept} lines", flush=True)
    elif arm == "cgrpo":
        t_c = time.time()
        qhats, delta = up.up_train.calibrate_conformal(
            calib_cfg, tok, pi, cal_ds, delta, device=dev, shared_ref=True, auto_delta=True
        )
        calib_seconds = time.time() - t_c
        ledger.step_done(0, "calibration")
        print(f"[calibration] {calib_seconds:.0f}s qhats={qhats} delta={delta:.3f}", flush=True)

    def _state_blob() -> dict:
        return {
            "step": step, "qhats": {str(k): float(x) for k, x in qhats.items()}, "delta": float(delta),
            "ema_loss": ema_loss, "calib_seconds": calib_seconds, "arm": arm, "run_key": run_key,
        }

    track = _TrackioSink(run_key, {"arm": arm, "seed": run.seed, "steps": run.steps})
    status = RS.STATUS_COMPLETE
    cap_exc: Optional[CapReached] = None
    try:
        while step < cfg.steps:
            t0 = time.time()
            idx = torch.randint(0, len(train_prompts), (bs,), device="cpu").tolist()
            prompts = [train_prompts[i] for i in idx]
            gold = [train_answers[i] for i in idx]

            all_full_texts: List[str] = []
            all_prompts_rep: List[str] = []
            rewards_list: List[float] = []
            group_ids_list: List[int] = []
            token_cost = 0
            k_used_list: List[int] = []
            k_gen_list: List[int] = []
            hard_rate = 1.0

            def verify(c: str, gd: str) -> int:
                return v.verify_answer(c, gd, ds_name)

            if arm == "cgrpo":
                groups2 = g.generate_n(pi, tok, prompts, 2, cfg.max_new_tokens, cfg.temperature, cfg.top_p, dev)
                answers2 = []
                for gi, outs in enumerate(groups2):
                    answers2.append([v.canonicalize_answer(c, ds_name) for c in _extract(outs, prompts[gi])])
                hard_mask = []
                for a2 in answers2:
                    c2 = cf.conformal_set_from_freqs(cf.answer_freqs(a2), 2, qhats[2])
                    hard_mask.append(int(len(c2) != 1))
                hard_rate = float(sum(hard_mask) / max(len(hard_mask), 1))
                hard_indices = [i for i, h in enumerate(hard_mask) if h == 1]
                extra_groups = {i: [] for i in hard_indices}
                if hard_indices:
                    hard_prompts = [prompts[i] for i in hard_indices]
                    groups_extra = g.generate_n(
                        pi, tok, hard_prompts, k_max - 2, cfg.max_new_tokens, cfg.temperature, cfg.top_p, dev
                    )
                    for bi, outs in zip(hard_indices, groups_extra):
                        extra_groups[bi] = outs
                for i in range(bs):
                    outs = groups2[i] + extra_groups.get(i, [])
                    comps = _extract(outs, prompts[i])
                    ans = [v.canonicalize_answer(c, ds_name) for c in comps]
                    k_used, _ck = up.up_train.choose_k_and_sets(ans, qhats, k_values)
                    k_used_list.append(int(k_used))
                    k_gen_list.append(len(outs))
                    outs, comps = outs[:k_used], comps[:k_used]
                    for j, o in enumerate(outs):
                        rewards_list.append(cgrpo_reward.binary_reward(comps[j], gold[i], verify))
                        all_full_texts.append(o)
                        all_prompts_rep.append(prompts[i])
                        group_ids_list.append(i)
                        token_cost += g.count_new_tokens(tok, prompts[i], o)
            else:
                groups = g.generate_n(
                    pi, tok, prompts, P.BASELINE_N_ROLLOUTS, cfg.max_new_tokens, cfg.temperature, cfg.top_p, dev
                )
                for i, outs in enumerate(groups):
                    comps = _extract(outs, prompts[i])
                    k_used_list.append(len(outs))
                    k_gen_list.append(len(outs))
                    for j, o in enumerate(outs):
                        rewards_list.append(cgrpo_reward.binary_reward(comps[j], gold[i], verify))
                        all_full_texts.append(o)
                        all_prompts_rep.append(prompts[i])
                        group_ids_list.append(i)
                        token_cost += g.count_new_tokens(tok, prompts[i], o)

            assert set(rewards_list) <= set(cgrpo_reward.REWARD_SET), "reward outside {1,0,-1}"
            rewards = torch.tensor(rewards_list, dtype=torch.float32, device=dev)
            group_ids = torch.tensor(group_ids_list, dtype=torch.long, device=dev)
            avg_reward = float(rewards.mean().item()) if rewards.numel() else 0.0
            avg_k_used = float(sum(k_used_list) / max(len(k_used_list), 1))

            with autocast(dev.type, dtype=amp_dtype):
                logp_pi, per_tok_pi = gl.completion_logprob(
                    pi, tok, all_prompts_rep, all_full_texts, dev,
                    microbatch=cfg.logprob_microbatch, max_length=cfg.max_seq_len, compute_grads=True,
                )
            with torch.no_grad():
                if hasattr(pi, "disable_adapter_layers"):
                    pi.disable_adapter_layers()
                try:
                    logp_ref, per_tok_ref = gl.completion_logprob(
                        pi, tok, all_prompts_rep, all_full_texts, dev,
                        microbatch=cfg.logprob_microbatch, max_length=cfg.max_seq_len, compute_grads=False,
                    )
                finally:
                    if hasattr(pi, "enable_adapter_layers"):
                        pi.enable_adapter_layers()

            if step < warmup_steps:
                lr_scale = (step + 1) / warmup_steps
                for pg in opt.param_groups:
                    pg["lr"] = base_lr * lr_scale

            loss, avg_kl = gl.grpo_objective(
                logp_pi, logp_ref, rewards, group_ids, cfg.beta_kl,
                per_tok_pi=per_tok_pi, per_tok_ref=per_tok_ref,
            )
            loss.backward()
            if cfg.grad_clip is not None and cfg.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(pi.parameters(), cfg.grad_clip)
            opt.step()
            opt.zero_grad(set_to_none=True)
            cur_loss = float(loss.item())
            del logp_pi, logp_ref, per_tok_pi, per_tok_ref, rewards, group_ids, loss
            torch.cuda.empty_cache()

            step += 1
            dt = time.time() - t0
            ema_loss = cur_loss if ema_loss is None else (1 - ema_alpha) * ema_loss + ema_alpha * cur_loss

            # upstream order after the step: log, (in-loop eval: not run), checkpoint, recalibrate.
            # The final-step recalibration is skipped: nothing consumes it (disclosed deviation,
            # recorded as final_recalibration=false).
            if (arm == "cgrpo" and cfg.recalibrate_every > 0 and step % cfg.recalibrate_every == 0
                    and step < cfg.steps):
                ledger.check_cap(projected_usd=cost_usd(calib_seconds), where=f"before recalibration at step {step}")
                old_qhats = dict(qhats)
                qhats, delta = up.up_train.calibrate_conformal(
                    calib_cfg, tok, pi, cal_ds, delta, device=dev, shared_ref=False, auto_delta=True
                )
                print(f"[recalibration] step {step} old={old_qhats} new={qhats} delta={delta:.3f}", flush=True)

            rec = {
                "step": step, "arm": arm,
                "k_generated": [int(x) for x in k_gen_list],
                "k_consumed": [int(x) for x in k_used_list],
                "k_generated_mean": float(np.mean(k_gen_list)),
                "k_consumed_mean": avg_k_used,
                "hard_rate": hard_rate if arm == "cgrpo" else None,
                "avg_reward": avg_reward, "loss": cur_loss, "loss_ema": float(ema_loss), "kl": float(avg_kl),
                "token_cost": int(token_cost), "step_seconds": dt,
                "qhats": {str(k): float(x) for k, x in qhats.items()}, "delta": float(delta),
                "ledger_usd": ledger.total_usd(),
            }
            RS.append_metric(metrics_path, rec)
            track.log({k: x for k, x in rec.items() if isinstance(x, (int, float))}, step)
            if step % run.ckpt_every == 0:
                save_state_checkpoint(root, run_key, step, pi, opt, _state_blob())
            ledger.step_done(step, "train")  # record + vol.commit(); raises CapReached at the cap
            if run.kill_at_step and step == run.kill_at_step and marker.n_attempts() == 1:
                print(f"[T4-kill hook] SIGKILL after step {step}", flush=True)
                os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))
    except CapReached as exc:
        status, cap_exc = RS.STATUS_CAP, exc
        print(f"[ledger] {exc}", flush=True)
    finally:
        track.finish()

    out_dir = root / "runs" / run_key / ("adapter" if status == RS.STATUS_COMPLETE else "adapter_capped")
    out_dir.mkdir(parents=True, exist_ok=True)
    pi.save_pretrained(str(out_dir))
    return {
        "status": status,
        "steps_done": step,
        "final_qhats": {str(k): float(x) for k, x in qhats.items()},
        "final_delta": float(delta),
        "calibration_seconds": calib_seconds,
        "adapter_dir": str(out_dir),
        "cap_message": str(cap_exc) if cap_exc else None,
    }


# --------------------------------------------------------------------------------------
# evaluation (one shard per container)
# --------------------------------------------------------------------------------------
def rung_ave_items(rung: str, n_eval: int) -> int:
    spec = P.EVAL_RUNGS[rung]["ave_items"]
    if spec == "all":
        return n_eval
    return min(int(spec), n_eval)


def item_id_for(question: str) -> str:
    return hashlib.sha1(question.encode("utf-8")).hexdigest()[:12]


def make_item_id(pos: int, question: str) -> str:
    """Unique and identical across arms: fixed-order position plus a question hash (order guard)."""
    return f"{pos:04d}-{item_id_for(question)[:8]}"


def eval_shard(
    run: P.RunConfig, arm: str, eval_key: str, train_key: Optional[str], shard: int,
    root: Path, ledger: Ledger, up: SimpleNamespace, cfg: Any,
) -> Dict[str, Any]:
    """Evaluate this shard's items; append per-item JSONL lines (resumable, ledgered per batch)."""
    import torch
    from datasets import load_dataset
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    d, g, v = up.data, up.generation, up.verifier
    ds_name = cfg.dataset_name
    _, _, eval_ds = d.load_gsm8k_splits(
        cfg.dataset_name, cfg.dataset_config, cfg.n_train, cfg.n_cal, cfg.n_eval, cfg.seed
    )
    test_full = load_dataset(cfg.dataset_name, cfg.dataset_config)["test"]
    qindex = {ex["question"]: i for i, ex in enumerate(test_full)}

    n_eval = len(eval_ds)
    n_ave = rung_ave_items(run.eval_rung, n_eval)
    n_shards = P.eval_shards_for(run, arm)
    assert 0 <= shard < n_shards, f"shard {shard} outside 0..{n_shards - 1}"
    mine = [p for p in range(n_eval) if p % n_shards == shard]
    out_path = root / "eval" / eval_key / f"items_shard{shard}.jsonl"
    done = {int(r["pos"]) for r in RS.read_metrics(out_path)} if out_path.is_file() else set()
    todo = [p for p in mine if p not in done]

    model_path = up.model_registry.get_model_path(cfg.model_key)
    tok = AutoTokenizer.from_pretrained(model_path, use_fast=True, trust_remote_code=False, local_files_only=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id
        tok.pad_token = tok.convert_ids_to_tokens(tok.pad_token_id)
    tok.chat_template = None  # same as eval_pareto.py
    base = AutoModelForCausalLM.from_pretrained(
        model_path, dtype=torch.bfloat16, device_map=None, trust_remote_code=False, local_files_only=True
    )
    if arm == "base":
        model = base
    else:
        adapter = root / "runs" / str(train_key) / "adapter"
        assert adapter.is_dir(), f"adapter missing: {adapter}"
        model = PeftModel.from_pretrained(base, str(adapter), local_files_only=True).merge_and_unload()
    dev = str(pick_device())
    model.to(dev)
    model.eval()
    ledger.step_done(len(done), "loaded")

    status = "complete"
    bs = 4
    status_msg = ""
    try:
        for b0 in range(0, len(todo), bs):
            poss = todo[b0:b0 + bs]
            rows = [eval_ds[p] for p in poss]
            pairs = [d.extract_example(ex, ds_name) for ex in rows]
            questions = [q for q, _ in pairs]
            golds = [gd for _, gd in pairs]
            prompts = [d.format_prompt(q, ds_name) for q in questions]
            torch.manual_seed(10_000 + poss[0])
            greedy = g.generate_n(
                model, tok, prompts, 1, cfg.max_new_tokens, temperature=None, top_p=1.0,
                device=dev, repetition_penalty=1.0,
            )
            ave_sel = [i for i, p in enumerate(poss) if p < n_ave]
            sampled: Dict[int, List[str]] = {}
            if ave_sel:
                sg = g.generate_n(
                    model, tok, [prompts[i] for i in ave_sel], P.EVAL_AVE_K, cfg.max_new_tokens,
                    temperature=P.EVAL_TEMPERATURE, top_p=P.EVAL_TOP_P, device=dev,
                )
                sampled = dict(zip(ave_sel, sg))
            for i, p in enumerate(poss):
                gold_c = v.canonicalize_answer(golds[i], ds_name)
                gcomp = _extract(greedy[i], prompts[i])[0]
                g_hit = int(v.verify_answer(f"#### {v.canonicalize_answer(gcomp, ds_name)}", f"#### {gold_c}", ds_name))
                rec: Dict[str, Any] = {
                    "pos": p, "item_id": make_item_id(p, questions[i]), "test_index": qindex.get(questions[i]),
                    "gold": gold_c, "greedy": g_hit, "greedy_text": gcomp, "ave": None,
                    "ave_correct": None, "samples": None,
                    "greedy_trunc": is_truncated(tok, gcomp, cfg.max_new_tokens),
                    "n_trunc_sampled": None, "n_sampled": None,
                }
                if i in sampled:
                    comps = _extract(sampled[i], prompts[i])
                    hits = [
                        int(v.verify_answer(f"#### {v.canonicalize_answer(c, ds_name)}", f"#### {gold_c}", ds_name))
                        for c in comps
                    ]
                    rec.update(ave=sum(hits) / len(hits), ave_correct=hits, samples=comps,
                               n_sampled=len(comps),
                               n_trunc_sampled=sum(is_truncated(tok, c, cfg.max_new_tokens) for c in comps))
                RS.append_metric(out_path, rec)
            ledger.step_done(len(done) + b0 + len(poss), "eval")
    except CapReached as exc:
        status, status_msg = "PARTIAL (cap)", str(exc)
    return {"shard": shard, "status": status, "message": status_msg, "n_mine": len(mine)}


def merge_eval(run: P.RunConfig, arm: str, eval_key: str, root: Path) -> Dict[str, Any]:
    """Combine shard files into the verdict-input JSON (no sample text) plus a full outputs file."""
    items: List[Dict[str, Any]] = []
    full: List[Dict[str, Any]] = []
    base = root / "eval" / eval_key
    for p in sorted(base.glob("items_shard*.jsonl")):
        for r in RS.read_metrics(p):
            full.append(r)
            items.append({
                "item_id": r["item_id"], "pos": r["pos"], "test_index": r["test_index"],
                "greedy": r["greedy"], "ave": r["ave"],
                "n_trunc_sampled": r.get("n_trunc_sampled"), "n_sampled": r.get("n_sampled"),
                "greedy_trunc": r.get("greedy_trunc"),
            })
    items.sort(key=lambda r: r["pos"])
    n_expected = run.n_eval
    n_ave_expected = rung_ave_items(run.eval_rung, run.n_eval)
    have_ave = sum(1 for r in items if r["ave"] is not None)
    complete = len(items) == n_expected and have_ave == n_ave_expected
    aves = [r["ave"] for r in items if r["ave"] is not None]
    greedy = [r["greedy"] for r in items]
    with open(base / "outputs.jsonl", "w", encoding="utf-8") as f:
        for r in sorted(full, key=lambda r: r["pos"]):
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return {
        "arm": arm,
        "status": "complete" if complete else "PARTIAL",
        "n_items": len(items), "n_items_expected": n_expected,
        "n_ave_items": have_ave, "n_ave_expected": n_ave_expected,
        "ave32_mean": (sum(aves) / len(aves)) if aves else None,
        "greedy_acc": (sum(greedy) / len(greedy)) if greedy else None,
        **trunc_rates(items),
        "items": items,
    }


# --------------------------------------------------------------------------------------
# stage entry points (called by the Modal functions; also run directly by the local CPU smoke)
# --------------------------------------------------------------------------------------
def common_record(run: P.RunConfig, repo_info: Dict[str, Any], run_key: str) -> Dict[str, Any]:
    return {
        "workspace": run.workspace,
        "run_id": run.run_id,
        "run_key": run_key,
        "upstream_sha": P.UPSTREAM_SHA,
        "repo_commit": repo_info.get("repo_commit"),
        "repo_dirty": repo_info.get("repo_dirty"),
        "lock_sha256": repo_info.get("lock_sha256"),
        "patches_sha256": repo_info.get("patches_sha256"),
        "protocol": P.protocol_record(run),
        "smoke": run.smoke,
    }


def run_train_stage(
    run: P.RunConfig, arm: str, root: Path, commit, input_id: Optional[str],
    repo_info: Dict[str, Any], ledger_clock=None,
) -> Dict[str, Any]:
    """Whole train stage: ledger from entry, attempt marker, startup asserts, loop, results JSON."""
    stage = f"train-{arm}"
    run_key = P.arm_run_id(run.run_id, stage)
    root = Path(root)
    kw = {"clock": ledger_clock} if ledger_clock is not None else {}
    ledger = Ledger(root, run_key, run.caps_usd[stage], commit=commit, **kw)  # bills from entry
    marker = RS.AttemptMarker(root, run_key, commit=commit)
    has_ckpt = RS.latest_complete_checkpoint(root, run_key) is not None
    decision = marker.begin(ledger.container_id, run.resume_enabled, has_ckpt, input_id=input_id)
    rec = common_record(run, repo_info, run_key)
    rec.update({"arm": arm, "stage": stage, "attempt_decision": decision,
                "reward_set_used": list(P.REWARD_SET), "final_recalibration": False})
    results_path = root / "runs" / run_key / "results_train.json"
    if decision == RS.DECISION_PREEMPTED:
        rec.update(status=RS.STATUS_PREEMPTED, attempts=marker.n_attempts(),
                   ledger_usd=ledger.record(phase="preempted-exit"), train_metrics=[])
        RS.write_json(results_path, rec)
        if commit is not None:
            commit()
        return rec
    try:
        setup_env(offline=True, root=str(root))
        up = import_upstream()
        cfg = build_cfg(run, up)
        facts = startup_asserts(run, up, cfg, arm)
        out = train_arm(run, arm, run_key, root, ledger, marker, decision, up, cfg)
        marker.finish(out["status"])
        rec.update(out)
        rec.update(facts)
        rec.update(attempts=marker.n_attempts(), ledger_usd=ledger.record(phase="done"),
                   train_metrics=RS.read_metrics(root / "runs" / run_key / "metrics.jsonl"))
        RS.write_json(results_path, rec)
        if commit is not None:
            commit()
        return rec
    except Exception as exc:
        # Only ordinary exceptions mark the run FAILED. A BaseException (e.g. Modal's graceful preemption
        # shutdown) leaves the marker 'running' so the automatic restart takes the resume / INCONCLUSIVE path.
        marker.finish(RS.STATUS_FAILED, error=repr(exc))
        ledger.record(phase="failed")
        raise


def run_eval_shard_stage(
    run: P.RunConfig, arm: str, shard: int, root: Path, commit,
) -> Dict[str, Any]:
    stage = f"eval-{arm}"
    eval_key = P.arm_run_id(run.run_id, stage)
    train_key = None if arm == "base" else P.arm_run_id(run.run_id, f"train-{arm}")
    root = Path(root)
    ledger = Ledger(root, eval_key, run.caps_usd[stage], commit=commit)
    setup_env(offline=True, root=str(root))
    up = import_upstream()
    cfg = build_cfg(run, up, for_eval=True)
    startup_asserts(run, up, cfg, arm, for_eval=True)
    out = eval_shard(run, arm, eval_key, train_key, shard, root, ledger, up, cfg)
    ledger.record(phase="eval-done")
    if commit is not None:
        commit()
    return out


def run_merge_stage(run: P.RunConfig, arm: str, root: Path, commit, repo_info: Dict[str, Any]) -> Dict[str, Any]:
    from cgrpo_ledger import sum_ledger_dir

    eval_key = P.arm_run_id(run.run_id, f"eval-{arm}")
    root = Path(root)
    res = merge_eval(run, arm, eval_key, root)
    res.update(common_record(run, repo_info, eval_key))
    res["ledger_usd"] = sum_ledger_dir(root / "ledger" / eval_key)
    res["eval_rung"] = run.eval_rung
    RS.write_json(root / "eval" / eval_key / "results_eval.json", res)
    if commit is not None:
        commit()
    return res
