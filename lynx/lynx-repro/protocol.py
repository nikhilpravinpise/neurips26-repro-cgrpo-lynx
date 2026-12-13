"""Pre-registered protocol pins (PLAN s3.2 / s4.1). Pure data, no heavy imports.

Everything that the results JSON must record as "protocol values actually used" is defined here
once, so the runner, the verdict and the tests (T7) read the same numbers.
"""

from __future__ import annotations

from typing import Any

ARXIV_ID = "2512.05325"

# ---- model / data revisions (asserted by T7) --------------------------------------------------
MODEL_ID = "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B"
MODEL_REVISION = "ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562"
GSM8K_ID = "openai/gsm8k"
GSM8K_REVISION = "740312add88f781978c0658806c59bc2815b9866"
MATH_ID = "EleutherAI/hendrycks_math"
MATH_REVISION = "21a5633873b6a120296cce3e2df9d5550074f4a3"
MATH500_ID = "HuggingFaceH4/MATH-500"
MATH500_REVISION = "6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be"
DEER_REPO = "https://github.com/iie-ycx/DEER.git"
DEER_COMMIT = "c9dd19fbffa27f841cfe47502d015b63811b4d1b"

MATH_CATEGORIES = (
    "algebra",
    "counting_and_probability",
    "geometry",
    "intermediate_algebra",
    "number_theory",
    "prealgebra",
    "precalculus",
)

# ---- prompt / decoding ------------------------------------------------------------------------
PROMPT_NAME = "zst"
PROMPT_SUFFIX = "Please reason step by step, and put your final answer within \\boxed{}."
THINK_CAP = 12_740
TOTAL_CAP = 13_000
ROLLOUT_TEMPERATURE = 0.6  # MATH rollouts for probe data (paper Sec. 4.1)
EVAL_TEMPERATURE = 0.0  # GSM8K evaluation (paper Sec. 4.1, main results)
THINK_END = "</think>"
NATURAL_END_INSERT = "\n</think>\n\n"  # appended at a natural </think> or at the cap (DEER code)
ANSWER_CUE = "</think> Final Answer: \\boxed{"  # paper Sec. 3.2 (one space after </think>)
FORCED_ANSWER_MAX_TOKENS = 32  # (ours)

# ---- cues / features --------------------------------------------------------------------------
CUE_WORDS = ("hmm", "wait", "alternatively")
FEATURE_LAYERS = (9, 16, 28)  # 0-based output_hidden_states index; 28 = final layer (28 layers)
NUM_LAYERS = 28
HIDDEN_SIZE = 1536
FEATURE_DIM = HIDDEN_SIZE * len(FEATURE_LAYERS)
EVENTS_PER_ROLLOUT = 25  # (ours): first 25 cues of each rollout, for builds and eval replay

# ---- probe ------------------------------------------------------------------------------------
PROBE_HIDDEN = (256, 64)
PROBE_ACTIVATION = "GELU"
PROBE_LR = 1e-3
PROBE_WEIGHT_DECAY = 1e-4
PROBE_BATCH = 64
PROBE_MAX_EPOCHS = 50
PROBE_PATIENCE = 5
PROBE_VAL_FRAC = 0.20
PROBE_SEEDS = (0, 1, 2)  # seed 0 decides, 1-2 reported

# ---- confidence grid / verdict ----------------------------------------------------------------
C_GRID = (0.97, 0.95, 0.90, 0.80, 0.70)
C_DEFAULT = 0.90
SAVINGS_LO_PP = 50.0
SAVINGS_HI_PP = 60.0
SAVINGS_TARGET_PP = 54.8  # paper Table 2, c=0.90, GSM8K, DeepSeek-R1-1.5B
PARITY_PP = 10.0
G_DEER_MIN_PP = 3.0
TOO_LONG_MARGIN_PP = 5.0
BOOTSTRAP_B = 10_000  # (ours)
BOOTSTRAP_SEED = 0  # (ours)
BOOTSTRAP_ALPHA = 0.05  # two-sided 95% percentile interval
GSM8K_TEST_N = 1_319

# ---- data subsets -----------------------------------------------------------------------------
SUBSETS = {
    "minimal": {"train_per_cat": 140, "calib_per_cat": 70},
    "full": {"train_per_cat": 400, "calib_per_cat": 200},
}
SUBSET_SEED = 0
SMOKE = {"train_per_cat": 6, "calib_per_cat": 4, "gsm8k_n": 20, "deer_n": 20}

