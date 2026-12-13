# Paper-only specification: LYNX re-implementation

Source paper: arXiv 2512.05325, "LYNX: Learning Dynamic Exits for Confidence-Controlled Reasoning" (v1, 5 Dec 2025).
This spec is derived only from the paper text and from the protocol pins of our reproduction plan. Where the paper
does not define a choice and the plan pins one, or where we had to choose, the item is marked **(ours)**. Where the
paper is ambiguous or self-inconsistent, the item is listed in section 12 (ambiguity register). Section numbers
quoted as "Sec. N" or "App. X" are the paper's; "Eq. N" are the paper's equation numbers.

A reader should be able to implement the pipeline from this file alone. No upstream source code was consulted.

## 1. What is being reproduced

LYNX is an inference-time early-exit method for reasoning models. During chain-of-thought generation, at naturally
occurring "cue" words (Sec. 3.1, Eq. 2: hmm, wait, alternatively) a small probe reads the model's hidden state; a
conformally calibrated threshold on the probe score decides whether to stop thinking and force a short final answer
(Sec. 3.4, Alg. 1 in App. A). The probe is trained once on Hendrycks MATH rollouts with labels obtained by forced exits
(Sec. 3.2) and reused unchanged on other benchmarks (Sec. 4.1).

Claim under test (our pre-registered reading of Table 2, GSM8K, DeepSeek-R1-Distill-Qwen-1.5B, T = 0.0): at the matched
operating point `c*` LYNX is at least 3.0 percentage points (pp) more accurate than DEER (a rival early-exit method)
and not worse than vanilla CoT. Paper reference values at c = 0.90: LYNX 78.70% accuracy, 792.24 mean tokens
(-54.8% vs baseline 1751.23 tokens); DEER 69.14%; CoT 75.97% (n = 1,319).

## 2. Fixed setup

