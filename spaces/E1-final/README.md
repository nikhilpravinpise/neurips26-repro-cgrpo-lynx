---
title: C-GRPO reproduction (2611.05591)
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
license: mit
tags:
  - arxiv:2611.05591
  - neurips-2026
  - reproduction
  - grpo
  - conformal-prediction
  - reasoning
  - modal
---


# C-GRPO (arXiv 2611.05591): reproduction results

<p><span class="badge badge-inconclusive">INCONCLUSIVE</span> <strong>against the card's falsification thresholds</strong></p>

**Cost and time per verdict: $83.27** of Modal GPU ledger (17.58 H100-h, both arms, training plus evaluation, H100). **Wall clock:** the two training arms ran concurrently on separate Modal workspaces; their recorded training time (logged step seconds plus calibration) was 3.2 h for C-GRPO and 8.0 h for G=32, so 8.0 h for the slower arm. Evaluation, model-loading and queueing time were not recorded, so there is no measured end-to-end wall clock. **Re-run:** `bash run.sh full` prints the projected cost and the exact Modal commands, and `bash run.sh full --yes` runs them.

<div class="found">

**What we found.** Rollouts per prompt match the paper: C-GRPO generated 9.95 [8.15, 11.75] per prompt over steps 251 to 300, against the paper's 10.4 and the static G=32 arm's 32.00; our interval contains the paper's value, and the card's falsification threshold is 16. Accuracy: pass@1 is 69.5 [67.8, 71.1] for C-GRPO and 72.4 [70.8, 74.0] for static G=32 (paper: 57.2 and 54.8). The difference D is -2.87 [-3.34, -2.40] pp against the paper's +2.4 pp; our interval does not contain the paper's value, and the pre-registered margin of -3.0 pp lies inside our interval, so the pre-registered rule outputs INCONCLUSIVE. Seeds with a complete verdict: 2 of 8 planned (the headline run `seed0`; `seed1` is complete (D -3.62 pp, FALSIFIED)). Intervals cover prompts or items, not training-seed variance.

</div>

**Rule output:** L_D=-3.343 pp <= -3 pp while U_D=-2.405 pp >= -3 pp (D CI includes the margin)

| Key numbers | Paper (claim card) | Ours (run `seed0`, 95% CI) |
|---|---|---|
| Rollouts per prompt, C-GRPO (k-bar) | 10.4 | 9.95 [8.15, 11.75] |
| Rollouts per prompt, static G=32 | 32 | 32.00 [32.00, 32.00] |
| pass@1 C-GRPO (%) | 57.2 | 69.5 [67.8, 71.1] |
| pass@1 G=32 (%) | 54.8 | 72.4 [70.8, 74.0] |
| D = C-GRPO minus G=32 (pp) | +2.4 | -2.87 [-3.34, -2.40] |
| Pre-registered margin for D (pp) | n/a | -3.0 |

The magnitude comparison with the paper is descriptive and never changes the verdict. The verdict is about the claim card's two falsification thresholds (rollouts above 16, or pass@1 more than 3.0 pp below G=32). It is not a statement that the paper is right or wrong in general. **Relation to the claim card.** The official claim card's falsification clause (papers Space, [data file of this paper](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/blob/7f8d16cd29c94c37103bc2b27519541e60d62792/data/p/2611.05591.json)) is the same two-part test: mean training rollouts per prompt not well below the static G=32 arm (its example: above 16), or pass@1 more than about 3.0 pp below static GRPO with G=32. Our pre-registered rule makes each part operational with a 95% interval: the rollout part falsifies when the lower end of the k-bar interval is above 16, the accuracy part when the upper end of the D interval is below the margin, and a D interval that straddles the margin is INCONCLUSIVE rather than falsified. Headline run: `seed0`. Full deviation list and run record: [REPORT.md](REPORT.md).

> On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt vs 32 for static GRPO (G=32), a 68% reduction, reaching pass@1 57.2% vs 54.8%.

## Figures

<p><picture><source media="(max-width: 600px)" srcset="figures/kbar_steps-narrow.png"><img src="figures/kbar_steps.png" alt="Generated rollouts per prompt over training steps, with the paper's k-bar and the threshold"></picture></p>

<p><picture><source media="(max-width: 600px)" srcset="figures/accuracy-narrow.png"><img src="figures/accuracy.png" alt="GSM8K accuracy: base, static G=32 and C-GRPO, primary and greedy"></picture></p>

