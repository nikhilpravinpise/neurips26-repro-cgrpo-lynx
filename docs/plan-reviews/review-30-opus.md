# Plan Review 30 (Opus, independent reviewer)

**Target:** `docs/PLAN.md` v29. **Date:** Mon 2026-12-07, about 01:20 IST.
**State:** still no runner code. `git log --all -- '*.py'` is empty, and the worktree holds only `README.md` and `docs/`.
**Method:** primary sources were re-checked this round (section 5); earlier reviewers' claims were not reused.
**Bytes:** the working copy is 45,127 B because of CRLF line endings (312 CR bytes). The LF blob in the index is 44,815 B. There is one control byte, 0x08 (M2).

---

## 1. Scores

| # | Criterion | Score | Justification |
|---|---|---:|---|
| a | Science protocol and verdict rules | 6 | C-GRPO is sound. The LYNX exit rule is now monotone and its bound has the right form. Open: the population contradicts the rule (M1), the DEER thinking cap is asymmetric (S2), and the `c*` grid assumes the paper's `c` (S5). |
| b | Pre-registration completeness | 5 | The prompt pin is corrupt (M2). Unpinned: forced exit, cue token, hidden-state path, subset order (S4), and the quantile formula (M1). |
| c | Compute and budget realism | 7 | All sums recompute. Modal's maximum budget may fall below the core caps (S6). |
| d | Schedule and critical path vs gates | 7 | G1-C is `S_C + 1.5` everywhere. The "13.4 h" figure is stale (nit). |
| e | Reproducibility and pins | 6 | SHAs verified and locks resolve. The grader silently loses `parse_latex` (S3). Hidden-state path unpinned (S4). |
| f | Licensing and data handling | 7 | Zero-copy LYNX handling is good. MATH-500 has no licence tag; the E3 card needs the base model's Apache-2.0 notice (nits). |
| g | Disclosure of deviations and scale | 6 | The s10 list omits the exit-rule reading and its limits (S1). The token-accounting citation is partly wrong (nit). |
| h | Internal consistency | 5 | Population vs rule (M1). The "13.4 h" figure is stale. Twelve review-29 nits are still open. |
| i | Feasibility vs the deadline | 6 | The MVP fits if runners start Monday. Full-rest needs G1-L by about Tue 04:00 IST, so expect it to be cut. |
| j | Clarity for an implementer | 5 | Line 81 is one 3.3 KB bullet. Two implementers would build different forced-exit, cue and quantile code (M1, S4). |

**Overall = min = 5.**

---

## 2. MUST-FIX

### M1. s3.2: the threshold population contradicts the exit rule, and the quantile is not exact

- **Claim (s3.2):** "threshold population = correct cues only; ... exit at cue `e` iff `p(x,e)` is above the finite-sample `c`-quantile of incorrect-cue probe scores". s4.1 records "population" in each run, and T7 asserts it.
- **What is wrong:**
  - The rule thresholds on label-0 cues. The population pin names correct cues, which is the paper's Eq. 10 population used by the literal Eq. 12 ablation. The public pre-reg would freeze both statements, and T7 would assert the wrong one.
  - "Finite-sample quantile" admits three readings: `np.quantile(c)`, the `ceil((m0+1)c)`-th order statistic, or upstream's version clamped to `m0`.
  - Strict vs non-strict `>` is unstated. Sigmoid outputs saturate (Fig. 4 `p ~ 1.00`, Fig. 7 `p ~ 0.999`), so ties at `tau` can silently stop exits at high `c`.
- **Evidence:**
  - Paper Sec. 3.4, Eq. 10-11: the population is `{s_j : y_j = 1}`.
  - Upstream `lynx/utils.py` @ `e62c6c2` (read-only) defines `conformal_quantile` as the `ceil((n+1)(1-delta))`-th order statistic, clamped to `n`. In `predictive_set_binary`, label 0 is in the set iff `p <= q_neg`.