| Item | Value |
|---|---|
| Model | `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B`, revision `ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562`, 28 layers, hidden size 1536 |
| Precision | bf16 for generation and for the feature re-forward |
| GSM8K (eval, 1,319 test items) | `openai/gsm8k` config `main`, split `test`, revision `740312add88f781978c0658806c59bc2815b9866` |
| MATH (probe data) | `EleutherAI/hendrycks_math`, train split of the 7 category configs, revision `21a5633873b6a120296cce3e2df9d5550074f4a3` |
| MATH-500 (full run only) | `HuggingFaceH4/MATH-500`, revision `6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be` |
| GPU | 1 x A100-80GB (the paper used different hardware, App. B; irrelevant to the protocol) |
| Prompt `zst` | a single user message `<question> Please reason step by step, and put your final answer within \boxed{}.` (one space between question and instruction), rendered with the model's chat template and `add_generation_prompt=True`; the template suffix (which ends the prompt inside the thinking block) is kept. No system message. Identical for LYNX, DEER and CoT. (ours; the paper says only "reason step by step, put the final answer in \boxed{}", Sec. 4.1) |
| Decoding | MATH rollouts: temperature 0.6, top-p 1.0 (ours; top-p not stated), one rollout per problem (Sec. 3.2, Sec. 4.1). GSM8K evaluation: greedy (T = 0.0, Sec. 4.1 "main results") |
| Thinking cap | 12,740 generated tokens; total cap 13,000 tokens (thinking + answer). The paper states a 13,000-token maximum CoT length for all methods (Sec. 4.2, App. B); the 12,740/260 split is DEER's code convention (ours) |
| Natural end | Thinking ends at a natural `</think>` (used as a stop string and not kept) or at the 12,740 cap. In both cases the text `\n</think>\n\n` is appended and the answer is decoded freely to EOS inside the 13,000 total (no answer prompt). (ours, from DEER's code) |
| Answer extraction and grading | the last `\boxed{...}` (brace matched) of the part of the saved text after the last `</think>` (the whole text if there is none), the same scope for all three systems, so a box inside the thinking never counts; no last-number fallback; equivalence by DEER's `utils/grader.py` (MIT, `math_equal` after `strip_string`) with `latex2sympy2==1.9.1` and `antlr4-python3-runtime==4.7.2`, vendored with a published diff that removes `parse_latex` and `parse_expr` from `symbolic_equal._parse`. The same grader grades all three systems from saved text. The paper says only "rule-based extractor" and "task-specific normalization" (Sec. 3.2, Sec. 4.1) |

## 3. Cues (Sec. 3.1, Eq. 2-3)

Paper: "We treat these as natural decision points and define a small set of cue token types
S = {"hmm", "wait", "alternatively"}" (Eq. 2) and "E(x) = { e in {1..T} : t_e in S }" (Eq. 3). "These cue positions are the
only places where LYNX considers early exit."

Operational definition (ours; the paper's Eq. 3 is token-level and does not say how words map to tokens):

1. Decode the generated thinking tokens one token at a time and concatenate the pieces to obtain the thinking text.
2. A cue is every case-insensitive whole-word match of `hmm`, `wait` or `alternatively` in that text (regex word
   boundaries; so "Hmm," and "WAIT..." match, while "await", "waiting", "hmmm" do not).
3. The cue's token is the generated token whose character span contains the first character of the match. Its index
   `e` (0-based among thinking tokens) is the cue position.
4. **Events:** only the first 25 cues of each rollout are used, in order of appearance, both when building probe data and
   when replaying the policy on GSM8K (ours; the paper does not cap the number of cues). If a rollout has fewer than 25
   cues, all are used.
5. Online whole-word confirmation needs the character after the word. The cost rule (section 9) therefore charges the
   token that contains the character right after the cue word (the "lookahead token"), or all thinking tokens if the
   word ends the text (ours).

## 4. Supervision by forced exits (Sec. 3.2, Eq. 4)

Paper: for each cue e of rollout i, "Let pref_i(e) denote the prompt consisting of x_i and the generated tokens up to
(but not including) t_{i,e}. We append the model's native answer cue (e.g., `</think> Final Answer: \boxed{`) and let the
base model generate a short answer-only continuation ... label y_i(e) = 1[ parse(a_hat_i(e)) = a*_i ]" (Eq. 4).
Algorithm 1 line 8 repeats "tokens up to t_{e-1}"; line 12 builds the feature "from hidden states at e".

Both statements are used exactly as written: **the forced-exit prefix excludes the cue token; the feature is the hidden
state AT the cue token.** (The feature is available online because the cue token has already been generated and
processed when the decision is made.)

Operational definition:

- Forced exit prompt (token ids) = prompt ids + thinking ids `[0, e)` + ids of the string `</think> Final Answer: \boxed{`
  (one space after `</think>`, tokenised separately and concatenated as ids, never re-tokenised together with the prefix).
  The `</think>` in the string is the model's single special token.
- Generate greedily (temperature 0), at most 32 new tokens (ours). Take the text after `\boxed{`; the answer is the content
  up to the brace that returns the brace depth to zero. If no such brace occurs within the 32 tokens the answer is
  "unclosed" and the label is 0 (ours). The tokens counted for the generation are those up to and including the closing
  brace (or all 32 when unclosed) (ours).
- Label = 1 iff the answer, wrapped back as `\boxed{answer}`, is equivalent to the gold answer under the grader of
  section 2. MATH gold = last `\boxed{}` of the reference solution; GSM8K gold = text after the last `####` with commas
  removed.
- Dataset: each cue event gives a row (problem id, event index, feature, label). Probe training and calibration use
  disjoint **problems** (section 6).

## 5. Probe (Sec. 3.3, Eq. 5-9; App. B)

Input (Eq. 5): z = [h_l1(e) || h_l2(e) || h_L(e)] with "two middle layers and the final layer". Layers are not given in
the paper; we use the output_hidden_states indices (9, 16, 28) (0-based; index 0 is the embedding output, 28 = the final
layer of the 28-layer model) (ours). Features come from a bf16 forward pass of the saved prompt+thinking ids (not
re-tokenised text), cast to fp32 (ours). Dimension 3 x 1536 = 4608. Because the model is causal, one forward pass over
the whole trace yields the same value at position e as the online value (up to numerics).

Architecture. The paper contradicts itself: Eq. 7-8 say "two-layer MLP with ReLU activations and a sigmoid output",
while App. B says "two-layer MLP with hidden dimensions [256, 64] and GELU activation". We implement App. B:
Linear(4608, 256) - GELU - Linear(256, 64) - GELU - Linear(64, 1); the output is a logit, `p = sigmoid(logit)`. A ReLU
variant (Eq. 7) is a $0 ablation, never the verdict.

Training (App. B): Adam, lr 1e-3, weight decay 1e-4, class-weighted binary cross-entropy, early stopping on a held-out
validation split of D_probe. Pinned remaining values (ours): 20% validation split, stratified and grouped by problem
(whole problems go to one side; problems are typed by "has any positive cue" and 20% of each type is held out), batch 64,
at most 50 epochs, patience 5 on the validation weighted loss, best-validation weights restored. Class weights follow
Eq. 9, computed on the 80% training part: w1 = n / (2 n1), w0 = n / (2 n0); the loss is the mean over a batch of
`w_y * bce(logit, y)` (the sum is divided by n, as in Eq. 9, not by the sum of weights). Features are z-scored with the
training-part mean and standard deviation (ours; the paper is silent). Three probe seeds (0, 1, 2) are trained; seed 0
decides the verdict, seeds 1 and 2 are reported.

## 6. Data subsets (Sec. 4.1)

Paper: Hendrycks MATH, seven categories, "we draw 400 training and 200 calibration problems per category (2,800 train,
1,400 calibration total)" for the 1.5B model; one rollout per problem at T = 0.6.

For each category, one permutation of the train-split row indices is drawn with a NumPy `default_rng([0, category_index])`
(seed 0; category order algebra, counting_and_probability, geometry, intermediate_algebra, number_theory, prealgebra,
precalculus) (ours):

- full train = `perm[:400]`, full calibration = `perm[400:600]`;
- **minimal** (the budget-limited run) = first 140 of full train and first 70 of full calibration per category
  (980 + 490 problems, 35% of the paper's scale; disclosed as reduced scale);
- **full-rest** = full minus minimal (260 + 130 per category). Minimal is a strict subset of full. A category with fewer
  than 600 train rows is an error. Items whose reference solution has no `\boxed{}` are skipped.

Item id = `<category>-train-<row index in the train split>`.

The subset draw seed is fixed at 0 and is independent of the run seed; the run seed (`--seed`) only seeds rollout sampling and the serving engine. Probe seeds are always 0, 1, 2.

## 7. Conformal exit rule (Sec. 3.4, Eq. 10-12) and our pinned reading

### 7.1 What the paper writes

"From the calibration subset D_cal ... we compute nonconformity scores for correctly answered cues (y_j = 1):
s_j = 1 - g_psi(z_j)" (Eq. 10); "q_delta = Quantile({s_j : y_j = 1}, 1 - delta)" (Eq. 11); "Exit at cue e iff
1 - p(x,e) <= q_delta" (Eq. 12), with c = 1 - delta. The guarantee is stated as "if (x_test, e_test) is exchangeable with
D_cal and we exit at e_test, then Pr[y(e_test) = 1] >= 1 - delta". Sec. 3.4 also says "higher c means more conservative
exits".

### 7.2 Why the literal rule is not used

Read literally, Eq. 10-12 calibrate on correct cues. The (1 - delta) = c quantile of 1 - p over correct cues grows with c,
so the exit condition `1 - p <= q` becomes easier to satisfy as c grows: the literal rule exits MORE when c is higher,
contradicting Sec. 3.4 and Sec. 5.1 ("c behaves monotonically, higher values yield more conservative exits"). The stated
guarantee `Pr[y = 1 | exit] >= 1 - delta` is also not what a split-conformal quantile on correct cues delivers. The literal
rule is kept as a $0 ablation (`literal_eq12`).

### 7.3 Pinned rule (ours)

Population = **incorrect** calibration cues. Let m0 be the number of calibration cue events with label 0 and let their
probe logits (pre-sigmoid, to avoid saturation ties) be sorted ascending as x_(1) <= ... <= x_(m0). For confidence c in the
paper's grid {0.97, 0.95, 0.90, 0.80, 0.70} (Sec. 3.4, Sec. 4.1):

    k = ceil((m0 + 1) * c)           (exact rational arithmetic; c is read as its decimal string)
    threshold = x_(k)  if k <= m0,   +infinity if k > m0 (including m0 = 0)
    exit at a cue iff logit > threshold   (strict)

Under exchangeability of a new incorrect cue with the calibration incorrect cues, P(exit | incorrect cue) <= 1 - c per cue
(not per trace). It is not the paper's `Pr[y = 1 | exit] >= 1 - delta` statement. The thresholds are computed once on
MATH calibration cues and applied unchanged on GSM8K (the paper's deployment, Sec. 3.4 "practical considerations"), so
the bound is only nominal after the MATH-to-GSM8K shift; the runner reports the empirical GSM8K rate for diagnosis.
At T = 0 the policy exits at the FIRST event (in cue order) whose logit exceeds the threshold, and never exits otherwise.

### 7.4 Section 5.2 "predictive set collapses to {1}"

Sec. 5.2 describes exiting "when the conformal predictive set collapses to {1}", which needs a class-0 threshold that
Eq. 10-12 do not define. Ablation `class_conditional` (ours): q1 = c-quantile of 1 - p over correct calibration cues;
q0 = c-quantile of p over incorrect calibration cues; exit iff 1 - p <= q1 and p > q0.

## 8. Evaluation protocol (Sec. 4.1-4.2, App. E.1)

Three systems on GSM8K test (1,319 items), all with prompt `zst`, one tokenizer (the model's), thinking cap 12,740 and
total cap 13,000:

1. **CoT baseline**: greedy generation with the natural-end rule of section 2.
2. **LYNX**: at T = 0 the LYNX trajectory is identical to the CoT trajectory up to the exit cue, so the policy is evaluated
   as a **replay**: take the greedy CoT trace, compute probe logits at its first 25 cue events, find the first event
   exceeding the threshold for each c, force the answer there (section 4 procedure), and grade. Items with no exit take
   the CoT row unchanged. All c in the grid are evaluated. An independent online implementation (token-by-token decoding,
   probe on the cue token's hidden state, decision as soon as the whole-word boundary is known) is used to verify the
   replay on 20 items: at least 19 must have the same exit event and consumed-token count.
3. **DEER** (`iie-ycx/DEER` commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b`, MIT), run with its own script and settings:
   `--threshold 0.95 --policy avg1 --points 1 --max_judge_steps 10 --prob_check_max_tokens 20 --max_generated_tokens 13000
   --temperature 0.0`, with its system prompt replaced by `zst` and its trial answers logged, through a published patch.
   **Primary arm = total-cap matched**: `--think_ratio 0.98` (12,740 thinking + 260 answer tokens = 13,000 total, the same
   total as CoT and LYNX; the paper matches the cap at 13,000, Sec. 4.2). Secondary arm = repo setting `--think_ratio 0.6`
   (7,800 thinking tokens), reported but not used by the verdict. DEER's trial answer call samples at vLLM's default
   temperature unless patched; the patch makes it greedy (ours, disclosed).

Metrics (Sec. 4.1): pass@1 accuracy and mean generated tokens per item; savings vs CoT = 100 * (1 - mean tokens / mean CoT
tokens) in pp. The paper's Delta-Tokens (Sec. 4.1) is the same ratio.

## 9. Token counting (Sec. 4.2 and App. E.1) - one rule for all three systems (ours)

Paper Sec. 4.2: "For LYNX and DEER this coincides with visible tokens, as our policy never induces extra generations"
versus App. E.1: "LYNX: Total tokens including pre-exit CoT + short answer-only rollout at the exit cue" and "DEER: Total
tokens in CoT + final answer". These are not consistent for DEER (which does induce trial answers). We count every token
the system processes as generated or inserted, with the model tokenizer:

- CoT: thinking tokens + tokens of the inserted `\n</think>\n\n` + generated answer tokens.
- LYNX exit at event e: thinking tokens through the lookahead token (section 3, item 5) + tokens of the inserted answer cue
  `</think> Final Answer: \boxed{` + forced-answer tokens through the closing brace. No exit: identical to CoT.
- DEER: tokens of its saved response text (thinking including its appended continuation words and inserted
  `\n</think>\n\n`, plus the final answer) + for each logged trial answer, the tokens of its answer prompt
  (`\n**Final Answer**\n\boxed`) plus its generated trial tokens.

`too_long` = the saved final text has no `\boxed{}` answer (computed from saved text for all three systems). DEER rows
flagged as errors (for example context overflow) count as wrong.

## 10. Verdict rule (pre-registered)

All gaps and savings in pp; comparisons use values rounded to 9 decimals; interval ends are inclusive where stated.

- **Matched c\***: c = 0.90 if its savings vs CoT lie in [50, 60] %; otherwise the c in {0.97, 0.95, 0.90, 0.80, 0.70} with
  savings in [50, 60] % closest to 54.8 % (ties: larger c); otherwise none. Savings use no accuracy labels.
- At c\*: g_deer = acc(LYNX) - acc(DEER primary), g_cot = acc(LYNX) - acc(CoT), each with a paired bootstrap 95% percentile
  interval [L, U] over items (B = 10,000 resamples, NumPy `default_rng(0)`, n = 1,319) (B and seed ours).
- Rules, in order, first match wins:
  1. INCONCLUSIVE if any of: no c\*; the DEER or CoT arm failed; |savings(LYNX) - savings(DEER)| > 10 pp (exactly 10 passes);
     savings not nonincreasing as c increases over the grid (ties allowed); the DEER primary arm's too_long rate exceeds
     CoT's by more than 5 pp; the cap-matched DEER arm was not run; the c grid was not fully evaluated.
  2. FALSIFIED if U_deer < 3.0 or (g_cot < 0 and U_cot < 0).
  3. VERIFIED iff g_deer >= 3.0 and L_deer > 0 and not (g_cot < 0 and U_cot < 0).
  4. INCONCLUSIVE otherwise.

## 11. Cost and run bookkeeping (not part of the method)

A GPU-seconds ledger kept on a persistent volume charges wall time at the A100-80GB cap rate of $2.69 per hour plus CPU and
memory metering, shared across restarts of a run id (at most 3 attempts); stages stop when the cap is reached
(smoke $3.50, minimal $40.00, full-rest $59.00) and the run is reported INCONCLUSIVE. Every results JSON records the
protocol values actually used (model and data revisions, prompt, caps, temperatures, cue set, layers, probe settings,
population and exit rule, c grid, subset sizes, seeds, grader, workspace label (`--workspace W1-W4`, never a profile name) and lock hashes read at run time).

## 12. Ambiguity register

| # | Topic | Paper says | Choice |
|---|---|---|---|
| 1 | Calibration population and direction | Eq. 10-12: correct cues, `1 - p <= q`; higher c is "more conservative" (Sec. 3.4, 5.1) | Literal rule exits more at higher c. Pinned rule: incorrect-cue logits, k-th order statistic, strict (section 7.3). Literal rule = ablation |
| 2 | Guarantee | Pr[y = 1 given exit] >= 1 - delta | Replaced by P(exit given incorrect cue) <= 1 - c per cue under exchangeability; nominal on GSM8K only |
| 3 | Probe activation / depth | Eq. 7: ReLU, two-layer; App. B: [256, 64] GELU | GELU, three linear maps; ReLU = ablation |
| 4 | Middle layers | "two middle layers and the final layer" | output_hidden_states indices 9, 16, 28 (ours) |
| 5 | Prefix vs feature position | prefix excludes t_e (Sec. 3.2, Alg. 1 line 8); feature at t_e (Alg. 1 line 12) | Both, as written |
| 6 | Cue matching | token-level `t_e in S` (Eq. 3) | Whole-word, case-insensitive on decoded text; token containing the first character; lookahead cost |
| 7 | Number of cue events per rollout | not stated | First 25, for builds and replay (ours) |
| 8 | Feature normalisation | not stated | z-score with training-part statistics (ours) |
| 9 | Validation split, patience, batch, epochs, stopping metric | "early stopping on a held-out validation split" | 20% problem-grouped stratified, patience 5, batch 64, 50 epochs, weighted validation loss, best weights restored (ours) |
| 10 | Class weights | Eq. 9 on D_probe | Computed on the 80% training part (ours) |
| 11 | Forced-answer length and stop | "short answer-only continuation" | Greedy, 32 tokens, parse at the closing brace; unclosed = label 0 (ours) |
| 12 | Rollout top-p | not stated | 1.0 (ours) |
| 13 | Token accounting | Sec. 4.2 vs App. E.1 differ | One rule, section 9 (ours) |
| 14 | DEER cap | "maximum CoT length 13,000" for all methods | Primary DEER arm uses think_ratio 0.98 (12,740 + 260); repo setting 0.6 is secondary |
| 15 | Qualitative cap | Fig. 7 mentions a 16k limit; Sec. 4.2 and App. B say 13,000 | 13,000 total |
| 16 | Hardware | App. B: "RTX A6000 (Blackwell, 96GB)" | Irrelevant to the protocol; A100-80GB used |
| 17 | Grader | "rule-based extractor", "task-specific normalization" | DEER grader with `latex2sympy2` 1.9.1 / antlr 4.7.2 and the published diff, for all systems |
| 18 | Calibration vs deployment shift | probe and thresholds trained at T = 0.6 on MATH, evaluated at T = 0.0 on GSM8K (Sec. 4.1) | As written; reported empirical exit rate on incorrect GSM8K cues |
| 19 | Set-collapse wording | Sec. 5.2 needs a class-0 threshold | Ablation `class_conditional` (section 7.4) |
| 20 | Bootstrap | not in the paper | B = 10,000, seed 0, percentile interval (ours) |

## 13. Artifacts expected from a run

- Per probe seed: probe weights with feature mean and std, calibration logits and labels, thresholds, m0 and k per c.
- GSM8K: base CoT rows (text, ids, correctness, tokens), per-cue event table with probe logits and forced-answer labels
  for every saved event, per-item arms for CoT, DEER (cap-matched and repo setting) and LYNX at every c.
- `results.json` with the protocol record, accuracy and savings by seed and c, DEER summaries, and the verdict with reasons;
  `verify_replay.json` with the online-vs-replay agreement.
