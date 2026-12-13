---
title: When should a reasoning model stop thinking? (LYNX explained)
emoji: 🛑
colorFrom: blue
colorTo: green
sdk: static
pinned: false
license: mit
short_description: One-screen interactive explainer of LYNX early exit
tags:
  - arxiv:2512.05325
  - neurips-2026
  - explainer
  - early-exit
  - conformal-prediction
  - reasoning
  - chain-of-thought
---

# When should a reasoning model stop thinking? LYNX explained

A single-screen, interactive explainer of **LYNX** (arXiv 2512.05325), a conformal early-exit method for reasoning models. It is a static page (`index.html`, `app.js`, `style.css`, `data.json`): no framework, no CDN, no external fonts.

![The explainer at 1440x900: problem list, confidence slider, reasoning trace with probe confidence at each cue, the conformal threshold distribution and the all-problems strip](screenshot.png)

## What you do

1. **Pick a GSM8K problem** from the list on the left. Each label says what would happen at the current confidence: stops early and still right, stops early and now wrong, or never stops.
2. **Move the confidence `c`** with the slider. The threshold line on the trace moves, and the cards below it show where LYNX would stop, how many tokens it saves against the full chain of thought, and whether the answer at that point is right.
3. **Click a cue pill** (`Wait`, `Hmm`, `Alternatively`) to read the text around it, the probe's confidence there and whether stopping at that cue would have given the right answer.
4. **Read the right-hand panel** to see what the threshold is made of (probe scores of calibration cues where stopping would have been wrong) and what the guarantee does not promise.
5. **Check the strip at the bottom**: accuracy and mean tokens against `c` over all 1,319 problems, with the paper's numbers at `c = 0.90` beside ours.

## Related

- Results and verdict of our reproduction (this page's data comes from that run): [T0X1N/repro-2512.05325-lynx](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx).
- Agent trace (raw Claude Code sessions, keys and personal details removed): [T0X1N/neurips26-claude-code-traces](https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces).
- The paper: [arXiv 2512.05325](https://arxiv.org/abs/2512.05325).

## What it shows

- **Pick a GSM8K problem** and read its reasoning trace as a timeline. Every cue word the method watches (`Wait`, `Hmm`, `Alternatively`) is a pill; under each pill is the probe's confidence **p** at that cue and a tick or cross for whether stopping *right there* would have given the right answer.
- **Move the confidence `c`** (the pre-registered grid 0.70, 0.80, 0.90, 0.95, 0.97). The threshold line moves, and the page shows where LYNX would exit, how many tokens that saves versus the full chain of thought, and whether the answer at the exit is right.
- **See what the conformal threshold is made of**: the distribution of probe scores on calibration cues where stopping would have been wrong, with the threshold at the k-th lowest of them. A plain-language panel and a "What this does NOT promise" box explain what the guarantee covers (a per-cue rate over wrong cues, under exchangeability) and what it does not (per-question correctness, per-trace safety, off-distribution validity).
- **Aggregate strip**: accuracy and mean tokens versus `c` over all evaluated problems, with the paper's Table 2 numbers at `c = 0.90` beside ours, each labelled with its scale.

Honest labels on the page: "reduced probe scale (minimal subset, 35%)" (derived from the run's protocol record, never hard-coded) and "our exit rule, not the paper's guarantee" (see the pre-registration for the exit rule, cue set and `c` grid).

## Data provenance

`data.json` is built from saved outputs of our own run by `build_data.py`. The page shows the run id and probe seed in its header chips.

| File | Source | Status |
|---|---|---|
| `data.json` | run `lynx-minimal-seed0` (probe seed 0) | built from the real run with `build_data.py --fetch-questions` |
| `data.sample.json` | `make_sample_run.py` (synthetic) | **ILLUSTRATIVE, NOT RESULTS**: invented questions, templated traces and made-up probe scores; flagged inside the file and shown as a banner on the page |

Paper numbers shown (GSM8K, DeepSeek-R1-Distill-Qwen-1.5B, `c = 0.90`, n = 1,319): LYNX 78.70% accuracy and 792.24 mean tokens (54.8% saved vs 1751.23), CoT 75.97%, DEER 69.14%. These are the only paper numbers used.

## Rebuild the data

```bash
# 1. fetch the run outputs and the GSM8K trace chunks to a local folder (read-only download)
#    <vol>/runs/<run_id>/{results.json,per_item.json,cot_events.npz,calib-seed0.npz}
#    <vol>/data/cot/gsm8k-seed0[-smoke]/chunk-*.json      (large: they also hold token ids)
# 2. build (needs numpy; --fetch-questions also needs `datasets`)
python build_data.py --run-dir <vol>/runs/<run_id> --cot-dir <vol>/data/cot/gsm8k-seed0 --fetch-questions --out data.json
# or with your own questions file (JSONL, one {"id": "gsm8k-test-17", "question": "..."} per line)
python build_data.py --run-dir <vol>/runs/<run_id> --questions questions.jsonl --out data.json
```

`build_data.py` imports `cues.py`, `exit_rule.py` and `replay.py` from `../lynx-repro` (or `--repro-dir`), recomputes the cue words from the saved trace text, precomputes every exit decision with the repo's own replay code, and refuses to write if the replay disagrees with `per_item.json`. Calibration scores come from `calib-seed0.npz`; thresholds from `results.json`. Serve the folder over http to preview (`python -m http.server`), because browsers block `fetch()` from `file://`.

Tests: `pytest` in this folder (`test_build_data.py` builds a synthetic run and checks the output). `make_sample_run.py` and `test_build_data.py` are not in this Space, and `build_data.py` needs `../lynx-repro`: run all three from the full project repo.

## Authors' notes

The three sections below are written by the entrant, in their own words.

## Why I chose this concept

<!-- HUMAN: why-chose-concept -->
LYNX stops a reasoning model from thinking too much by stopping it early, and reasoning changes vary way too much from model to model.
<!-- /HUMAN: why-chose-concept -->

## What was confusing

<!-- HUMAN: what-was-confusing -->
The differences between the method in the paper and the one in the code.
<!-- /HUMAN: what-was-confusing -->

## How this Space explains it

<!-- HUMAN: how-space-explains -->
We pick a problem and see a cue word. We then move the c slider and watch where it stops, how many tokens it saves, and whether the answer is still right or not. We also know the limits of the guarantee.
<!-- /HUMAN: how-space-explains -->