# ---- DEER (DEER commit above) -----------------------------------------------------------------
DEER_THRESHOLD = 0.95
DEER_POLICY = "avg1"
DEER_POINTS = 1
DEER_MAX_JUDGE_STEPS = 10
DEER_PROB_CHECK_MAX_TOKENS = 20
DEER_TEMPERATURE = 0.0
DEER_THINK_RATIO_CAP_MATCHED = 0.98  # int(13000 * 0.98) = 12740 thinking tokens
DEER_THINK_RATIO_REPO = 0.6  # repo recommended: int(13000 * 0.6) = 7800 thinking tokens
DEER_VLLM = "0.6.1"
DEER_TRANSFORMERS = "4.45.2"
DEER_ANTLR = "4.7.2"

# ---- compute ----------------------------------------------------------------------------------
GPU = "A100-80GB"
LYNX_VLLM = "0.34.0"
LYNX_PYTHON = "3.11"
CAP_USD = {"smoke": 3.50, "minimal": 40.00, "full-rest": 59.00}
A100_CAP_RATE_USD_PER_H = 2.69
MAX_ATTEMPTS = 3

GRADER_NAME = "deer-utils-grader+latex2sympy2==1.9.1+antlr4==4.7.2"


def deer_think_cap(think_ratio: float) -> int:
    """DEER's own rule: int(max_len * think_ratio)."""
    return int(TOTAL_CAP * think_ratio)


def protocol_record(
    *,
    subset: str,
    smoke: bool,
    seed: int,
    events_per_rollout: int,
    eval_policy: str,
    c_values: tuple[float, ...],
) -> dict[str, Any]:
    """The protocol values actually used, written into every results JSON (PLAN s4.1)."""
    return {
        "paper": ARXIV_ID,
        "model": {"id": MODEL_ID, "revision": MODEL_REVISION},
        "datasets": {
            "gsm8k": {"id": GSM8K_ID, "revision": GSM8K_REVISION},
            "math_train": {"id": MATH_ID, "revision": MATH_REVISION},
            "math500": {"id": MATH500_ID, "revision": MATH500_REVISION},
        },
        "deer_source": {"repo": DEER_REPO, "commit": DEER_COMMIT},
        "prompt": PROMPT_NAME,
        "grader": GRADER_NAME,
        "thinking_cap": THINK_CAP,
        "total_cap": TOTAL_CAP,
        "rollout_temperature": ROLLOUT_TEMPERATURE,
        "eval_temperature": EVAL_TEMPERATURE,
        "cue_words": list(CUE_WORDS),
        "cue_matching": "whole-word, case-insensitive, on decoded thinking text",
        "feature": "hidden state at cue first sub-token",
        "feature_layers": list(FEATURE_LAYERS),
        "feature_dtype": "bf16 forward, cast to fp32",
        "events_per_rollout": events_per_rollout,
        "answer_cue": ANSWER_CUE,
        "forced_answer_max_tokens": FORCED_ANSWER_MAX_TOKENS,
        "probe": {
            "hidden": list(PROBE_HIDDEN),
            "activation": PROBE_ACTIVATION,
            "optimizer": "Adam",
            "lr": PROBE_LR,
            "weight_decay": PROBE_WEIGHT_DECAY,
            "loss": "class-weighted BCE (paper Eq. 9)",
            "val_frac": PROBE_VAL_FRAC,
            "val_split": "stratified, grouped by problem",
            "patience": PROBE_PATIENCE,
            "batch": PROBE_BATCH,
            "max_epochs": PROBE_MAX_EPOCHS,
            "seeds": list(PROBE_SEEDS),
        },
        "population": "incorrect cues",
        "exit_rule": "k=ceil((m0+1)c); exit iff logit > k-th smallest incorrect-cue logit; +inf if k>m0",
        "c_grid": list(c_values),
        "subset": subset,
        "subset_sizes": SUBSETS["minimal" if subset == "minimal" else "full"],
        "subset_seed": SUBSET_SEED,
        "smoke": smoke,
        "seed": seed,
        "eval_policy": eval_policy,
        "token_rule": "all generated + inserted tokens, Qwen tokenizer; see paper-only-spec.md s9",
        "deer": {
            "threshold": DEER_THRESHOLD,
            "policy": DEER_POLICY,
            "points": DEER_POINTS,
            "max_judge_steps": DEER_MAX_JUDGE_STEPS,
            "prob_check_max_tokens": DEER_PROB_CHECK_MAX_TOKENS,
            "temperature": DEER_TEMPERATURE,
            "think_ratio_primary": DEER_THINK_RATIO_CAP_MATCHED,
            "think_ratio_secondary": DEER_THINK_RATIO_REPO,
            "max_generated_tokens": TOTAL_CAP,
        },
        "bootstrap": {"B": BOOTSTRAP_B, "seed": BOOTSTRAP_SEED, "alpha": BOOTSTRAP_ALPHA},
    }
