"""Greedy re-check ablation: why did an independent greedy re-run score 73.54 percent vs our 77.03 percent?

Runs the seed-0 C-GRPO adapter (merged into the pinned Qwen2.5-7B-Instruct base) greedily over all 1,319
GSM8K test items under several settings, one container, configs in sequence, on a single H100:

    R  independent re-check protocol: its prompt (no newline after 'Answer:'), rep inherited (1.05), batch 16,
       test order, pad = <|im_end|>, LoRA left unmerged
    Q  as R with the LoRA merged (our eval's merge)
    P  as Q with rep 1.0
    B  as Q with our prompt (newline after 'Answer:')
    A  as B with rep 1.0
    C/D  batch 4 on our two-shard batching, pad = <|endoftext|> (D is our eval path; C has rep 1.05)

Prompts, gold canonicalisation and scoring are the upstream functions our eval used. Raw generated ids are
kept, so each item is scored two ways without a second generation: `full` (generation stops only on 151645,
as in our eval) and `stop2` (truncate at the first 151645 or 151643, as the independent re-check's default
generation_config does).

    modal run cgrpo-repro/recheck_greedy.py --stage prefetch --confirm-gpu-cost --run-id R
    modal run cgrpo-repro/recheck_greedy.py --stage smoke    --confirm-gpu-cost --run-id R
    modal run --detach cgrpo-repro/recheck_greedy.py --stage full --confirm-gpu-cost --run-id R

Profiles come from MODAL_PROFILE in the environment; this file holds no account names. Output goes to
/vol/recheck/<run_id>/ on the cgrpo-repro Volume; fetch with `modal volume get`.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
for _p in (str(HERE), "/root/cgrpo"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import modal  # noqa: E402

import cgrpo_ledger as L  # noqa: E402
import recheck_helpers as H  # noqa: E402

APP_NAME = "cgrpo-recheck"
VOLUME_NAME = os.environ.get("CGRPO_VOLUME_NAME", "cgrpo-repro")
VOL_ROOT = "/vol"
CU121_INDEX = "https://download.pytorch.org/whl/cu121"
GPU_STRING = "H100!"  # same GPU as the original eval (bf16 greedy numerics are kernel dependent)

MODEL_REPO = "Qwen/Qwen2.5-7B-Instruct"
MODEL_SHA = "a09a35458c702b33eeacc393d103063234e8bc28"
ADAPTER_REPO = "T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora"
ADAPTER_SUBFOLDER = "cgrpo"
OUTPUTS_REPO = "T0X1N/repro-2611.05591-cgrpo-outputs"
DATASET_NAME = "openai/gsm8k"
DATASET_CONFIG = "main"
DATASET_REVISION = "740312add88f781978c0658806c59bc2815b9866"

# name -> batch size, order, repetition_penalty (None = inherit the base generation_config, 1.05), pad id,
# prompt ("ours" = upstream format_prompt ending 'Answer:' + newline; "mli" = same without the final newline),
# merged (LoRA merged into the weights as in our eval, or left active as the independent re-check did)
CONFIGS: Dict[str, Dict[str, Any]] = {
    "R": {"bs": 16, "order": "test", "rep": None, "pad": H.IM_END, "prompt": "mli", "merged": False},
    "Q": {"bs": 16, "order": "test", "rep": None, "pad": H.IM_END, "prompt": "mli", "merged": True},
    "P": {"bs": 16, "order": "test", "rep": 1.0, "pad": H.IM_END, "prompt": "mli", "merged": True},
    "B": {"bs": 16, "order": "test", "rep": None, "pad": H.IM_END, "prompt": "ours", "merged": True},
    "A": {"bs": 16, "order": "test", "rep": 1.0, "pad": H.IM_END, "prompt": "ours", "merged": True},
    "C": {"bs": 4, "order": "ours", "rep": None, "pad": H.ENDOFTEXT, "prompt": "ours", "merged": True},
    "D": {"bs": 4, "order": "ours", "rep": 1.0, "pad": H.ENDOFTEXT, "prompt": "ours", "merged": True},
}
MLI_PROMPT = (  # the independent re-check's template, copied from its script
    "Solve the following math word problem.\n"
    "Show your reasoning step by step, then write the final numeric answer after '####'.\n"
    "\n"
    "Problem: {question}\n"
    "Answer:"
)
DEFAULT_CONFIGS = "R,Q,P,B,A"
SMOKE_CAP_USD = 0.8
FULL_CAP_USD = 5.0  # smoke runs (about $0.5) plus this stay under the $6 total


def _build_image() -> "modal.Image":
    img = modal.Image.debian_slim(python_version="3.10")
    if not modal.is_local():
        return img
    img = img.pip_install_from_requirements(str(HERE / "requirements.lock"), extra_index_url=CU121_INDEX)
    img = img.env({"PYTHONUNBUFFERED": "1", "HF_HUB_DISABLE_TELEMETRY": "1", "TOKENIZERS_PARALLELISM": "false"})
    return img.add_local_dir(
        str(HERE), "/root/cgrpo", ignore=["**/__pycache__", "*.pyc", "results", ".pytest_cache", "STATUS.md"],
    )


app = modal.App(APP_NAME)
vol = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
image = _build_image()
_CPU_KW: Dict[str, Any] = dict(cpu=2, memory=8192, image=image, volumes={VOL_ROOT: vol})
_GPU_KW: Dict[str, Any] = dict(
    gpu=GPU_STRING, cpu=L.CPU_CORES, memory=L.MEMORY_GIB * 1024, image=image, volumes={VOL_ROOT: vol},
)
STATIC_TIMEOUT_S = 4 * 3600
# `timeout` is the cap-derived backstop; the in-container ledger is the primary cap.
SMOKE_TIMEOUT_S = L.timeout_for_cap(SMOKE_CAP_USD, STATIC_TIMEOUT_S)
FULL_TIMEOUT_S = L.timeout_for_cap(FULL_CAP_USD, STATIC_TIMEOUT_S)


def inputs_dir() -> Path:
    return Path(VOL_ROOT) / "recheck" / "inputs"


@app.function(timeout=3600, **_CPU_KW)
def prefetch_fn() -> Dict[str, Any]:
    """CPU: model snapshot, adapter, GSM8K test split and our pos->test_index map into the Volume."""
    from datasets import load_dataset
    from huggingface_hub import HfApi, hf_hub_download, snapshot_download

    d = inputs_dir()
    d.mkdir(parents=True, exist_ok=True)
    model_path = snapshot_download(
        repo_id=MODEL_REPO, revision=MODEL_SHA, cache_dir=f"{VOL_ROOT}/models",
        allow_patterns=["*.json", "*.safetensors", "*.txt"],
    )
    adapter_sha = HfApi().model_info(ADAPTER_REPO).sha
    adapter_root = snapshot_download(
        repo_id=ADAPTER_REPO, revision=adapter_sha, cache_dir=f"{VOL_ROOT}/recheck/adapter",
        allow_patterns=[f"{ADAPTER_SUBFOLDER}/*"],
    )
    ds = load_dataset(DATASET_NAME, DATASET_CONFIG, revision=DATASET_REVISION, split="test")
    rows = [{"question": r["question"], "answer": r["answer"]} for r in ds]
    (d / "gsm8k_test.json").write_text(json.dumps(rows), encoding="utf-8")
    res = hf_hub_download(OUTPUTS_REPO, "eval/cgrpo/results_eval.json", repo_type="dataset")
    items = json.load(open(res, encoding="utf-8"))["items"]
    pos_map = {int(r["pos"]): int(r["test_index"]) for r in items}
    (d / "pos_to_test_index.json").write_text(json.dumps(pos_map), encoding="utf-8")
    info = {
        "model_path": model_path, "adapter_dir": os.path.join(adapter_root, ADAPTER_SUBFOLDER),
        "adapter_sha": adapter_sha, "n_test": len(rows), "n_pos_map": len(pos_map),
    }
    (d / "prefetch.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    vol.commit()
    return info


def _read_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def _append_jsonl(path: Path, rec: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def _run(run_id: str, cap_usd: float, config_names: List[str], limit: Optional[int]) -> Dict[str, Any]:
    import gc as gc_mod
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, __version__ as tf_version

    ledger = L.Ledger(VOL_ROOT, f"recheck-{run_id}", cap_usd, commit=vol.commit)
    vol.reload()
    info = json.loads((inputs_dir() / "prefetch.json").read_text(encoding="utf-8"))
    # prefetch recorded realpaths under the Volume's internal mount; rebuild them under /vol
    info["model_path"] = (f"{VOL_ROOT}/models/models--{MODEL_REPO.replace('/', '--')}/snapshots/{MODEL_SHA}")
    info["adapter_dir"] = (f"{VOL_ROOT}/recheck/adapter/models--{ADAPTER_REPO.replace('/', '--')}"
                           f"/snapshots/{info['adapter_sha']}/{ADAPTER_SUBFOLDER}")
    rows = json.loads((inputs_dir() / "gsm8k_test.json").read_text(encoding="utf-8"))
    pos_map = {int(k): int(v) for k, v in json.loads((inputs_dir() / "pos_to_test_index.json").read_text()).items()}
    assert len(rows) == 1319 and len(pos_map) == 1319 and sorted(pos_map.values()) == list(range(1319))

    sys.path.insert(0, "/root/cgrpo/upstream")
    import data as up_data
    import generation as up_gen
    import verifier as up_ver

    ds_name = DATASET_NAME
    out_dir = Path(VOL_ROOT) / "recheck" / run_id
    tok = AutoTokenizer.from_pretrained(info["model_path"], use_fast=True, trust_remote_code=False,
                                        local_files_only=True)
    tok.padding_side = "left"
    tok.chat_template = None  # same as our eval
    default_pad = tok.pad_token_id
    assert tok.eos_token_id == H.IM_END and default_pad == H.ENDOFTEXT, (tok.eos_token_id, default_pad)
    assert torch.cuda.is_available() and torch.cuda.device_count() == 1
    dev = "cuda:0"

    def load_model(merged: bool) -> Any:
        """Base + adapter on the GPU. merged=True is our eval's merge_and_unload; False leaves the LoRA active
        (the independent re-check). A merged model cannot be unmerged exactly in bf16, so switching reloads."""
        base = AutoModelForCausalLM.from_pretrained(info["model_path"], dtype=torch.bfloat16, device_map=None,
                                                    trust_remote_code=False, local_files_only=True)
        m = PeftModel.from_pretrained(base, info["adapter_dir"], local_files_only=True)
        if merged:
            m = m.merge_and_unload()
        m.to(dev)
        m.eval()
        return m

    cur_merged = CONFIGS[config_names[0]]["merged"]
    model = load_model(cur_merged)
    gcfg = model.generation_config
    gen_cfg = {"repetition_penalty": gcfg.repetition_penalty, "eos_token_id": gcfg.eos_token_id,
               "temperature": gcfg.temperature, "top_p": gcfg.top_p, "top_k": gcfg.top_k}
    ledger.step_done(0, "loaded")

    exs = [up_data.extract_example(r, ds_name) for r in rows]  # (question, gold) in test order
    prompts_all = {"ours": [up_data.format_prompt(q, ds_name) for q, _ in exs]}
    prompts_all["mli"] = [H.no_newline_prompt(p) for p in prompts_all["ours"]]
    for r, p in zip(rows, prompts_all["mli"]):  # byte-identical to the independent re-check's PROMPT.format
        assert p == MLI_PROMPT.format(question=r["question"])
    golds_all = [up_ver.canonicalize_answer(g, ds_name) for _, g in exs]
    test_to_pos = {t: p for p, t in pos_map.items()}

    def score(text: str, gold_c: str, raw_gold: str) -> Dict[str, Any]:
        ext = up_ver.canonicalize_answer(text, ds_name)
        hit = int(up_ver.verify_answer(f"#### {ext}", f"#### {gold_c}", ds_name))
        return {"ext": ext, "hit": hit, "hit_vg": int(up_ver.verify_gsm8k(text, raw_gold))}

    meta: Dict[str, Any] = {
        "run_id": run_id, "gpu": torch.cuda.get_device_name(0), "torch": str(torch.__version__),
        "transformers": str(tf_version), "generation_config": gen_cfg, "adapter_sha": info["adapter_sha"],
        "limit": limit, "configs": {}, "generate_n_check": None,
    }
    status, status_msg = "complete", ""
    try:
        for name in config_names:
            spec = CONFIGS[name]
            if spec["merged"] != cur_merged:
                del model
                gc_mod.collect()
                torch.cuda.empty_cache()
                model = load_model(spec["merged"])
                cur_merged = spec["merged"]
            tok.pad_token = tok.convert_ids_to_tokens(spec["pad"])
            assert tok.pad_token_id == spec["pad"], (tok.pad_token_id, spec["pad"])
            if spec["order"] == "test":
                batches = H.test_order_batches(1319, spec["bs"], limit)
                tests = [list(b) for b in batches]
            else:
                batches = H.ours_batches(1319, spec["bs"], 2, limit)
                tests = [[pos_map[p] for p in b] for b in batches]
            path = out_dir / f"items_{name}.jsonl"
            done = {int(r["test_index"]) for r in _read_jsonl(path)}
            t0 = time.monotonic()
            for b_i, tis in enumerate(tests):
                if all(t in done for t in tis):
                    continue
                prompts = [prompts_all[spec["prompt"]][t] for t in tis]
                inputs = tok(prompts, return_tensors="pt", padding=True, truncation=True,
                             add_special_tokens=True).to(dev)
                kw: Dict[str, Any] = dict(
                    do_sample=False, max_new_tokens=H.MAX_NEW_TOKENS, num_return_sequences=1,
                    pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id, use_cache=True,
                    no_repeat_ngram_size=0,
                )
                if spec["rep"] is not None:
                    kw["repetition_penalty"] = spec["rep"]
                with torch.no_grad():
                    out = model.generate(**inputs, **kw)
                in_len = inputs["input_ids"].shape[1]
                new_all = out[:, in_len:].tolist()
                for i, t in enumerate(tis):
                    ids = H.trim_generated(new_all[i])
                    p_ids = inputs["input_ids"][i][inputs["attention_mask"][i].bool()].tolist()
                    view_ids = {"full": ids, "stop2": H.cut_at_first_stop(ids)}
                    rec: Dict[str, Any] = {
                        "config": name, "test_index": t, "pos": test_to_pos[t], "gold": golds_all[t],
                        "n_new": len(ids), "ids": ids,
                    }
                    rec.update(H.truncation_flags(ids))
                    for view, vids in view_ids.items():
                        dec = tok.decode(p_ids + vids, skip_special_tokens=True)
                        comp = H.extract_completion(dec, prompts[i])
                        sc = score(comp, golds_all[t], rows[t]["answer"])
                        rec[f"text_{view}"] = comp
                        rec[f"ext_{view}"] = sc["ext"]
                        rec[f"hit_{view}"] = sc["hit"]
                        rec[f"hit_{view}_vg"] = sc["hit_vg"]
                    _append_jsonl(path, rec)
                if name == "D" and meta["generate_n_check"] is None:
                    # literal upstream path on the same batch: must reproduce our 'full' text exactly
                    ref = up_gen.generate_n(model, tok, prompts, 1, H.MAX_NEW_TOKENS, temperature=None, top_p=1.0,
                                            device=torch.device(dev), repetition_penalty=1.0)
                    ref_txt = [H.extract_completion(r[0], p) for r, p in zip(ref, prompts)]
                    mine = [r["text_full"] for r in _read_jsonl(path)[-len(tis):]]
                    assert spec["prompt"] == "ours"
                    meta["generate_n_check"] = {"n": len(tis), "identical": sum(a == b for a, b in zip(ref_txt, mine))}
                ledger.step_done(b_i + 1, f"cfg-{name}")
            items = _read_jsonl(path)
            summ = H.summarize_items(items)
            summ.update({"config": name, "spec": spec, "effective_pad_id": tok.pad_token_id,
                         "wall_s": time.monotonic() - t0, "status": "complete"})
            meta["configs"][name] = summ
            _write_json(out_dir / f"summary_{name}.json", summ)
    except L.CapReached as exc:
        status, status_msg = "PARTIAL (cap)", str(exc)
        for name in config_names:
            if name not in meta["configs"]:
                items = _read_jsonl(out_dir / f"items_{name}.jsonl")
                if items:
                    s = H.summarize_items(items)
                    s.update({"config": name, "spec": CONFIGS[name], "status": "partial"})
                    meta["configs"][name] = s
    total = ledger.record(phase="done")
    meta.update({"status": status, "status_msg": status_msg, "ledger_usd": total, "cap_usd": cap_usd,
                 "rate_usd_per_h": L.rate_usd_per_hour(), "elapsed_s": ledger.elapsed_s()})
    _write_json(out_dir / "summary.json", meta)
    vol.commit()
    return meta


@app.function(timeout=SMOKE_TIMEOUT_S, **_GPU_KW)
def smoke_fn(run_id: str, configs: str, limit: int) -> Dict[str, Any]:
    return _run(run_id, SMOKE_CAP_USD, configs.split(","), limit)


@app.function(timeout=FULL_TIMEOUT_S, **_GPU_KW)
def full_fn(run_id: str, configs: str) -> Dict[str, Any]:
    return _run(run_id, FULL_CAP_USD, configs.split(","), None)


@app.local_entrypoint()
def main(stage: str = "none", confirm_gpu_cost: bool = False, run_id: str = "", configs: str = DEFAULT_CONFIGS,
         limit: int = 32) -> None:
    if stage not in ("prefetch", "smoke", "full"):
        raise SystemExit("choose --stage prefetch|smoke|full")
    if not confirm_gpu_cost:
        raise SystemExit("refused: this spends Modal money; add --confirm-gpu-cost")
    if not run_id:
        raise SystemExit("refused: --run-id is required")
    names = configs.split(",")
    bad = [n for n in names if n not in CONFIGS]
    if bad:
        raise SystemExit(f"unknown configs {bad}; known {sorted(CONFIGS)}")
    if stage == "prefetch":
        print(json.dumps(prefetch_fn.remote(), indent=2))
    elif stage == "smoke":
        print(json.dumps(smoke_fn.remote(run_id, configs, limit), indent=2))
    else:
        print(json.dumps(full_fn.remote(run_id, configs), indent=2))