<p><picture><source media="(max-width: 600px)" srcset="figures/cost-narrow.png"><img src="figures/cost.png" alt="Ledger dollars per arm and per verdict"></picture></p>

SVG versions, narrow (phone) versions and plotted-value sidecars are in `figures/`.

## Paper vs ours

| Quantity | Paper (claim card) | Ours |
|---|---|---|
| Rollouts per prompt, C-GRPO (k-bar, steps 251 to 300) | 10.4 | 9.95 [8.15, 11.75] |
| Rollouts per prompt, static G=32 arm | 32 | 32.00 [32.00, 32.00] |
| Rollout reduction vs G=32 (%) | 68 | 68.9 [63.3, 74.5] |
| pass@1 C-GRPO (Ave@32, T=1, %) | 57.2 | 69.5 [67.8, 71.1] |
| pass@1 G=32 (Ave@32, T=1, %) | 54.8 | 72.4 [70.8, 74.0] |
| D = C-GRPO minus G=32 (pp) | +2.4 | -2.87 [-3.34, -2.40] |
| Base model pass@1 (Ave@32, %) | not in claim card | 51.0 [49.2, 52.7] |
| Greedy T=0, C-GRPO (secondary, %) | not in claim card | 77.0 [74.8, 79.2] |
| Greedy T=0, G=32 (secondary, %) | not in claim card | 78.7 [76.5, 80.9] |
| Greedy T=0, base model (secondary, %) | not in claim card | 52.5 [49.9, 55.2] |
| Truncated at 256 tokens, sampled, C-GRPO / G=32 / base (%) | not in claim card | 43.8 / 39.7 / 69.1 |
| Truncated at 256 tokens, greedy, C-GRPO / G=32 / base (%) | not in claim card | 32.8 / 29.0 / 66.9 |
| Training H100-h, C-GRPO arm | 3.8 | 4.21 |
| Training H100-h, G=32 arm | 11.7 | 8.17 |

Intervals are 95% percentile bootstrap intervals (B = 10,000): over prompts for k-bar, over items for accuracy and D. They are conditional on one training seed per arm. "pending" means the stage has not finished or its file is not here yet; "not recorded" means the stage ran but did not save that field; "smoke-refused" means only a smoke run exists (never a result).

## Cost and the dry-run

**$/verdict: $83.27** (17.58 H100-h), both arms, training plus evaluation.

| Arm | Train ($) | Eval ($) | Total ($) | H100-h (train + eval) |
|---|---|---|---|---|
| C-GRPO arm | 19.92 | 11.46 | 31.38 | 6.63 |
| Static G=32 arm | 38.70 | 13.18 | 51.88 | 10.96 |
| **Per verdict (both arms)** | | | **83.27** | **17.58** |
| Base-model eval (extra, not in the verdict) | | 11.35 | 11.35 | 2.40 |

Dollars come from the run's GPU-seconds ledger at the plan's cap rates (H100 $4.29/h, $4.74/h with the pinned CPU and memory), not from Modal's billing report. Arm caps: C-GRPO $45.00, G=32 $40.00, each evaluation $18.00. The per-verdict figure counts only the four verdict-input stages (two training arms, two evaluations); it excludes the base-model evaluation, every gate and smoke run, failed runs and prefetch, which are listed with their own costs in [logs/INDEX.md](logs/INDEX.md).

The dry-run costs **$0** and makes no Modal call:

```
python cgrpo-repro/repro_cgrpo.py --stage none
```

## Honest scale

- Training steps run: C-GRPO 300, G=32 300, against 300 in the paper (status: complete / complete).
- Evaluation: 1,319 of 1,319 GSM8K test items, rung a, Ave@32 samples per item at T=1.0. The paper evaluates fewer items.
- Seeds on this page: 2 out of 8 planned (seeds 0 to 7); a planned seed missing from the table below was not run.
- Generation is capped at 256 new tokens; truncation rates are in the table above.
- Training attempts: C-GRPO 1, G=32 2 (more than one means a preemption restart).
- The arms ran in separate Modal workspaces: C-GRPO on W2, G=32 on W3.

## Seeds

