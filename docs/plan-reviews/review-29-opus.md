# Plan Review 29 (Opus, independent reviewer)

**Target:** `docs/PLAN.md` v28 (44,933 B by `wc -c`; 0 non-ASCII bytes). **Date:** Mon 2026-12-07, 01:09 IST. Still no runner code: `git log --all` finds no `.py` file, and the worktree holds only `README.md` and `docs/`.
Primary sources were checked directly (section 5). Earlier reviewers' claims were re-checked, not reused. Response-28 says review-28 M1 is "accepted". It is not fixed (M1 below).

---

## 1. Scores

| # | Criterion | Score | Justification |
|---|---|---:|---|
| a | Science protocol and verdict rules | 4 | C-GRPO rules are sound and their partitions do not overlap. The LYNX primary exit rule, as now pinned, is algebraically the same as the literal Eq. 12 "ablation". It runs `c` backwards, so partition (1) makes LYNX INCONCLUSIVE by construction (M1). The cap-limited rule sits outside the partition (S1). |
| b | Pre-registration completeness | 5 | Several values are called "ours" but given no number: validation split, patience, batch and epochs. The draw seed, prompt string, revision SHAs and eval-time event cap are also missing. All of them go public at G1-L and cannot be changed afterwards (M2). |
| c | Compute and budget realism | 7 | Every cap and sum recomputes. The workspace-budget step does not handle Modal allowing a maximum below the caps (S5). Eval throughput risk is covered by the ladder. |
| d | Schedule and critical path vs gates | 6 | T1 now runs to `S_C+1.5`, yet G1-C stays `S_C+1.25` and needs T1 green (S4). Stale "Sun" labels remain (S6). |
| e | Reproducibility and pins | 6 | Both the DEER lock and the grader-in-LYNX-venv now resolve (checked). Still open: SHAs deferred to G0, the hidden-state extraction path, and a grader defined by a LYNX-code policy name (S3, M2). |
| f | Licensing and data handling | 7 | LYNX zero-copy handling is good. MATH-500 has no licence tag on the Hub. The plan holds a personal profile name and a local user path (nits). |
| g | Disclosure of deviations and scale | 7 | The DEER token-accounting deviation from the paper is not disclosed (S2). The exit-rule interpretation needs disclosure (M1). |
| h | Internal consistency | 6 | T1 vs G1-C (S4). The cap-limited rule is outside the partition (S1). The residual re-run is ambiguous (nit). "T1-T10 by Dec 11" conflicts with T10 at G5 (nit). |
| i | Feasibility vs the deadline | 6 | MVP still fits: Seed 0 lands about G1-C + 12.1 h. The full-rest cutoff needs G1-L before Tue 04:00 IST, which needs a LYNX runner by about Tue 02:45. No code exists at Mon 01:09, so expect minimal only. |
| j | Clarity for an implementer | 6 | Two implementers would build different exit rules (M1) and different hidden-state paths (S3). |

**Overall = min = 4.**

---

## 2. MUST-FIX

### M1. s3.2 exit rule: the "prose reading" with a correct-cue-only threshold is literal Eq. 12, so `c` still runs backwards

- **Claim (s3.2):**
  - "threshold population = correct cues only";
  - "exit rule: the paper's prose reading (Sec. 3.4: exit when the conformal set at `c` collapses to `{1}`)";
  - "Literal Eq. 12 ... is a `$0` ablation"; "class-conditional thresholds" is a `$0` ablation.
- **What is wrong:** with one threshold `q` from correct cues (Eq. 10-11), the label set is `{y : S(z,y) <= q}`, with `S(z,1) = 1-p` and `S(z,0) = p`.
  - The set is `{1}` iff `1-p <= q` AND `p > q`.
  - Whenever `q < 0.5`, the second condition is implied by the first, because `p >= 1-q > 0.5 > q`. `q < 0.5` is the normal case for a usable probe, since correct cues have high `p`.
  - So the "primary" rule is exactly the literal Eq. 12 rule that v28 labels an ablation.
  - A higher `c` gives a higher `q`, which means more exits. That is the inverted direction review 28 flagged.
  - Partition (1) ("savings not nonincreasing in `c`" => INCONCLUSIVE) would then fire almost by construction, and the LYNX verdict is lost before any run.
  - The alternative, a set with no rule for label 0, is undefined.