- **Fix (about 300 B):**
  - Population = incorrect calibration cues (`y = 0`), `m0` of them.
  - `tau_c` = the `k`-th smallest label-0 probe **logit**, with `k = ceil((m0+1)c)`; `tau_c = +inf` if `k > m0`.
  - Exit at the first cue whose logit is `> tau_c`.
  - Add a T3 synthetic test of the formula, of monotonicity in `c`, and of a simulated `P(exit | y=0) <= 1-c`.
  - Make the s4.1 record name the population used by the primary rule and by each ablation.

### M2. s3.2: the pre-registered `zst` prompt contains a backspace byte

- **Claim:** "question plus `Please reason step by step, and put your final answer within oxed{}.`"
- **What is wrong:**
  - The file bytes are `within \x08oxed{}`: a `\b` became ASCII 0x08.
  - T7 asserts this pin, so the public pre-reg and any runner that copies it would carry the corrupt string. Response-29's "0 non-ASCII bytes" check cannot see control bytes.
  - The question-instruction separator is also unpinned.
  - The plan does not say whether the chat template is applied. At `ad9f0ae` the template ends with `<|Assistant|><think>\n` when `add_generation_prompt` is true.
- **Evidence:** a Python byte read of PLAN.md, and a control-byte count (one 0x08). DEER `vllm-deer.py` line 225 has `\\boxed{}`. Checked R1-1.5B `tokenizer_config.json` @ `ad9f0ae`.
- **Fix (about 120 B):**
  - Restore `\boxed{}`.
  - Pin: user message = `{question}` + `\n` + instruction; no system message; template @ `ad9f0ae` with `add_generation_prompt=True`; identical for all three systems.
  - Make T8 fail on any byte `< 0x20` other than LF or CR.

### M3. Size: over 45,000 B as measured, and the fixes add bytes

- **What is wrong:**
  - Under the strict 45,000 B reading, which response-29 uses, the working copy is 127 B over and the LF blob is 185 B under.
  - M1, M2 and the should-fix items add about 1 KB. The file is about 4.8 KB over the ~40 KB guidance.
- **Fix:** cut at least 2.5 KB net, measured on the LF blob. No pin or gate is lost:
  - s6.1 line 146: the second S_C, G1-C, S_L and G1-L definitions and the void-clock sentence (~330 B).
  - s9 table: keep only the `H200` row and the Lor row (~550 B).
  - s7 hard stops (2), (3) and (5) (~400 B).
  - s1.2 stretch gate text (~300 B).
  - s3.3 org-card quote (~250 B).
  - s6.1 speedup bullet (~200 B).
  - s5 trace column, which overlaps s6.6 (~300 B).
  - Split s3.2 line 81 into labelled sub-bullets and drop its duplicate "identical for all three" (~400 B).

---

## 3. SHOULD-FIX

### S1. s3.2, E5, s10: the guarantee is right but under-conditioned, and the disclosure list omits it

- **Claim:** "so `P(exit | incorrect cue) <= 1-c`". This is correct as a per-cue bound, marginal over the calibration draw, given M1's order statistic, and it is honestly labelled "our pinned reading". It omits four things:
  1. It needs the test cue to be exchangeable with the label-0 calibration cues. Cues cluster within rollouts, and the shift from MATH at T=0.6 to GSM8K at T=0 breaks exchangeability, so on GSM8K the bound is nominal. The paper's limitations paragraph says the same of its own guarantee.
  2. It is not the paper's guarantee, `Pr[y=1 | exit] >= 1-delta` (Sec. 3.4). `P(wrong | exit)` depends on the base rate of incorrect cues, which Sec. 3.3 says dominate early cues.
  3. It is per cue, not per trace. With up to 25 sequential tests, `P(exit at some incorrect cue)` can approach `25(1-c)`.
  4. The rule equals the label-0 half of upstream's `predictive_set_binary`. Its provenance is therefore partly code-side, which should be stated beside "not clean-room".
- **Fix (about 350 B):**
  - Put these points in s3.2 and in the E5 "does NOT promise" panel.
  - Add "LYNX exit-rule reading and its guarantee" to the s10 list.
  - Report the `$0` empirical check: the share of GSM8K `y=0` cues with logit `> tau_c`, against `1-c`.