| Run | Train steps C-GRPO / G=32 | k-bar C-GRPO | pass@1 C-GRPO (%) | D (pp) [95% CI] | Verdict | Greedy D vs headline G=32 (pp, secondary) |
|---|---|---|---|---|---|---|
| `seed0` | 300 / 300 | 9.95 | 69.5 | -2.87 [-3.34, -2.40] | INCONCLUSIVE | n/a |
| `seed1` | 300 / 300 | 8.90 | 69.1 | -3.62 [-4.11, -3.12] | FALSIFIED | n/a |

Combined statement over paired seeds: **INCONCLUSIVE** (paired seeds disagree). k-bar across runs: mean 9.43, min 8.90, max 9.95 over 2 runs. If paired seeds disagree the combined statement is INCONCLUSIVE.

## Supplementary: independent greedy re-check

*Supplementary. This section is not a verdict input and cannot change the verdict above; the verdict rests on the pre-registered Ave@32 rule only. Greedy accuracy is a secondary metric.*

Our seed-0 C-GRPO adapter scored 77.03% greedy (T=0) on 1,319 GSM8K test items in our evaluation. An independent ML Intern re-check of the same adapter scored 73.54%, a gap of 3.49 pp. We re-ran the adapter greedily on one H100 with the settings below, all with batch size 16 in test order and generation capped at 256 new tokens. Setting R ran out of budget after 896 items.

| Setting | Prompt | Repetition penalty | LoRA | Items | Greedy accuracy (%) [95% CI] |
|---|---|---|---|---|---|
| A | ours (newline after `Answer:`) | 1.00 | merged | 1,319 | 77.4 [75.1, 79.7] |
| B | ours (newline after `Answer:`) | 1.05 | merged | 1,319 | 74.3 [71.9, 76.6] |
| P | re-check (no newline) | 1.00 | merged | 1,319 | 73.3 [71.0, 75.7] |
| Q | re-check (no newline) | 1.05 | merged | 1,319 | 69.0 [66.5, 71.4] |
| R | re-check (no newline) | 1.05 | unmerged | 896 | 72.8 [69.9, 75.7] |

Paired differences below are on the same items, with 95% bootstrap intervals over items (B = 10,000) and exact McNemar tests.

- **Our number reproduces.** Setting A scores 77.4% against our 77.03%: +0.4 pp [-0.8, +1.5] (26 items correct only before, 31 only after; McNemar p 0.597); the interval includes zero. A differs from our evaluation in batch size, padding id and item order together; their separate effects were not tested.
- **Prompt.** Dropping the newline after `Answer:` changes accuracy by -4.1 pp [-6.2, -2.0] (130 items correct only before, 76 only after; McNemar p <0.001) at repetition penalty 1.00.
- **Repetition penalty.** The base model's shipped generation config sets 1.05; our evaluation overrides it to 1.00. Applying 1.05 changes accuracy by -3.1 pp [-5.1, -1.1] (111 items correct only before, 70 only after; McNemar p 0.003) with our prompt and -4.3 pp [-6.5, -2.0] (144 items correct only before, 87 only after; McNemar p <0.001) with the re-check prompt. The prompt and penalty effects interact, so any split of the gap is path dependent.
- **LoRA merged or not.** On the 896 items R finished, leaving the LoRA unmerged changes accuracy by +3.1 pp [+0.9, +5.4] (39 items correct only before, 67 only after; McNemar p 0.008) against merged, measured only with the re-check prompt and penalty 1.05. Whether it carries over to our settings was not tested.
- **What the re-check ran.** Its script (in its session trace, linked under Agent traces below) loads the adapter with `PeftModel.from_pretrained` and never merges it, and calls `generate` with no repetition penalty and no stop-id argument, so the base generation config applies (penalty 1.05, stops on either id): setting R. Its completions are identical to R's on 256 of 896 items, against 117 for Q and 0 for P, consistent with that. R against the re-check still differs by +1.7 pp [+0.0, +3.5] (23 items correct only before, 38 only after; McNemar p 0.072); that remainder is unexplained (its job asked for an A100, ours ran on an H100; hardware and kernel differences are plausible but untested).
- **Stop token.** The adapter ends answers with `<|endoftext|>` (151643), never with `<|im_end|>` (151645): 0 of 6,172 generations contain 151645 in these re-runs. Our evaluation stops only on 151645, so a generation continues past the answer to the 256-token cap (all 6,172 of 6,172 re-run generations did). Cutting each generation at the first of the two ids instead changes the correctness of at most 1 item per setting. Our greedy truncation flag (432 items) matches the strict count of A (434 items with neither id), with 95.5% item-level agreement. Sampled (Ave@32) answers were not re-generated, so their effect is untested.
- **Not established.** Batch size and padding id separately (settings C and D never ran: the $5.00 cap was reached); the cause of the remaining difference between R and the re-check. One adapter (seed 0), one GPU type.

