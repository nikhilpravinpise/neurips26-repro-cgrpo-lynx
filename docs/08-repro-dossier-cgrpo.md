# 08 - Reproduction dossier: C-GRPO (arXiv 2611.05591)

Research date: 2026-12-05. Deadline for submissions: 2026-12-13 23:59 AoE (see [00](00-README-winning-strategy.md) s5.6).
Scope: paper essentials, code walkthrough, Modal reproduction recipe, build-entry designs, risks, first-2-hours checklist.

Sources used (all fetched 2026-12-05):
- Claim card: local `docs/sources/claimlist-llm-candidates.jsonl`, line with id 2611.05591.
- Paper HTML: https://arxiv.org/html/2611.05591 (read via WebFetch extraction, two passes; numbers below are extraction output, to be re-checked against the PDF before any submission text. [UNVERIFIED-extraction])
- Code: https://github.com/AryaFayyazi/CGRPO and raw files at https://raw.githubusercontent.com/AryaFayyazi/CGRPO/main/ (README, REPRODUCTION.md, LICENSE, requirements.txt, config.py, run_train.py, train.py, model_registry.py, eval_pareto.py).
- Commit list: https://api.github.com/repos/AryaFayyazi/CGRPO/commits
- Modal pricing: https://modal.com/pricing ; Modal GPU docs: https://modal.com/docs/guide/gpu
- Trackio: https://huggingface.co/docs/trackio/index

Legend: [INFERRED] = my arithmetic or judgement; [UNVERIFIED] = not checked against a primary source.

---

## 1. Paper essentials (plain language)