### S2. s3.2: DEER's thinking cap is 7,800 tokens against a matched 13,000, and the cap-limited rule is outside the partition

- **Evidence:**
  - Paper Sec. 4.2 uses "matched prompts, decoding settings, and maximum CoT length (13,000 tokens)".
  - `vllm-deer.py` line 275 sets the thinking cap to `int(max_len * think_ratio)`, which is 7,800 with the plan's flags.
  - Truncation lowers DEER's accuracy and inflates `g_deer`, which biases the verdict toward VERIFIED.
  - "VERIFIED is not asserted" names no class. CoT `too_long` is undefined. DEER sets `too_long` at line 390 (thinking limit) and at line 641.
- **Fix:** choose before the G1-L push:
  - **(a)** `--max_generated_tokens 21667 --think_ratio 0.6`, which gives a thinking cap of 13,000. Line 203 then sets `max_model_len = max_len + 8000`, so DEER's total budget exceeds 13,000. Disclose this; post-think answers are short and are counted.
  - **(b)** Keep 7,800 and put the rule in partition (3) as "AND NOT cap-limited, else INCONCLUSIVE". Cap-limited means: in more than 2% of items, DEER hit the line-390 limit and CoT thought for more than 7,800 tokens.

### S3. s3.2, T2: the grader degrades silently under the pinned antlr

- **Evidence (run this round):**
  - With `sympy==1.14.0` and `antlr4-python3-runtime==4.7.2`, the versions both locks resolve to, `parse_latex(r'\frac{1}{2}')` raises `ImportError ... version 4.11`. `latex2sympy` works.
  - DEER `utils/math_normalization.py` `check_sympy_equivalence` catches the error and falls back to string equality.
  - `utils/grader.py` `symbolic_equal` tries `parse_latex` first. `grader.py` has 13 bare `except:` and imports `.parser` and `.math_normalization`, so three files are needed.
- **Impact:**
  - On GSM8K integers the effect is small, and it is the same for all three systems.
  - On **MATH forced-exit labels**, which train the probe and set the thresholds, LaTeX-equivalent answers can be mislabelled. The plan does not say which grader labels them.
- **Fix:**
  - Vendor the three files @ `c9dd19fb` with the MIT notice.
  - State that the same grader labels the MATH forced exits.
  - Reword T2 "no bare-except fallback" as "20 fixture pairs (`\frac{1}{2}` vs `0.5`, `1,000` vs `1000`, `\dfrac`, `x=3` vs `3`) give the expected result".
  - Disclose that `parse_latex` is unavailable.

### S4. s3.2: label-defining pins are missing, and they freeze at G1-L

- **Forced exit:**
  - Suffix `</think> Final Answer: \boxed{` (paper Sec. 3.2).
  - The prefix ends before the cue token.
  - Greedy decoding; set the maximum answer tokens and the stop condition.
- **Cue detection:** case-insensitive whole-word match. State which token of a multi-token cue carries the feature; the paper takes the hidden state "at token `t_{i,e}`".
- **Features:** HF re-forward of the saved ids. Pin the dtype. Say that vLLM is not the feature path.
- **Subset order:** "seed 0" alone does not guarantee the strict-subset property. Pin the assignment, e.g. a per-category `random.Random(0)` shuffle of `train`: first 140 train and next 70 calib; full tier first 400 and next 200.
- **Validation split:** say whether the 20% split is grouped by problem. A cue-level split leaks rollouts.
- **Fix:** one sub-bullet, about 400 B.

### S5. s3.2: the `c*` grid assumes the paper's `c`

- **What is wrong:**
  - Our rule drops upstream's label-1 condition, so at any `c` it exits at least as often. Savings at `c=0.90` may sit above 54.8%.
  - The grid `{0.95, 0.90, 0.80}` (paper savings 39.5, 54.8 and 66.2%) can then miss 50-60% and give INCONCLUSIVE on a technicality.
- **Fix:**
  - Pre-register a fallback: `c` in `0.80..0.99` in steps of 0.01; take the savings closest to 54.8% within 50-60%.
  - Select on savings only. Savings use no labels.
  - Keep the monotonicity clause as a bug check.