Cost: $5.27 of ledger dollars in total, the capped full run ($5.01 of a $5.00 cap, 63 minutes) plus two smoke runs ($0.26). The re-check's own per-item outputs are in the public dataset [T0X1N/repro-2611.05591-cgrpo-mlintern-check](https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-mlintern-check). Our re-run's per-item files with the raw generated ids are not published. The analysis code is `cgrpo-repro/recheck_analyze.py` and its output `cgrpo-repro/recheck_summary.json` in `code/`.

## Re-run it

Everything below runs from the `code/` folder of this Space (download it, then `cd code`). The vendored upstream is copied byte for byte with its MIT `LICENSE`; the pinned container environment is `cgrpo-repro/requirements.lock`, and the local launcher needs only `requirements-local.txt`.

**Dry-run, $0, no network, no Modal call.** It validates every pinned setting and prints the plan and the projected cost; the tests run on CPU only.

```
pip install -r requirements-local.txt
python cgrpo-repro/repro_cgrpo.py --stage none
python -m pytest tests -q
sha256sum -c MANIFEST.sha256
```

**The whole pipeline with one command (`bash run.sh full`).** One attached `modal run` of `--stage all` on a single workspace: prefetch, both training arms (concurrently), both verdict-input evaluations and the verdict, then the base-model evaluation. `bash run.sh full` only prints the dry-run's projected cost and these commands; `bash run.sh full --yes` runs them (it spends Modal money, bounded by the caps above). If the client dies mid-run, run the same command again: `--resume-enabled` continues from the last checkpoint.

```
modal run cgrpo-repro/repro_cgrpo.py --stage all --confirm-gpu-cost --run-id full1 --workspace W1 --seed 0 --resume-enabled --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage eval-base --confirm-gpu-cost --run-id full1 --workspace W1 --seed 0 --eval-rung a
```

**Smoke run of the whole pipeline on Modal.** It spends GPU money, capped at $1.99 in total, and is never a verdict input. It needs a Modal account (`modal setup`, or `MODAL_PROFILE` for a named profile) and refuses to start without `--confirm-gpu-cost` and a `--run-id`.

```
modal run cgrpo-repro/repro_cgrpo.py --stage all --smoke --confirm-gpu-cost --run-id smoke1
```

**The full seeds.** Per-arm caps: C-GRPO $45.00, static G=32 $40.00, each evaluation $18.00. The training arms run detached and need `--resume-enabled` so a preempted container resumes from its last checkpoint. Evaluations must use the run id of their training stage. Results land in `results/<run-id>/`; `fetch-*` copies the files of a detached run from the Modal Volume (run it under the profile of the workspace that holds that arm); the verdict is computed locally from them. The first seed:

```
modal run cgrpo-repro/repro_cgrpo.py --stage prefetch --confirm-gpu-cost --run-id seed0
modal run --detach cgrpo-repro/repro_cgrpo.py --stage train-cgrpo --confirm-gpu-cost --run-id seed0 --seed 0 --resume-enabled
modal run --detach cgrpo-repro/repro_cgrpo.py --stage train-g32 --confirm-gpu-cost --run-id seed0 --seed 0 --resume-enabled
modal run cgrpo-repro/repro_cgrpo.py --stage eval-cgrpo --confirm-gpu-cost --run-id seed0 --seed 0 --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage eval-g32 --confirm-gpu-cost --run-id seed0 --seed 0 --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage eval-base --confirm-gpu-cost --run-id seed0 --seed 0 --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage fetch-cgrpo --confirm-gpu-cost --run-id seed0
modal run cgrpo-repro/repro_cgrpo.py --stage fetch-g32 --confirm-gpu-cost --run-id seed0
python cgrpo-repro/repro_cgrpo.py --stage verdict --run-id seed0
```

A further seed repeats the sequence with its own run id and `--seed` value (the prefetch is done once per Modal workspace), for example:

```
modal run --detach cgrpo-repro/repro_cgrpo.py --stage train-cgrpo --confirm-gpu-cost --run-id seed1 --seed 1 --resume-enabled
modal run --detach cgrpo-repro/repro_cgrpo.py --stage train-g32 --confirm-gpu-cost --run-id seed1 --seed 1 --resume-enabled
modal run cgrpo-repro/repro_cgrpo.py --stage eval-cgrpo --confirm-gpu-cost --run-id seed1 --seed 1 --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage eval-g32 --confirm-gpu-cost --run-id seed1 --seed 1 --eval-rung a
```

Every flag above is checked against the runner's own argument parser by the test suite of the repository. `python cgrpo-repro/repro_cgrpo.py --help` lists all flags.

## Code, environment, logs, artifacts

- Code: the runnable code is in this Space, folder [code/](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo/tree/main/code) (the project's working repository is private; everything needed to re-run is in this folder): `cgrpo-repro/` as of repo commit `4d1fc670d3803eb2430efa8cc74857807f2a5562`, the runner and protocol tests, and `MANIFEST.sha256` with the sha256 of every file. Re-run it: see the next section. Upstream: [AryaFayyazi/CGRPO](https://github.com/AryaFayyazi/CGRPO) at `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05`.
- Environment: pinned lockfile [requirements.lock](requirements.lock), sha256 `4b0eb16968aeb298fc3da870df38b3b96ee25d59801fb4412973050b966bd348`.
- Entry point: [run.sh](run.sh) runs the free dry-run plan (`bash run.sh`), prints the Modal commands (`bash run.sh commands`), and has a `full` mode that prints the projected cost and the whole pipeline's commands (`bash run.sh full`) and runs them only with an explicit `--yes`.
- Machine-readable results: [results.json](results.json) (claim id, paper value, our value, tolerance, hardware, GPU time, one entry per paper-vs-ours pair), generated from the same file as every table on this page.
- Logs: the full output of every run, including the failed, capped and resumed ones, is in [logs/](logs/INDEX.md); the index lists each log with its run, stage and outcome. Only workspace names, local paths and Modal app URLs were replaced by neutral tokens.
- Agent traces: Claude Code sessions (raw export, public): [neurips26-claude-code-traces](https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces); ML Intern greedy re-check session (raw export, public): [hf-chat-traces](https://huggingface.co/datasets/T0X1N/hf-chat-traces).
- Open artifact (E3): [adapters](https://huggingface.co/T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora) and [outputs dataset](https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-outputs).
- Pre-registration commits on this Space: [`7ed29e31`](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo/commit/7ed29e31) (text and verdict rule) and [`0f5f3d5d`](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo/commit/0f5f3d5d) (cleanup). The paper: [arXiv 2611.05591](https://arxiv.org/abs/2611.05591).

## Authors' takeaway

<!-- HUMAN: takeaway -->
I found significant savings, as C-GRPO used 9.95 rollouts instead of 32, which is close to the paper's 10.4. Seed 0 did not give any accuracy gain, and Seed 1 alone counts as falsified. Hence my combined verdict is inconclusive.

ML Intern got an even lower score, but this was proved to be entirely from evaluation settings, and only +1.7 points is unexplained. Hence we can conclude that even small evaluation details can move a reported score by 3-4 points.
<!-- /HUMAN: takeaway -->

## Why I built this

<!-- HUMAN: why -->
C-GRPO fits on one H100 GPU, the code is public, and it has only a single claim.
<!-- /HUMAN: why -->

## Pre-registration (published unchanged)

The block below is the pre-registration text exactly as published at commit `7ed29e31`, byte for byte, including its own empty authors' notes section. Its "No verdict yet" status line describes that commit and is not updated; the verdict is the badge at the top of this page. The authors' own text is in the slots above, not inside this block. It is collapsed here; click the line below to read it.

<details class="prereg">
<summary>Pre-registration text, published unchanged (click to expand)</summary>

<!-- PREREG:BEGIN full -->
# C-GRPO (arXiv 2611.05591) - pre-registration

**Status: PRE-REGISTERED. No verdict yet.** This page fixes the claim, the thresholds, the verdict rule and the known deviations *before* the main training runs. At the time of writing only small smoke and gate runs exist (listed in the run index); no main-run number has been seen.

The verdict will be stated "against the card's falsification thresholds" below. It is not a statement that the paper is right or wrong in general.

Files in this Space: `verdict.py` (the verdict rule, exactly as it will be run), `test_cgrpo_verdict.py` (its tests). Run them with `pip install numpy pytest` then `pytest` inside this folder.

## 1. Claim card (verbatim)

> On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt vs 32 for static GRPO (G=32), a 68% reduction, reaching pass@1 57.2% vs 54.8%.

**Falsification thresholds (from the claim card's falsification line):** rollouts at step 300 "above 16", or pass@1 "more than about 3 pp" below G=32.

We operationalise these two thresholds as `16` rollouts and `M = -3.0` percentage points (pp). Both numbers are fixed here.

## 2. What is run

| Item | Value |
|---|---|
| Upstream code | `AryaFayyazi/CGRPO`, commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` (MIT, licence kept) |
| Base model | `Qwen/Qwen2.5-7B-Instruct`, revision `a09a35458c702b33eeacc393d103063234e8bc28` |
| Data | `openai/gsm8k` config `main`, revision `740312add88f781978c0658806c59bc2815b9866` |
| LoRA | `r=16`, `alpha=32`, `dropout=0.05` |
| Optimiser and loss | `lr=2e-6`, `beta_kl=0.05`, `batch_size=4`, `steps=300` |
| Data sizes | `n_train=2000`, `n_cal=200`, `recalibrate_every=50` |
| Rollout grid | `k_values=2,4,8,16,32`, `--k-max 32` |
| Training sampling | `T=0.7`, `top_p=0.9` (upstream code values, disclosed) |
| Generation length | `max_new_tokens=256` |
| Conformal settings | `--delta auto`, `epsilon=0.05` |
| Arms | C-GRPO, and static GRPO baseline with `--n-rollouts 32` (upstream's `REPRODUCTION.md` uses 16; we pin 32 to match the claim card) |
| Training caps (both arms) | C-GRPO arm $45.00; static G=32 arm $40.00 (ledger-enforced, per seed) |

Upstream `config.py` defaults that differ from these pins are blocked by startup `assert`s, and the values actually used are recorded in every results JSON.

## 3. Reward

The paper's binary reward: `1` correct, `0` wrong, `-1` degenerate. Upstream additionally gives `0.1` partial credit to a wrong answer that contains `####`; a published patch (`patches/01-binary-reward.patch` in this Space, shown below) removes it. An `assert` in the training loop and the run-time protocol check enforce that the reward set is exactly `{1, 0, -1}`.

Patch `01-binary-reward.patch` (applies to upstream `train.py`; upstream is MIT, its licence is in `patches/UPSTREAM-LICENSE`):

```diff
diff --git a/train.py b/train.py
index ed7d0fc..78a6be4 100644
--- a/train.py
+++ b/train.py
@@ -869,11 +869,9 @@ def train(cfg: TrainConfig):
                         # Verify if answer is correct (use completion, not full text)
                         from verifier import verify_answer
                         r = float(verify_answer(completion, gold[i], cfg.dataset_name))
-
-                        # Small format-shaping reward: encourage outputs with ####
-                        # (mostly relevant for math problems)
-                        if r == 0.0 and '####' in completion:
-                            r = 0.1  # Partial credit for correct format
+                        # Binary reward (paper Sec. 4.4.2): the 0.1 partial credit for wrong
+                        # answers containing '####' is removed; reward set is exactly {1, 0, -1}.
+                        assert r in (0.0, 1.0), f"non-binary reward {r!r}"
                 
                 rewards_list.append(r)
                 all_full_texts.append(o)
```

The degenerate rule (mirrors upstream, paper Sec. 4.4.2): fewer than 5 non-space characters, or more than 20 characters with fewer than 8 distinct non-space characters.

## 4. Evaluation protocol

| Item | Value |
|---|---|
| Items | GSM8K test, `n = 1,319`, one fixed seed-0 order shared by every arm |
| Primary metric | `Ave@32`: per-item fraction correct over 32 samples at `T = 1.0`, `top_p = 1.0` ("pass@1" in the verdict is this per-item value) |
| Secondary metric | greedy, `T = 0` (labelled secondary wherever shown) |
| Generation length | `max_new_tokens = 256` |
| `--k-max` | 32 (upstream default is 64) |
| Upstream change | upstream samples at its training temperature (default 0.7); a published patch (`patches/02-eval-sampling-t1.patch` in this Space) sets eval to `T=1.0`, `top_p=1.0`. Training sampling is unchanged. |
| Per-arm eval cap | $18.00 per arm (ledger-enforced) |

### Eval ladder

The rung is fixed before the main runs start, from the measured smoke-eval batch time, and stays fixed. **Rung in force: a (n=1,319, `Ave@32` + greedy).**

| Rung | Content | Effect on the verdict |
|---|---|---|
| a | `Ave@32` and greedy on all 1,319 items | full rule applies |
| b | `Ave@32` on 400 items and greedy on all 1,319 | rule applies; D is paired on the 400 common items |
| c | greedy only | primary verdict is `INCONCLUSIVE`; a greedy-labelled verdict is shown as secondary only |
| d | halt (eval incomplete) | `INCONCLUSIVE` |

## 5. Verdict rule (exactly as implemented in `verdict.py`)

**k-bar (a labelled deviation from the paper's step-300 consumed count).** The mean number of *generated* rollouts per prompt over training steps **251 to 300 inclusive**. That is 50 steps of 4 prompts, so 200 per-prompt values (each is `2`, or `k_max` for a prompt that needed the full budget). Interval: percentile bootstrap over prompts, `B = 10,000`, 95% (2.5 and 97.5 percentiles), `numpy.random.RandomState` seed 0, giving `[L_k, U_k]`. Secondary, always reported: the literal step-300 generated value, and the consumed-count k-bar over the same window.

**D.** `D = 100 x mean(Ave@32 of C-GRPO - Ave@32 of G=32)` in pp, over the same items, with a paired item-level percentile bootstrap, `B = 10,000`, 95%, `RandomState` seed 1, giving `[L_D, U_D]`. The two eval files must cover the same item ids, otherwise the tool refuses.

**Conditions (strict comparisons exactly as written):**

| Verdict | Condition |
|---|---|
| **FALSIFIED** | `L_k > 16` **or** `U_D < -3.0 pp` |
| **VERIFIED** | `k-bar <= 16` **and** `L_D > -3.0 pp` |
| **INCONCLUSIVE** | otherwise; the reason is written (for example "cost CI straddles the threshold", "D CI includes the margin") |

Boundary behaviour, all pinned by tests: `k-bar = 16` passes the cost clause; `L_D = -3.0` does **not** pass (needs `> -3.0`); `L_k = 16` does **not** falsify (needs `> 16`); `U_D = -3.0` does **not** falsify (needs `< -3.0`). `FALSIFIED` is checked first, so an interval that excluded its own point estimate could never be reported as `VERIFIED`.

Fail-closed cases (all `INCONCLUSIVE`, with the reason written): the k-bar window is incomplete (not exactly 50 logged steps in 251-300, for example an arm that hit its cap early); either eval did not finish; `Ave@32` was not evaluated (rung c). Results from smoke runs are refused outright (exit code 2) and are never a verdict input.

**Magnitude line (always reported next to the verdict).** Whether the k-bar interval contains the paper's `10.4`, and whether the D interval contains the paper's `+2.4 pp`. This is descriptive and never changes the verdict.

**Reporting.** The headline says "VERIFIED / FALSIFIED / INCONCLUSIVE against the card's falsification thresholds", plus the magnitude line. The greedy-metric result is always labelled "secondary".

### Power (assumptions, not measurements)

Normal approximation with `p = 0.57`, paired standard error about 1.5 pp at `n = 1,319`, and a paired correlation of about 0.4 (assumed, not measured):

| True D | P(`L_D > -3.0`), n = 1,319 | n = 400 |
|---|---|---|
| 0 pp | about 52% | about 20% |
| +2.4 pp | about 95% | about 51% |

So `INCONCLUSIVE` at true D = 0 is a normal outcome, not a failure of the setup.

## 6. Seeds

- **Seed 0** is primary and decides the verdict.
- **Seed 1** (paired C-GRPO and G=32) is planned under the same rule; if seeds 0 and 1 disagree the combined statement is `INCONCLUSIVE`. This comparison is done on the two verdict outputs; `verdict.py` itself reads one seed.
- **Seeds 2-7** (C-GRPO only) are planned to report k-bar across seeds 0-7 plus an unpaired, greedy-labelled D.
- Any seed that is not run is reported as not run. The confidence intervals above are conditional on one training seed.

If C-GRPO is `FALSIFIED`, `$0` CPU probes on the saved outputs (which clause failed, the k-bar trajectory, greedy vs `Ave@32`) will be reported.

## 7. Disclosed deviations (known now)

1. **Calibration generation batch.** Calibration generation uses 16 prompts per `generate` call (`--calib-batch-size`, allowed 4 to 32), only inside the calibration step. Training stays at batch size 4. It uses the same prompts, temperature, top-p and scoring as batch 4 and is statistically equivalent, but it makes different random draws and has slightly different bf16 padding numerics. Reason: calibration dominated the GPU bill. Recorded as `calib_batch_size`.
2. **No in-loop evaluation.** Upstream evaluates every 50 steps; we do not. The final eval stage is the measurement. Recorded as `in_loop_eval: false`.
3. **No conformal calibration for the G=32 arm.** Upstream's baseline calibrates only for its own evaluation; our G=32 arm trains with fixed 32 rollouts and does not calibrate.
4. **Final recalibration skipped.** Upstream recalibrates after every 50 steps including step 300. Nothing consumes the step-300 thresholds (no further training, and eval does not use them), so it is skipped to save budget. Recalibrations at steps 50 to 250 are unchanged. Recorded as `final_recalibration: false`.
5. **Shared reward for the G=32 arm.** Both arms use the same reward function including the `-1` degenerate rule; upstream's own baseline reward has no `-1` rule.
6. **Determinism claim dropped.** In a GPU A/B test with identical settings, step 1 was bit-identical across runs but the runs diverged from step 2 (GPU nondeterminism after the first update). We therefore make no bit-for-bit reproducibility claim for any arm.
7. **Resume enabled after the kill test passed on GPU.** A SIGKILL at step 6 was restarted by the platform on the same input, restored the step-5 checkpoint, and the spend ledger continued across the restart. Resume is therefore enabled: a preempted arm continues from its last 5-step checkpoint. Because of item 6, a resumed arm is a valid continuation, not a bit-identical replay of an uninterrupted run.
8. **Own train and eval loops.** Training and evaluation run through our loops that mirror upstream's `train()` and `eval_pareto.py` line by line and call upstream functions. Reasons: upstream has no per-step ledger, commit or resume hooks, and its eval script saves no per-item results (needed for the paired bootstrap). Upstream's tie-breaking draw inside its `sample_every` block is omitted, so the conformal random stream (and the trajectories) differ from upstream at the same seed.
9. **k-bar definition.** The primary statistic is the mean of generated rollouts over steps 251-300 (section 5), not the paper's step-300 consumed count. Reported as secondary: the step-300 generated value and the consumed-count mean over steps 251-300. The paper's literal quantity (the step-300 consumed value) is not reported as a separate number.
10. **Evaluation sampling and size.** `Ave@32` at `T=1.0` (a patch to upstream's eval) and `n = 1,319` items, versus the 200-400 items the paper evaluates.
11. **Spend caps end arms early.** Each arm stops at its spend cap (overshoot at most one step). An arm that stops before step 300 leaves the k-bar window incomplete, and the verdict is then `INCONCLUSIVE`.
12. **256-token generation cap.** In a 50-item smoke eval the untrained base model scored 66% greedy, which looks low for this model on GSM8K. A 256-token cap may truncate some answers. We keep the pinned 256 and report greedy as secondary. The truncation rate (share of completions that reach 256 tokens without finishing) was not recorded in the smoke runs; the main evals record it per item and per arm (an approximate count: a completion counts as truncated if its re-tokenised text reaches 256 tokens, because the generation helper returns text, not token ids), and we report it next to every accuracy number. It does not enter the verdict.

## 8. What this does not promise

- It does not test the paper beyond one setting: GSM8K, Qwen2.5-7B-Instruct, LoRA, 300 steps.
- A `VERIFIED` verdict means the card's two falsification thresholds were not crossed. It does not mean the paper's `10.4` rollouts or `57.2 vs 54.8` were reproduced; the magnitude line says how close.
- The bootstrap intervals cover sampling of prompts and items. They do not cover variance across training seeds.
- `INCONCLUSIVE` is a likely outcome if the true accuracy difference is near zero (see Power).
- Reruns will not be bit-identical (deviation 6).
- The thresholds here were fixed after smoke and gate runs but before any main run. Any later change will be published as a dated amendment with its own commit; the original text stays in the history.
- Greedy and `Ave@32` can disagree; only `Ave@32` is the pre-registered primary.

## 9. Authors' notes

<!-- HUMAN: why -->

Authors' notes are added after the verdict; nothing here is written in advance of the results.

<!-- HUMAN: takeaway -->
<!-- PREREG:END full -->

</details>
