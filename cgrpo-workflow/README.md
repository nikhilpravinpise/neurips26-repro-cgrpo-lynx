---
title: C-GRPO workflow - base vs static GRPO vs C-GRPO
emoji: 🧭
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12"
app_file: app.py
hf_oauth: true
pinned: false
license: mit
short_description: Replay of saved Modal outputs - conformal rollout budgets
tags:
  - arxiv:2611.05591
  - neurips-2026
  - gradio-workflow
  - reproduction
  - conformal-prediction
  - grpo
---

# C-GRPO workflow: base vs static GRPO vs C-GRPO

A public `gr.Workflow` that walks one GSM8K test item through the pipeline of our reproduction of C-GRPO (arXiv 2611.05591, conformal rollout budgets for GRPO):

```
GSM8K item -> base model output ----------------\
           -> static GRPO (G=32) output ---------+-> verifier {1, 0, -1} -> side by side -> running totals
           -> C-GRPO output -> conformal budget -/                                  ^
                                                (rollouts used vs 32) --------------+
```

**This is a replay.** Every card says "Replay of saved Modal outputs. Nothing on this page is generated live." The three policies' outputs, the per-item scores and the run records were saved by the reproduction runs; this Space only reads them. Pick an item index and press Run (App view), or open the Workflow view to see the graph and run it node by node.

One thing is live and yours to change: the conformal miscoverage **alpha**. Node 3b recomputes the conformal quantiles, set sizes and stopping k from the saved evaluation samples whenever you change alpha, with no model call (details under "What-if alpha"). It is a what-if, not a result, and it feeds nothing else.

![The workflow canvas at 1440x900 after a run: item, three policies, conformal budget, what-if alpha, verifier, side by side, running totals](canvas-1440x900.png)

The canvas after a run (item 0, alpha 0.065), 1440x900. Left to right: the item index and the alpha input, the nodes, and their output cards.

## What each node does

| Node | Reads | Shows |
|---|---|---|
| 1. GSM8K item | replay item | question, gold answer |
| 2a / 2b / 2c. Policies | saved greedy output (T=0, 256 new tokens max) per arm | completion, extracted answer, Ave@32 on this item |
| 3. Conformal budget | final calibrated qhat per k, the C-GRPO policy's 32 saved eval samples | conformal set size at each k, where the stopping rule stops, rollouts used of 32 |
| 3b. What-if alpha | the alpha you set, the 32 saved eval samples and the gold answer of every saved item | recomputed qhat per k, conformal set size and decision at each k, where the rule would stop at your alpha, stop counts over all saved eval items (a what-if, see below) |
| 4. Verifier | the three answers and the gold answer | binary reward {1 correct, 0 wrong, -1 degenerate}, the paper's reward set |
| 5. Side by side | verdicts and budget | correct?, reward, Ave@32, rollouts for this prompt, rollout tokens, answer tokens |
| 6. Running totals | all items up to this one | accuracy per policy, rollouts and tokens saved, measured training k-bar (steps 251-300), cost per verdict (four verdict runs; base eval shown separately) |

## How to read the budget node

The stopping rule is the C-GRPO training rule (`cgrpo_loops.train_arm` and upstream `choose_k_and_sets`): sample 2 rollouts; if the k=2 conformal set is a single answer stop there, otherwise generate all 32 and use the smallest k in {2, 4, 8, 16, 32} whose conformal set over the first k answers is a single answer. Here it is **replayed on the 32 saved eval samples** (T=1.0) of the final C-GRPO policy with the final calibrated qhats (step-250 recalibration; the final-step recalibration is skipped). Training sampled at T=0.7, top_p 0.9, so the node shows what the rule would spend on this prompt. It is not measured training spend; the measured number is the k-bar in the running totals node.

Token counts are a proxy (`ceil(characters / 4)`) unless the replay was built with an exact tokenizer; the page states which. Evaluation caps generation at 256 new tokens, so a completion can be cut off; the per-item flag is kept in the replay.

## What-if alpha

Node 3b (`whatif.py`, rendered by `replay_view.node_whatif`) lets a visitor change the conformal miscoverage alpha (0 < alpha < 1; default 0.065, the delta the training run used) and see what the stopping rule would do. It needs no model call and runs in well under a second on cpu-basic (the 200 x 5 APS scores are computed once, the quantiles per click).

