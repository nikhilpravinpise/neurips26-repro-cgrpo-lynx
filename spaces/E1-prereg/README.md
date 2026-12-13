---
title: C-GRPO pre-registration (2611.05591)
emoji: 📋
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
license: mit
---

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