- **The code-side class-conditional rule is not a cure either.** Upstream `lynx/utils.py` `predictive_set_binary` is `1-p <= q_pos` AND `p > q_neg`, with `conformal_quantile` using `ceil((n+1)(1-delta))`. Its direction depends on which condition binds. Monte-Carlo illustration (the identity above is the evidence; Beta-distributed probe scores, exit rate per cue):

| c | literal Eq. 12 | v28 shared-q `{1}` | class-cond `{1}` | label-0 exclusion only |
|---|---:|---:|---:|---:|
| A: 0.97 / 0.90 / 0.70 | .584 / .498 / .367 | identical | .374 / .498 / .367 | .374 / .501 / .643 |
| B: 0.97 / 0.90 / 0.70 | .486 / .451 / .352 | identical | identical to literal | .514 / .550 / .652 |

- **Citation:** "collapses to `{1}`" is not in Sec. 3.4. It appears in Sec. 5.2 and in the captions of Figs. 4, 6 and 7. Sec. 3.4 gives only Eq. 10-12 and the guarantee "`Pr[y=1 | exit] >= 1-delta`".
- **Minimal fix (about 400 B in s3.2, the pre-reg and s10):**
  1. Pin one exact formula, labelled "interpretation, disclosed":
     - `tau_c = Quantile_{ceil((m0+1)c)/m0}({p_j : y_j = 0})` over the `m0` incorrect calibration cues;
     - exit at the first cue with `p > tau_c`. This is "label 0 excluded at level `c`".
  2. Why this rule:
     - it is monotone by construction, so savings are nonincreasing in `c` at the cue and trace level on a fixed replay;
     - it bounds `P(exit | incorrect cue) <= 1-c`, the closest valid statement to the paper's guarantee;
     - E5's "what this promises" text must state exactly this bound.
  3. `$0` ablations from the saved per-cue `p`: literal Eq. 12, and the class-conditional `{1}` set (code-side).
  4. Keep partition (1) as a bug check. Add a T3 synthetic test that asserts the formula and the monotonicity.
  5. Fix the Sec. 3.4 citation.

  Every rule is a `$0` replay, so the only cost is choosing before the push.

### M2. s3.2 / s3.1: pre-registered values still have no number

- **Claims:**
  - "early stopping on a held-out split (App. B; split size and patience are ours, disclosed)";
  - "Minimal is a strict subset (same seed, order, event cap)";
  - "prompt `zst` = user-only message";
  - "model and dataset commit SHAs recorded at G0";
  - "`25` events per rollout for both builds".
- **What is wrong:** none of these has a value. The pre-reg is pushed before G1-L and is then frozen, so an unnumbered "ours" can be chosen after seeing results. Specifically:
  1. Validation fraction, patience, batch size and max epochs are not given.
  2. The subset draw seed and the train/calib assignment rule are not given.
  3. The `zst` string is undefined. The paper (Sec. 4.1) quotes "reason step by step, put the final answer in `\boxed{}`". DEER's MIT `vllm-deer.py` line 225 has the exact string "Please reason step by step, and put your final answer within \boxed{}." Defining `zst` by LYNX code would import unlicensed text.
  4. The SHAs are knowable now (table in section 5).
  5. Whether the 25-event cap also applies to GSM8K eval replay is not stated. If it does, exits after cue 25 are impossible and savings are biased down. The paper exits at "whenever a cue appears"; Fig. 7 shows an exit at cue 24.
- **Minimal fix (about 350 B):**
  - "Probe: 20% validation split of probe-train cues by problem, patience 10, batch 256, max 200 epochs, probe seed 0."
  - "Subset: per config, `random.Random(0)` shuffle of `train`; first 140 train, next 70 calib (full tier: first 400 / next 200)."
  - "`zst` = user message `{question}\nPlease reason step by step, and put your final answer within \boxed{}.`, with no system message, chat template with generation prompt."
  - "Eval replay: forced exits at every cue (no cap)."
  - List the five SHAs inline. Values are illustrative; the point is that numbers exist.

---

## 3. SHOULD-FIX

### S1. s3.2: the cap-limited rule is outside partitions (1)-(4), and its trigger is crude

- **Claim:** "If over 5% of DEER items hit `too_long`, DEER is labelled cap-limited and `VERIFIED` is not asserted."
- **What is wrong:**
  - The rule names no resulting class.
  - `too_long` is set both on the think limit (`vllm-deer.py` line 390) and on context overflow (line 641).
  - R1-1.5B greedy loops on a few percent of GSM8K items. Those loop for CoT at 13k too, so the 5% trigger may fire with no cap effect and make VERIFIED unreachable.
