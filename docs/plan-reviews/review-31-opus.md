# Plan Review 31 (Opus, independent reviewer)

**Target:** `docs/PLAN.md` v30. **Date:** Mon 2026-12-07.
**State:** still no runner code. `git log --all -- '*.py'` is empty, and the worktree holds only `README.md` and `docs/`.
**Method:** section 5 claims were re-checked this round against primary sources or recomputed in Python.

**Size:**
- The v30 working copy is 45,234 B with CRLF line endings and 44,923 B with LF.
- `core.autocrlf=true`, so the committed blob will be 44,923 B: 77 B under 45,000. The CRLF reading is over.
- Both readings are about 4.9 KB over the ~40 KB guidance.
- Checks: 0 control bytes, 0 non-ASCII bytes.

---

## 1. Scores

| # | Criterion | Score | Justification |
|---|---|---:|---|
| a | Science protocol and verdict rules | 5 | C-GRPO is sound and its power is recomputed. The LYNX exit rule is now exact, and its per-cue bound holds (simulated). But the LYNX partition does not say which of the two DEER arms defines `g_deer` (M1), and the `c*` grid may miss the band (S1). |
| b | Pre-registration completeness | 5 | The forced-exit, cue, feature, chat-template and separator pins are still open (M2), yet these define the probe labels that freeze at the public G1-L push. The DEER arm is unnamed (M1). |
| c | Compute and budget realism | 7 | All caps, sums and GPU-h recompute. The cap-matched DEER arm is not budgeted (S7). A Modal maximum budget below the core caps is still unhandled (S5). |
| d | Schedule and critical path vs gates | 5 | The gate-relative design is right. The absolute LYNX backstops have no trigger condition, and with no code on Monday they are now likely to bind (M3). |
| e | Reproducibility and pins | 6 | All 8 SHAs match their HEAD or tag. The grader patch is underspecified (S2). The chat template is unpinned (M2). |
| f | Licensing and data handling | 7 | Zero-copy LYNX handling is good. Open: the 3-file DEER grader vendoring with its MIT notice (S2), MATH-500's missing licence tag, and the E3 Apache-2.0 notice (nits). |
| g | Disclosure of deviations and scale | 6 | The s10 list omits the exit-rule reading, the two DEER caps, the line-434 patch, the code-derived layer indices and the trial-answer counting (S4). |
| h | Internal consistency | 6 | Five risk IDs dangle. There is an orphan label and an unbalanced parenthesis. Response-30's "S6 already in v29" claim is wrong (S5). |
| i | Feasibility vs the deadline | 6 | The MVP fits if both runners start today. Full-rest needs G1-L by Tue 04:00 IST: effectively dead. |
| j | Clarity for an implementer | 5 | Line 81 is one 4,015 B bullet; DEER arm, forced exit and backstops are ambiguous. |

**Overall = min = 5.**

---

## 2. MUST-FIX

### M1. s3.2: two DEER arms, but the partition names neither, and the cap-limited rules sit outside it

- **Claim:** "the DEER arm of the verdict is also run cap-matched (`--think_ratio 1.0`, thinking cap 13,000) inside the `deer-eval` budget; if that projection does not fit at T2, `VERIFIED` is labelled cap-limited and not asserted." Also: "If DEER's `too_long` rate exceeds CoT's by more than 5 pp, DEER is labelled cap-limited and `VERIFIED` is not asserted."
- **What is wrong:**
  1. Partition items (1)-(3) use `g_deer`, `L_deer`, `U_deer` and the 10 pp savings-parity clause, but never say which arm feeds them: the repo-recommended 0.6 arm (7,800-token thinking cap) or the cap-matched arm. Nothing says what happens if the two arms disagree. This is a forking path in a public pre-registration.
  2. "Not asserted" names no class, and neither cap-limited rule appears in the four-way partition. CoT `too_long` is still undefined (open since review 30 S2).
  3. The paper's own baseline matches "maximum CoT length (13,000 tokens)" (Sec. 4.2, text line 343). The cap-matched arm is therefore the paper-faithful one, yet the plan treats it as the add-on.
- **Evidence:**
  - All flags exist in `vllm-deer.py` @ `c9dd19fb` argparse: `--think_ratio` (float, default 0.9), `--points`, `--max_judge_steps`, `--prob_check_max_tokens`, `--max_generated_tokens`/`--max-len`, `--temperature`.
  - Line 275 sets `think_limit_tokens = int(max_len * think_ratio)`.
  - At ratio 1.0, line 634 switches to the answer at `>= limit - 50`. Lines 455-466 then give the answer `max_len - thinking` tokens (0 to 50). When that is `<= 0`, the row ends in `error` state with "Skipped answer generation", carries no `\boxed`, and is still written (line 687). This roughly matches CoT's hard truncation at 13,000.