**Problem.** GRPO-style RL for LLMs samples a fixed group of G completions per prompt (the paper's static baseline uses G=32). Most prompts are easy (the model already gets them right) or hopeless; the extra rollouts are mostly wasted.

**Method (C-GRPO).** For each prompt, C-GRPO draws rollouts in a budget grid K = {2, 4, 8, 16, 32} (K_max = 32) and stops at the smallest k where the conformal prediction set collapses to a single answer. Details from the paper, Sec. 4 and 5.1 ([paper HTML](https://arxiv.org/html/2611.05591)):
- Nonconformity score: APS (Romano et al. 2020) with a randomized term for closed-form tasks (math, science); a "first-success" score for code (fraction of budget used before the first passing sample, or 1 if none passes).
- Two-phase generation: probe with k_1 = 2 samples; if the set is a singleton, stop; otherwise expand through the grid.
- Stopping rule: k_used(x) = min{k in K : |C_k(x)| = 1}, default K_max if no singleton (Eq. 9).
- Prediction set: C_k(x) = {a : s_APS(a; a_1:k) <= q_k} (Eq. 8), quantile at order statistic ceil((n+1)(1-delta)) (Def. 1, Eq. 6), computed per budget k.
- Miscoverage delta set automatically per model and dataset: delta_auto = clip((1 - ps@K_max) + eps, delta_min, delta_max), eps = 0.05, delta_min = 0.05, delta_max = 0.95 (Sec. 4.4.3, Eq. 14).
- Calibration: n_cal = 200 per benchmark, disjoint from training; recalibrated every 50 steps with the current policy (Eq. 12).
- Training loss: GRPO objective with the adaptively chosen rollouts; reward is binary verifier reward, with degenerate completions (<5 tokens or <8 unique characters) given -1 (Sec. 4.4.2).

Source: paper HTML Sec. 4.2, 4.4, 5.1 (extraction, two passes).

**Claim (card).** On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt vs 32 for static GRPO (G=32), a 68% reduction, and reaches pass@1 57.2% vs 54.8%. Card falsification clause: "falsified if ... C-GRPO's mean training rollouts per prompt at step 300 are not well below 32 (e.g. above 16, i.e. under 50% savings), or its pass@1 is more than about 3 pp (one binomial SE) below static GRPO with G=32." Card also says single run per method, binomial SE 2.5-3.5 pp. Source: local claim card; paper Table 7 and App. J.

### 1.1 Claimed numbers

**Table 7 (Appendix I, page 19), GSM8K, Qwen2.5-7B-Instruct, 300 steps, 1x H100.** Source: [paper HTML](https://arxiv.org/html/2611.05591) (extraction). p@1 column = the paper's "pass@1" column.

| Method | G / k̄ | p@1 | p@8 | p@16 | p@32 | GPU-h |
|---|---|---|---|---|---|---|
| GRPO | 2 | 48.2 | 64.0 | 67.5 | 68.0 | 1.8 |
| GRPO | 4 | 51.0 | 68.2 | 70.1 | 71.2 | 2.4 |
| GRPO | 8 | 52.8 | 70.1 | 72.0 | 73.1 | 3.6 |
| GRPO | 10 (matched) | 53.1 | 70.5 | 72.4 | 73.5 | 4.2 |
| GRPO | 16 | 54.2 | 71.8 | 73.2 | 74.1 | 6.2 |
| **GRPO** | **32** | **54.8** | 72.0 | 73.5 | 74.6 | **11.7** |
| GRPO | 64 | 55.1 | 72.2 | 73.8 | 74.8 | 22.8 |
| GRPO | 128 | 55.3 | 72.4 | 74.0 | 75.0 | 44.5 |
| **C-GRPO** | **10.4** | **57.2** | 70.5 | 73.8 | 75.0 | **3.8** |

**Table 7, MATH-500 rows (same table):** GRPO G=16 47.9 (8.1 GPU-h); GRPO G=32 48.5 (15.9 GPU-h); GRPO G=128 49.2 (61.2 GPU-h); C-GRPO k̄ 15.9, p@1 52.5 (5.1 GPU-h).

**Table 2 (Sec. 5.3, page 9), Qwen2.5-7B-Instruct, step 300, 1x H100.** Source: paper HTML (extraction).

| Algorithm | GSM8K | HumanEval | MBPP | MATH-500 | k̄_train | GPU-h | VRAM GB | Tok/s |
|---|---|---|---|---|---|---|---|---|
| GRPO (static, G=32) | 54.8 | 33.3 | 56.0 | 48.5 | 32.0 | 11.7 | 26.8 | 3,180 |
| GDRO | 56.8 | 34.5 | 58.2 | 51.0 | 32.0* | 11.7 | 26.8 | 3,180 |
| AERO | 56.1 | 34.0 | 57.5 | 50.2 | 16.6 | 6.1 | 22.4 | 4,270 |
| GRESO | 54.7 | 33.1 | 55.8 | 48.3 | 15.6 | 5.7 | 21.9 | 4,410 |
| Reinforce-Ada | 55.4 | 33.8 | 56.5 | 49.5 | 14.8 | 5.4 | 21.4 | 4,520 |
| Reinforce-Est | 55.1 | 33.5 | 56.1 | 49.0 | 15.2 | 5.6 | 21.6 | 4,460 |
| **C-GRPO** | **57.2** | **36.5** | **60.5** | **52.5** | **10.4** | **3.8** | **18.6** | **5,240** |

*GDRO uses a compute-neutral global budget. Table 2 k̄ for C-GRPO is 10.4 on GSM8K.

**Card vs paper:** the card's 57.2 / 54.8 / 10.4 / 32 / 3.8 / 11.7 / 44.5 / 55.3 match the extraction. Card wording "pass@1 on the held-out GSM8K test split" is ambiguous; see section 2.4 for the metric conflict.

**Other paper numbers used later.** Seeds: "three seeds" only for a separate full-parameter Qwen2.5-Math-7B-Instruct run (Sec. 5.5); main results are single runs (Sec. 5.3 refers to "the standard error of a single run"). Statistical reporting (App. J): binomial SE sqrt(p(1-p)/n_test); n_test = 200-400 gives 2.5-3.5 pp SE near 57%. With SE ~3 pp per run, a 2.4 pp gap is within one SE of noise (see section 3.7).

### 1.2 Hyperparameters (paper, with status)

| Item | Paper value | Paper source | Status |
|---|---|---|---|
| Primary model | Qwen2.5-7B-Instruct | Sec. 5.1 | Stated |
| Other models | Llama-3.1-8B-Instruct, Gemma-3-4B-IT, Qwen2.5-Math-7B-Instruct (full-param, 3 seeds) | Sec. 5.1, 5.4, 5.5 | Stated |
| LoRA | r=16, alpha=32, dropout 5% | Sec. 5.1 | Stated |
| LoRA target modules | not in paper | - | Absent (code uses q,k,v,o_proj) |
| Optimizer / LR | AdamW, lr 2e-6 | Sec. 5.1 | Stated (no weight decay, betas, warmup in paper text) |
| Batch size | 4 prompts | Sec. 5.1 | Stated |
| Steps | 300 | Sec. 5.1 | Stated |
| Training examples | 2,000 per benchmark | Sec. 5.1 | Stated |
| KL coefficient beta | 0.05 | Sec. 5.1 | Stated |
| Calibration | n_cal = 200 per benchmark, disjoint | Sec. 5.1 | Stated |
| Test | n_test = 200-400 "sealed" | Sec. 5.1 | Stated (exact GSM8K sizes absent) |
| Recalibration | every 50 steps | Sec. 5.1 | Stated |
| Epsilon (delta_auto) | 0.05; delta bounds [0.05, 0.95] | Sec. 4.4.3 / 5.1 | Stated |
| K grid / K_max | {2,4,8,16,32}; 32 | Sec. 5.1 | Stated |
| Static G | 32 (main), sweep 2 to 128 | Sec. 5.1, 5.5 | Stated |
| Max new tokens | not in visible text | - | Absent [UNVERIFIED] (code uses 256) |
| Training temperature / top_p | not stated | Sec. 4.4.1 | Absent (code: 0.7 / 0.9) |
| Eval sampling | single rollout at T=1, "Ave@32" | Sec. 5.1 | Stated (conflicts with code, section 2.4) |
| Reward | binary verifier; degenerate -1 | Sec. 4.4.2 | Stated (code adds partial credit, section 2.4) |
| Seeds | single run for main; 3 seeds only for full-param run | Sec. 5.3, 5.5 | Stated |
| Hardware | 1x H100 | Table 2, Table 7 | Stated |

Sources: [paper HTML](https://arxiv.org/html/2611.05591) (Sec. 4.2-4.4, 5.1, 5.3, 5.5; App. I-J).

### 1.3 Compute reported

- C-GRPO 3.8 H100-h (includes calibration generation); G=32 11.7 H100-h; G=128 44.5 H100-h (Table 7). Source: paper HTML.
- VRAM 18.6 GB (C-GRPO) vs 26.8 GB (GRPO G=32) (Table 2).
- The card notes the timing "includes calibration; no local measurement." Source: local claim card.

---

## 2. Code walkthrough

### 2.1 Repository facts

- Repo: https://github.com/AryaFayyazi/CGRPO. HEAD commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` (2026-09-30, "README: install from PyPI (pip install trl-cgrpo)"). This matches the card's pinned commit. Source: https://api.github.com/repos/AryaFayyazi/CGRPO/commits
- Note: the latest commits mention a PyPI package `trl-cgrpo` and a TRL feature request. Not checked further. [UNVERIFIED relevance]
- Root contents: `analysis/`, `baselines/`, `integrations/`, `scripts/`, `tests/`, `conformal.py`, `config.py`, `data.py`, `env_config.py`, `eval_pareto.py`, `generation.py`, `grpo_loss.py`, `logger.py`, `model_registry.py`, `run_train.py`, `run_train_baseline.py`, `train.py`, `train_baseline.py`, `verifier.py`, `REPRODUCTION.md`, `requirements.txt`, `LICENSE`. Source: repo root page.
- `grpo_loss.py`, `conformal.py`, `data.py`, `generation.py`, `verifier.py` were not fetched. [UNVERIFIED]

### 2.2 LICENSE

Confirmed from https://raw.githubusercontent.com/AryaFayyazi/CGRPO/main/LICENSE: "MIT License. Copyright (c) 2026 C-GRPO authors." Standard MIT text. Redistribution and our own re-packaging are allowed with the notice kept. Card and doc 06 say MIT: consistent.

### 2.3 Pinned environment

From https://raw.githubusercontent.com/AryaFayyazi/CGRPO/main/requirements.txt (Python 3.10.19 per the file header):
```
torch==2.5.1          # install with: pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121
transformers==5.1.0
peft==0.18.1
datasets==4.5.0
accelerate==1.12.0
safetensors==0.7.0
numpy==1.26.4
tqdm==4.67.3
tensorboard==2.20.0
# optional: wandb>=0.16
```
README install: `conda create -n cgrpo python=3.10`, then PyTorch 2.5.1 cu121, then `pip install -r requirements.txt`. Source: repo README.

### 2.4 Hyperparameter mapping (paper -> code)

Code values from `config.py` (default TrainConfig), `run_train.py` (CLI overrides), `eval_pareto.py`, `model_registry.py`. Source URLs: `https://raw.githubusercontent.com/AryaFayyazi/CGRPO/main/<file>`.

| Paper | Code / flag | Code value | Match? |
|---|---|---|---|
| Qwen2.5-7B-Instruct | registry key `QWEN2.5-7b` (`--model-key QWEN2.5-7b`); path `models--Qwen--Qwen2.5-7B-Instruct` | README command uses it | Match via flag. **Default `config.py` model is `qwen2.5-3b`** (mismatch if flag omitted) |
| LoRA r=16, alpha=32, dropout 5% | `lora_r`, `lora_alpha`, `lora_dropout` | 16 / 32 / 0.05 | Match |
| LoRA targets (absent in paper) | `lora_targets` in `train.py` | q_proj, k_proj, v_proj, o_proj | Code-only |
| lr 2e-6 | `lr` | 2e-6 | Match |
| Batch 4 | `batch_size` / `--batch-size` | 4 | Match |
| 300 steps | `steps` / `--steps` | 300 in config.py | **Mismatch in REPRODUCTION.md**: its run example uses 100 steps. Pass `--steps 300` |
| 2,000 training examples | `n_train` | **4,000** in config.py; REPRODUCTION says 400 training prompts | **Three-way mismatch** (paper 2,000; config 4,000; REPRODUCTION 400) |
| n_cal = 200 | `n_cal` | config.py **400**; REPRODUCTION 200 for GSM8K, 100 for others | **Mismatch** with config.py default |
| n_test 200-400 | `n_eval` | config.py 400; REPRODUCTION 200 | Within paper range only for 200 or 400 |
| KL beta 0.05 | `beta_kl` | 0.05 | Match |
| Weight decay (not in paper) | `weight_decay` | 0.01 | Code-only |
| AdamW betas (not in paper) | `train.py` | (0.9, 0.95), eps 1e-8 | Code-only |
| Warmup (not in paper) | `train.py` | min(100, steps // 5) | Code-only |
| Grad clip (not in paper) | `grad_clip` | 0.5 | Code-only |
| Recalibrate every 50 | `recalibrate_every` / flag | 50 | Match |
| Epsilon 0.05 (delta_auto) | `auto_delta` | True; help text: "(1 - pass@K_max) + 0.05" | Match in code help text (formula not re-read in grpo/conformal.py) |
| delta (paper: auto) | `deltas` | (0.1,) default, overridden by `--delta auto` | OK if flag passed |
| K grid {2,4,8,16,32} | `k_values` / `--k-values` | config default **2,4,8,16** (stops at 16) | **Mismatch by default**; pass `--k-values 2,4,8,16,32` (REPRODUCTION.md says so) |
| K_max = 32 | `eval_pareto.py` `K_MAX` | **64** default; FIXED_K up to 64 | **Mismatch**; pass `--k-max 32` |
| Static G = 32 | `run_train_baseline.py --method grpo --n-rollouts` | REPRODUCTION example uses 16; paper G=32 | Pass `--n-rollouts 32` for the baseline |
| Max new tokens: not stated in paper | `max_new_tokens` / `--max-new-tokens` | config.py 256 (single value); REPRODUCTION: 256 GSM8K, 512 MATH-500/MBPP/GPQA | Paper silent; code uses 256 for GSM8K. Flag |
| Training temperature: not stated | `temperature`, `top_p` | 0.7 / 0.9 | Paper silent |
| Eval: single rollout at T=1 (Ave@32) | `eval_pareto.py` | Greedy (`temperature=None, top_p=1.0`) for the pass@1 row; sampled Ave@K at `cfg.temperature` | **Metric conflict**, see below |
| Binary reward, degenerate -1 | `train.py` reward block | Degenerate -1 (match); **plus partial credit 0.1 when wrong answer contains "####"** | **Extra partial-credit term not in paper** |
| Seed | `seed` | 0 default; eval `random.seed(0)`, `np.random.seed(0)`, `torch.manual_seed(0)` | Single seed by default |
| Dataset GSM8K | `openai/gsm8k`, config `main` | Match (train/test split logic in data.py, not fetched) | [UNVERIFIED] split |
| Hardware 1x H100 | REPRODUCTION.md | "H100 (95 GB)" | Match |
| Software | requirements.txt | torch 2.5.1, transformers 5.1.0, peft 0.18.1 | Stated in repo, not in paper |

**Metric conflict (important).** Paper Sec. 5.1 says p@1 is "Ave@32 single-rollout accuracy at T=1 (not greedy decoding)". `eval_pareto.py` labels its pass@1 row as "greedy (T=0, 1 sample)" and computes Ave@K separately at sampled temperature. The card says "pass@1 on the held-out GSM8K test split" without saying which. We do not know which one produced 57.2 / 54.8. Our pre-registration must pick one and report both. [UNVERIFIED which metric the table uses]

**Other repo claims to take with care.**
- REPRODUCTION.md: "untrained Qwen2.5-7B-Instruct scores 89.5% on GSM8K greedy at 512 tokens versus 52.2% at 256" (per doc 07). Not re-verified.
- REPRODUCTION.md: rollouts actually generated per prompt = 2 + (K_max - 2) x hard-prompt rate. The paper defines k̄_train as rollouts "consumed" per prompt. These can differ; we should log both, and report savings on the generated count (the repo's own advice).
- Calibration cost is part of the efficiency claim (README warns; paper's 3.8 H100-h includes it).

### 2.5 Entry points

- Train C-GRPO: `run_train.py --model-key QWEN2.5-7b --dataset-name openai/gsm8k --dataset-config main --k-values 2,4,8,16,32 --delta auto --steps 300 --recalibrate-every 50 --n-train 2000 --n-cal 200 --n-eval 200 --seed 0 --log-dir ...` (flags from run_train.py argparse; the values after `--model-key` are my choices to match the paper, [INFERRED]).
- Baseline: `run_train_baseline.py --method grpo --n-rollouts 32 ...` (REPRODUCTION example used 16 and n_cal 40, not paper settings).
- Evaluate: `eval_pareto.py --ckpt-dir ... --k-max 32 [--no-lora]`.
- Hub publish: `scripts/push_to_hub.py --dry-run` first.
- Model weights: `model_registry.py` resolves local snapshot paths under `CGRPO_MODEL_ROOT` (default `/data/models`). Needs a pre-filled volume, not an HF repo id, unless the registry is edited. Source: model_registry.py.
- Logging: `config.py` enables W&B (project `conformal-grpo-rlvr`) and TensorBoard. Disable W&B; add Trackio (Trackio is "API compatible" with wandb.init / wandb.log / wandb.finish: https://huggingface.co/docs/trackio/index).

### 2.6 Mismatch list (code vs paper vs card)

1. Model default: `config.py` = `qwen2.5-3b`; paper = Qwen2.5-7B-Instruct. Always pass `--model-key QWEN2.5-7b`.
2. Steps: REPRODUCTION.md example = 100; paper = 300.
3. Training set size: paper 2,000; config.py 4,000; REPRODUCTION 400.
4. Calibration size: paper 200; config.py 400; REPRODUCTION 200 (GSM8K) / 100 (others).
5. Eval size: paper 200-400; config.py 400; REPRODUCTION 200.
6. K grid: paper {2,...,32}; config default {2,4,8,16}; eval_pareto K_MAX 64.
7. Reward: paper binary + degenerate penalty; code adds 0.1 partial credit for "####" in wrong answers.
8. pass@1 definition: paper Ave@32 at T=1 vs code greedy row.
9. Max new tokens: paper silent; code 256 (GSM8K); REPRODUCTION 512 for MATH.
10. Seeds: paper "single run" (3 seeds only for full-param); code seed 0.
11. Card: "single run per method" consistent with paper; card's "held-out GSM8K test split" vs code's "eval set" naming.
12. Our own doc 07 says the C-GRPO arm alone for 3 seeds costs about $200. Recomputed: C-GRPO arm alone = 3 x 3.8 x $4.29 = about $49; the G=32 arm alone = 3 x 11.7 x $4.29 = about $151; both = about $200. The doc 07 figure is for both arms, and is labeled "C-GRPO arm" wrongly. Fix in doc 07 later (not touched here, per instructions).
13. Doc 07 also cites "100-step protocol about 5.2 H100-h per seed". The card says about 1.3 h for 100 steps [INFERRED]. Neither was found in REPRODUCTION.md (no GPU-h given there). [UNVERIFIED]
14. Paper Table 7 k̄ for MATH-500 (15.9) differs from Table 2's k̄ (10.4, GSM8K only). Not a contradiction, but a reader can confuse them.

---

## 3. Reproduction recipe on Modal

### 3.1 Hardware and pins

- GPU: `gpu="H100!"` (exclamation mark). Modal's GPU docs say a plain `gpu="H100"` request "may automatically upgrade ... to run on an H200", and that this "does not change the cost of the GPU"; `H100!` prevents the upgrade. Source: https://modal.com/docs/guide/gpu. Use `H100!` to keep hardware identical to the paper's 1x H100.
- Image: Python 3.10; `torch==2.5.1` from the cu121 index; then `requirements.txt` as pinned in section 2.3. Pin the repo at commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` (`git clone` then `git checkout`, or `pip install git+...@dd4af76`).
- Model volume: a Modal Volume holding `models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28` (the snapshot hash from model_registry.py; use `CGRPO_MODEL_ROOT` pointing at the volume). Download with Python `huggingface_hub.snapshot_download` using the cached login token (not curl). [INFERRED: exact snapshot must match the registry hash; check.]
- Dataset: `openai/gsm8k` config `main`, cached in the same volume (`CGRPO_DATASETS_ROOT`).

### 3.2 Single end-to-end script structure

One Modal app file, `repro_cgrpo.py` (scratch first, then a clean copy in the Space repo):
1. `image` = debian + python 3.10 + pinned pip stack + repo at `dd4af76`.
2. `volume` = models and datasets (pre-filled by a `prefetch()` function, run once).
3. `@app.function(gpu="H100!", timeout=<set explicitly>, volumes=..., secrets=[...optional HF token...])` `def run_arm(arm, seed, steps)`: calls `run_train.py` (C-GRPO) or `run_train_baseline.py --method grpo --n-rollouts 32` with the flags in section 2.5, then `eval_pareto.py --k-max 32`, then writes results JSON, per-step CSV and the Trackio run.
4. `@app.local_entrypoint() def main(smoke: bool, seeds: str)`: `--smoke` runs 20 steps, prints estimated $ (H100 rate x elapsed time), needs no owner secrets.
5. Aggregation: `analysis/collect_results.py` (from the repo) plus a small script that computes the verdict (section 3.6).

Timeout note: Modal's default container timeout was not found on the fetched doc page. Set `timeout` explicitly (C-GRPO arm 3.8 h, G=32 arm 11.7 h per paper; use at least 1.5x). [UNVERIFIED Modal default]

### 3.3 Exact commands (after the script exists)

```
modal run repro_cgrpo.py::prefetch
modal run repro_cgrpo.py --smoke                       # 20 steps, both arms, cost estimate
modal run repro_cgrpo.py --seeds 0                     # seed 0, both arms, 300 steps
modal run repro_cgrpo.py --seeds 1,2                   # only if budget gate passes (3.5)
```
Smoke runs must also finish `eval_pareto.py` so the eval path is tested before the main runs.

### 3.4 Expected runtime and cost

Prices (per second, from modal.com/pricing, read 2026-12-05): H100 $0.001192/s = $4.29/h; A100 80GB $0.000747/s = $2.69/h; H200 $0.001386/s = $4.99/h; CPU $0.0000131/core/s; memory $0.00000222/GiB/s. Source: https://modal.com/pricing (the page's per-hour column shows the per-second value; the hourly figures are my multiplication, [INFERRED]).

| Item | GPU-h (paper) | Cost at $4.29/h | Note |
|---|---|---|---|
| C-GRPO, 300 steps, seed 0 | 3.8 | $16.30 | includes calibration |
| G=32 static, 300 steps, seed 0 | 11.7 | $50.19 | |
| Seed 0 both arms | 15.5 | $66.49 | run arms in parallel: wall-clock about 11.7 h |
| Extra seed, both arms | 15.5 | $66.49 each | |
| Seeds 0,1,2 both arms | 46.5 | $199.47 | |
| 20-step smoke, both arms | about 1 | about $4-5 | [INFERRED] by scaling 20/300 |
| Eval (eval_pareto, K_max 32, n_eval 200-400, both arms) | not in paper | about $10-25 | [INFERRED], unmeasured |
| Modal CPU + RAM (assume 4 cores, 32 GiB) | - | about $0.45 per container-hour, about $7 per seed | [INFERRED] from the per-second rates; cut to 2 cores / 16 GiB to halve |
| Model + dataset prefetch and volume | - | a few dollars | [INFERRED], unmeasured |

Wall-clock: C-GRPO 3.8 h and G=32 11.7 h on one H100 each (paper). Launch both arms in parallel. Concurrency limits on the Modal account were not checked. [UNVERIFIED]

Budget verdict (see 3.5): seed 0 both arms plus smoke plus eval plus CPU is about $90-100 [INFERRED]. Full 3 seeds both arms plus overhead is about $240-260 [INFERRED]. The team pool is $300 (3 x $100 Modal credit, stated in doc 07 [UNVERIFIED credit terms]) and the second paper needs about $40-60. Full 3-seed plan does not fit comfortably. Hence the gate in 3.5.

### 3.5 Seed plan and budget gate

- Step 1: smoke (about $5). Step 2: seed 0 both arms, 300 steps (about $70-75 with CPU and eval). Step 3: decide.
- Gate: go to seeds 1 and 2 only if seed 0 gives a verdict that could flip with more seeds, i.e. C-GRPO k̄ within about 2 of the threshold (16), or the pass@1 gap within about 2 pp of the -3 pp line. Otherwise report seed 0 as the verdict with the explicit single-seed caveat (card says single seed is "inconclusive").
- Fallback if the gate passes but money is short: run seeds 1 and 2 for C-GRPO only (about $49 for two extra seeds at 3.8 h each: 2 x 16.3 = $32.6 [INFERRED]) and keep G=32 at seed 0, with the verdict stated as "single-seed baseline".
- 100-step protocol: different setting, disclose if used (card and doc 07 both note this). Do not present as the 300-step claim.

### 3.6 Logging and artifacts

- Trackio: `import trackio`; `trackio.init(project=..., space_id=...)` or local dashboard; log per step: k̄ generated, k̄ consumed, pass@1 (greedy), Ave@32 (T=1), loss, KL, calibration delta and thresholds. Trackio persists to a Hugging Face Bucket via `bucket_id` / `TRACKIO_BUCKET_ID` (its docs say Dataset persistence is deprecated). Source: https://huggingface.co/docs/trackio/index. Exact init signature not re-checked against the installed version. [UNVERIFIED]
- Checkpoints: LoRA adapters every 100 steps (repo default) and final, uploaded to a private HF Bucket first, then public at submission (scrub). [INFERRED: the bucket upload path is ours to write.]
- Logs: keep failed and smoke runs (submission rule).
- Results: `results/paper_vs_ours.json` with seeds, CIs, cost; `logs/` with exact commit hash and pinned requirements.

### 3.7 Pre-registered verdict rule (card-based)

Card falsification clauses: (a) rollouts not well below 32 (e.g. above 16); (b) pass@1 more than about 3 pp below static G=32.

Definitions (fixed before the main run):
- k̄ = mean rollouts per prompt at step 300. Primary: the generated count; also report the consumed count (paper's wording). [Pick one as primary before the run; recommend generated, since it is the honest cost.]
- Primary metric for pass@1: the one the paper's text describes (Ave@32 at T=1) on the 200-400 eval set. Secondary: greedy pass@1. Report both for both arms. [UNVERIFIED which one matches Table 7]
- Difference D = pass@1(C-GRPO) - pass@1(G=32), both arms run by us with the same eval code. CI by bootstrap over eval items within each seed, then across seeds.

Rules:
- **Verified**: mean k̄ <= 16 AND the 95% CI of D has a lower bound > -3.0 pp. (Card: "not lower than G=32" within one SE.)
- **Falsified**: the 95% CI of k̄ lower bound > 16 (card clause a), OR the 95% CI of D upper bound < -3.0 pp (card clause b). A falsified verdict needs the script and the defect class (grading artifact, code bug, paper error) per the org card.
- **Inconclusive**: anything else. Write the reason.
- Scale statement: 300 steps, n_train used (2,000 vs config 4,000), seeds count, eval set size, max tokens (256 vs paper unknown), reward (with or without partial credit). Must be in the README.

Note on power: with SE about 3 pp per run (paper), one seed gives D a SE of about 4 pp (two runs). Three seeds per arm reduce the mean SE to about 1.7 pp per arm, D about 2.5 pp [INFERRED]. So the 2.4 pp gap cannot be separated from zero at 3 seeds; the verdict is therefore likely driven by clause (a) (rollouts) and by whether D's CI lower bound stays above -3 pp, which is likely. Expect "verified" on the cost clause and "inconclusive" on the "better accuracy" clause. Be explicit about this in the write-up.

### 3.8 Pre-run checks (before spending money)

- Confirm the paper's 57.2 / 54.8 are from which pass@1 definition (email authors or Discord/GitHub issue; [UNVERIFIED]).
- Confirm max new tokens used for GSM8K (paper not stated; repo 256).
- Check `grpo_loss.py` (KL form, clip, advantage normalization) and `conformal.py` (APS randomization, singleton rule) by reading them; they were not fetched.

---

## 4. Build-entry designs (feasible in the time left)

Org card requires: each entry builds on a reproduced paper; at least one build entry per reproduction; human-written takeaway and "why" sections; everything public on the Hub. Source: org card as quoted in [07](07-llm-two-paper-selection.md) s1 (local `docs/sources/org-card-plaintext.md`).

### 4.1 RL environment (Harbor or OpenEnv): "adaptive-budget math env" (stretch)

- Format: Harbor or OpenEnv dataset, tags `rl-environment` plus `harbor` or `openenv`; a Dockerfile; a verifier that computes reward. Required by the org card (quoted in doc 07 s1). The exact Harbor / OpenEnv file schema was **not** checked here. [UNVERIFIED]
- Task: GSM8K-style word problems (train split of our choice, held-out 200 from the test split) with the same binary verifier and degenerate penalty as the paper (-1 for <5 tokens or <8 unique characters).
- Verifier: exact numeric match after "####" extraction. Anti-hack checks: (1) reject `\boxed{}`-only outputs that lack a final answer line; (2) enforce the length cap (256 tokens); (3) measure reward change when the partial-credit 0.1 term is removed (the code adds it, the paper does not); (4) transfer test on MATH-500 held out; (5) oracle reward 1.0 and no-op reward 0.0 unit tests.
- Post-trained model: a small model (Qwen2.5-3B from the config default, or Qwen2.5-7B-Instruct only if budget allows) with GRPO on the env; model card shows base vs trained reward on held-out tasks and the reward-hack audit. Cost [INFERRED]: small model at G=8 for 100 steps is a few GPU-hours; keep within a $10-20 budget. Do not run the 7B version unless the C-GRPO repro is finished.

### 4.2 gr.Workflow app: "budget dial" (side by side)

- Input: a user GSM8K-style question.
- Left: static G=32 vote (sample 32 completions, majority vote); right: adaptive C-GRPO-style stop (probe with k=2, expand while the answers disagree; show k used and the answer). Both use the trained LoRA adapter (from our repro) on the same base model.
- Output: answer, k used, rollouts used, agreement histogram, and a "why I built this" section (human-written).
- Feasibility: needs GPU inference per query. Options: Modal endpoint with H100 (cost per query tiny but the Space needs a backend), or a precomputed-trace mode (pre-generated 200 GSM8K items with rollouts stored in a dataset, Space replays them). Precomputed is the safe default. [INFERRED]
- Requirements: pinned `requirements.txt`, public Space, gr.Workflow API check against gradio docs [UNVERIFIED: not checked].

### 4.3 Open artifact (safest, do this regardless)

- LoRA adapter (`r=16`, `alpha=32`) from our seed-0 run (and seeds 1-2 if run).
- Per-step rollout and calibration log (k̄, thresholds, delta) as a public dataset.
- Model card and dataset card: exact protocol, commit, seeds, metric definition, the verdict.

### 4.4 Explainer (optional, cheap)

- One screen: a single GSM8K prompt where the model is confident (k=2 stop) vs one where it is not (expands to 32). The conformal prediction set shown as sets of answers at each k. Static page or Gradio. Human README section required.

---

## 5. Risks and mitigations

| # | Risk | Likelihood | Mitigation |
|---|---|---|---|
| 1 | Metric definition mismatch (greedy vs Ave@32 T=1) changes the numbers | High | Report both; pre-register primary; ask authors (section 3.8) |
| 2 | Config default drift (3B model, K=2..16, n_cal 400, 4,000 train) silently used | High | Pass every flag explicitly; assert in script that `model_key`, `k_values`, `n_train`, `steps` match the paper before launch |
| 3 | Budget: full 3-seed plan does not fit the $300 pool | High | Budget gate (3.5); seed 0 first |
| 4 | H100 auto-upgrade to H200 changes hardware | Medium | Use `gpu="H100!"` |
| 5 | Eval default K_max 64 raises cost and changes the comparison | Medium | `--k-max 32` |
| 6 | W&B hard-coded in config.py; no key present; job blocks | Medium | Set `WANDB_MODE=disabled`; add Trackio |
| 7 | Old pinned stack (torch 2.5.1, transformers 5.1.0) fails on Modal base images | Medium | Build image once; run smoke first; pin CUDA 12.1 wheels |
| 8 | Model snapshot hashes differ from the registry paths | Medium | Use `huggingface_hub` to fetch the exact snapshot hash `a09a3545...` and check it exists before the run |
| 9 | Partial-credit reward changes results relative to paper | Medium | Run with the paper's binary reward as primary; partial credit as ablation only if budget allows, or disclose |
| 10 | Statistical noise (SE 2.5-3.5 pp) makes any accuracy claim inconclusive | High | Pre-registered rule (3.7); say so explicitly |
| 11 | Calibration overhead omitted from efficiency claim | Low | Use the paper's inclusive 3.8 h convention; report calibration time separately |
| 12 | Unknown Modal default timeout kills a 11.7-h run | Medium | Explicit `timeout`; checkpoint every 100 steps; resume logic [UNVERIFIED] |
| 13 | Competition: a same-ID or personal-namespace reproduction appears | Low | Re-check on Dec 11 with `huggingface_hub` (not done in this run) |
| 14 | Upstream commit changes (repo is actively edited; latest commit 2026-09-30) | Low | Pin `dd4af76` in the image |

---

## 6. First 2 hours checklist (Dec 5 or Dec 6)

1. Confirm the team's form status and that each member has Modal access and credit (credit terms [UNVERIFIED]).
2. Create a private Hub Bucket for checkpoints and a Trackio bucket id.
3. Create the Modal image: Python 3.10, cu121 torch 2.5.1, requirements.txt, repo at `dd4af76`.
4. Pre-fill the Modal Volume: Qwen2.5-7B-Instruct snapshot `a09a35458c702b33eeacc393d103063234e8bc28` and the GSM8K dataset, via a Python `huggingface_hub` script (cached token).
5. Write the pre-registration (section 3.7) into the Space README draft with the date; commit it before any main run.
6. Write the wrapper (`repro_cgrpo.py`) that refuses to run unless `model_key=QWEN2.5-7b`, `k_values=2,4,8,16,32`, `k_max=32`, `steps=300`, `seed=0`, `wandb disabled`.
7. Run the smoke (20 steps, both arms, `gpu="H100!"`), including `eval_pareto.py`. Save the logs, including any failure.
8. Read `grpo_loss.py` and `conformal.py` once (not fetched yet) and note the exact KL, APS randomization and singleton rule.
9. Check the paper's pass@1 definition (authors' GitHub issues or the PDF Table 7 caption) and the GSM8K max-token value.
10. Re-run the Hub competition check for 2611.05591 with Python `huggingface_hub`.
11. Launch seed 0 both arms (300 steps) in parallel once the smoke passes and the budget gate is recorded.

---

## 7. Discrepancy summary (paper vs claim card vs code)

- **Numbers:** paper Table 7 and Table 2 match the card (57.2, 54.8, 10.4, 32, 3.8, 11.7, 44.5, 55.3). No numeric disagreement found between card and paper.
- **pass@1 definition:** paper = Ave@32 at T=1; card = unspecified "pass@1"; code's pass@1 row = greedy T=0. Real conflict.
- **Seeds:** card and paper = single runs for main results; code default = seed 0; paper's "3 seeds" only for a different (full-parameter) experiment.
- **Train/eval/cal sizes:** paper 2,000 / 200 / 200-400; config.py 4,000 / 400 / 400; REPRODUCTION 400 / 100-200 / 200. Conflict within code and vs paper.
- **Steps:** paper 300; REPRODUCTION.md example 100.
- **Default model in code:** qwen2.5-3b (config.py) vs paper Qwen2.5-7B-Instruct.
- **K grid / K_max:** paper {2..32} / 32; config default {2..16}; eval default 64.
- **Reward:** paper binary + degenerate -1; code also gives 0.1 partial credit.
- **Max tokens:** paper silent; code 256; REPRODUCTION 512 for MATH.
- **License:** MIT (confirmed). **Commit:** dd4af76 (confirmed, HEAD).
- **Doc 07 cost error:** "3 seeds of C-GRPO about $200" should be C-GRPO arm about $49 (3 x 3.8 x $4.29) and G=32 arm about $151. Needs fixing in doc 07 (not done here).

No file in the repo other than this dossier was modified.