- **Fix:**
  - Put the rule into partition (3): "AND DEER not cap-limited; else INCONCLUSIVE (cap-limited)".
  - Define cap-limited as more than 2% of items where DEER hit the line-390 think limit AND CoT finished correct with more than 7,800 thinking tokens. Computable at `$0` from saved outputs.

### S2. s3.2 token rule: DEER accounting deviates from the paper and is not disclosed

- **Evidence:**
  - Paper Sec. 4.2: "For LYNX and DEER this coincides with visible tokens, as our policy never induces extra generations."
  - App. E.1: "DEER: Total tokens in CoT + final answer, using authors' implementation."
  - The plan counts DEER's trial answers as well. That raises DEER tokens and lowers DEER savings, which moves the 10 pp parity check and the comparison with the paper's DEER -59.1%.
- **Fix:**
  - Keep the plan's rule as primary.
  - Report the paper-accounting DEER count (CoT + final answer) as a secondary.
  - Run the parity check under both and disclose any disagreement.
  - Add the deviation to the s10 list.

### S3. s3.2 hidden states and grader definition are not implementable as written (review-28 nits, unaddressed)

- **Hidden states:** vLLM 0.34 does not return per-layer hidden states by default. Pin "HF re-forward of the saved token ids, `output_hidden_states=True`, bf16, layers index `hidden_states[9]`, `[16]`, `[28]` (`[0]` = embeddings; `[28]` = post-norm final)". Add its A100-h to `build-math` and `cot-eval`.
- **Grader:**
  - "grader `zst` = last `\boxed{}` with numeric equivalence from DEER's ... `utils/grader.py`" names a LYNX-code policy.
  - Define it self-contained: "extract the last `\boxed{...}`; `math_equal(pred, gold)` from DEER `utils/{grader,parser,math_normalization}.py` @ `c9dd19fb`, vendored".
  - `grader.py` imports `.parser` and `.math_normalization`, so all three files are needed.
  - It has about 13 bare `except:`. "no bare-except fallback" cannot hold without a patch. Reword T2 to "20 fixture pairs give the expected equal/not-equal result".

### S4. s6.1: T1 slot vs G1-C

- **What is wrong:**
  - The table runs T1 `S_C -> S_C+1.5` (fixed per review-28).
  - "G1-C = S_C + ~1.25 h, T1, T1b green" and the critical path "G1-C (1.25 h)" were not updated.
  - The 13.4 h and 2.7x figures depend on 1.25.
- **Fix:** "G1-C = max(S_C + 1.25 h, T1 and T1b end)". Or cap T1 at 1.1 H100-h (`$4.75`) and keep 1.25.

### S5. s6.2 step 1: Modal's maximum budget may be below the caps

- **Evidence:** the Modal budgets guide says "The maximum budget you can set depends on prior successful charges". The plan only says "record what Modal allowed".
- **Problem:** if the maximum is below 1.1 x caps, a budget at that maximum stops runs before their ledger exits, and no `INCONCLUSIVE` marker is written.
- **Fix:** "If Modal's maximum is below 1.1 x the caps, leave the workspace budget unset. The `$0` spend limit plus the ledger are the stop. Log it."

### S6. Stale day labels (review-28 S6, only partly fixed)

- **Remaining labels:**
  - s1.3: "Sun AM", "(Sun)", "(Sun-Mon)";
  - s2.2 rule 5: "runner start (Sun)";
  - s6.2 header: "(Sun Dec 6, before S_C)";
  - s6.4 step 4: "Sun-Thu";
  - s6.1: "Clock times are void as of Sun 20:15 IST".
- **Fix:** replace each with gate-relative wording ("at G0", "S_C to G3"). It is now Monday.

---

## 4. Nits

- **s3.2 DEER temperature:** "commented-out line 432" should be **line 434** (`#temperature=args.temperature, # Greedy decoding`). This is the third round this has been reported.
- **s3.1 eval patch:**
  - `eval_pareto.py` samples with `temperature=cfg.temperature, top_p=cfg.top_p` at lines 236 and 305, and `cfg.top_p` defaults to 0.9.
  - The patch must set both values, and only in eval sampling.
  - Line 305 also generates `K_MAX` samples for the calibration set; say whether that step is skipped.
