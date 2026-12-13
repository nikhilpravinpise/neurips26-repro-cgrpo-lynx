# C-GRPO (arXiv 2611.05591) reproduction: report


**Verdict: INCONCLUSIVE against the card's falsification thresholds.** L_D=-3.343 pp <= -3 pp while U_D=-2.405 pp >= -3 pp (D CI includes the margin)

Headline run `seed0`. Magnitude line: the k-bar interval contains the paper's 10.4; the D interval does not contain the paper's +2.4 pp. Secondary, greedy metric (not the pre-registered primary): INCONCLUSIVE, D = -1.67 pp [-3.03, -0.30].

The takeaway is written by the author on the Space page, not here. Pre-registration: [`7ed29e31`](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo/commit/7ed29e31).

## Claim and thresholds

> On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt vs 32 for static GRPO (G=32), a 68% reduction, reaching pass@1 57.2% vs 54.8%.

Falsified if k-bar's interval lies above 16 rollouts per prompt, or D's interval lies below -3.0 pp. Verified if k-bar is at most 16 and D's lower bound is above -3.0 pp. k-bar is the mean generated rollouts per prompt over steps 251 to 300. The verdict comes from `verdict.py` only (verdict.json in sync with a recomputation: yes; `verdict.py` identical to the pre-registered copy: yes).

## Results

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

Secondary statistics: step 300 generated value 9.50; consumed-count k-bar over the same window 9.95.

<p><picture><source media="(max-width: 600px)" srcset="figures/kbar_steps-narrow.png"><img src="figures/kbar_steps.png" alt="k-bar over steps"></picture></p>

<p><picture><source media="(max-width: 600px)" srcset="figures/accuracy-narrow.png"><img src="figures/accuracy.png" alt="accuracy"></picture></p>

## Cost

| Arm | Train ($) | Eval ($) | Total ($) | H100-h (train + eval) |
|---|---|---|---|---|
| C-GRPO arm | 19.92 | 11.46 | 31.38 | 6.63 |
| Static G=32 arm | 38.70 | 13.18 | 51.88 | 10.96 |
| **Per verdict (both arms)** | | | **83.27** | **17.58** |
| Base-model eval (extra, not in the verdict) | | 11.35 | 11.35 | 2.40 |

<p><picture><source media="(max-width: 600px)" srcset="figures/cost-narrow.png"><img src="figures/cost.png" alt="cost"></picture></p>

## Run record (protocol values actually used)

| Item | Value |
|---|---|
| Seed | 0 |
| Steps | 300 |
| k_max | pending |
| LoRA r / alpha / dropout | 16 / 32 / 0.05 |
| Learning rate, beta_kl | 2e-6, 0.05 |
| Batch size, n_train, n_cal, recalibrate_every | 4, 2,000, 200, 50 |
| Training T, top_p, max_new_tokens | 0.7, 0.9, 256 |
| Eval T, top_p, samples per item | 1.0, 1.0, 32 |
| G=32 arm n-rollouts, epsilon, delta mode | 32, 0.05, auto |
| Calibration generation batch | 16 |
| Reward set | 1 0 -1 |
| Final recalibration / in-loop eval / scale deviation | no / no / no |
| Eval rung | a |
| Model revision, dataset revision | `a09a35458c702b33eeacc393d103063234e8bc28`, `740312add88f781978c0658806c59bc2815b9866` |
| Upstream commit | `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` |
| Repo commit | `4d1fc670d3803eb2430efa8cc74857807f2a5562` |

The pins are asserted at container start and recorded in each results JSON; this table is copied from that record. Dollar figures above count only the verdict-input stages (two training arms, two evaluations) at ledger rates; gates, smoke and failed runs are listed in `logs/INDEX.md`, and ledger totals were not reconciled against Modal's billing report.

## Seeds

| Run | Train steps C-GRPO / G=32 | k-bar C-GRPO | pass@1 C-GRPO (%) | D (pp) [95% CI] | Verdict | Greedy D vs headline G=32 (pp, secondary) |
|---|---|---|---|---|---|---|
| `seed0` | 300 / 300 | 9.95 | 69.5 | -2.87 [-3.34, -2.40] | INCONCLUSIVE | n/a |
| `seed1` | 300 / 300 | 8.90 | 69.1 | -3.62 [-4.11, -3.12] | FALSIFIED | n/a |

Combined statement over paired seeds: INCONCLUSIVE (paired seeds disagree).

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

Cost: $5.27 of ledger dollars in total, the capped full run ($5.01 of a $5.00 cap, 63 minutes) plus two smoke runs ($0.26). The re-check's own per-item outputs are in the public dataset [T0X1N/repro-2611.05591-cgrpo-mlintern-check](https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-mlintern-check). Our re-run's per-item files with the raw generated ids are not yet published. The analysis code is `cgrpo-repro/recheck_analyze.py` and its output `cgrpo-repro/recheck_summary.json` in `code/`.

Every paired contrast (accuracy after minus accuracy before, same items):

