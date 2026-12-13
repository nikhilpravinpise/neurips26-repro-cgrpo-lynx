---
title: LYNX pre-registration (2512.05325)
emoji: 📋
colorFrom: green
colorTo: blue
sdk: static
pinned: false
license: mit
---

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