### S6. s6.2 step 1: Modal's maximum budget can fall below the *core* caps

- **Evidence:** the budgets guide says "The maximum budget you can set depends on prior successful charges".
- **What is wrong:** v29 handles this only for the residual. A budget below 1.1 x the core caps would kill Seed 0 before its ledger writes `INCONCLUSIVE`.
- **Fix:** "If the maximum < 1.1 x core caps, leave the budget unset; the `$0` spend limit and the ledger are the stop; log it."

### S7. s6.3 Go/No-Go: the backstops have no trigger condition

- **Claim:** "past Tue Dec 8 12:00 use the `300+300` calib backstop ... past Wed Dec 9 12:00 `P2` is `INCONCLUSIVE`". The text does not say what must be unfinished for each to fire.
- **Fix:** "if minimal `train-calib-eval` has not started by Tue 12:00 ...; if no `P2` verdict JSON exists by Wed 12:00 ...".

---

## 4. Nits

- **s6.1:** "`13.4 h` from S_C" should be 13.6 h (1.5 + 12.1). The speedup becomes 2.67x, so "~2.7x" still holds.
- **s3.2:** "literal Eq. 12 rises with `c`" should be "literal Eq. 12's exit rate rises with `c`".
- **s3.2 token accounting:** Sec. 4.2's principle counts "speculative branches or trial answers". Only App. E.1 counts DEER as CoT + final answer. Cite our rule as following the Sec. 4.2 principle.
- **s3.2 activation:** App. B says GELU `[256, 64]`; Sec. 3.3 Eq. 7-8 say one ReLU layer. Cite both.
- **s3.2 eval cap:** the 25-event cap biases savings down (Fig. 7 exits at cue 24). Report the share of GSM8K traces with more than 25 cues, and the logits past cue 25 (`$0`).
- **s6.2 step 1:** remove the stray " ;".
- **E3 card:** state the base model's Apache-2.0 licence (Hub tag checked).
- **Lor L2:** `1x L4` for `$15` cannot rebuild 12.5 A100-h of work. State that it re-runs from the E7 features.
- **s6.4 step 1:** Starter keeps logs for 1 day (pricing page), so live `-f > logs/` capture is mandatory.
- **Carried from review 29, still open:**
  - "`T1-T10`" by Dec 11, though T10 is the G5 gate.
  - The s7 residual re-run wording.
  - Lane M needs W1 >= core + `$10`.
  - G0 (c): docs/02 line 582 says Maritime VMs need a card or trial, so expect the box test to fail.
  - MATH-500 has no licence tag.
  - Pair DEER rows with `gsm8k@740312a` by index and assert in T2 that the questions match.
  - `$54.50` vs `60/1.1`.
  - The `$5` reserve cannot fund an arm.
  - Upload `cgrpo/` at G1-C + 4.4 for E-ML.
  - The redundant `g_cot < 0` clause.
  - The Bernoulli SE is conservative for `Ave@32`.
  - The `eval_pareto.py` patch must set `temperature` and `top_p` at lines 236 and 305; lines 289-305 also sample `K_MAX` on the cal set.
- **s2.1 / s2.2:** a personal Modal profile name and a local user path. Keep `docs/` out of public repos, or scrub it.

---

## 5. Verified claims

