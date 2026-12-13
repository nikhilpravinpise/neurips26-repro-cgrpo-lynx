#!/usr/bin/env python3
"""C-GRPO reproduction runner: one Modal app, one CLI (docs/PLAN.md s4.4).

Local, $0 (no Modal auth, no network):
    python repro_cgrpo.py --stage none                # validate config, print plan and projected cost
Modal (spends money; every stage below needs --confirm-gpu-cost and an explicit --run-id):
    modal run [--detach] repro_cgrpo.py --stage prefetch --confirm-gpu-cost --run-id R
    modal run --detach repro_cgrpo.py --stage train-cgrpo --confirm-gpu-cost --run-id R
    modal run --detach repro_cgrpo.py --stage train-g32   --confirm-gpu-cost --run-id R
    modal run repro_cgrpo.py --stage eval-cgrpo --confirm-gpu-cost --run-id R
    modal run repro_cgrpo.py --stage eval-g32   --confirm-gpu-cost --run-id R
    python verdict.py ...  (or --stage verdict, local CPU)
    modal run repro_cgrpo.py --stage all --smoke --confirm-gpu-cost --run-id R   # T5a path

Stages: none | prefetch | train-cgrpo | train-g32 | eval-cgrpo | eval-g32 | eval-base | verdict | all.
Profiles come from MODAL_PROFILE in the environment; this file holds no account names.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

HERE = Path(__file__).resolve().parent
for _p in (str(HERE), "/root/cgrpo"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import modal  # noqa: E402

import cgrpo_ledger as L  # noqa: E402
import cgrpo_protocol as P  # noqa: E402
import cgrpo_runstate as RS  # noqa: E402

APP_NAME = "cgrpo-repro"
VOLUME_NAME = os.environ.get("CGRPO_VOLUME_NAME", "cgrpo-repro")
VOL_ROOT = "/vol"
CU121_INDEX = "https://download.pytorch.org/whl/cu121"

# CLI contract (checked by tests): argparse flags and local_entrypoint parameters must cover these.
CONTRACT_FLAGS = (
    "--stage", "--smoke", "--confirm-gpu-cost", "--run-id", "--cap-usd", "--seed",
    "--steps", "--k-max", "--ckpt-every",
)
EXTRA_FLAGS = (
    "--recalibrate-every", "--n-cal", "--n-eval", "--eval-rung", "--eval-shards",
    "--resume-enabled", "--kill-at-step", "--scale-deviation", "--workspace", "--out-dir",
)


# --------------------------------------------------------------------------------------
# CLI (shared by `python repro_cgrpo.py` and the `modal run` local entrypoint)
# --------------------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="repro_cgrpo.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--stage", default="none", choices=P.STAGES,
                    help="; ".join(f"{k}: {v}" for k, v in P.STAGE_HELP.items()))
    ap.add_argument("--smoke", action="store_true",
                    help="scoped smoke overrides (steps 20, n_cal 40, n_eval 50, smoke caps); never a verdict input")
    ap.add_argument("--confirm-gpu-cost", action="store_true",
                    help="required for every stage that spends Modal money; otherwise the runner refuses")
    ap.add_argument("--run-id", default=None, help="base run id (required for Modal stages); arms add a suffix")
    ap.add_argument("--cap-usd", type=float, default=None,
                    help="ledger cap per GPU stage launched (default: train-cgrpo 45, train-g32 40, eval 18)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=None, help="pinned 300; smoke or --scale-deviation only")
    ap.add_argument("--k-max", type=int, default=None, help="pinned 32; smoke only")
    ap.add_argument("--ckpt-every", type=int, default=None, help="checkpoint cadence (default 5)")
    ap.add_argument("--recalibrate-every", type=int, default=None, help="pinned 50; smoke only (T4 uses 4)")
    ap.add_argument("--n-cal", type=int, default=None, help="pinned 200; smoke only")
    ap.add_argument("--n-eval", type=int, default=None, help="pinned 1319; smoke only")
    ap.add_argument("--eval-rung", default=None, choices=tuple(P.EVAL_RUNGS),
                    help="eval ladder rung a|b|c (fixed at G1-C); default a")
    ap.add_argument("--eval-shards", type=int, default=0, help="GPU shards per eval (0: cgrpo 2, g32 4, smoke 1)")
    ap.add_argument("--calib-batch-size", type=int, default=P.CALIB_BATCH_DEFAULT,
                    help=f"prompts per generate call, calibration only ({P.CALIB_BATCH_MIN}..{P.CALIB_BATCH_MAX}, "
                         f"default {P.CALIB_BATCH_DEFAULT}); training batch_size stays 4; disclosed deviation")
    ap.add_argument("--resume-enabled", action="store_true",
                    help="allow resume from the last checkpoint after a preemption restart "
                         "(set only after T4-kill passed); otherwise a restart writes INCONCLUSIVE (preempted)")
    ap.add_argument("--kill-at-step", type=int, default=0, help="T4-kill test hook (needs --smoke)")
    ap.add_argument("--scale-deviation", action="store_true",
                    help="allow --steps below 300 outside smoke (labelled in the results JSON)")
    ap.add_argument("--workspace", default=None,
                    help="workspace label such as W1 (not a profile name); default env CGRPO_WORKSPACE_LABEL")
    ap.add_argument("--out-dir", default="results", help="local directory for result JSON files")
    return ap


def config_from_args(ns: argparse.Namespace) -> P.RunConfig:
    return P.build_run_config(
        stage=ns.stage, smoke=ns.smoke, confirm_gpu_cost=ns.confirm_gpu_cost, run_id=ns.run_id,
        cap_usd=ns.cap_usd, seed=ns.seed, steps=ns.steps, k_max=ns.k_max, ckpt_every=ns.ckpt_every,
        recalibrate_every=ns.recalibrate_every, n_cal=ns.n_cal, n_eval=ns.n_eval, eval_rung=ns.eval_rung,
        eval_shards=ns.eval_shards, calib_batch_size=ns.calib_batch_size,
        resume_enabled=ns.resume_enabled, kill_at_step=ns.kill_at_step,
        scale_deviation=ns.scale_deviation,
        workspace=ns.workspace or os.environ.get("CGRPO_WORKSPACE_LABEL", "unspecified"),
    )


def plan_text(run: P.RunConfig) -> str:
    """Human-readable plan and projected cost. Pure; makes no Modal call."""
    rate = L.rate_usd_per_hour()
    lines: List[str] = []
    add = lines.append
    add("C-GRPO reproduction runner - dry-run plan (no Modal calls were made)")
    add(f"  stage={run.stage} smoke={run.smoke} run_id={run.run_id} seed={run.seed} workspace={run.workspace}")
    add(f"  upstream {P.UPSTREAM_REPO}@{P.UPSTREAM_SHA[:12]} + patches 01 (binary reward) "
        "and 02 (eval T=1.0, top_p=1.0)")
    add(f"  model {P.MODEL_REPO}@{P.MODEL_SNAPSHOT_SHA[:12]}  "
        f"data {P.DATASET_NAME}:{P.DATASET_CONFIG}@{P.DATASET_REVISION[:12]}")
    add("  pins: " + ", ".join(
        f"{k}={v}" for k, v in P.expected_trainconfig_values(run).items()
        if k in ("lora_r", "lora_alpha", "lora_dropout", "lr", "beta_kl", "batch_size", "steps", "n_train",
                 "n_cal", "recalibrate_every", "k_values", "max_new_tokens", "temperature", "top_p")))
    add(f"        k_max={run.k_max} delta={P.DELTA_MODE} epsilon={P.EPSILON} "
        f"baseline_n_rollouts={P.BASELINE_N_ROLLOUTS} "
        f"reward_set={{1,0,-1}} eval T={P.EVAL_TEMPERATURE} top_p={P.EVAL_TOP_P} Ave@{P.EVAL_AVE_K}")
    add(f"  calibration generation batch: {run.calib_batch_size} prompts per call (training batch_size "
        f"{P.TRAINCONFIG_PINS['batch_size']}); est. peak {P.calib_peak_gib(run.calib_batch_size):.0f} GiB of "
        f"{P.GPU_MEM_GIB:.0f}")
    if run.smoke:
        add(f"  SMOKE overrides (scoped to --smoke): steps={run.steps} n_cal={run.n_cal} n_eval={run.n_eval} "
            f"recalibrate_every={run.recalibrate_every} ckpt_every={run.ckpt_every}")
    elif run.scale_deviation:
        add(f"  SCALE DEVIATION: steps={run.steps} instead of 300 (labelled in the results JSON)")
    add(f"  hardware: gpu={P.GPU_STRING} cpu={P.CPU_CORES} memory={P.MEMORY_GIB} GiB; ledger rate "
        f"${rate:.4f}/h (H100 ${L.GPU_USD_PER_H}/h + cpu + memory)")
    stages = _stages_of(run.stage)
    total_proj = 0.0
    total_cap = 0.0
    for st in stages:
        if st in P.GPU_STAGES:
            cap = run.caps_usd[st]
            total_cap += cap
            hours = P.PAPER_GPU_HOURS.get(st)
            if hours and not run.smoke:
                proj = hours * rate
                total_proj += proj
                add(f"  - {st}: paper {hours} H100-h -> ~${proj:.2f} at ledger rate; cap ${cap:.2f}; "
                    f"exit at cap, overshoot <= one step")
            else:
                add(f"  - {st}: cap ${cap:.2f} (ledger stops the stage at the cap)")
        else:
            add(f"  - {st}: {P.STAGE_HELP[st]}")
    if total_cap:
        add(f"  projected GPU spend (paper hours): ~${total_proj:.2f}; summed caps: ${total_cap:.2f}")
    if run.stage in P.CONFIRM_STAGES:
        add("  this stage spends Modal money and was confirmed with --confirm-gpu-cost")
    else:
        add("  $0 stage: nothing launched")
    return "\n".join(lines)


def _stages_of(stage: str) -> List[str]:
    if stage == "all":
        return ["prefetch", "train-cgrpo", "train-g32", "eval-cgrpo", "eval-g32", "verdict"]
    if stage == "none":
        return ["prefetch", "train-cgrpo", "train-g32", "eval-cgrpo", "eval-g32", "verdict"]
    return [stage]


# --------------------------------------------------------------------------------------
# Modal definitions (lazy objects; no API call at import time)
# --------------------------------------------------------------------------------------
def _build_image() -> "modal.Image":
    img = modal.Image.debian_slim(python_version="3.10")
    if not modal.is_local():
        return img  # inside the container the image is already built
    lock = HERE / "requirements.lock"
    img = img.pip_install_from_requirements(str(lock), extra_index_url=CU121_INDEX)
    img = img.env({
        "PYTHONUNBUFFERED": "1",
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "TOKENIZERS_PARALLELISM": "false",
        "WANDB_MODE": "disabled",
    })
    return img.add_local_dir(
        str(HERE), "/root/cgrpo",
        ignore=["**/__pycache__", "*.pyc", "results", ".pytest_cache", "STATUS.md"],
    )


app = modal.App(APP_NAME)
vol = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
image = _build_image()

_GPU_KW: Dict[str, Any] = dict(
    gpu=P.GPU_STRING,
    cpu=(P.CPU_CORES, P.CPU_CORES),
    memory=(P.MEMORY_MIB, P.MEMORY_MIB),
    image=image,
    volumes={VOL_ROOT: vol},
)
_CPU_KW: Dict[str, Any] = dict(cpu=2, memory=8192, image=image, volumes={VOL_ROOT: vol})
TRAIN_TIMEOUT_S = 86400
EVAL_TIMEOUT_S = 4 * 3600

# No `retries=`: Modal restarts a preempted input anyway, and retries would also relaunch code bugs
# and spend money. `timeout` is per attempt, not a spend cap; the ledger is the cap.


def _run_from(d: Dict[str, Any]) -> P.RunConfig:
    d = dict(d)
    d["k_values"] = tuple(d["k_values"])
    return P.RunConfig(**d)


@app.function(timeout=3600, **_CPU_KW)
def prefetch_fn(repo_info: Dict[str, Any]) -> Dict[str, Any]:
    """CPU: pinned model snapshot and GSM8K revision into the Volume."""
    os.environ["HF_HOME"] = f"{VOL_ROOT}/hf"
    os.environ["HF_DATASETS_CACHE"] = f"{VOL_ROOT}/datasets"
    from datasets import load_dataset
    from huggingface_hub import snapshot_download

    path = snapshot_download(
        repo_id=P.MODEL_REPO, revision=P.MODEL_SNAPSHOT_SHA, cache_dir=f"{VOL_ROOT}/models",
        allow_patterns=["*.json", "*.safetensors", "*.txt"],
    )
    expected = f"{VOL_ROOT}/models/models--Qwen--Qwen2.5-7B-Instruct/snapshots/{P.MODEL_SNAPSHOT_SHA}"
    assert os.path.realpath(path) == os.path.realpath(expected), f"unexpected snapshot path {path}"
    ds = load_dataset(P.DATASET_NAME, P.DATASET_CONFIG, revision=P.DATASET_REVISION)
    info = {
        "model_path": expected,
        "gsm8k_rows": {k: len(v) for k, v in ds.items()},
        "dataset_revision": P.DATASET_REVISION,
        "model_snapshot_sha": P.MODEL_SNAPSHOT_SHA,
    }
    with open(f"{VOL_ROOT}/prefetch.json", "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    vol.commit()
    return info


@app.function(timeout=TRAIN_TIMEOUT_S, **_GPU_KW)
def train_fn(run_dict: Dict[str, Any], arm: str, repo_info: Dict[str, Any]) -> Dict[str, Any]:
    """GPU: one training arm. Ledger from function entry; attempt marker; 5-step checkpoints."""
    import cgrpo_loops as CL

    return CL.run_train_stage(_run_from(run_dict), arm, Path(VOL_ROOT), vol.commit,
                              modal.current_input_id(), repo_info)


@app.function(timeout=EVAL_TIMEOUT_S, **_GPU_KW)
def eval_shard_fn(run_dict: Dict[str, Any], arm: str, shard: int) -> Dict[str, Any]:
    """GPU: one eval shard (per-item JSONL on the Volume; resumable, ledgered per batch)."""
    import cgrpo_loops as CL

    return CL.run_eval_shard_stage(_run_from(run_dict), arm, shard, Path(VOL_ROOT), vol.commit)


@app.function(timeout=1800, **_CPU_KW)
def merge_eval_fn(run_dict: Dict[str, Any], arm: str, repo_info: Dict[str, Any]) -> Dict[str, Any]:
    import cgrpo_loops as CL

    vol.reload()
    return CL.run_merge_stage(_run_from(run_dict), arm, Path(VOL_ROOT), vol.commit, repo_info)


@app.function(timeout=600, **_CPU_KW)
def fetch_fn(run_dict: Dict[str, Any], arm: str) -> Dict[str, Any]:
    """CPU: read this arm's saved result JSONs from the Volume (detached runs leave nothing locally)."""
    run = _run_from(run_dict)
    root = Path(VOL_ROOT)
    vol.reload()
    out: Dict[str, Any] = {}
    for name, path in (
        ("train", root / "runs" / P.arm_run_id(run.run_id, f"train-{arm}") / "results_train.json"),
        ("eval", root / "eval" / P.arm_run_id(run.run_id, f"eval-{arm}") / "results_eval.json"),
    ):
        out[name] = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    return out