- **Minimal fix (about 300 B):**
  - "`g_deer`, `L_deer`, `U_deer` and the parity clause use the cap-matched arm (`--max_generated_tokens 13000 --think_ratio 1.0`). The 0.6 arm is secondary and always reported."
  - Add to (3): "AND the cap-matched arm ran, else (4)."
  - Define `too_long` for CoT as "hit 13,000 without `</think>`", or drop the 5 pp rule, which is redundant once the arms are cap-matched.
  - State that `error` rows are graded wrong, keep their tokens, and are kept.

### M2. s3.2: label-defining LYNX pins are still open, and they freeze at the public G1-L push

- **Claim:** response-30 S4 says the forced-exit suffix, decoding, and hidden-state path are "not pinned yet; to add at the next round or at G0". On M2 it says the chat template is "left as a T2 check (not yet pinned)".
- **What is wrong:**
  - These choices define the probe's training labels and features. s6.2 step 7 pushes "the s3.2 protocol pins" publicly before G1-L, and T7 asserts the pins from the results JSON. A pin that does not exist can be neither pushed nor asserted.
  - At T=0, the prompt bytes and the template change every output, and the separator is unpinned.
- **Evidence:**
  - Paper Sec. 3.2 (text lines 258-259): the prefix runs "up to (but not including) `t_{i,e}`", followed by `</think> Final Answer: \boxed{`.
  - The paper's examples use capital "Hmm".
  - docs/09 s2.3 says the code locates cues by token ids.
  - DEER line 225 uses the same instruction string, but as a system message.
- **Minimal fix (about 350 B), one sub-bullet:**
  - Forced exit: prefix before the cue token, then `</think> Final Answer: \boxed{`, greedy, at most `N` tokens, stop at the matching `}`, graded by the s3.2 grader.
  - Cue match: case-insensitive whole word; the feature is read at the first sub-token.
  - Features: HF re-forward of the saved ids in bf16 at `ad9f0ae`; vLLM is not the feature path.
  - Prompt: `{question}\n{instruction}` as the user message; template @ `ad9f0ae` with `add_generation_prompt=True`.

### M3. s6.3 Go/No-Go: the absolute LYNX backstops have no trigger, and they now bind

- **Claim:** "past Tue Dec 8 12:00 use the `300+300` backstop ...; past Wed Dec 9 12:00 `P2` is `INCONCLUSIVE`". Open since review 30 S7; response-30 left it "for the next round".
- **What is wrong:**
  - The schedule is gate-relative, but these two cutoffs are absolute.
  - On Monday there is no LYNX runner, which is ~9 agent-h of work. A G1-L around Tue 09:00-10:00 is therefore plausible.
  - Read literally, the Tue 12:00 cutoff would cut the MVP minimal build to 300+300 while it is mid-run and about 1 h from done. "Past" does not say what must be unfinished.
- **Minimal fix (about 200 B):**
  - "If minimal `build-math` has not finished by Tue 12:00, `train-calib-eval` uses the first 300+300 completed items and minimal continues as a disclosed re-run if time allows."
  - "If no `P2` verdict JSON exists by Wed 12:00, ..."
  - Or re-base both cutoffs on G1-L.

### M4. Size: zero headroom, and M1-M3 add about 850 B

- **What is wrong:**
  - The LF blob has 77 B of headroom and the CRLF working copy is 234 B over.
  - Every fix above adds bytes, and the file is about 4.9 KB over the 40 KB guidance.
- **Cuts with no pin or gate lost, measured in LF bytes this round:**
  - s9, the whole section (782 B; net about 715 B). Its rows restate s3.1, s7 and s8, but the `H200` row's gates are unique. Move "each run asserts H100 at startup; abort if queued > 30 min; billing report every 2 h" into hard stop (1).
  - s7 hard stops (2), (3) and (5) (376 B). They duplicate s3.1, s7 and s6.3.
  - s5 "Trace capture" column (net about 350 B). Move its capture commands and fallbacks (trace buttons, slug grep, `logs/agy-review.md`, `lor session inspect`) into s6.6 step 1.
  - Line 146: the void-clock sentence and the second S_C/G1-C/S_L/G1-L definitions (163 B).
  - s3.2: drop one of "identical for LYNX, DEER and CoT" and "One grader grades all three systems from saved text", but not both (about 55 B). Also split line 81 into labelled sub-bullets.
  - s3.3 org-card quote and R-WF-01 (about 110 B). The orphan "**Why packed:**" (16 B).
