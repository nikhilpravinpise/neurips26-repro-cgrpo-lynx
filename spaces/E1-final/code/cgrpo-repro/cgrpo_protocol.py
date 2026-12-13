"""Pre-registered C-GRPO protocol: pins, smoke scope, caps, config resolution.

Pure Python (stdlib only, Python 3.10 compatible). No Modal, no torch. Used by the
local CLI (dry-run, refusal), by the container (startup asserts on the real upstream
TrainConfig) and by the tests.

Source of truth: docs/PLAN.md s3.1 (pins), s4.4 (CLI contract), s7 (caps).
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Mapping, Optional, Tuple

# --------------------------------------------------------------------------------------
# Identity pins
# --------------------------------------------------------------------------------------
UPSTREAM_REPO = "AryaFayyazi/CGRPO"
UPSTREAM_SHA = "dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05"
MODEL_REPO = "Qwen/Qwen2.5-7B-Instruct"
MODEL_KEY = "QWEN2.5-7b"  # upstream model_registry key
MODEL_SNAPSHOT_SHA = "a09a35458c702b33eeacc393d103063234e8bc28"
DATASET_NAME = "openai/gsm8k"
DATASET_CONFIG = "main"
# openai/gsm8k revision from PLAN s3.2 (the same repo revision is used for prefetch).
DATASET_REVISION = "740312add88f781978c0658806c59bc2815b9866"

# --------------------------------------------------------------------------------------
# Protocol pins (PLAN s3.1). `TRAINCONFIG_PINS` are attribute names of upstream TrainConfig.
# --------------------------------------------------------------------------------------
K_GRID = (2, 4, 8, 16, 32)
TRAINCONFIG_PINS: Dict[str, Any] = {
    "model_key": MODEL_KEY,
    "dataset_name": DATASET_NAME,
    "dataset_config": DATASET_CONFIG,
    "lora_r": 16,
    "lora_alpha": 32,
    "lora_dropout": 0.05,
    "lr": 2e-6,
    "beta_kl": 0.05,
    "batch_size": 4,
    "steps": 300,
    "n_train": 2000,
    "n_cal": 200,
    "recalibrate_every": 50,
    "k_values": K_GRID,
    "max_new_tokens": 256,
    "auto_delta": True,  # `--delta auto`
    "temperature": 0.7,  # training T (code value; disclosed)
    "top_p": 0.9,  # training top_p (code value; disclosed)
    # upstream code-only values we leave untouched but pin so drift is caught
    "weight_decay": 0.01,
    "grad_clip": 0.5,
    "use_bf16": True,
    "split_delta_calibration": False,
    "full_finetune": False,
    "max_seq_len": 512,
    "logprob_microbatch": 1,
}

K_MAX = 32
EPSILON = 0.05
DELTA_MIN = 0.05
DELTA_MAX = 0.95
DELTA_MODE = "auto"
BASELINE_N_ROLLOUTS = 32
EVAL_TEMPERATURE = 1.0
EVAL_TOP_P = 1.0
EVAL_MAX_NEW_TOKENS = 256
EVAL_N_ITEMS = 1319
EVAL_AVE_K = 32
EVAL_SPLIT_SEED = 0  # fixes the eval item order for every arm and seed
REWARD_SET = (1.0, 0.0, -1.0)
CKPT_EVERY_DEFAULT = 5
K_BAR_WINDOW = (251, 300)  # inclusive, steps used for the k-bar verdict statistic

# In-loop evaluation (upstream eval_every=50) is NOT run: the final eval stage is the
# measurement. Recorded in every results JSON.
IN_LOOP_EVAL = False

# Hardware pins (ledger rates, PLAN s3.1 / s7)
# Calibration generation batch (prompts per generate_n call), a disclosed deviation from the pinned training
# batch_size 4: the calibration only needs rollouts, so a larger batch cuts the number of generate calls. It
# changes which random draws are made (statistically equivalent, different RNG draws). Training stays at 4.
CALIB_BATCH_DEFAULT = 16
CALIB_BATCH_MIN = 4
CALIB_BATCH_MAX = 32
# generate_n (upstream/generation.py) samples at most _SAMPLE_CHUNK=8 sequences per prompt per generate() call,
# so one call holds calib_bs * min(k_max, 8) sequences. cgrpo_loops.startup_asserts checks that constant.
SAMPLE_CHUNK = 8
# Qwen2.5-7B: 28 layers, 4 KV heads, head_dim 128, bf16 -> K and V per token.
QWEN7B_KV_BYTES_PER_TOKEN = 2 * 28 * 4 * 128 * 2  # 57,344 B
QWEN7B_WEIGHT_GIB = 14.2  # bf16 weights (7.6 B params)
QWEN7B_MLP_DIM = 18944
QWEN7B_VOCAB = 152064
CALIB_PROMPT_TOKENS = 400  # generous bound for a padded GSM8K prompt incl. the template
GPU_MEM_GIB = 80.0


def calib_peak_gib(calib_bs: int, seqs_per_prompt: int = SAMPLE_CHUNK,
                   prompt_tokens: int = CALIB_PROMPT_TOKENS, new_tokens: int = 256) -> float:
    """Upper-bound peak GPU memory (GiB) of one calibration generate() call on Qwen2.5-7B bf16.

    weights + KV cache for seqs x (prompt + new tokens) + prefill MLP transient (gate, up, product
    activations over seqs x prompt tokens) + fp32 sampling logits (sort/softmax copies, x3).
    Worked numbers: calib_bs=16 as actually run (16 x 8 = 128 seqs) -> KV 4.5 GiB, 24 GiB total;
    the 512-sequence reading (16 x 32, as if upstream did not chunk) -> KV 18 GiB, 55 GiB total;
    calib_bs=32 as run (256 seqs) -> 34 GiB. All below 80 GiB with margin (test asserts <= 85 percent).
    """
    seqs = calib_bs * seqs_per_prompt
    gib = 1024 ** 3
    kv = seqs * (prompt_tokens + new_tokens) * QWEN7B_KV_BYTES_PER_TOKEN / gib
    prefill = seqs * prompt_tokens * QWEN7B_MLP_DIM * 2 * 3 / gib
    logits = seqs * QWEN7B_VOCAB * 4 * 3 / gib
    return QWEN7B_WEIGHT_GIB + kv + prefill + logits


GPU_STRING = "H100!"
CPU_CORES = 4
MEMORY_GIB = 32
MEMORY_MIB = MEMORY_GIB * 1024

# --------------------------------------------------------------------------------------
# Stages and caps
# --------------------------------------------------------------------------------------
STAGES = (
    "none",
    "prefetch",
    "train-cgrpo",
    "train-g32",
    "eval-cgrpo",
    "eval-g32",
    "eval-base",
    "fetch-cgrpo",
    "fetch-g32",
    "verdict",
    "all",
)
GPU_STAGES = ("train-cgrpo", "train-g32", "eval-cgrpo", "eval-g32", "eval-base")
# Stages that need --confirm-gpu-cost (any Modal spend, including the CPU prefetch).
CONFIRM_STAGES = ("prefetch", "fetch-cgrpo", "fetch-g32") + GPU_STAGES + ("all",)

STAGE_HELP = {
    "none": "$0 dry-run: validate config, print plan and projected cost; zero Modal calls",
    "prefetch": "CPU: download the pinned model snapshot and GSM8K revision to the Volume",
    "train-cgrpo": "GPU: C-GRPO training arm (upstream train loop semantics, ledger, 5-step ckpt)",
    "train-g32": "GPU: static GRPO G=32 baseline arm (same loop semantics, no conformal stopping)",
    "eval-cgrpo": "GPU: eval of the C-GRPO adapter (Ave@32 T=1 + greedy, per-item records)",
    "eval-g32": "GPU: eval of the G=32 adapter",
    "eval-base": "GPU: eval of the base model without adapter (T1 sanity)",
    "fetch-cgrpo": "CPU: copy this workspace's C-GRPO result JSONs from the Volume to --out-dir",
    "fetch-g32": "CPU: copy this workspace's G=32 result JSONs from the Volume to --out-dir",
    "verdict": "local CPU: verdict.py over saved result files",
    "all": "prefetch, both arms, both evals, then verdict (local orchestration)",
}

CAP_DEFAULTS_USD = {
    # Re-capped 2026-12-09 with user approval from measured T1/T1b/T4/calib16 costs (logs/INDEX.md):
    # C-GRPO 300 steps + 6 calibrations ~$26-43; G=32 ~$23-37; eval rung (a) n=1,319 x 32 ~$14-22 per arm.
    "train-cgrpo": 45.00,
    "train-g32": 40.00,
    "eval-cgrpo": 18.00,
    "eval-g32": 18.00,
    "eval-base": 18.00,
}
SMOKE_CAP_DEFAULTS_USD = {
    "train-cgrpo": 6.50,
    "train-g32": 1.00,
    "eval-cgrpo": 1.50,
    "eval-g32": 1.50,
    "eval-base": 1.50,
}
# `--stage all`: --cap-usd (or the smoke default) is the TOTAL for the four GPU stages, split by weight.
ALL_SPLIT = {"train-cgrpo": 0.30, "train-g32": 0.30, "eval-cgrpo": 0.20, "eval-g32": 0.20}
SMOKE_ALL_TOTAL_USD = 1.99  # T5a budget (PLAN s7)
SMOKE_ALL_DEFAULTS = {"steps": 2, "n_cal": 8, "n_eval": 8, "recalibrate_every": 50}

# Gate commands (PLAN s6.3 / s7). Each run is (cli args); caps must sum to at most the gate budget
# (tests/test_cgrpo_protocol.py). The README lists the same commands.
GATES = {
    "T1": {"budget": 6.50, "runs": [
        ["--stage", "train-cgrpo", "--smoke", "--steps", "20", "--cap-usd", "4.00"],
        ["--stage", "eval-cgrpo", "--smoke", "--cap-usd", "1.25"],
        ["--stage", "eval-base", "--smoke", "--cap-usd", "1.25"]]},
    "T1b": {"budget": 1.00, "runs": [
        ["--stage", "train-g32", "--smoke", "--steps", "5", "--cap-usd", "1.00"]]},
    "T4-A/T4-B": {"budget": 1.51, "runs": [
        ["--stage", "train-cgrpo", "--smoke", "--steps", "10", "--recalibrate-every", "4", "--ckpt-every", "5",
         "--cap-usd", "1.51"]]},
    "T4-kill": {"budget": 2.00, "runs": [
        ["--stage", "train-cgrpo", "--smoke", "--steps", "10", "--recalibrate-every", "4", "--ckpt-every", "5",
         "--kill-at-step", "6", "--resume-enabled", "--cap-usd", "2.00"]]},
    "T5a": {"budget": 1.99, "runs": [
        ["--stage", "all", "--smoke", "--cap-usd", "1.99"]]},
}

# Paper compute (H100-hours) used for the dry-run projection only.
PAPER_GPU_HOURS = {"train-cgrpo": 3.8, "train-g32": 11.7}

# Values that `--smoke` may override, and ONLY under --smoke (PLAN s3.1 / s6.3).
SMOKE_SCOPED = ("steps", "k_max", "ckpt_every", "recalibrate_every", "n_cal", "n_eval", "eval_rung")
SMOKE_DEFAULTS = {
    "steps": 20,
    "n_cal": 40,
    "n_eval": 50,
    "recalibrate_every": 50,
}

EVAL_RUNGS = {
    "a": {"ave_items": "all", "greedy_items": "all", "note": "Ave@32 + greedy, n=1,319"},
    "b": {"ave_items": 400, "greedy_items": "all", "note": "Ave@32 n=400 + greedy n=1,319"},
    "c": {"ave_items": 0, "greedy_items": "all", "note": "greedy only; primary verdict INCONCLUSIVE"},
}

_RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class ProtocolError(ValueError):
    """A pin or CLI rule was violated."""


@dataclass
class RunConfig:
    stage: str = "none"
    smoke: bool = False
    confirm_gpu_cost: bool = False
    run_id: str = "dryrun"
    cap_usd: Optional[float] = None
    seed: int = 0
    steps: int = 300
    k_max: int = K_MAX
    ckpt_every: int = CKPT_EVERY_DEFAULT
    recalibrate_every: int = 50
    n_cal: int = 200
    n_train: int = 2000
    n_eval: int = EVAL_N_ITEMS
    eval_rung: str = "a"
    eval_shards: int = 0  # 0 = per-arm default (see eval_shards_for)
    calib_batch_size: int = CALIB_BATCH_DEFAULT  # calibration generation only; training batch_size stays 4
    resume_enabled: bool = False
    kill_at_step: int = 0
    scale_deviation: bool = False
    workspace: str = "unspecified"
    # filled by validate()
    k_values: Tuple[int, ...] = field(default=K_GRID)
    caps_usd: Dict[str, float] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["k_values"] = list(self.k_values)
        return d


def arm_run_id(run_id: str, stage: str) -> str:
    """Ledger/attempt/checkpoint key for a GPU stage. Training and eval never share a key."""
    suffix = {
        "train-cgrpo": "train-cgrpo",
        "train-g32": "train-g32",
        "eval-cgrpo": "eval-cgrpo",
        "eval-g32": "eval-g32",
        "eval-base": "eval-base",
    }[stage]
    return f"{run_id}-{suffix}"


def build_run_config(
    stage: str = "none",
    smoke: bool = False,
    confirm_gpu_cost: bool = False,
    run_id: Optional[str] = None,
    cap_usd: Optional[float] = None,
    seed: int = 0,
    steps: Optional[int] = None,
    k_max: Optional[int] = None,
    ckpt_every: Optional[int] = None,
    recalibrate_every: Optional[int] = None,
    n_cal: Optional[int] = None,
    n_eval: Optional[int] = None,
    eval_rung: Optional[str] = None,
    eval_shards: int = 0,
    calib_batch_size: int = CALIB_BATCH_DEFAULT,
    resume_enabled: bool = False,
    kill_at_step: int = 0,
    scale_deviation: bool = False,
    workspace: str = "unspecified",
) -> RunConfig:
    """Resolve CLI values into a validated RunConfig. Raises ProtocolError.

    Order matters: the confirm-gpu-cost refusal comes before anything that could touch Modal.
    """
    if stage not in STAGES:
        raise ProtocolError(f"unknown --stage {stage!r}; choose from {', '.join(STAGES)}")
    if stage in CONFIRM_STAGES and not confirm_gpu_cost:
        raise ProtocolError(
            f"refusing --stage {stage}: this stage spends money on Modal. "
            "Re-run with --confirm-gpu-cost after reading the --stage none plan."
        )

    overrides = {
        "steps": steps,
        "k_max": k_max,
        "ckpt_every": ckpt_every,
        "recalibrate_every": recalibrate_every,
        "n_cal": n_cal,
        "n_eval": n_eval,
        "eval_rung": eval_rung,
    }
    given = [k for k, v in overrides.items() if v is not None]
    if smoke:
        base = dict(SMOKE_ALL_DEFAULTS if stage == "all" else SMOKE_DEFAULTS)
    else:
        base = {}
    non_smoke_ok = {"ckpt_every", "eval_rung"}  # not protocol pins
    bad = [k for k in given if k not in non_smoke_ok and not smoke]
    if bad and not (bad == ["steps"] and scale_deviation):
        raise ProtocolError(
            "these values are pinned and may only change under --smoke: "
            + ", ".join(sorted(bad))
            + ("; use --scale-deviation to run fewer --steps (labelled in the results JSON)"
               if "steps" in bad else "")
        )

    r_steps = steps if steps is not None else base.get("steps", TRAINCONFIG_PINS["steps"])
    r_kmax = k_max if k_max is not None else K_MAX
    r_ckpt = ckpt_every if ckpt_every is not None else CKPT_EVERY_DEFAULT
    r_recal = (
        recalibrate_every if recalibrate_every is not None
        else base.get("recalibrate_every", TRAINCONFIG_PINS["recalibrate_every"])
    )
    r_ncal = n_cal if n_cal is not None else base.get("n_cal", TRAINCONFIG_PINS["n_cal"])
    r_neval = n_eval if n_eval is not None else base.get("n_eval", EVAL_N_ITEMS)
    r_rung = eval_rung if eval_rung is not None else "a"

    if r_steps < 1:
        raise ProtocolError("--steps must be >= 1")
    if r_ckpt < 1:
        raise ProtocolError("--ckpt-every must be >= 1")
    if r_recal < 1:
        raise ProtocolError("--recalibrate-every must be >= 1")
    if r_kmax not in K_GRID[1:]:
        raise ProtocolError(f"--k-max must be one of {K_GRID[1:]} (the grid starts at 2)")
    if r_rung not in EVAL_RUNGS:
        raise ProtocolError(f"--eval-rung must be one of {tuple(EVAL_RUNGS)}")
    if eval_shards < 0:
        raise ProtocolError("--eval-shards must be >= 0 (0 = per-arm default)")
    if not CALIB_BATCH_MIN <= calib_batch_size <= CALIB_BATCH_MAX:
        raise ProtocolError(f"--calib-batch-size must be in {CALIB_BATCH_MIN}..{CALIB_BATCH_MAX}")
    if r_ncal < 4 or r_neval < 1:
        raise ProtocolError("n_cal must be >= 4 and n_eval >= 1")
    if kill_at_step and not smoke:
        raise ProtocolError("--kill-at-step is a T4-kill test hook and needs --smoke")
    if kill_at_step and not (0 < kill_at_step <= r_steps):
        raise ProtocolError("--kill-at-step must be within 1..--steps")
    if cap_usd is not None and not cap_usd > 0:
        raise ProtocolError("--cap-usd must be > 0")

    rid = run_id
    if rid is None:
        if stage in CONFIRM_STAGES:
            raise ProtocolError("--run-id is required for any Modal stage (it keys ledger and checkpoints)")
        rid = "dryrun"
    if not _RUN_ID_RE.match(rid):
        raise ProtocolError("--run-id must match [A-Za-z0-9][A-Za-z0-9._-]{0,63}")
    if not smoke and "smoke" in rid.lower():
        raise ProtocolError("a non-smoke run id must not contain 'smoke'")

    k_values = tuple(k for k in K_GRID if k <= r_kmax)
    cfg = RunConfig(
        stage=stage, smoke=smoke, confirm_gpu_cost=confirm_gpu_cost, run_id=rid,
        cap_usd=cap_usd, seed=seed, steps=r_steps, k_max=r_kmax, ckpt_every=r_ckpt,
        recalibrate_every=r_recal, n_cal=r_ncal, n_train=TRAINCONFIG_PINS["n_train"],
        n_eval=r_neval, eval_rung=r_rung, eval_shards=eval_shards, calib_batch_size=calib_batch_size,
        resume_enabled=resume_enabled, kill_at_step=kill_at_step,
        scale_deviation=bool(scale_deviation and r_steps != TRAINCONFIG_PINS["steps"]),
        workspace=workspace, k_values=k_values,
    )
    table = SMOKE_CAP_DEFAULTS_USD if smoke else CAP_DEFAULTS_USD
    cfg.caps_usd = {s: (cap_usd if cap_usd is not None else c) for s, c in table.items()}
    if stage == "all" and (smoke or cap_usd is not None):
        total = cap_usd if cap_usd is not None else SMOKE_ALL_TOTAL_USD
        cfg.caps_usd = {**cfg.caps_usd, **{st: round(total * w, 4) for st, w in ALL_SPLIT.items()}}
    return cfg


EVAL_SHARDS_DEFAULT = {"cgrpo": 2, "g32": 4, "base": 1}  # PLAN s6.1


def eval_shards_for(run: RunConfig, arm: str) -> int:
    if run.eval_shards > 0:
        return run.eval_shards
    return 1 if run.smoke else EVAL_SHARDS_DEFAULT[arm]


def expected_trainconfig_values(run: RunConfig) -> Dict[str, Any]:
    """What every upstream TrainConfig attribute must equal for this run (pins plus scoped overrides)."""
    exp = dict(TRAINCONFIG_PINS)
    exp["steps"] = run.steps
    exp["n_cal"] = run.n_cal
    exp["recalibrate_every"] = run.recalibrate_every
    exp["k_values"] = tuple(run.k_values)
    exp["seed"] = run.seed
    return exp


def check_trainconfig(cfg_obj: Any, run: RunConfig) -> None:
    """Assert every pin on a real (upstream) TrainConfig instance. Called at container startup."""
    for name, want in expected_trainconfig_values(run).items():
        got = getattr(cfg_obj, name)
        if isinstance(want, tuple):
            got = tuple(got)
        assert got == want, f"pin violated: TrainConfig.{name} = {got!r}, expected {want!r}"


def check_pins(values: Mapping[str, Any]) -> None:
    """Assert the non-TrainConfig protocol constants (used by the container and tests)."""
    assert values["k_max"] == K_MAX or values.get("smoke"), "k_max pin"
    assert values["epsilon"] == EPSILON, "epsilon pin"
    assert values["delta_min"] == DELTA_MIN and values["delta_max"] == DELTA_MAX, "delta bounds pin"
    assert values["baseline_n_rollouts"] == BASELINE_N_ROLLOUTS, "baseline n-rollouts pin"
    assert tuple(values["reward_set"]) == REWARD_SET, "reward set pin"
    assert values["eval_temperature"] == EVAL_TEMPERATURE and values["eval_top_p"] == EVAL_TOP_P, "eval sampling pin"
    assert values["model_snapshot_sha"] == MODEL_SNAPSHOT_SHA, "model SHA pin"
    assert values["upstream_sha"] == UPSTREAM_SHA, "upstream SHA pin"


def protocol_record(run: RunConfig) -> Dict[str, Any]:
    """Protocol values actually used; written into every results JSON (PLAN s4.1)."""
    rec = {
        "upstream_repo": UPSTREAM_REPO,
        "upstream_sha": UPSTREAM_SHA,
        "model_repo": MODEL_REPO,
        "model_key": MODEL_KEY,
        "model_snapshot_sha": MODEL_SNAPSHOT_SHA,
        "dataset": f"{DATASET_NAME}:{DATASET_CONFIG}",
        "dataset_revision": DATASET_REVISION,
        "trainconfig": {k: (list(v) if isinstance(v, tuple) else v)
                        for k, v in expected_trainconfig_values(run).items()},
        "k_max": run.k_max,
        "epsilon": EPSILON,
        "delta_mode": DELTA_MODE,
        "delta_min": DELTA_MIN,
        "delta_max": DELTA_MAX,
        "baseline_n_rollouts": BASELINE_N_ROLLOUTS,
        "train_temperature": TRAINCONFIG_PINS["temperature"],
        "train_top_p": TRAINCONFIG_PINS["top_p"],
        "eval_temperature": EVAL_TEMPERATURE,
        "eval_top_p": EVAL_TOP_P,
        "eval_max_new_tokens": EVAL_MAX_NEW_TOKENS,
        "eval_ave_k": EVAL_AVE_K,
        "eval_rung": run.eval_rung,
        "reward_set": list(REWARD_SET),
        "in_loop_eval": IN_LOOP_EVAL,
        "calib_batch_size": run.calib_batch_size,  # calibration generation only (disclosed deviation)
        "final_recalibration": False,  # step-300 recalibration skipped (unused qhats); disclosed deviation
        "ckpt_every": run.ckpt_every,
        "smoke": run.smoke,
        "scale_deviation": run.scale_deviation,
        "resume_enabled": run.resume_enabled,
        "workspace": run.workspace,
        "gpu": GPU_STRING,
        "cpu_cores": CPU_CORES,
        "memory_gib": MEMORY_GIB,
        "seed": run.seed,
    }
    return rec
