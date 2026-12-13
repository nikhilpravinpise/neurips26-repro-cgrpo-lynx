"""Modal app definition and driver. Imported ONLY by GPU/prefetch stages (never by `--stage none`).

Two images: the vLLM 0.34.0 image (Py 3.11) runs every LYNX stage; the DEER image (vllm 0.6.1,
transformers 4.45.2, antlr4 4.7.2) runs only the DEER baseline. No secrets are mounted (public models and
datasets). The Modal workspace is whatever the local profile points to; results record only the --workspace label.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import modal
import protocol as P
from ledger import GPU_STAGE, STATIC_TIMEOUT_S, Ledger, TooManyAttempts, per_call_cap, timeout_for_cap

HERE = Path(__file__).resolve().parent
SRC = "/root/lynx_repro_src"
VOLUME_NAME = "lynx-repro-vol"

app = modal.App("lynx-repro")
vol = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)

_code = dict(remote_path=SRC, ignore=["__pycache__", "*.pyc", "requirements", "patches/*.orig"])

lynx_image = (
    modal.Image.debian_slim(python_version=P.LYNX_PYTHON)
    .pip_install_from_requirements(str(HERE / "requirements" / "lynx.lock.txt"))
    .env(
        {
            "PYTHONPATH": SRC,
            "HF_HOME": "/vol/hf",
            "LYNX_VOL": "/vol",
            "TOKENIZERS_PARALLELISM": "false",
            # T2 (2026-12-09): FlashInfer's sampler JIT-compiles with the image's nvcc, which does not match
            # its bundled CUDA 13 headers, and vLLM engine start fails. The PyTorch-native sampler is used.
            "VLLM_USE_FLASHINFER_SAMPLER": "0",
        }
    )
    .add_local_dir(str(HERE), **_code)
)

deer_image = (
    modal.Image.debian_slim(python_version=P.LYNX_PYTHON)
    .apt_install("git")
    .pip_install_from_requirements(str(HERE / "requirements" / "deer.lock.txt"))
    .add_local_file(str(HERE / "patches" / "deer-trial-log.patch"), "/tmp/deer-trial-log.patch", copy=True)
    .run_commands(
        f"git clone {P.DEER_REPO} /opt/DEER && cd /opt/DEER && git checkout {P.DEER_COMMIT}"
        " && git apply -p1 /tmp/deer-trial-log.patch"
    )
    .env({"PYTHONPATH": SRC, "LYNX_VOL": "/vol", "HF_HOME": "/vol/hf"})
    .add_local_dir(str(HERE), **_code)
)

_vols = {"/vol": vol}
_gpu = dict(gpu=P.GPU, cpu=4.0, memory=32768, volumes=_vols, timeout=STATIC_TIMEOUT_S)


@app.function(image=lynx_image, cpu=2.0, memory=4096, volumes=_vols, timeout=600)
def ledger_start(run_id: str, cap_usd: float, max_attempts: int) -> dict[str, Any]:
    import datetime

    import remote_common as R
    from ledger import CapExceeded

    vol.reload()
    d = R.run_dir(run_id)
    led = R.load_ledger(run_id) if (d / "ledger.json").exists() else Ledger(run_id, cap_usd)
    try:
        attempt = led.start_attempt(max_attempts, datetime.datetime.now(datetime.UTC).isoformat())
    except (CapExceeded, TooManyAttempts) as exc:
        return {"ok": False, "error": str(exc), "spent_usd": led.spent_usd}
    R.save_ledger_header(led)
    vol.commit()
    return {"ok": True, "attempt": attempt, "remaining_usd": led.remaining_usd}


@app.function(image=lynx_image, cpu=2.0, memory=4096, volumes=_vols, timeout=600)
def ledger_finish(run_id: str, attempt: int, status: str) -> dict[str, Any]:
    import datetime

    import remote_common as R

    vol.reload()
    led = R.load_ledger(run_id)
    led.finish_attempt(attempt, datetime.datetime.now(datetime.UTC).isoformat(), status)
    R.save_ledger_header(led)
    vol.commit()
    return {"spent_usd": led.spent_usd, "remaining_usd": led.remaining_usd, "gpu_seconds": led.spent_gpu_seconds}


@app.function(image=lynx_image, cpu=2.0, memory=4096, volumes=_vols, timeout=600)
def ledger_status(run_id: str) -> dict[str, Any]:
    import remote_common as R

    vol.reload()
    led = R.load_ledger(run_id)
    return {"spent_usd": led.spent_usd, "remaining_usd": led.remaining_usd}


@app.function(image=lynx_image, cpu=4.0, memory=16384, volumes=_vols, timeout=2 * 3600)
def prefetch(cfg: dict[str, Any]) -> dict[str, Any]:
    import remote_stages as RS

    out = RS.prefetch_body(cfg)
    vol.commit()
    return out


@app.function(image=lynx_image, **_gpu)
def build_math(cfg: dict[str, Any], shard: int) -> dict[str, Any]:
    import remote_common as R
    import remote_stages as RS

    return R.run_stage_body(cfg, "build-math", GPU_STAGE, lambda b: RS.build_math_body(cfg, shard, b), vol)


@app.function(image=lynx_image, **_gpu)
def cot_eval(cfg: dict[str, Any], shard: int) -> dict[str, Any]:
    import remote_common as R
    import remote_stages as RS

    return R.run_stage_body(cfg, "cot-eval", GPU_STAGE, lambda b: RS.cot_eval_body(cfg, shard, b), vol)


@app.function(image=lynx_image, **_gpu)
def train_calib_eval(cfg: dict[str, Any]) -> dict[str, Any]:
    import remote_common as R
    import remote_eval as RE

    return R.run_stage_body({**cfg, "shards": 1}, "train-calib-eval", GPU_STAGE, lambda b: RE.train_calib_eval_body(cfg, b), vol)


@app.function(image=lynx_image, **_gpu)
def verify_replay(cfg: dict[str, Any]) -> dict[str, Any]:
    import remote_common as R
    import remote_online as RO

    return R.run_stage_body({**cfg, "shards": 1}, "verify-replay", GPU_STAGE, lambda b: RO.verify_body(cfg, b), vol)


@app.function(image=deer_image, **_gpu)
def deer_eval(cfg: dict[str, Any], arm: str) -> dict[str, Any]:
    import remote_common as R
    import remote_stages as RS

    return R.run_stage_body({**cfg, "shards": 1}, f"deer-eval-{arm}", GPU_STAGE, lambda b: RS.deer_eval_body(cfg, arm, b), vol)


def _bounded(fn, cap_usd: float):
    """GPU function whose Modal timeout is derived from the budget this call may spend (ledger backstop)."""
    return fn.with_options(timeout=timeout_for_cap(cap_usd, STATIC_TIMEOUT_S))


def _remaining(run_id: str) -> float:
    return float(ledger_status.remote(run_id)["remaining_usd"])


def _shards(fn, cfg: dict[str, Any], remaining_usd: float) -> list[dict[str, Any]]:
    bounded = _bounded(fn, per_call_cap(remaining_usd, cfg["shards"]))
    return list(bounded.starmap([(cfg, s) for s in range(cfg["shards"])]))


def drive(stages: list[str], cfg: dict[str, Any]) -> int:
    """Run the requested stages in order under the ledger. Returns the process exit code (0 ok, 3 cap/INCONCLUSIVE).

    Every GPU call goes through `_bounded`: its Modal timeout is the time the call's share of the REMAINING ledger
    budget buys (re-read from the Volume before each call), so a hung container cannot bill past cap + margin."""
    code = 0
    with modal.enable_output(), app.run():
        st = ledger_start.remote(cfg["run_id"], cfg["cap_usd"], P.MAX_ATTEMPTS)
        if not st["ok"]:
            print(f"INCONCLUSIVE: {st['error']}")
            return 3
        cfg = {**cfg, "attempt": st["attempt"]}
        final = "ok"
        for stage in stages:
            print(f"== stage {stage}")
            remaining = _remaining(cfg["run_id"])
            if stage != "prefetch" and remaining <= 0:
                print(f"INCONCLUSIVE: ledger cap reached before {stage}")
                final, code = "cap_reached", 3
                break
            if stage == "prefetch":
                res = [prefetch.remote(cfg)]
            elif stage == "build-math":
                res = []
                for sub in cfg["build_subsets"]:
                    rem = _remaining(cfg["run_id"])
                    if rem <= 0:
                        res.append({"status": "cap_reached"})
                        break
                    res += _shards(build_math, {**cfg, "build_subset": sub}, rem)
            elif stage == "cot-eval":
                res = _shards(cot_eval, cfg, remaining)
            elif stage == "deer-eval-cm":
                res = [_bounded(deer_eval, remaining).remote(cfg, "cm")]
            elif stage == "deer-eval":
                res = [_bounded(deer_eval, remaining).remote(cfg, "repo")]
            elif stage == "train-calib-eval":
                res = [_bounded(train_calib_eval, remaining).remote(cfg)]
            elif stage == "verify-replay":
                res = [_bounded(verify_replay, remaining).remote(cfg)]
            else:
                raise ValueError(stage)
            for r in res:
                print(r)
            if any(r.get("status") == "cap_reached" for r in res):
                print(f"INCONCLUSIVE: ledger cap reached during {stage}")
                final, code = "cap_reached", 3
                break
        print(ledger_finish.remote(cfg["run_id"], cfg["attempt"], final))
    return code