- **Total:** about 1.8 KB; LF blob about 44.0 KB after M1-M3.

---

## 3. SHOULD-FIX

### S1. s3.2: the `c*` grid can miss 50-60% under our rule (review 30 S5, still open)

- **Claim:** "`c=0.90` if savings vs CoT are in `50-60%`; else one `c` in `{0.95, 0.90, 0.80}` in `50-60%`; else `INCONCLUSIVE`."
- **What is wrong:**
  - Our rule is the label-0 half of upstream's set rule, so at a given `c` it exits at least as often as the code that produced Table 2.
  - Table 2 savings are 39.5%, 54.8% and 66.2% at c = 0.95, 0.90 and 0.80 (verified).
  - If our curve shifts by about 10 pp, no grid point lands in 50-60%, and the result is INCONCLUSIVE on a technicality.
- **Fix:** pre-register a fallback: `c` in `0.80..0.99`, step 0.01, taking the savings closest to 54.8% inside 50-60%.
  - Savings use no GSM8K labels, so this adds no forking on accuracy.
  - Thresholds are a `$0` recompute from the saved logits.

### S2. s3.2, T2: "parse_latex is not used" needs a published patch, and T2's wording cannot pass as written

- **Claim:** "`sympy` `parse_latex` is not used"; "`T2` asserts a 20-item fixture set parses through `latex2sympy2` with no string-equality fallback".
- **Evidence:**
  - `utils/grader.py` @ `c9dd19fb` imports `parse_latex` (line 18). It imports `.parser` and `.math_normalization`.
  - `symbolic_equal._parse` (line 359) tries `[parse_latex, parse_expr, latex2sympy]` behind bare excepts. `parse_expr` therefore runs **before** `latex2sympy2`, and "parses through latex2sympy2" is not literally what happens.
  - DEER `requirements.txt` pins `sympy==1.12` and `antlr4-python3-runtime==4.11.1`. The latter conflicts with `latex2sympy2==1.9.1` (needs 4.7.2, PyPI). That conflict is confirmed.
- **Fix:**
  - Vendor `grader.py`, `parser.py` and `math_normalization.py` with the MIT notice.
  - Publish a diff that drops `parse_latex` from `_parse`, and pin the grading venv's `sympy`.
  - State that GSM8K gold is the text after `####`.
  - State that the same grader labels the MATH forced exits, which train the probe.
  - Reword T2 as "20 fixture pairs give the expected equal or unequal results".

### S3. s3.2: the DEER temperature wording conflates a default with a patch

- **Claim:** "`--temperature 0.0` (patched to match DEER's commented-out line 434; disclosed)".
- **What is wrong:**
  - `--temperature 0.0` is already DEER's argparse default (line 175).
  - The real change is uncommenting line 434, the prob-check `SamplingParams`. vLLM v0.6.1 `SamplingParams.temperature` defaults to `1.0` (line 124), so upstream DEER samples its trial answer at T=1.
  - The patched DEER is therefore not quite the "authors' public implementation" (Sec. 4.2), and the direction of the effect is unknown.
- **Fix:**
  - "Patch line 434 so that the prob check uses greedy decoding (upstream samples it at vLLM's default T=1.0); disclosed."

### S4. s10: the disclosure list omits v30's new deviations

- **Claim:** "`REPORT.md` discloses every s3 deviation (...)". The list names none of the items below.
- **Evidence:** paper text line 343 (token rule); docs/09 lines 52-53 (layer indices from code).
- **Fix (about 150 B).** Add:
  - the exit-rule reading and its per-cue, nominal guarantee;
  - the two DEER arms and their caps;
  - the line-434 greedy patch;
  - the layer indices (9, 16), which are code-derived because the paper gives none (docs/09 line 52-53, s2.5 item 4);
  - the grader patch;
  - trial-answer token counting. Paper Sec. 4.2 says that "for LYNX and DEER this coincides with visible tokens", so our DEER savings will read lower than the paper's. Report both counts.

### S5. s6.2 step 1: the Modal maximum budget can fall below the *core* caps (review 30 S6, wrongly marked done)

- **What is wrong:**
  - The text re-runs only the residual on "the allowed amount".
  - If Modal caps W1's budget below 1.1 x `$109.50`, the workspace budget kills Seed 0 before the ledger writes `INCONCLUSIVE`.
- **Fix (about 90 B):** "If the maximum is below 1.1 x core caps, leave the budget unset; the `$0` spend limit and the ledger are the stop; log it."

### S6. T3: the exit-rule test checks only `k > m0`