| Contrast | Items | Change (pp) [95% CI] | Correct only before / only after | McNemar p |
|---|---|---|---|---|
| Our evaluation to A (batch, padding id, order) | 1,319 | +0.4 [-0.8, +1.5] | 26 / 31 | 0.597 |
| A to P: prompt, penalty 1.00 | 1,319 | -4.1 [-6.2, -2.0] | 130 / 76 | <0.001 |
| A to B: penalty 1.05, our prompt | 1,319 | -3.1 [-5.1, -1.1] | 111 / 70 | 0.003 |
| P to Q: penalty 1.05, re-check prompt | 1,319 | -4.3 [-6.5, -2.0] | 144 / 87 | <0.001 |
| B to Q: prompt, penalty 1.05 | 1,319 | -5.3 [-7.7, -3.0] | 166 / 96 | <0.001 |
| P to the re-check | 1,319 | +0.2 [-2.0, +2.6] | 117 / 120 | 0.897 |
| Q to the re-check | 1,319 | +4.5 [+2.7, +6.4] | 54 / 114 | <0.001 |
| Our evaluation to the re-check (the gap) | 1,319 | -3.5 [-5.8, -1.2] | 137 / 91 | 0.003 |
| Shared items: our evaluation to A | 896 | +1.1 [-0.2, +2.5] | 15 / 25 | 0.154 |
| Shared items: A to P | 896 | -4.0 [-6.7, -1.3] | 94 / 58 | 0.004 |
| Shared items: P to Q | 896 | -4.6 [-7.5, -1.8] | 105 / 64 | 0.002 |
| Shared items: A to B | 896 | -4.2 [-6.7, -1.8] | 83 / 45 | <0.001 |
| Shared items: B to Q | 896 | -4.4 [-7.4, -1.3] | 111 / 72 | 0.005 |
| Shared items: Q to R (merged to unmerged) | 896 | +3.1 [+0.9, +5.4] | 39 / 67 | 0.008 |
| Shared items: R to the re-check | 896 | +1.7 [+0.0, +3.5] | 23 / 38 | 0.072 |
| Shared items: our evaluation to the re-check | 896 | -2.7 [-5.5, +0.0] | 88 / 64 | 0.062 |

Two telescoping paths from our evaluation to the re-check on the shared items add up to the same total, with different step sizes (prompt first: -4.0, -4.6; penalty first: -4.2, -4.4; then merge +3.1 and residual +1.7 pp in both).

## Deviations

Everything below is disclosed, with the pre-registered list reproduced unchanged first.

<details class="prereg" open>
<summary>Pre-registered deviation list, published unchanged</summary>

<!-- PREREG:BEGIN 7 -->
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
<!-- PREREG:END 7 -->

</details>

Index of the deviations and pins the plan requires to be listed, with the values from the run record:

- Binary-reward patch: the upstream partial credit is removed; reward set 1 0 -1.
- Evaluation sampling patch: Ave@32 at T=1.0, top_p=1.0; training sampling stays at T=0.7, top_p=0.9.
- Baseline arm: static G=32 uses 32 rollouts (upstream's reproduction notes use half as many), no conformal calibration, the shared reward.
- k-bar is the mean over steps 251 to 300 of generated rollouts, a labelled deviation from the paper's step-300 consumed count.
- Seed-conditional intervals: each interval covers prompts or items, not training-seed variance. Seeds requested here: 2 of 8 planned.
- Scale: steps run 300 / 300 of 300; evaluation items 1,319 / 1,319 of 1,319; the paper evaluates fewer items.
- 256-token cap: truncation rates are reported next to every accuracy (table above); they do not enter the verdict.
- Workspace split: the C-GRPO arm ran on W2, the G=32 arm on W3 (Modal workspace labels; an arm and its evaluation stay in one workspace).
- Preemptions and restarts: training attempts 1 (C-GRPO) and 2 (G=32). A resumed arm is a valid continuation, not a bit-identical replay; no determinism claim is made.
- Non-Modal runs: any gate or debug run on a non-Modal GPU is labelled as such in `logs/INDEX.md`; no result in this report comes from one. If an HF Jobs greedy rerun of the adapter (E-ML) is reported, it is supplementary and not on Modal.
- Residual rows: seeds beyond the headline run and every stretch row ran only if their workspace balance allowed; missing ones show "pending" above and were not run.
- Provenance: upstream [AryaFayyazi/CGRPO](https://github.com/AryaFayyazi/CGRPO) at `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` (MIT, licence kept); runner code, tests and this pipeline were written with Claude Code; the takeaway and any "why" text are written by the author; agent traces: Claude Code sessions (raw export, public) https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces and the ML Intern re-check session https://huggingface.co/datasets/T0X1N/hf-chat-traces.

## What this does not promise

- It tests one setting only: GSM8K, Qwen2.5-7B-Instruct, LoRA.
- VERIFIED means the two falsification thresholds were not crossed, not that the paper's numbers were reproduced; the magnitude line says how close.
- INCONCLUSIVE is a normal outcome when the true accuracy difference is near zero (see the pre-registered power note).

## Reproduce

```
python cgrpo-repro/repro_cgrpo.py --stage none
python cgrpo-repro/verdict.py --cgrpo-train results/<run>/train_cgrpo.json \
    --cgrpo-eval results/<run>/eval_cgrpo.json --g32-eval results/<run>/eval_g32.json
python tools/build_results.py --run-id <run> --results-dir results --out spaces/E1-final
python tools/check_consistency.py --dir spaces/E1-final
```

Dry-run cost: $0. Logs: [logs/INDEX.md](logs/INDEX.md). Artifacts: [adapters](https://huggingface.co/T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora), [outputs](https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-outputs).