- **s1.2 Success:** "MVP frozen Dec 11 passing `T1-T10`", but T10 is the G5 (Sat Dec 12) gate. Say "T1-T9; T10 at G5".
- **s7 residual re-run:** "the same exclusive order is re-run once". Say "only rows not already fired; D only if neither A nor B fired at G1-C".
- **s3.3 Lane M:** it is placed on W1 with `$10` added at G1-C. W1 already holds `$109.50` of core caps on an account of about `$100-130`. Add "only if W1's measured balance >= core + `$10`, else not built".
- **s6.2 G0 (c):** the cited docs/02 line 582 says Maritime VMs need "a paid tier or 7-day trial (card on file)". So expect the box test to fail and pre-plan the `$30` fallback.
- **s3.2 data:** `HuggingFaceH4/MATH-500` has no licence tag on the Hub. Note "derived from MATH test (MIT) via PRM800K", or check.
- **s3.2 pairing:** DEER reads `data/gsm8k/test.jsonl` (1,319 rows, `problem`/`answer`). Say "DEER input generated from `openai/gsm8k@740312a` test; items paired by row index; T2 asserts the question strings match".
- **s3.2 cut threshold:** `$54.50` vs `60/1.1 = $54.55`. Harmless, but say "`<= 60/1.1`".
- **s3.1:** "reruns only from the reserve or an unused residual row": the `$5` reserve cannot fund an arm (carried over from review 28).
- **s6.1:** E-ML starts at G1-C+4.4, but E3 uploads "at Seed 0 end" (+12.1). Upload `cgrpo/` at +4.4 (carried over).
- **s3.2:** LYNX partition (2) clause `g_cot < 0 AND U_cot < 0` is redundant, since `U_cot < 0` implies `g_cot < 0`. Harmless.
- **Power line:** the SE uses Bernoulli variance. That is right for greedy and conservative for `Ave@32`. Say so.
- **s2.1 / s2.2 personal identifiers:** the plan contains a Modal profile name and a local Windows user path. Keep `docs/` out of every public repo, or scrub.

**Text that can be cut without losing a pin or gate (about 2 KB):**
- s6.1: the second definition of `S_C`/`G1-C`/`S_L`/`G1-L` ("**S_C = G0 end; ...**") and "Clock times are void ..." (about 300 B).
- s9: the table repeats s3.1, s6.3 and s7 hard stops. Keep only the rows with a unique recovery action (about 800 B).
- s7: hard stops (2), (3) and (5) restate s3.1, s6.3 and s7 rules verbatim (about 400 B).
- s3.3: the org-card quote and the Lane L history (about 250 B).
- s1.2: the stretch gate text duplicates s6/s7. Keep the names and the order only (about 300 B).

---

## 5. Verified claims