- **Claim:** "LYNX exit-rule quantile on synthetic logits (`k > m0` never exits)".
- **Evidence:** float `math.ceil` matched exact `Fraction` arithmetic for `m0 <= 20,000` at the grid `c` values (checked).
- **Fix:**
  - Compute `k` with integer or `Fraction` arithmetic anyway, so that a future `c` cannot introduce an off-by-one.
  - Assert monotonicity in `c`.
  - Assert a simulated `P(exit | y=0)` within MC error of `(m0+1-k)/(m0+1)`.

### S7. s6.1, T2, s7: the cap-matched DEER arm has no row, no time and no test

- **Claim:** "run cap-matched ... inside the `deer-eval` budget"; T2 "20 DEER".
- **What is wrong:**
  - `deer-eval` is still 1.0 A100-h, the minimal total is still 12.5 A100-h, and T2 says "20 DEER" without naming an arm.
  - If the arm is unbudgeted, the plan's own "does not fit" clause fires and VERIFIED becomes unassertable by construction.
  - Throughput is not the risk (CoT mean 1,751 tokens; DEER is batched).
  - Minimal's `$40` cap has about `$6.4` of headroom over 12.5 A100-h.
- **Fix:**
  - "`deer-eval` runs both arms in one container, <= 1.5 A100-h; minimal 13.0 A100-h, cap unchanged."
  - "T2: 10 items per arm."

---

## 4. Nits

1. Dangling risk IDs: R-WF-01 (s3.3), R-BUD-01/02, R-WSP-01 and R-LAN (s9) are not in docs/13 (gone if s9 is cut).
2. s3.2 cites docs/09 line 224 for 25 events, but that line proposes 40. Say "ours (docs/09 line 224 proposed 40)".
3. s7 line 264: orphan "**Why packed:**" label.
4. s6.2 step 1: stray " ;".
5. s4.3: unbalanced parenthesis after "`torch==2.4.0`;".
6. s3.2: "(disclosed); The paper's" has a capital after a semicolon.
7. s3.2: "literal Eq. 12 rises with `c`" should be "literal Eq. 12's exit rate rises with `c`" (Eq. 11-12, verified).
8. s1.3 cites a "13 h slot (s6.1)", but s6.1 has no 13 h slot. The s6.1 "~41 h serial" residual figure is not derivable: rows A-D are exclusive, and Seed 1 plus full-rest is 37.1 h.
9. T4-A and T4-B: 0.35 H100-h x `$4.29` = `$1.5015`, against a `$1.50` cap. Use 0.349 h or a `$1.51` cap.
10. T8: add the control-byte check (any byte `< 0x20` other than LF or CR) that review 30 M2 asked for. Without it the 0x08 regression can recur.
11. DEER line 186 overwrites `--max-model-len`; exception-path rows lack `too_long`.
12. Carried from review 30:
    - s1.2 says "`T1-T10`" by Dec 11, though T10 is the G5 gate.
    - The redundant `g_cot < 0` (since `U_cot < 0` implies it).
    - MATH-500 has no licence tag (HF API, confirmed).
    - The E3 card needs the Qwen2.5 Apache-2.0 notice.
    - Lane M needs W1 >= core + `$10`.
    - Pair DEER rows with `gsm8k@740312a` by index, and assert in T2 that the questions match.
13. s2.1 and s2.2 contain a personal Modal profile name and a local user path. Keep `docs/` out of every public repo, or scrub it, before T8.

---

## 5. Verified claims (this round)

