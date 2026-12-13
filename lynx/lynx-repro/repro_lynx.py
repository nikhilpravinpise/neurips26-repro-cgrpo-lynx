"""LYNX (arXiv 2512.05325) reproduction runner. CLI contract: PLAN s4.4.

  python lynx-repro/repro_lynx.py --stage none                 # $0 dry-run, no Modal import, no network
  python lynx-repro/repro_lynx.py --stage all --smoke --confirm-gpu-cost --run-id t2

`--stage none` never imports `modal`. GPU stages need `--confirm-gpu-cost`. Spend is capped by a
GPU-seconds ledger kept on a Modal Volume (ledger.py holds the arithmetic).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import ledger as L  # noqa: E402
import protocol as P  # noqa: E402
from ledger import per_call_cap  # noqa: E402

STAGES = ("none", "prefetch", "build-math", "train-calib-eval", "deer-eval", "deer-eval-cm", "cot-eval", "verify-replay", "all")
# `all` order: data first, baselines, then the LYNX stage which also grades everything and runs verdict.py
ALL_ORDER = ["prefetch", "build-math", "cot-eval", "deer-eval-cm", "deer-eval", "train-calib-eval"]
GPU_STAGES = {"build-math", "cot-eval", "deer-eval-cm", "deer-eval", "train-calib-eval", "verify-replay"}
EXIT_USAGE, EXIT_CAP = 2, 3


def workspace_label(value: str) -> str:
    if not re.fullmatch(r"W[1-4]", value):
        raise argparse.ArgumentTypeError(f"--workspace must match ^W[1-4]$ (a label, not a Modal profile name), got {value!r}")
    return value


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=STAGES, default="none")
    ap.add_argument("--smoke", action="store_true", help="tiny scale (PLAN T2): 6+4 problems per category, 20 GSM8K/DEER items")
    ap.add_argument("--confirm-gpu-cost", action="store_true", help="required for any stage that bills GPU time")
    ap.add_argument("--run-id", default=None)
    ap.add_argument(
        "--cap-usd", type=float, default=None, help="ledger cap; default by scale (smoke 3.50, minimal 40.00, full-rest 59.00)"
    )
    ap.add_argument(
        "--workspace", type=workspace_label, default=None, help="workspace label W1-W4 recorded in results (never a profile name)"
    )
    ap.add_argument(
        "--source-run",
        default=None,
        metavar="RUN_ID",
        help="verify-replay only: read results.json and probe-seed0.pt from this earlier run id (cot traces come from the "
        "shared data dir) and bill/ledger under --run-id; default: the run's own artifacts",
    )
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--subset", choices=("minimal", "full-rest"), default="minimal")
    ap.add_argument("--c", type=float, nargs="+", default=list(P.C_GRID), help="confidence levels (default: the paper grid)")
    ap.add_argument("--events-per-rollout", type=int, default=P.EVENTS_PER_ROLLOUT)
    ap.add_argument(
        "--eval-policy",
        choices=("replay", "online"),
        default="replay",
        help="replay: scan saved greedy traces (default). online: independent HF online decode over every item at "
        "c=0.90, compared with the replay",
    )
    ap.add_argument("--shards", type=int, default=1, help="parallel containers for build-math and cot-eval")
    ap.add_argument("--verify-replay", action="store_true", help="after the LYNX stage, check 20 items online vs replay (T4)")
    return ap


def validate(args: argparse.Namespace) -> None:
    if args.shards < 1:
        raise SystemExit("--shards must be >= 1")
    if args.events_per_rollout < 1:
        raise SystemExit("--events-per-rollout must be >= 1")
    for c in args.c:
        if not 0 < c < 1:
            raise SystemExit(f"--c values must be in (0, 1), got {c}")
    if args.source_run is not None:
        if args.stage != "verify-replay":
            raise SystemExit("--source-run is only valid with --stage verify-replay")
        if not re.fullmatch(r"[A-Za-z0-9._-]+", args.source_run):
            raise SystemExit("--source-run must be a plain run id")
    if args.cap_usd is not None and args.cap_usd <= 0:
        raise SystemExit("--cap-usd must be positive")


def scale_name(args: argparse.Namespace) -> str:
    return "smoke" if args.smoke else args.subset


def effective_cap(args: argparse.Namespace) -> float:
    return args.cap_usd if args.cap_usd is not None else P.CAP_USD[scale_name(args)]


def stage_list(args: argparse.Namespace) -> list[str]:
    stages = list(ALL_ORDER) if args.stage == "all" else [args.stage]
    if (args.verify_replay or args.eval_policy == "online") and "verify-replay" not in stages:
        stages.append("verify-replay")
    return stages


def lock_hashes() -> dict[str, str | None]:
    out: dict[str, str | None] = {}
    for name in ("lynx.lock.txt", "deer.lock.txt"):
        p = HERE / "requirements" / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    return out


def code_version() -> dict[str, Any]:
    """Git SHA of the running code and a dirty flag, read at run time (None when git or a repo is unavailable)."""
    import subprocess

    def git(*a: str) -> str | None:
        try:
            out = subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    sha = git("rev-parse", "HEAD")
    status = git("status", "--porcelain", "--", ".")
    return {"sha": sha, "dirty": None if status is None else bool(status)}


def make_protocol(args: argparse.Namespace) -> dict[str, Any]:
    rec = P.protocol_record(
        subset=args.subset, smoke=args.smoke, seed=args.seed, events_per_rollout=args.events_per_rollout,
        eval_policy=args.eval_policy, c_values=tuple(args.c),
    )  # fmt: skip
    rec["workspace"] = args.workspace  # label only (W1-W4); the Modal profile name is never read or recorded
    rec["lock_sha256"] = lock_hashes()
    rec["code"] = code_version()
    return rec


def build_subsets(args: argparse.Namespace) -> list[str]:
    # full-rest only builds the items that are not in minimal (minimal data is reused from the Volume)
    return ["full-rest"] if args.subset == "full-rest" else ["minimal"]


def call_timeouts(args: argparse.Namespace, stages: list[str], remaining_usd: float) -> dict[str, list[int]]:
    """Modal timeout (s) of every GPU call per stage, as modal_app.drive computes them from the remaining budget.

    At run time the budget is re-read before each call and only shrinks, so these are upper bounds (the first call
    of each stage sees the most money). Sharded stages split the budget across their parallel shards."""
    calls = {
        "build-math": [per_call_cap(remaining_usd, args.shards)] * (args.shards * len(build_subsets(args))),
        "cot-eval": [per_call_cap(remaining_usd, args.shards)] * args.shards,
    }
    out: dict[str, list[int]] = {}
    for st in stages:
        if st not in GPU_STAGES:
            continue
        caps = calls.get(st, [remaining_usd])
        out[st] = [L.timeout_for_cap(c, L.STATIC_TIMEOUT_S) for c in caps]
    return out


def dry_run_plan(args: argparse.Namespace) -> dict[str, Any]:
    cap = effective_cap(args)
    return {
        "stage": args.stage,
        "dry_run": True,
        "modal_api_calls": 0,
        "scale": scale_name(args),
        "run_id": args.run_id or f"lynx-{scale_name(args)}-seed{args.seed}",
        "cap_usd": cap,
        "stages_would_run": stage_list(args),
        "gpu": P.GPU,
        # `--stage none` previews the whole pipeline (all stages + the T4 check); a real stage previews what it would run
        "gpu_call_timeouts_s": call_timeouts(
            args, [*ALL_ORDER, "verify-replay"] if args.stage == "none" else stage_list(args), cap
        ),
        "gpu_call_timeout_rule": "int(min(24h, cap_for_call / all_in_usd_per_s + 600)); cap_for_call = remaining budget / shards",
        "images": {
            "lynx": f"vllm=={P.LYNX_VLLM} (Py {P.LYNX_PYTHON})",
            "deer": f"vllm=={P.DEER_VLLM}, transformers=={P.DEER_TRANSFORMERS}",
        },
        "gpu_usd_per_hour_cap_rate": L.A100_80GB_USD_PER_H,
        "all_in_usd_per_gpu_hour": round(L.GPU_STAGE.usd_per_second() * 3600, 4),
        "max_gpu_hours_under_cap": round(L.seconds_affordable(cap, L.GPU_STAGE) / 3600, 2),
        "confirm_gpu_cost_given": args.confirm_gpu_cost,
        "protocol": make_protocol(args),
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    validate(args)
    if args.stage == "none":
        print(json.dumps(dry_run_plan(args), indent=2, sort_keys=True))
        return 0
    stages = stage_list(args)
    needs_gpu = any(s in GPU_STAGES for s in stages)
    if needs_gpu and not args.confirm_gpu_cost:
        print("refusing to start GPU stages without --confirm-gpu-cost", file=sys.stderr)
        return EXIT_USAGE
    cfg = {
        "run_id": args.run_id or f"lynx-{scale_name(args)}-seed{args.seed}",
        "cap_usd": effective_cap(args),
        "seed": args.seed, "subset": args.subset, "smoke": args.smoke, "events": args.events_per_rollout,
        "c_values": [float(c) for c in args.c], "shards": args.shards, "eval_policy": args.eval_policy,
        "build_subsets": build_subsets(args),
        "source_run": args.source_run,
        "protocol": make_protocol(args),
    }  # fmt: skip
    import modal_app  # lazy: the only place `modal` is imported

    return modal_app.drive(stages, cfg)


if __name__ == "__main__":
    sys.exit(main())