Exact definition, a numpy-free port of upstream `conformal.py` and the rule in `cgrpo_loops.train_arm` with `choose_k_and_sets`:

1. For every k in {2, 4, 8, 16, 32} and every saved eval item j (200 items, 32 saved samples each, final C-GRPO policy, T=1.0), the APS nonconformity score of the gold answer over the first k samples: sort the distinct answers by frequency (ties in random order), score = cumulative probability of the answers ranked above the gold answer plus U times the gold answer's own probability, 1.0 if the gold answer was never sampled. The random draws are seeded with 0 and drawn in the same order as upstream `calibrate_qhats`, so the scores are the ones upstream would compute.
2. qhat for k at your alpha = the `ceil((n + 1) (1 - alpha))`-th smallest of those scores over the **other** saved items (leave one out, so the item on screen never calibrates its own set).
3. The stopping rule on the item's 32 saved samples, unchanged: sample 2; if the k = 2 set is a single answer, stop; otherwise take all 32 and use the smallest k in the grid whose set over the first k answers is a single answer (else 32). A set is the answers in decreasing frequency until their cumulative probability reaches qhat.

A larger alpha lowers every qhat, so sets shrink and the rule stops earlier. The card shows qhat at your alpha next to the qhat saved from the run, the per-k trace, the stopping k on this prompt (and the budget card's k for comparison), and how many of the 200 saved eval items would stop at each k.

What it is not, and the card says so every time: it is a what-if over saved **evaluation** samples. The training rollouts (T=0.7), where conformal stopping really happened, are not replayed, and the run's own qhats came from a separate calibration split during training, so the qhats here differ from the run's. The output is never a verdict number: no accuracy, no D, no training k-bar and no cost, and it does not feed the side-by-side or running-totals nodes. `tests/test_whatif.py` checks the port against upstream `calibrate_qhats` and `conformal_quantile` on a fixture and against the upstream set sizes, checks that with the run's own saved qhats it reproduces the stopping k and set sizes stored for all 200 replay items, and checks that a larger alpha never raises a qhat or the stopping k.

## Files

| File | Purpose |
|---|---|
| `app.py` | top-level `gr.Workflow`, binds the nine node functions |
| `workflow.json` | the graph (schema v2); also the workflow export |
| `replay_view.py` | pure node logic and markdown rendering (no state) |
| `whatif.py` | the what-if alpha recompute: port of the upstream conformal scoring, quantile and stopping rule |
| `canvas-1440x900.png` | the canvas screenshot above |
| `replay.json`, `replay.jsonl` | the replay (200 items, positions 0 to 199, seed 0 outputs plus both seeds' verdict records), built by `build_replay.py` |
| `replay.sample.json` | **smoke data, illustrative**: 50 items from the 20-step smoke runs, correctness flags only (no completion text, no G=32 eval); shown whenever `replay.json` is missing and clearly labelled on every card |
| `build_replay.py` | turns the saved run outputs into the replay, failing closed (see below) |
| `qa_playwright.py` | full repo only, not in this Space (see below); drives the running app on three items and a changed alpha at 1440x900 and 375x812, screenshots it and checks the layout and the what-if card against a recomputation (start the app with `CGRPO_REPLAY` set to the same replay you pass as `--replay`) |
| `tests/` | `pytest` tests for the builder and the app logic; they run from the full repo, because they also import `qa_playwright.py` and `../cgrpo-repro` |
| `requirements.txt` | exact pins for Linux, Python 3.12 (`uv pip compile --python-platform linux`) |

## App view layout

`gr.Workflow` builds the App view itself: the title is the graph `name` in `workflow.json`, inputs and Run go in a left column and every output card in a right one. `app.py` adds CSS so that from 1100px wide the cards flow across both columns (the right column dissolves into a two-column grid), the unrendered cards are hidden before the first Run, and below that width everything stacks in one column. The `name` doubles as the one-line explanation of the graph, so keep it short. Model text wraps inside the code boxes (`!important`, because gradio's own `.md pre` rule has a higher specificity and would otherwise cut long lines off). Text the model kept writing after its first `#### <answer>` is shown verbatim but dimmed under the label "after the scored answer (not scored)", with a one-line note that only the extracted answer counts. The fixed App/Workflow pill at the bottom left is gradio's own control: from 1100px the app is indented so its left edge clears the pill, and at every width the page ends with room for it (on a phone the pill can still float over a card while scrolling).

## Canvas layout

`workflow.json` carries no `x`/`y`: gradio then arranges the graph in columns (one per depth) and fits it to the view when the canvas loads, which is what makes the whole pipeline visible at 1440x900. Every card declares its `height` (gradio arranges from the declared heights, not the filled-in ones) and every output card also a `manual_height`, so filling the cards on Run cannot make them grow into their neighbours; long text scrolls inside the card. Hand-set coordinates would be kept at 100% zoom (cut off) or, when they overlap, thrown away. `qa_playwright.py` checks that no two node boxes overlap and, from 1100px wide, that all 20 are inside the viewport, before and after Run.

## Seeds

`build_replay.py --seed-dir results/seed0 --seed-dir results/seed1` (or `--add-seeds replay.json --seed-dir ...` for an existing replay) records each seed's verdict, D and k-bar with their CIs, and the cost per verdict: the sum of the `ledger_usd` of the four runs the verdict is computed from (`train_cgrpo`, `train_g32`, `eval_cgrpo`, `eval_g32`), the same for every seed (seed 0 $83.27, seed 1 $68.00). The base-model eval ledger (`eval_base.json`, seed 0 only, $11.35) is not part of the verdict and is shown separately. The running-totals card shows one row per seed and the cost per verdict across them. Per-item outputs stay one run (seed 0), as the card says.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                                      # http://127.0.0.1:7860 ; GRADIO_SERVER_PORT to change
python qa_playwright.py --replay replay.sample.json   # full repo only, not in the Space; needs `pip install playwright pytest numpy` and `playwright install chromium`
```

`qa_playwright.py` is not part of this Space, and `tests/` needs it and `../cgrpo-repro`: run both from a checkout of the full project repo, folder `cgrpo-workflow/`.

Locally the canvas is read-only unless you open the write-access link Gradio prints at launch; do not use it casually, because the canvas saves edits to `workflow.json`. `gradio` logs a beta warning, and on a Space without `hf_oauth_scopes` a note about missing OAuth scopes; the replay uses no inference quota and needs neither.

## Rebuild the replay from the run outputs

`build_replay.py` needs, per arm (base, g32, cgrpo), the per-item `outputs.jsonl` (the verdict-input `results_eval.json` has no text) and the two training JSONs:

```bash
python build_replay.py \
  --base-outputs base/outputs.jsonl --g32-outputs g32/outputs.jsonl --cgrpo-outputs cgrpo/outputs.jsonl \
  --cgrpo-train train_cgrpo.json --g32-train train_g32.json \
  --base-eval eval_base.json --g32-eval eval_g32.json --cgrpo-eval eval_cgrpo.json \
  --n-items 200 --out-dir .
```

It joins the arms by item id and refuses to build unless every arm has exactly items 0..N-1, the GSM8K question fetched for each test index hashes to the saved item id, the correctness recomputed from the saved text equals the saved flags, and the C-GRPO record has its final qhats. Only allowlisted fields are copied (no workspace, path or model-path fields).

## What this does not show

- No live generation: the Space never calls a model. A live lane would be a separate, rate-limited endpoint and is not part of this Space.
- The rollout counts in the budget node and everything in the what-if node are a replay of the rule on saved eval samples, not the training logs.
- Greedy accuracy is the secondary metric of the reproduction; the pre-registered primary is Ave@32 (shown next to it). The verdict itself lives in the reproduction Space, not here.
- Per-item outputs and the rollout replay come from seed 0 only. The running-totals card shows both seeds' own verdicts: seed 0 INCONCLUSIVE and seed 1 FALSIFIED on its own, so the seeds disagree and the combined statement under the pre-registered rule is INCONCLUSIVE. The intervals cover prompt and item sampling within a seed; two training seeds do not give a seed-level interval.

## Why we built this

<!-- HUMAN: why -->
I made it because anyone can see what "adaptive rollouts" means without spending GPU money.
<!-- /HUMAN: why -->