| Claim (PLAN v30) | Source checked | Result |
|---|---|---|
| Exit rule `k = ceil((m0+1)c)`, strict, `+inf` if `k > m0`; `P(exit \| incorrect cue) <= 1-c` | Order-statistic argument plus Monte Carlo (m0 = 9, 50, 500; c = 0.8, 0.9, 0.95; 40k trials) | **Correct.** Exact rate `(m0+1-k)/(m0+1)`; MC matched (for example 0.0976 vs 0.0980). Strict `>` is conservative under ties (0.035 at c=0.9 with rounded scores). Float ceil matched exact for `m0 <= 20,000` |
| Paper Eq. 10-12: correct-cue population, `1-p <= q`, `Pr[y=1 \| exit] >= 1-delta`; grid 0.97-0.70 | arXiv HTML 2512.05325, Sec. 3.4, Alg. 1 | Correct. The literal rule's exit rate rises with `c` |
| Table 2 GSM8K, R1-1.5B, T=0: CoT 75.97%, DEER 69.14% (-59.1%), LYNX 0.90 78.70% (-54.8%); 0.95 -39.5%; 0.80 -66.2% | Table 2 | Correct. CoT mean 1,751.23 tokens |
| 13,000-token matched cap; token rule counts trial answers | Sec. 4.2 | Correct. The paper also says the DEER count "coincides with visible tokens" (S4) |
| Forced-exit construction | Sec. 3.2 | `</think> Final Answer: \boxed{`, prefix before the cue. Not pinned in the plan (M2) |
| Probe `[256, 64]` GELU, Adam 1e-3, wd 1e-4, class-weighted BCE, early stopping | App. B; Sec. 3.3 says ReLU | Correct as cited |
| 400+200 per category, T=0.6; cue set {hmm, wait, alternatively} | Sec. 4.1, Sec. 3.1 | Correct. 1,470 / 4,200 = 35% |
| Layer indices (9, 16, 28) | Paper; docs/09 lines 52-53 | Code-derived. The paper gives no indices (S4) |
| DEER flags: `--threshold 0.95 --think_ratio 0.6 --policy avg1`, script 16000, argparse 16384; `--points`, `--max_judge_steps 10`, `--prob_check_max_tokens 20`, `--temperature`; line 434 commented | `bash-vllm-deer.sh`, `vllm-deer.py` @ `c9dd19fb` | Correct. Temperature default is already 0.0. Line 275 sets the thinking cap. Lines 455-466 and 634 govern the answer budget at ratio 1.0 (M1) |
| DEER prob check samples at T=1 upstream | vLLM v0.6.1 `sampling_params.py` line 124 | `temperature: float = 1.0` (S3) |
| DEER `requirements.txt` antlr conflict | DEER `requirements.txt`; PyPI `latex2sympy2` 1.9.1 | antlr 4.11.1 vs `==4.7.2`: conflict confirmed. DEER pins `sympy==1.12` |
| Grader is `utils/grader.py` only; `parse_latex` unused | `utils/grader.py` @ `c9dd19fb` | Imports `parse_latex`, `.parser` and `.math_normalization`. `_parse` order is `parse_latex, parse_expr, latex2sympy` (S2) |
| HEAD SHAs: CGRPO `dd4af76`, DEER `c9dd19fb`, LYNX `e62c6c2`; LYNX has no licence | `gh api` commits; `/license` | All match HEAD. LYNX licence 404 |
| Hub SHAs and licences | HF API | R1-1.5B `ad9f0ae` (MIT); Qwen2.5-7B-Instruct `a09a354` (Apache-2.0); gsm8k `740312a` (MIT); hendrycks_math `21a5633` (MIT); MATH-500 `6e4ed1a` (no tag). All match |
| PyPI pins | PyPI JSON | modal 1.7.0 latest, Py >= 3.11; 1.6.0 Py >= 3.10. vllm 0.34.0: torch==2.14.0, transformers >=5.16.1,<5.23. vllm 0.6.1: torch==2.4.0. gradio 6.33.0, trackio 0.46.0, harbor 0.28.0 (Py >= 3.12) exist. Correct |
| H100 `$4.29/h`, A100-80GB `$2.69/h`; Starter 10 GPU concurrency | modal.com/pricing | `$0.001192/s` and `$0.000747/s`; "250 containers + 10 GPU concurrency". Correct |
| Caps and sums: W1 `$109.50`, W2 `$45.51`, core `$155.01`; GPU-h to `$`; Lor `5.37` node-h | Python | All correct except nit 9 (`$1.5015`) |
| Power: paired SE 1.49 pp; 52% / 95%; n=400 20% / 51% | Python NormalDist | Correct (0.520, 0.951, 0.197, 0.513) |
| Cited docs/08, docs/02, docs/00, docs/09 lines | Repo files | Match, except docs/09 line 224 (nit 2) |
| Modal preemption and budget guides | Modal docs | Not re-checked (review 30) |

---

## 6. Recommendation

Start the C-GRPO runner and G0 today: nothing here touches C-GRPO, whose pins, verdict rule, power, caps and SHAs all re-check.

v30 fixed review 30's central LYNX defect: the exit rule is now exact, and its per-cue guarantee is verified by simulation.

The LYNX pre-registration still cannot be pushed as written:
- it does not say which DEER arm decides the verdict (M1);
- the forced-exit, cue, feature and prompt pins that define the probe labels are still open (M2);
- the Tue/Wed backstops would misfire under the slipped, gate-relative schedule (M3).

All are `$0` text edits. Land them with the M4 cuts and S1-S7, alongside the LYNX runner spec and before the G1-L push, not as another round. With M1-M4 fixed, the plan would score about 7. Expect LYNX full-rest to be cut.