# --------------------------------------------------------------------------------------
# local orchestration (runs on the user's machine under `modal run`)
# --------------------------------------------------------------------------------------
def _repo_info() -> Dict[str, Any]:
    info: Dict[str, Any] = {"repo_commit": None, "repo_dirty": None}
    try:
        info["repo_commit"] = subprocess.run(
            ["git", "-C", str(HERE), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        info["repo_dirty"] = bool(subprocess.run(
            ["git", "-C", str(HERE), "status", "--porcelain", "--", str(HERE)],
            capture_output=True, text=True, check=True).stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        pass
    lock = HERE / "requirements.lock"
    info["lock_sha256"] = hashlib.sha256(lock.read_bytes()).hexdigest() if lock.is_file() else None
    info["patches_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((HERE / "patches").glob("*.patch"))
    }
    return info


def _save(out_dir: Path, run_id: str, name: str, obj: Dict[str, Any]) -> Path:
    d = out_dir / run_id
    d.mkdir(parents=True, exist_ok=True)
    p = d / name
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
    return p


def _train_fn_for(run: P.RunConfig, arm: str):
    """train_fn with a per-attempt timeout derived from the arm's cap (ledger backstop)."""
    return train_fn.with_options(timeout=L.timeout_for_cap(run.caps_usd[f"train-{arm}"], TRAIN_TIMEOUT_S))


def _eval_arm(run: P.RunConfig, arm: str, repo_info: Dict[str, Any], out_dir: Path) -> Dict[str, Any]:
    n = P.eval_shards_for(run, arm)
    rd = run.as_dict()
    shard_cap = run.caps_usd[f"eval-{arm}"] / n
    shard_fn = eval_shard_fn.with_options(timeout=L.timeout_for_cap(shard_cap, EVAL_TIMEOUT_S))
    shard_results = list(shard_fn.map([rd] * n, [arm] * n, list(range(n))))
    res = merge_eval_fn.remote(rd, arm, repo_info)
    res["shard_results"] = shard_results
    _save(out_dir, run.run_id, f"eval_{arm}.json", res)
    return res


def run_stages(run: P.RunConfig) -> None:
    """Dispatch a validated RunConfig. Only reached after the refusal checks passed."""
    out_dir = Path(os.environ.get("CGRPO_OUT_DIR", "results"))
    info = _repo_info()
    rd = run.as_dict()
    st = run.stage
    if st in ("prefetch", "all"):
        print(json.dumps(prefetch_fn.remote(info), indent=2))
    if st in ("train-cgrpo", "train-g32"):
        arm = st.split("-")[1]
        res = _train_fn_for(run, arm).remote(rd, arm, info)
        print(f"{st}: status={res['status']} steps_done={res.get('steps_done')} ledger=${res.get('ledger_usd', 0):.2f}")
        _save(out_dir, run.run_id, f"train_{arm}.json", res)
    if st == "all":
        calls = {arm: _train_fn_for(run, arm).spawn(rd, arm, info) for arm in ("cgrpo", "g32")}
        for arm, call in calls.items():
            res = call.get()
            print(f"train-{arm}: status={res['status']} steps_done={res.get('steps_done')} "
                  f"ledger=${res.get('ledger_usd', 0):.2f}")
            _save(out_dir, run.run_id, f"train_{arm}.json", res)
            if res["status"] != RS.STATUS_COMPLETE:
                raise SystemExit(f"train-{arm} ended {res['status']}; not continuing to eval")
    if st in ("eval-cgrpo", "eval-g32", "eval-base"):
        res = _eval_arm(run, st.split("-")[1], info, out_dir)
        print(f"{st}: status={res['status']} ave32={res.get('ave32_mean')} greedy={res.get('greedy_acc')}")
    if st == "all":
        for arm in ("cgrpo", "g32"):
            res = _eval_arm(run, arm, info, out_dir)
            print(f"eval-{arm}: status={res['status']} ave32={res.get('ave32_mean')} greedy={res.get('greedy_acc')}")
    if st in ("fetch-cgrpo", "fetch-g32"):
        arm = st.split("-")[1]
        got = fetch_fn.remote(rd, arm)
        for kind in ("train", "eval"):
            if got[kind] is None:
                print(f"{st}: no {kind} result on this Volume for run id {run.run_id}")
            else:
                print(f"{st}: saved {_save(out_dir, run.run_id, f'{kind}_{arm}.json', got[kind])}")
    if st in ("verdict", "all"):
        if run.smoke:
            print("smoke run: verdict skipped (smoke results are never a verdict input)")
            return
        import verdict as V

        d = out_dir / run.run_id
        rc = V.main([
            "--cgrpo-train", str(d / "train_cgrpo.json"), "--cgrpo-eval", str(d / "eval_cgrpo.json"),
            "--g32-eval", str(d / "eval_g32.json"), "--out", str(d / "verdict.json"),
        ])
        if rc:
            raise SystemExit(rc)


def _cli_run(run: P.RunConfig, in_modal: bool) -> int:
    print(plan_text(run))
    if run.stage == "none":
        return 0
    if run.stage == "verdict":
        run_stages(run)
        return 0
    if not in_modal:
        print("\nModal stages must be launched with `modal run` (add --detach for training arms):\n"
              "  modal run [--detach] cgrpo-repro/repro_cgrpo.py --stage ... --confirm-gpu-cost --run-id ...",
              file=sys.stderr)
        return 2
    run_stages(run)
    return 0


def _main(
    stage: str = "none", smoke: bool = False, confirm_gpu_cost: bool = False, run_id: str = "",
    cap_usd: float = -1.0, seed: int = 0, steps: int = -1, k_max: int = -1, ckpt_every: int = -1,
    recalibrate_every: int = -1, n_cal: int = -1, n_eval: int = -1, eval_rung: str = "",
    eval_shards: int = 0, calib_batch_size: int = P.CALIB_BATCH_DEFAULT, resume_enabled: bool = False,
    kill_at_step: int = 0, scale_deviation: bool = False, workspace: str = "", out_dir: str = "results",
) -> None:
    """`modal run` local entrypoint. Sentinels (-1, "") mean 'not given'."""
    os.environ["CGRPO_OUT_DIR"] = out_dir

    def opt(v):
        return None if v in (-1, -1.0, "") else v

    try:
        run = P.build_run_config(
            stage=stage, smoke=smoke, confirm_gpu_cost=confirm_gpu_cost, run_id=opt(run_id),
            cap_usd=opt(cap_usd), seed=seed, steps=opt(steps), k_max=opt(k_max), ckpt_every=opt(ckpt_every),
            recalibrate_every=opt(recalibrate_every), n_cal=opt(n_cal), n_eval=opt(n_eval),
            eval_rung=opt(eval_rung), eval_shards=eval_shards, calib_batch_size=calib_batch_size,
            resume_enabled=resume_enabled,
            kill_at_step=kill_at_step, scale_deviation=scale_deviation,
            workspace=workspace or os.environ.get("CGRPO_WORKSPACE_LABEL", "unspecified"),
        )
    except P.ProtocolError as exc:
        raise SystemExit(f"refused: {exc}")
    rc = _cli_run(run, in_modal=True)
    if rc:
        raise SystemExit(rc)


main = app.local_entrypoint()(_main)


def cli(argv: Optional[Sequence[str]] = None) -> int:
    ns = build_parser().parse_args(argv)
    os.environ["CGRPO_OUT_DIR"] = ns.out_dir
    try:
        run = config_from_args(ns)
    except P.ProtocolError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    return _cli_run(run, in_modal=False)


if __name__ == "__main__":
    sys.exit(cli())