| Claim (PLAN v29) | Source checked | Result |
|---|---|---|
| Eq. 10-12, `delta = 1-c`, higher `c` more conservative; set-collapse in Sec. 5.2 | arXiv HTML 2512.05325, Sec. 3.4, 5.2 and Fig. 4, 6, 7 | Correct. Literal Eq. 12 exits more as `c` rises |
| New rule: `P(exit \| incorrect cue) <= 1-c`, our reading | conformal argument; Sec. 3.4; upstream `utils.py` (read-only) | Correct per cue and marginal; not the paper's `P(y=1 \| exit)`. Equals upstream's label-0 half (S1). Upstream licence still 404; HEAD `e62c6c2` |
| Table 2, T=0: LYNX 0.90 78.70% (-54.8%), DEER 69.14% (-59.1%), CoT 75.97% | Table 2 | Correct; grid 0.97-0.70 |
| App. B probe and 13,000 cap; 400+200 per category at T=0.6 | App. B, Sec. 4.1 | Correct. Sec. 3.3 says ReLU. 35% = 1,470 / 4,200 |
| Token accounting "(Sec. 4.2, App. E.1)" | Sec. 4.2, App. E.1 | Partly. Sec. 4.2 includes trial answers and matches CoT length at 13,000 (S2) |
| Forced-exit construction | Sec. 3.2 | `</think> Final Answer: \boxed{`, prefix before the cue. Not pinned (S4) |
| DEER script and argparse values; lines 225, 275, 390, 434, 641 | `bash-vllm-deer.sh`, `vllm-deer.py` @ `c9dd19fb` | Correct. Default `think_ratio` 0.9; line 203 `max_len+8000`; no GSM8K script |
| Grader = `utils/grader.py` | `utils/` @ `c9dd19fb` | Also needs `parser.py` and `math_normalization.py`; 13 bare excepts |
| Grader in the LYNX venv | local venv: sympy 1.14.0, antlr 4.7.2, latex2sympy2 1.9.1 | `parse_latex` raises ImportError, silently (S3) |
| Locks resolve | `uv pip compile`, linux x86_64 | LYNX: torch 2.14.0, transformers 5.22.2. DEER: torch 2.4.0, transformers 4.45.2. C-GRPO core subset: torch 2.5.1, transformers 5.1.0, trackio 0.46.0 (upstream `requirements.txt` not included) |
| PyPI pins | PyPI JSON | modal 1.7.0 Py >= 3.11; vllm 0.34.0 torch==2.14.0, transformers <5.23; vllm 0.6.1 torch 2.4.0; gradio 6.33.0, trackio 0.46.0, harbor 0.28.0 (Py >= 3.12); latex2sympy2 needs antlr 4.7.2. Correct |
| Hub SHAs and licences | HF API | `ad9f0ae` (MIT, 28 layers, template appends `<think>\n`), gsm8k `740312a` (MIT), hendrycks_math `21a5633` (MIT), MATH-500 `6e4ed1a` (no tag), Qwen2.5-7B `a09a354` (Apache-2.0); `competition_math` disabled. Correct |
| Upstream C-GRPO @ `dd4af76`, DEER @ `c9dd19fb`, both MIT | gh api | Correct; both are HEAD |
| C-GRPO defaults; eval samples at `cfg` T/top_p | `config.py`; `eval_pareto.py` 35, 236, 305 | Correct |
| Modal `$4.29/h` H100, `$2.69/h` A100-80GB; Starter 10 GPUs | modal.com/pricing | Correct. Logs kept 1 day |
| Preemption restarts on the same input; budget maximum; Environment budgets need Team | Modal guides | Correct (S6) |
| docs/08, docs/02, docs/00 cited lines; deadline | repo files | Match. Line 582 implies the box test fails |
| Caps, sums, GPU-h, S1, Lor, human hours | python | All correct. The critical path is 13.6 h, not 13.4 |
| Power: SE 1.49 pp; 52 / 95%; n=400 20 / 51% | NormalDist | Correct |

---

## 6. Recommendation

Start the C-GRPO runner and G0 now. Its protocol, pins, verdict rule, power and budget all re-check against upstream code, pricing and recomputation, and nothing here touches it. After 30 rounds there is still no runner code, so the review loop is now the main schedule risk.

v29 fixed review-29's central LYNX problem. The exit rule is monotone in `c` and carries a correct per-cue bound, honestly labelled as our reading. But the pre-reg cannot be pushed as written:
- the population pin contradicts the rule (M1);
- the prompt contains a backspace byte (M2);
- the forced-exit, cue, feature and subset choices are still open (S4).

These are `$0` byte-level edits. Land them, with the M3 cuts, alongside the runner work and before the G1-L push, not as another round. Decide S2 and S5 in the same edit.

Expect LYNX full-rest to be cut. With M1-M3 fixed, the plan would score about 7.