| Claim (PLAN v28) | Source checked | Result |
|---|---|---|
| Eq. 10-12, `delta = 1-c`, "higher `c` more conservative" | arXiv HTML 2512.05325 Sec. 3.4 (math alt-text) | Correct as quoted; direction conflict (M1) |
| Prose "set collapses to `{1}`" is Sec. 3.4 | same | **No**: Sec. 5.2 and Figs. 4, 6, 7 captions |
| Table 2 R1-1.5B GSM8K T=0: LYNX 0.90 78.70% (-54.8% tok), DEER 69.14% (-59.1%), CoT 75.97% | same | Correct; parity gap 4.3 pp |
| App. B: 13,000 max; MLP `[256,64]` GELU; Adam 1e-3, wd 1e-4; class-weighted BCE; early stop; 400+200 per category | same | Correct; no split, patience, batch or epochs given |
| Paper prompt; token accounting | same, Sec. 4.1, 4.2, App. E.1 | Prompt quoted (M2); DEER = CoT + final answer (S2) |
| Upstream class-conditional set, `(n+1)` quantile | `lynx/utils.py`, `calibrate_conformal.py` @ `e62c6c2` (read-only) | As described in M1 |
| DEER `bash-vllm-deer.sh`: MATH, 0.95, `avg1`, ratio 0.6, 16000; no GSM8K script | GitHub API @ `c9dd19fb` | Correct (R1-14B) |
| DEER argparse: points 1, judge 10, prob-check 20, 16384, temp 0.0; think cap `int(max_len*ratio)` | `vllm-deer.py` 164-179, 275 | Correct |
| DEER commented temperature "line 432" | `vllm-deer.py` | **Line 434** |
| DEER system prompt; `too_long` | lines 225, 280, 390, 641 | System message; set twice (S1) |
| DEER lock: `vllm==0.6.1` + `transformers==4.45.2` + antlr 4.7.2 + latex2sympy2 1.9.1 | `uv pip compile` Py 3.11 linux | Resolves (torch 2.4.0, tokenizers 0.20.3, sympy 1.14.0) |
| Grader in LYNX venv | `uv pip compile` vllm 0.34.0 + latex2sympy2 | Resolves (antlr 4.7.2, transformers 5.22.2) |
| DEER grader imports | `utils/grader.py` | Needs `parser.py`, `math_normalization.py`, `latex2sympy2`; bare excepts (S3) |
| C-GRPO pins + `trackio==0.46.0` resolve | `uv pip compile` Py 3.10, cu121 | Resolves (hub 1.33.0) |
| Upstream defaults: model key 3b, n_train 4000, n_cal 400, T 0.7/top_p 0.9, `k_values` (2..16), `K_MAX=64`, `--n-rollouts` 4, partial credit 0.1 | `config.py`, `eval_pareto.py`, `run_train_baseline.py`, `train.py` 875-876 @ `dd4af76` | Correct (asserts needed, as planned) |
| PyPI: vllm 0.34.0 (Py >=3.11, torch 2.14.0, transformers >=5.16.1,<5.23); vllm 0.6.1 torch 2.4.0; modal 1.7.0 Py >=3.11 (Dec 1); gradio 6.33.0; trackio 0.46.0; harbor 0.28.0 Py >=3.12; latex2sympy2 1.9.1 needs antlr 4.7.2 | PyPI JSON | Correct. "1.7 drops Py 3.10 Function images" not checked (only the client floor is visible) |
| HF SHAs: gsm8k `740312a`, hendrycks_math `21a5633` (MIT), MATH-500 `6e4ed1a` (no licence tag), R1-1.5B `ad9f0ae` (MIT), Qwen2.5-7B `a09a354`; `competition_math` disabled | HF API | Correct; add inline (M2) |
| Modal H100 `$0.001192/s`, A100-80GB `$0.000747/s`, Starter 10 GPU concurrency | modal.com/pricing | `$4.29/h`, `$2.69/h`; correct |
| Preemption "restart it on the same input"; Environment budgets Team/Enterprise; spend-limit semantics; maximum budget depends on prior charges | Modal guides (preemption, budgets) | Correct; S5 |
| docs/08 lines 33, 159, 161, 162, 165, 166, 176, 261, 339; docs/02 66, 71, 197, 582, 604, 609, 632; deadline | repo files | Match, except docs/02 582 contradicts the box-test expectation (nit) |
| Arithmetic: W1 `$14.50`/`$109.50`; W2 `$5.51`/`$45.51`; core `$155.01`; arms `$16.30`/`$50.19`; minimal `$33.63`; full-rest `$50.30`; S1 18.42 h = `$79.02`; gates 5.36 GPU-h; speedup 36.28/13.35 = 2.72x; Lor 5.375 node-h, `$290`; human 13.75 h; 35% probe scale | recomputed (python) | All correct |
| Power: paired SE 1.49 pp (`p=.57`, `rho=.4`); 51.6% / 94.9%; n=400 19.5% / 50.9% | recomputed (NormalDist) | Correct |

---

## 6. Recommendation

C-GRPO is ready: its protocol, pins, verdict rule, power statement and budget all check out against upstream code and recomputation. It should not wait. Start the C-GRPO runner and run G0 at the user's first slot.

LYNX must not be pre-registered as written. The v28 "prose reading" with a correct-cue-only threshold is literally the Eq. 12 rule it calls an ablation. A higher `c` then exits more, and partition (1) turns the verdict INCONCLUSIVE before any data exists. The upstream class-conditional set is not reliably monotone either.

Pin the label-0 exclusion threshold (`p` above the finite-sample `c`-quantile of incorrect-cue scores). It is monotone by construction and carries a real guarantee, `P(exit | incorrect cue) <= 1-c`. Keep the other two rules as `$0` ablations, and put numbers on every "ours" value (M2). Both changes are a few hundred bytes and cost no compute, but they cannot be made after the pre-reg push.

Then fold the cap-limited rule into the partition (S1), disclose DEER token accounting (S2), and pin the hidden-state and grader paths (S3). With M1 and M2 fixed, the plan would score about 6-7.
