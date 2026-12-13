---
title: LYNX reproduction (2512.05325)
emoji: 📊
colorFrom: green
colorTo: blue
sdk: static
pinned: false
license: mit
tags:
  - arxiv:2512.05325
  - neurips-2026
  - reproduction
  - reproducibility
  - modal
  - early-exit
  - conformal-prediction
  - reasoning
  - chain-of-thought
---

# LYNX (arXiv 2512.05325): reproduction results

<p><span class="badge badge-inconclusive">INCONCLUSIVE - at reduced probe scale, against the pre-registered rule</span></p>

**Cost and time:** $6.41 of Modal GPU ledger and 2.04 A100-80GB GPU-hours for the whole run ($6.01 and 1.92 GPU-hours for the verdict-input stages), 2.12 hours wall clock from the first stage start to the last stage end (1 attempt, stages one after another on one GPU). Dollars are the run ledger's GPU-seconds times the pinned price, not Modal's billing report; the stage table is under "Cost and the dry-run" below.

<div class="found">

**What we found.** At the paper's operating point (c = 0.90, probe seed 0, 35% of the paper's probe data) LYNX reaches 77.94% accuracy against the paper's 78.70% (difference -0.76 pp) and 817.95 mean tokens against 792.24 (difference +25.7). The savings differ: 78.27% against our own CoT, versus the paper's 54.8%, because our CoT baseline averages 3,764.82 tokens, 2.15 times the paper's 1,751.23. In our CoT, 290 traces (22.0%) hit the 12,740-token thinking cap, and a post-hoc repeated-n-gram count flags 290 of the 290 cap-hit traces as loop-like. Under pre-registered rule 1 the verdict is INCONCLUSIVE: over the c grid our savings against our own CoT range from 65.1% to 90.6%, so no grid value has savings in the pre-registered band of 50 to 60% and no matched operating point c* exists.

</div>

**Rule output:** Rule 1 of the pre-registered partition fired: no c with savings in 50-60%.

| Key numbers (GSM8K, c = 0.90, probe seed 0) | Paper | Ours |
|---|---|---|
| LYNX accuracy (%) | 78.70 | 77.94 |
| LYNX mean tokens | 792.24 | 817.95 |
| LYNX token savings vs the CoT of the same column (%) | 54.8 | 78.27 |
| CoT mean tokens | 1,751.23 | 3,764.82 |
| CoT accuracy (%) | 75.97 | 75.89 |
| DEER accuracy (%), cap-matched arm | 69.14 | 76.80 |

The two accuracy comparisons need a matched operating point `c*` and are not part of the verdict when none exists. This is a statement about the pre-registered rule at reduced probe scale (35% of the paper's probe data), not about LYNX in general.

**Magnitude line (descriptive, never the verdict).** At c = 0.90, the paper's operating point (no `c*` exists, so these are not the pre-registered V1 and V2), our probe-seed-0 LYNX has 77.94% accuracy against the paper's 78.70%, and 817.95 mean tokens against 792.24. It is +1.14 pp against our cap-matched DEER arm (paper: +9.56 pp) and +2.05 pp against our CoT (paper: +2.73 pp). Savings are 78.27% against our CoT, 18.3 pp above the top of the 50 to 60% band, because our CoT averages 3,764.82 tokens, 2.15 times the paper's 1,751.23.

**Relation to the claim card.** The official claim card for this paper (papers Space, [data file](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/blob/7f8d16cd29c94c37103bc2b27519541e60d62792/data/p/2512.05325.json)) says the claim is falsified if, at a confidence level whose token savings are similar to DEER's (about 50 to 60%), LYNX is not clearly more accurate than DEER (for example a gap under about 3.0 points), or if LYNX's accuracy falls clearly below the full-CoT baseline at that operating point. Our pre-registered rule is that test made operational with 95% intervals. "Savings similar to DEER" is the matched operating point `c*`: a grid value whose savings are in the 50 to 60% band (measured against our own CoT). "Not clearly more accurate" is falsifying only when the upper end of the LYNX minus DEER interval is below 3.0 pp, so a point gap under 3.0 pp whose interval reaches above it is not enough. "Clearly below full CoT" is a negative gap whose interval upper end is also negative. We added two checks the card does not have (savings within 10 pp of DEER's, and a `too_long` rate within 5 pp of the CoT's); they can only turn a result into INCONCLUSIVE. In this run no grid value has savings in the band, so there is no `c*` and the rule returns INCONCLUSIVE, not FALSIFIED and not VERIFIED. For orientation only, at c = 0.90 the point gap to our cap-matched DEER arm is +1.14 pp, under the card's 3.0 points, but its interval (-1.21 to +3.41) reaches above 3.0 and our savings there (78.27%) are outside the card's band, so that comparison is not at the card's operating point and is not a falsification under our rule.

**Another reproduction.** The Hugging Face user kimteyley published an independent reproduction of this claim ([Space](https://huggingface.co/spaces/kimteyley/neurips26-lynx-2512-05325-repro/tree/6c18223e16ed9ce0c044ec6740c60e546be0bab4), [results.json](https://huggingface.co/spaces/kimteyley/neurips26-lynx-2512-05325-repro/blob/6c18223e16ed9ce0c044ec6740c60e546be0bab4/results.json)). Its vanilla CoT mean on all 1,319 GSM8K test problems is 3,804.9 tokens, in line with our 3,764.82 and well above the paper's 1,751.23.

> Claim under test, as pre-registered: at a matched operating point `c*`, LYNX is at least 3.0 percentage points (pp) more accurate than DEER, and not worse than vanilla CoT, at comparable token savings.

Headline run: `lynx-minimal-seed0`. Full deviation list and run record: [REPORT.md](REPORT.md). Authors' takeaway: below, pending.

## Figures

<p><picture><source media="(max-width: 600px)" srcset="figures/accuracy_vs_c-narrow.png"><img src="figures/accuracy_vs_c.png" alt="GSM8K accuracy against c, three probe seeds, with the paper's point and the CoT and DEER lines"></picture></p>

<p><picture><source media="(max-width: 600px)" srcset="figures/tokens_vs_c-narrow.png"><img src="figures/tokens_vs_c.png" alt="Mean tokens against c, three probe seeds, with the paper's point and both CoT means"></picture></p>

<p><picture><source media="(max-width: 600px)" srcset="figures/seeds_spread-narrow.png"><img src="figures/seeds_spread.png" alt="Per-seed accuracy and savings against c, with the pre-registered savings band"></picture></p>

SVG versions, narrow (phone) versions and plotted-value sidecars are in `figures/`.

## Paper vs ours

| Quantity (GSM8K, c = 0.90) | Paper (Table 2, from the pre-registration) | Ours |
|---|---|---|
| LYNX accuracy (%), probe seed 0 | 78.70 | 77.94 |
| LYNX mean tokens | 792.24 | 817.95 |
| LYNX token savings vs the CoT of the same column (%) | 54.8 | 78.27 |
| CoT accuracy (%) | 75.97 | 75.89 |
| CoT mean tokens | 1,751.23 | 3,764.82 |
| CoT traces with no `\boxed{}` by the total cap (%) | not in the pre-registration | 11.4 |
| DEER accuracy (%), cap-matched arm (primary) | 69.14 | 76.80 |
| DEER mean tokens, cap-matched arm | not in the pre-registration | 1,258.21 |
| DEER accuracy (%), repo-setting arm (secondary) | not in the pre-registration | 76.57 |
| LYNX minus DEER (pp); ours with 95% interval, descriptive | +9.56 | +1.14 [-1.21, +3.41] |
| LYNX minus CoT (pp); ours with 95% interval, descriptive | +2.73 | +2.05 [+0.15, +3.94] |

Paper values are Table 2 values as written in the pre-registration. The paper's DEER token count is not in the pre-registration and is not used here. The intervals are 95% paired percentile bootstrap intervals over the 1,319 GSM8K items (10,000 resamples). They do not cover probe-seed or probe-data variance. Our CoT is a different baseline from the paper's (see the post-hoc section), so a savings percentage in the "Ours" column is relative to our CoT and is not comparable with the paper's.

## Probe seeds (reported only, seed 0 decides)

| Probe seed | c | Accuracy (%) | Mean tokens | Savings vs our CoT (%) | Exit rate (%) | Savings in the band |
|---|---|---|---|---|---|---|
| 0 (decides) | 0.97 | 81.35 | 1,314.11 | 65.10 | 88.2 | no |
| 0 (decides) | 0.95 | 80.97 | 1,128.04 | 70.04 | 91.5 | no |
| 0 (decides) | 0.90 | 77.94 | 817.95 | 78.27 | 95.2 | no |
| 0 (decides) | 0.80 | 68.01 | 496.98 | 86.80 | 98.2 | no |
| 0 (decides) | 0.70 | 52.24 | 352.35 | 90.64 | 98.9 | no |
| 1 (reported only) | 0.97 | 81.73 | 1,608.58 | 57.27 | 83.3 | yes |
| 1 (reported only) | 0.95 | 81.27 | 1,285.70 | 65.85 | 89.9 | no |
| 1 (reported only) | 0.90 | 75.59 | 914.01 | 75.72 | 94.2 | no |
| 1 (reported only) | 0.80 | 56.33 | 526.29 | 86.02 | 97.6 | no |
| 1 (reported only) | 0.70 | 34.87 | 274.03 | 92.72 | 99.3 | no |
| 2 (reported only) | 0.97 | 81.80 | 1,121.82 | 70.20 | 80.0 | no |
| 2 (reported only) | 0.95 | 81.35 | 827.45 | 78.02 | 89.8 | no |
| 2 (reported only) | 0.90 | 78.47 | 594.50 | 84.21 | 96.5 | no |
| 2 (reported only) | 0.80 | 64.29 | 490.75 | 86.96 | 98.0 | no |
| 2 (reported only) | 0.70 | 48.67 | 368.45 | 90.21 | 98.9 | no |

The pre-registration fixes that probe seed 0 decides and that seeds 1 and 2 are reported only. Grid values with savings inside the band, by seed: seed 0: none; seed 1: 0.97; seed 2: none. The verdict uses seed 0 alone.

## DEER arms

| DEER arm | Thinking cap | Accuracy (%) | Mean tokens | Savings vs our CoT (%) | Mean trial-answer tokens | Items at the cap |
|---|---|---|---|---|---|---|
| Cap-matched (primary) | 12,740 | 76.80 | 1,258.21 | 66.58 | 24.0 | 52 |
| Repo setting (secondary) | 7,800 | 76.57 | 1,062.22 | 71.79 | 23.9 | 52 |

DEER's accuracy here is 76.80% (cap-matched) against the paper's 69.14%. The cap-matched arm is the primary DEER arm of the verdict; the repo-setting arm is reported and never used by the verdict. Trial-answer tokens are counted in DEER's token totals.

## Cost and the dry-run

**$/verdict: $6.01** (1.92 A100-h), the verdict-input stages of the run ledger. The whole run ledger is $6.41 (2.04 A100-h) of a $40.00 cap; the difference is the secondary DEER arm.

| Stage | Role | A100-h | Ledger ($) |
|---|---|---|---|
| `build-math`: Build the MATH probe and calibration data (rollouts, forced exits, features) | verdict input | 1.29 | 4.04 |
| `cot-eval`: CoT baseline on GSM8K, with a forced exit at every cue | verdict input | 0.33 | 1.04 |
| `deer-eval-cm`: DEER, cap-matched arm (primary) | verdict input | 0.22 | 0.70 |
| `deer-eval-repo`: DEER, repo-setting arm (secondary) | secondary, not a verdict input | 0.13 | 0.40 |
| `train-calib-eval`: Train probes (three seeds), calibrate, replay LYNX, grade, verdict | verdict input | 0.07 | 0.23 |
| **Per verdict (verdict-input stages)** |  | **1.92** | **6.01** |
| **Whole run ledger** |  | **2.04** | **6.41** |

Dollars come from the run's GPU-seconds ledger, not from Modal's billing report. Smoke runs and gate runs are not in this ledger. The dry-run costs $0 and makes no Modal call:

```
python code/lynx-repro/repro_lynx.py --stage none
```

## Honest scale

- Probe data: 140 train and 70 calibration problems per category over 7 MATH categories, 1,470 problems, 35% of the paper's 4,200. No MATH-500. The extension to the rest of the paper-scale draw was cut.
- Evaluation: all 1,319 GSM8K test items, greedy, one trace per item; thinking cap 12,740 tokens, total cap 13,000 tokens.
- One run (id above), 1 attempt, Modal workspace label W2. The first stage started 70 seconds after the pre-registration commit was uploaded.
- Probe seeds: three, seed 0 decides. The intervals are conditional on that probe.

## Post-hoc, exploratory (not part of the verdict)

Everything in this section was computed after the verdict from the saved run files, by `tools/build_p2.py`. None of it feeds the pre-registered rule, none of it changes the verdict, and none of it was pre-registered. The verdict stays INCONCLUSIVE.

### Why is our CoT so long?

Our CoT mean is 3,764.82 tokens against the paper's 1,751.23, while our LYNX mean (817.95) is close to the paper's (792.24). The difference is concentrated in traces that hit the 12,740-token thinking cap.

| CoT length diagnosis (our CoT, GSM8K, greedy) | Value |
|---|---|
| Mean tokens, all items | 3,765 |
| Mean tokens, excluding the items with no `\boxed{}` answer | 2,578 |
| Mean tokens, excluding every trace that hit the thinking cap | 1,184 |
| Median tokens, all items | 1,175 |
| Median tokens, excluding the items with no answer | 1,090 |
| Mean thinking-only tokens | 3,566 |
| Median thinking-only tokens | 950 |
| Mean of the rest (inserted `</think>` text plus the answer) | 198.6 |
| Traces that hit the thinking cap (no natural `</think>`) | 290 (22.0%) |
| ... of which no `\boxed{}` answer by the total cap | 151 |
| ... of which an answer after the forced `</think>` | 139 |
| Traces at the total cap | 90 |
| Share of the CoT token sum spent on cap-hit traces (%) | 75.5 |
| Mean tokens, cap-hit traces / other traces | 12,921 / 1,184 |
| CoT accuracy (%), cap-hit traces / other traces | 16.9 / 92.5 |

Repetition check, counted as the share of 16-token n-grams repeated within the last 4,000 thinking tokens (a trace is "loop-like" at 0.50 or more; the threshold is ours), for the cap-hit traces and for the other traces as a control:

| Group | Traces | Median repeated share of the tail | Loop-like traces | Loop-like (%) |
|---|---|---|---|---|
| Traces that hit the thinking cap | 290 | 0.96 | 290 | 100.0 |
| Other traces (control) | 1,029 | 0.00 | 0 | 0.0 |

| Repeated share of the tail (cap-hit traces) | Traces |
|---|---|
| 0.0 to 0.1 | 0 |
| 0.1 to 0.5 | 0 |
| 0.5 to 0.8 | 1 |
| 0.8 to 1.0 | 289 |

This is a count, not a classification of why the model loops. At c = 0.90 (probe seed 0) LYNX exits 257 of the 290 cap-hit traces (88.6%); on those items its accuracy is 46.9% against 16.9% for the CoT, and its mean is 2,024 tokens. On the other items LYNX has 86.7% accuracy and 478 mean tokens against the CoT's 92.5% and 1,184.

### Savings against each baseline variant

| c | vs our CoT, all items (%) | paired, without the items that have no answer (%) | paired, without every cap-hit trace (%) | thinking tokens only (%) | vs the paper's CoT mean (mixed, %) |
|---|---|---|---|---|---|
| 0.97 | 65.1 | 64.5 | 55.1 | 64.1 | 25.0 |
| 0.95 | 70.0 | 68.7 | 57.4 | 69.1 | 35.6 |
| 0.90 | 78.3 | 73.8 | 59.6 | 77.6 | 53.3 |
| 0.80 | 86.8 | 81.6 | 64.2 | 86.5 | 71.6 |
| 0.70 | 90.6 | 86.7 | 71.2 | 90.5 | 79.9 |

The paired variants drop the same items from both arms. The last column mixes our LYNX mean tokens with the paper's CoT mean (1,751.23); it is arithmetic, not a measurement of the paper's system, and it does not change the verdict. No alternative verdict is computed from any variant.

### How the paper counts tokens

The text of the paper, as retrieved from its arXiv HTML version (quoted):

- Sec. 4.2: "For all methods we count total generated tokens by the base model, including any speculative branches or trial answers that do not appear in the final output."
- Sec. 4.2: "For LYNX and DEER this coincides with visible tokens, as our policy never induces extra generations."
- App. E.1: "Baseline: Total tokens in CoT + final answer."
- App. E.1: "DEER: Total tokens in CoT + final answer, using authors' implementation."
- App. E.1: "LYNX: Total tokens including pre-exit CoT + short answer-only rollout at the exit cue."
- Qualitative example: "Baseline enters circular reasoning loops, exceeding the 16k token context window without an answer."

Our pre-registered token rule counts every generated or inserted token of the reasoning trace, including inserted cue text, forced-answer text and DEER's trial answers, with the model's tokenizer. Our transcription of the Sec. 4.2 and App. E.1 wording in `paper-only-spec.md` (published in the code bundle) says the same and notes that the paper's two passages are not consistent for DEER.

### Wrong-cue rate against the nominal 1 - c

The per-cue exit rate on cues whose forced answer is incorrect, `P(exit | incorrect cue)`, is the quantity the pre-registered exit rule bounds by 1 - c under exchangeability. The calibration columns are in sample (about 1 - c by construction); the GSM8K columns are after the MATH to GSM8K shift (5,810 incorrect cues out of 13,017, 44.6%).

| c | Nominal 1 - c (%) | GSM8K, seed 0 (%) | calibration, seed 0 (%) | GSM8K, seed 1 (%) | calibration, seed 1 (%) | GSM8K, seed 2 (%) | calibration, seed 2 (%) |
|---|---|---|---|---|---|---|---|
| 0.97 | 3.0 | 9.2 | 3.0 | 5.8 | 3.0 | 13.9 | 3.0 |
| 0.95 | 5.0 | 13.2 | 5.0 | 9.9 | 5.0 | 20.1 | 5.0 |
| 0.90 | 10.0 | 22.2 | 10.0 | 20.0 | 10.0 | 31.8 | 10.0 |
| 0.80 | 20.0 | 42.3 | 20.0 | 42.8 | 20.0 | 50.3 | 20.0 |
| 0.70 | 30.0 | 61.7 | 30.0 | 68.2 | 30.0 | 64.8 | 30.0 |

The seed table above also has the item-level share of exits whose forced answer is wrong (`wrong_given_exit_pct` in `paper_vs_ours.json`).

### falsify_lynx.py ablations ($0)

`python code/lynx-repro/falsify_lynx.py --from-saved <run folder> --cot-dir <CoT chunks>`, probe seed 0. Ablations only, never the verdict.

| Variant (seed 0) | c | Accuracy (%) | Savings vs our CoT (%) | Exit rate (%) | P(exit given incorrect cue) (%) |
|---|---|---|---|---|---|
| primary (the pinned rule) | 0.97 | 81.35 | 65.10 | 88.2 | 9.2 |
| primary (the pinned rule) | 0.95 | 80.97 | 70.04 | 91.5 | 13.2 |
| primary (the pinned rule) | 0.90 | 77.94 | 78.27 | 95.2 | 22.2 |
| primary (the pinned rule) | 0.80 | 68.01 | 86.80 | 98.2 | 42.3 |
| primary (the pinned rule) | 0.70 | 52.24 | 90.64 | 98.9 | 61.7 |
| paper exit equations read literally | 0.97 | 21.15 | 96.61 | 99.9 | 97.9 |
| paper exit equations read literally | 0.95 | 25.25 | 95.81 | 99.8 | 92.7 |
| paper exit equations read literally | 0.90 | 35.94 | 93.74 | 99.5 | 79.2 |
| paper exit equations read literally | 0.80 | 57.62 | 89.67 | 98.9 | 57.0 |
| paper exit equations read literally | 0.70 | 70.05 | 85.98 | 97.9 | 39.2 |
| class-conditional set rule (ours) | 0.97 | 81.35 | 65.13 | 88.3 | 9.4 |
| class-conditional set rule (ours) | 0.95 | 80.97 | 70.04 | 91.5 | 13.2 |
| class-conditional set rule (ours) | 0.90 | 77.86 | 78.28 | 95.2 | 22.3 |
| class-conditional set rule (ours) | 0.80 | 67.85 | 86.82 | 98.3 | 42.5 |
| class-conditional set rule (ours) | 0.70 | 70.05 | 85.98 | 97.9 | 39.2 |

Grader check on the CoT arm over 1,319 items: the DEER grader gives 75.89% and string equality gives 75.82% (the two agree on 99.9% of items). The ReLU-probe variant was skipped (it needs the probe-build files and torch, which are not part of this Space).

## Re-run it

Everything below runs from the Space root. The code is in `code/` (the files of commit `b662d28`, the one the run recorded, with `MANIFEST.sha256`; one string literal in `tests/test_cli.py` is replaced by a neutral one because the original text is on the project's publication denylist, and `MANIFEST.sha256` records the substituted file); the saved run data are in `data/`.

**$0, no network, no Modal call.** Dry-run of the runner and the pinned plan, recomputation of the verdict from the saved per-item results, and the ablations from the saved events:

```
pip install -r code/requirements-dev.txt
python code/lynx-repro/repro_lynx.py --stage none
python code/lynx-repro/verdict.py data/per_item.json
python code/lynx-repro/falsify_lynx.py --from-saved data
cd code && python -m pytest -q && sha256sum -c MANIFEST.sha256
```

**Smoke run of the whole pipeline on Modal.** It spends GPU money, is capped at the smoke cap of the runner and is never a verdict input. It needs a Modal account (`modal setup`) and refuses to start without `--confirm-gpu-cost`.

```
python code/lynx-repro/repro_lynx.py --stage all --smoke --confirm-gpu-cost --run-id smoke1 --workspace W1
```

**The minimal run (what produced the verdict).** Cap $40.00 enforced by the run ledger. The run recorded workspace label W2, probe-data seed 0 and the minimal subset; the number of shards is not recorded.

```
python code/lynx-repro/repro_lynx.py --stage all --subset minimal --confirm-gpu-cost --run-id lynx-minimal-seed0 --workspace W2 --seed 0
```

Every flag above is checked against the runner's own argument parser by the test suite of this repository. `python code/lynx-repro/repro_lynx.py --help` lists all flags. The pinned container environments are `code/lynx-repro/requirements/` (lynx lock sha256 `c71fd01d9074aa3a1fad59e861331f9daf43cc37d9bb52ac4a684893d3fd88da`, deer lock sha256 `dfacb356eb484c67222f3ea66b8ee9b07f523b13bdf098a862e1655338dbff9c`).

## Code, data, provenance

- Code: [code/](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx/tree/main/code) as of commit `b662d28f103a9bcf74de84133cac2a6994a2cd45`; every file is checked against that commit at build time.
- Entry point: [run.sh](run.sh) runs the free dry-run plan (`bash run.sh`), recomputes the verdict from the saved data (`bash run.sh verdict`) and prints the Modal commands (`bash run.sh commands`).
- Machine-readable results: [results.json](results.json) (claim id, paper value, our value, tolerance band, hardware, run time, one entry per paper-vs-ours pair), generated from the same file as every table on this page.
- Environment: [uv.lock](uv.lock) (with [pyproject.toml](pyproject.toml)) is the exact, hashed environment of the image that runs every LYNX stage; [deer-env/uv.lock](deer-env/uv.lock) is the one of the DEER baseline image. Both list exactly the packages and versions of the pinned lockfiles in `code/lynx-repro/requirements/`, which are what the Modal images install; the build and the checker compare them.
- Logs: the full output of every Modal run, including the failed gate runs, is in [logs/](logs/INDEX.md); the index lists each log with its run, stage and outcome. Only Modal app URLs, local paths and workspace names were replaced by neutral tokens.
- Agent trace: the raw Claude Code sessions behind this reproduction (the LYNX re-implementation is session `b0a0ba13`, branch `lynx-reimpl`), with keys and personal details removed and nothing else changed: [T0X1N/neurips26-claude-code-traces](https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces) (format: agent-traces).
- Data: `data/` holds the run's `results.json`, `per_item.json`, `cot_events.npz`, the three calibration files, the ledger, a per-item CoT summary (`cot_diag.json`) and the `falsify_lynx.py` output. The large CoT chunks and the probes are not here; they go to the open artifact (E7).
- Pre-registration: [`43ad5eba`](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx/commit/43ad5eba85f212f8d2ff902a211d5d14c43bbbb6), uploaded 2026-12-09 00:10:13 UTC, reproduced below. The paper: [arXiv 2512.05325](https://arxiv.org/abs/2512.05325).
- Provenance is stated in the pre-registration below: paper-first after prior code exposure, not clean-room. DEER is used under its MIT licence. Runner code, tests and this page's pipeline were written with Claude Code; the takeaway and any "why" text are written by the authors.

## Authors' takeaway

<!-- HUMAN: takeaway -->
I found LYNX accuracy to be more than that of DEER's but not by a significant amount. My savings were 78% but the final results were inconclusive because of different baseline reasoning. I even ran a reduced probe set 35% of the paper's size and the run cost $6.41.
<!-- /HUMAN: takeaway -->

## Why I built this

<!-- HUMAN: why -->
My first choice, Master Key was already reproduced by 2 other teams, LYNX uses a small model and is cheap to run. Its code doesn't match the paper hence re-implementing it from the paper was itself a real test and a challenge.
<!-- /HUMAN: why -->

## Pre-registration (published unchanged)

The block below is the pre-registration text exactly as published at commit `43ad5eba`, including its own empty authors' notes section. It was compared on 2026-12-09 with the file the Hub serves at that commit: equal after normalising line endings (yes; the Hub file uses CRLF on 144 lines, this page uses LF). Its "No verdict yet" status line describes that commit and is not updated; the verdict is the badge at the top of this page. Write the takeaway and the note in the two slots above, not inside this block. It is collapsed here; click the line below to read it.

<details class="prereg">
<summary>Pre-registration text, published unchanged (click to expand)</summary>

<!-- PREREG:BEGIN full -->
# LYNX (arXiv 2512.05325) - pre-registration

**Status: PRE-REGISTERED. No verdict yet.** This page fixes the claim, the verdict rule, the exit rule and the protocol pins *before* the main build and evaluation. At the time of writing only small smoke and gate runs exist (listed in the run index); no main-run number has been seen.

The verdict will be stated "at reduced probe scale" (section 7) and as a partition over the rules below. It is not a statement about LYNX in general.

Files in this Space: `verdict.py` (the verdict rule), `exit_rule.py` (our conformal exit rule), `protocol.py` (the pins, imported by the verdict), `replay.py` (used by one test), and the tests `test_verdict.py` and `test_exit_rule.py`. Run them with `pip install numpy pytest` then `pytest` inside this folder.

## 1. Claim (paper Table 2, GSM8K, `c = 0.90`)

DeepSeek-R1-Distill-Qwen-1.5B, GSM8K test (`n = 1,319`), `T = 0.0`. Paper values at `c = 0.90`:

| System | Accuracy | Note |
|---|---|---|
| LYNX | 78.70% | 792.24 mean tokens, -54.8% vs the baseline's 1751.23 |
| DEER | 69.14% | paper gap to LYNX +9.56 pp (the paper's number, not ours) |
| CoT | 75.97% | paper gap to LYNX +2.73 pp (the paper's number, not ours) |

**Claim under test (our pre-registered reading of Table 2):** at a matched operating point `c*`, LYNX is at least 3.0 percentage points (pp) more accurate than DEER, and not worse than vanilla CoT, at comparable token savings.

## 2. Matched `c*` rule

`c = 0.90` if its token savings versus CoT lie in `[50, 60]`%. Otherwise, the `c` in the paper's grid `{0.97, 0.95, 0.90, 0.80, 0.70}` whose savings lie in `[50, 60]`% and are closest to `54.8`% (ties: the larger `c`). Otherwise there is no `c*` and the verdict is `INCONCLUSIVE`. The band is inclusive at both ends. Savings are `100 x (1 - mean tokens of method / mean tokens of CoT)` and use no accuracy labels.

## 3. Comparisons at `c*` (V1, V2) and savings parity

All gaps are `acc(LYNX) - acc(other)` in pp, with a paired percentile bootstrap 95% interval over the `1,319` items (`B = 10,000` resamples, `numpy.random.default_rng(0)`; `B` and the seed are ours).

- **V1:** `g_deer`, with interval `[L_deer, U_deer]`, against the **primary DEER arm** (the arm whose cap matches CoT and LYNX, section 6).
- **V2:** `g_cot`, with interval `[L_cot, U_cot]`, against vanilla CoT.
- **Savings parity (our addition):** `|savings(LYNX) - savings(DEER)| <= 10 pp`. Exactly 10 passes.

Comparisons are made on values rounded to 9 decimals, so float noise (for example `3.0000000000000004`) cannot move a boundary case.

## 4. Verdict partition (ordered; the first matching rule wins)

1. **INCONCLUSIVE** if any of: no `c*`; the DEER or CoT arm failed; savings parity fails (checked when `c*` exists and DEER ran); savings are not nonincreasing as `c` increases over the grid (ties allowed); the primary DEER arm's `too_long` rate exceeds CoT's by more than 5 pp (exactly 5 passes); the cap-matched DEER arm was not run. The runner also forces `INCONCLUSIVE` if the full `c` grid was not evaluated (that check lives in the runner, not in `verdict.py`).
2. **FALSIFIED** if `U_deer < 3.0 pp`, **or** (`g_cot < 0` **and** `U_cot < 0`).
3. **VERIFIED** iff `g_deer >= 3.0 pp` **and** `L_deer > 0` **and not** (`g_cot < 0` and `U_cot < 0`).
4. **INCONCLUSIVE** otherwise.

Boundary behaviour, pinned by tests: `U_deer = 3.0` does not falsify (it falls to rule 4); `g_deer = 3.0` with `L_deer > 0` verifies; `L_deer = 0` does not verify; `g_cot = 0` is not "worse than CoT"; a CoT-hurts case with `g_cot < 0` but `U_cot >= 0` is not falsifying. Rule 1 beats rule 2: a missing arm can never become `FALSIFIED`.

Definition used by rule 1: `too_long` means no `\boxed{}` answer by the 13,000-token total cap, computed from saved text for all three systems (DEER rows flagged as errors count as wrong). Separately, the results file records a diagnostic that the two DEER arms are distinct files and that identical rows are legitimate only if the smaller cap never bound; this diagnostic is not a verdict input.

## 5. Exit rule (ours, not the paper's guarantee)

The paper's Eq. 10-12 calibrate on correct cues and exit when `1 - p <= q`; read literally the rule exits *more* as `c` rises, which contradicts the paper's own "higher `c` is more conservative". We therefore pin this reading:

- Let `m0` be the number of calibration cue events whose forced-exit label is **incorrect**, with probe logits (before the sigmoid) sorted ascending.
- `k = ceil((m0 + 1) * c)`, computed in exact rational arithmetic (`c` is read as its decimal string).
- Threshold = the `k`-th smallest incorrect-cue logit; `+inf` if `k > m0` (including `m0 = 0`), so no exit.
- Exit at a cue **iff** its probe logit is strictly greater than the threshold. At `T = 0` the policy exits at the first event (in cue order) that exceeds it, otherwise it never exits.

**Exchangeability statement.** If a new incorrect cue is exchangeable with the calibration incorrect cues, then `P(exit | incorrect cue) <= 1 - c` per cue (not per trace). The thresholds are computed once on MATH calibration cues and applied unchanged to GSM8K, so after that distribution shift the bound is only nominal. **This is not the paper's guarantee** `Pr[y = 1 | exit] >= 1 - delta`. Part of its form follows the upstream code's set rule (disclosed in section 9).

The paper's "predictive set collapses to {1}" wording (Sec. 5.2) needs a class-0 threshold that Eq. 11-12 do not define. The code-side variants (class-conditional thresholds, the literal Eq. 12, a ReLU probe) and the `strict` / `deer` graders are `$0` ablations on saved features and are never the verdict.

## 6. Protocol pins

**Models, data, code revisions (checked from the results JSON by a test):**

| Item | Value |
|---|---|
| Model | `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B` (MIT), revision `ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562`, 28 layers, hidden size 1536 |
| GSM8K (eval) | `openai/gsm8k` `main`, split `test`, revision `740312add88f781978c0658806c59bc2815b9866` |
| MATH (probe and calibration data) | `EleutherAI/hendrycks_math` (MIT mirror; the canonical Hub repo is disabled), `train` split, revision `21a5633873b6a120296cce3e2df9d5550074f4a3` |
| MATH-500 | `HuggingFaceH4/MATH-500`, revision `6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be` (pinned; not used at the reduced scale) |
| DEER | `iie-ycx/DEER`, commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b` (MIT) |
| Hardware | 1 x A100-80GB; bf16 |
| Compute cap (minimal build and eval) | $40.00 (ledger-enforced) |

**Prompt and decoding:**

- Prompt `zst`: a single user message `<question> Please reason step by step, and put your final answer within \boxed{}.` (one space between question and instruction), rendered with the chat template and `add_generation_prompt=True` (template suffix kept), no system message. Identical for LYNX, DEER and CoT.
- Probe-data rollouts: `T = 0.6`, `top_p = 1.0` (top-p ours), one rollout per problem. GSM8K evaluation: greedy, `T = 0.0`.
- **Caps:** thinking capped at **12,740** tokens; **13,000** total (thinking plus answer). At a natural `</think>` (a stop string, not kept) or at the cap, the text `\n</think>\n\n` is appended and the answer is decoded freely to EOS inside the 13,000 total (no answer prompt; DEER itself switches up to 50 tokens early). Same for all three systems.

**Cues and probe:**

- **Cue set:** `hmm`, `wait`, `alternatively`. A cue is every case-insensitive whole-word match in the decoded thinking text (the paper's Fig. 4 cues are "Hmm" and "Wait"). The first **25** cues per rollout are used for builds and for the GSM8K replay (not in the paper; ours).
- **Feature:** the hidden state at the cue's first sub-token, concatenated over output-hidden-state layers `(9, 16, 28)` (0-based; 28 is the final layer), from a bf16 forward pass of the saved token ids, cast to fp32 (ours), z-scored with training-part statistics (ours). Dimension 4,608.
- **Forced-exit labels:** the prefix ends *before* the cue's first sub-token; append `</think> Final Answer: \boxed{` (one space after `</think>`), decode greedily for at most 32 answer tokens (budget and stop ours), and stop at the brace that closes `\boxed{`. An unclosed answer is label 0.
- **Probe:** MLP `[256, 64]` with GELU (the paper's Eq. 7 says ReLU; Appendix B says GELU, we follow Appendix B), Adam `lr 1e-3`, weight decay `1e-4`, class-weighted BCE, early stopping on a 20% validation split stratified and grouped by problem, patience 5, batch 64, at most 50 epochs (the 20% split, patience, batch and epoch cap are ours). Probe seeds 0, 1, 2: **seed 0 decides**, seeds 1 and 2 are reported.
- **Token rule (one rule for all three systems):** every generated token of the reasoning trace, including inserted cue text, forced-answer text and DEER's trial answers, counted with one tokenizer (the model's).
- **Grader (all three systems, from saved text):** the last `\boxed{}` with numeric equivalence from DEER's MIT `utils/grader.py`, with `latex2sympy2` 1.9.1 and `antlr4-python3-runtime==4.7.2`, vendored under a published diff that drops `parse_latex` and `parse_expr` from `symbolic_equal._parse`.

**DEER settings** (`bashes/bash-vllm-deer.sh` recommended MATH settings; no GSM8K script exists): `--threshold 0.95 --policy avg1 --points 1 --max_judge_steps 10 --prob_check_max_tokens 20 --max_generated_tokens 13000 --temperature 0.0`. DEER's system prompt is replaced by `zst`, and its trial answers are logged, through a published patch; that patch also makes DEER's trial-answer call greedy (it otherwise samples at the engine default).

- **Primary DEER arm = cap-matched:** `--think_ratio 0.98`, i.e. 12,740 thinking plus 260 answer tokens, a 13,000 total like CoT and LYNX. The paper also matches DEER's cap at 13,000 (Sec. 4.2).
- **Secondary arm = repo setting:** `--think_ratio 0.6`, i.e. 7,800 thinking tokens. Reported, never used by the verdict.
- `g_deer`, `L_deer`, `U_deer` and the parity check use the primary arm.
- The paper's Sec. 4.2 says DEER's count equals its visible tokens; we count DEER's trial answers explicitly (disclosed).

**Replay.** At `T = 0` the LYNX trajectory equals the CoT trajectory up to the exit cue, so LYNX at each `c` is evaluated as a replay on the saved greedy CoT traces: scan the saved cue events in order, exit at the first whose probe logit exceeds the threshold, force the answer there, grade. An online (token by token) implementation checks the replay (section 9, item 8).

## 7. Reduced probe scale

The paper draws 400 train and 200 calibration MATH problems per category (7 categories: 2,800 train plus 1,400 calibration, 4,200 in total). Our minimal run draws **140 train and 70 calibration per category = 980 + 490 = 1,470 problems, 35% of the paper's scale.** No MATH-500 is run. The minimal subset is a strict subset of the paper-scale draw (seed 0, per-category `default_rng([0, category_index])` permutation, item-id order). The "full-rest" extension (the other 2,730 problems) is **cut**: it will not be run, so the headline carries the label "at reduced probe scale". A smaller probe set means a noisier probe and a coarser threshold (`m0` is smaller), and results may differ from the paper's.

## 8. Provenance

**Provenance: paper-first after prior code exposure, not clean-room.** We had seen the upstream repository (`farukakgul/LYNX`, commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f`) before writing. It carries no `LICENSE` file, so we copied none of its code; the implementation was written from the paper text and a written spec first, followed by a read-only audit. Licence status is tracked at https://github.com/farukakgul/LYNX/issues/2. DEER is used under its MIT licence. The spec (`paper-only-spec.md`, with an ambiguity register of 20 items) is published with the code.

## 9. Disclosed deviations and our choices (known now)

1. Reduced probe scale and no MATH-500 (section 7).
2. 25 cue events per rollout, for builds and for replay (not in the paper).
3. The exit rule is ours (section 5); part of its form follows the upstream code's set rule.
4. Paper-side pins and our additions listed in section 6: probe split, patience, batch, epochs, z-scoring, forced-answer budget (32 tokens) and stop, bf16 features, whole-word cue matching, bootstrap `B` and seed, the 10 pp savings-parity check and the 5 pp `too_long` check.
5. DEER: primary arm is cap-matched (12,740 + 260); the repo-setting arm (7,800) is secondary; DEER's trial-answer call is made greedy by our patch; trial answers are counted explicitly; DEER's `--max_generated_tokens` is 13,000 (its repo script uses 16,000 and its argparse default is 16,384).
6. DEER is run with its recommended MATH settings because no GSM8K script exists upstream.
7. Probe and thresholds are trained at `T = 0.6` on MATH and applied at `T = 0.0` on GSM8K, as in the paper; the runner reports the empirical GSM8K exit rate on incorrect cues for diagnosis.
8. **Online-versus-replay gate (T4).** The gate is **teacher-forced on the saved token ids**: the streaming, KV-cache online decisions are computed over the saved vLLM token ids and must match the replay's exit event and consumed-token count on at least 19 of 20 deterministically chosen items. A **free decode** (the model generating its own continuation in HF) is run as a disclosed *secondary*, on every third checked item and bounded to the saved length plus 256 tokens, and it never gates. History: a first design that gated on free decode failed (14 items checked, 6 agreed) because HF greedy decoding diverged from the saved vLLM ids at tokens 73 to 154, so free decode cannot equal replay by construction. The gate was redesigned before any main run.
9. Single probe seed decides (seed 0); seeds 1 and 2 are reported only.

## 10. What this does not promise

- It does not establish that LYNX works in general; it checks one model, one benchmark (GSM8K), one probe, at reduced scale.
- `VERIFIED` means the partition rules in section 4 were met at `c*`. It does not mean the paper's `78.70%`, `69.14%` or `75.97%` were reproduced; accuracies and savings are reported next to the paper's numbers.
- The exit rule is ours and its guarantee is `P(exit | incorrect cue) <= 1 - c` under exchangeability, nominal after the MATH-to-GSM8K shift. It is not the paper's `Pr[y = 1 | exit] >= 1 - delta`.
- The bootstrap intervals cover item sampling on GSM8K. They do not cover variance in the probe training data draw or the probe seed.
- Savings parity (10 pp) and the `too_long` check (5 pp) are our additions; they can turn an otherwise clear result into `INCONCLUSIVE`.
- If no `c` has savings in 50-60%, the verdict is `INCONCLUSIVE` by design, whatever the accuracies.
- The cap-matched DEER arm is our primary choice; against the repo-setting DEER arm the result may differ, and it is reported but not decisive.
- The thresholds here were fixed after smoke and gate runs but before any main run. Any later change will be published as a dated amendment with its own commit; the original text stays in the history.

## 11. Authors' notes

<!-- HUMAN: why -->

Authors' notes are added after the verdict; nothing here is written in advance of the results.

<!-- HUMAN: takeaway -->
<!-- PREREG:END full -->

</details>
