# Plan Review 32 (Opus, independent reviewer)

**Target:** `docs/PLAN.md` v31. **Date:** Mon 2026-12-07.
**State:** still no runner code (`git log --all -- '*.py'` is empty; the worktree holds `README.md` and `docs/` only).
**Method:** section 6 claims re-checked against DEER @ `c9dd19fb` (`gh api`), the arXiv HTML, HF API, PyPI JSON and Modal docs; arithmetic in Python.

**Size:** 45,285 B CRLF; 44,986 B LF (response-31 said ~44,970). 14 B under 45,000 (about 1.1 KB if 45 KB = 46,080 B); ~5 KB over the ~40 KB guidance. 0 non-ASCII bytes.

---

## 1. Scores

| # | Criterion | Score | Justification |
|---|---|---:|---|
| a | Science protocol and verdict rules | 5 | C-GRPO re-checks. LYNX: forced-exit pin does not match the DEER code it cites (M1); cap-matched DEER gets a 0-50 token answer budget, CoT and LYNX do not (M2). |
| b | Pre-registration completeness | 5 | Template and prompt pinned. Label exit, its tokens and stops, cue matching and feature path open or wrong (M1); two rules outside the partition (M3). |
| c | Compute and budget realism | 7 | Caps and sums recompute; the `$5` cap-matched arm is a "gate" with no time or GPU-h; expected column stale (S1). |
| d | Schedule and critical path vs gates | 5 | The backstop's trigger and its data source exclude each other (M4). "LYNX minimal done G1-L + 4.25 h" omits the cap-matched arm (S1). |
| e | Reproducibility and pins | 6 | All 8 SHAs and all PyPI pins match. The grader patch and the feature path remain open (S3, M1). |
| f | Licensing and data handling | 7 | Zero-copy LYNX handling is good. Still open: the 3-file DEER grader vendoring with its MIT notice, MATH-500's missing licence tag, and the E3 Apache-2.0 notice. |
| g | Disclosure of deviations and scale | 6 | The s10 list still omits the v30-v31 deviations (S4), and the s3.2 trial-answer disclosure misreads Sec. 4.2 (nit 17). |
| h | Internal consistency | 6 | s6.1 LYNX row: 5 jobs, 4 GPU-h values; stale expected costs (S1); most review 31 nits remain. |
| i | Feasibility vs deadline | 6 | MVP fits if both runners start today. Full-rest needs G1-L by Tue 04:00 IST: unlikely. |
| j | Clarity for an implementer | 5 | Line 81 is one 4,538 B bullet; its forced-exit clause cannot be implemented as written (M1). |

**Overall = min = 5.**

---

## 2. MUST-FIX

### M1. s3.2: the forced-exit pin is attributed to DEER's code, but DEER does not do it, and the label-defining exit is still unpinned

- **Claim:** "**forced exit** (DEER's code, all systems): at `</think>` or the thinking cap, append `\n</think>\n\n` and the answer prompt `\n**Final Answer**\n\boxed`". Response-31 M2 is marked "Accepted".
- **What is wrong:**
  1. **The cited DEER code does not do this.** `vllm-deer.py` @ `c9dd19fb` appends only `\n</think>\n\n` at both the cap (line 445) and a natural `</think>` (line 449), where `#+ answer_prompt_str` is commented out. It then generates a free answer until EOS with `max_tokens = max_len - thinking` (lines 455-478). `answer_prompt_str` is used only in the prob check (line 415, with no `</think>`) and in answer forcing (line 486), which needs `--af 1` (default 0, line 165). The combined string appears nowhere in DEER.
  2. **Unpatched DEER breaks "identical for all systems".** CoT and LYNX would get a forced `\boxed` answer while DEER gets a free answer. That changes the token counts, the parity clause and accuracy. Applying the pin to DEER would need another published patch, which is not listed.
  3. **The label-defining exit is still unpinned.** The probe's training labels come from the cue-level exit, which the pin does not mention. The paper (Sec. 3.2, Alg. 1 line 8) cuts the prefix "up to (but not including)" the cue token and appends `</think> Final Answer: \boxed{`. The plan claims "paper side primary" but adopts a different string without labelling it as a deviation. It also does not say whether the cue token is excluded. It pins no max tokens and no stop strings for the short answer: DEER's prob check uses 20 tokens plus a `}` stop list (lines 179 and 269), and its final answer runs until EOS.
  4. **Cue match and features are still ambiguous:**
     - "First whole-word occurrence in the decoded text" can be read as one cue per trace, against the paper's "all cue positions" `E_i`.
     - Case handling (`hmm` vs the paper's "Hmm") and the sub-token read are unstated.
     - The feature path is unstated: an HF re-forward or vLLM. The dtype before the fp32 cast is also unstated; response-31 left bf16 open.
  5. **The pins are needed before T2, not at G1-L.** Response-31 decision 3 proposes landing open pins "at the G1-L pre-reg push". But T2, which gates G1-L, passes only if "JSON pins = pre-reg". The label pins must therefore be frozen before S_L.
- **Minimal fix (about 450 B; offset by the S5 cuts).** Replace the clause with four named pins, each giving string, max tokens and stop:
  - (a) **Label exit and LYNX exit:** the prefix ends before the cue token; append `</think> Final Answer: \boxed{` (paper string), greedy, at most 32 tokens, stop at the matching `}`.
  - (b) **Natural `</think>`, all three systems:** DEER's behaviour, which is `\n</think>\n\n` and then a free answer to EOS within the total cap.
  - (c) **Cap:** same as (b), with the remaining budget (see M2).
  - (d) **Cues and features:** every case-insensitive whole-word cue occurrence; feature read at the cue's first sub-token; HF re-forward of the saved ids at `ad9f0ae` in bf16, cast to fp32.

  Add "pins frozen before S_L" to s6.2 step 7.

### M2. s3.2: the cap-matched DEER arm gets 0-50 answer tokens, so the `too_long` rule can fire by construction

- **Claim:** "Primary DEER arm = cap-matched (`--think_ratio 1.0`, thinking cap 13,000)". "`too_long` = generation hits the cap with no boxed answer, for all three systems; if the primary arm's `too_long` rate exceeds CoT's by more than 5 pp, the verdict is `INCONCLUSIVE`."
- **What is wrong:**
  - At ratio 1.0, `think_limit_tokens = 13000` (line 275), and the prob check switches to the answer at `>= 12,950` (line 634).
  - The answer then gets `max_len - thinking` = 0-50 tokens (lines 455-459). At 0 the row becomes `error` with "Skipped answer generation" and no `\boxed` (lines 461-464).
  - Under the s3.2 pin, CoT and LYNX get a forced answer after a 13,000-token thinking cap, with no stated answer budget. CoT's `too_long` rate is then about 0, while every DEER item that loops is `too_long`.
  - The 5 pp rule can therefore fire because of how the cap is configured, not because of any property of the method. Response-31 also did not adopt review 31's "`error` rows graded wrong, tokens kept, rows kept".
  - Note: DEER's own `too_long` field (set at lines 390 and 641) means "hit the thinking cap", even when a boxed answer follows.
- **Minimal fix (about 250 B):** make 13,000 the **total** generated-token cap, answer included, for all three systems, with the same post-cap answer allowance for each. Two ways:
  - Run DEER with `--max_generated_tokens 13000 --think_ratio 1.0` and give CoT and LYNX the same rule: answer tokens = 13,000 - thinking.
  - Or set `A` = the forced-answer budget and run `--max_generated_tokens 13000+A --think_ratio 13000/(13000+A)`. Assert in T2 that `int()` yields exactly 13,000, since float rounding can give 12,999.

  In either case, state:
  - `too_long` is computed by our grader from saved text, not from DEER's field.
  - `error` rows are graded wrong, keep their tokens, and stay in the denominator.

### M3. s3.2: two verdict rules still sit outside the partition, with no precedence (review 31 M1, marked "Accepted")

- **Claim:** "if the primary arm's `too_long` rate exceeds CoT's by more than 5 pp, the verdict is `INCONCLUSIVE`"; "If the cap-matched run does not fit its budget at T2, `VERIFIED` is not asserted."
- **What is wrong:**
  - Neither rule is in partition items (1)-(4). It is unstated whether the `too_long` rule overrides (2) `FALSIFIED`.
  - "Not asserted" still names no class.
  - `g_deer` and `g_cot` are used but never defined, presumably as acc(LYNX) - acc(baseline) at `c*`.
- **Minimal fix (about 150 B):**
  - Move both conditions into (1), which is checked first: "... or the cap-matched arm did not run, or `too_long(DEER) - too_long(CoT) > 5 pp`".
  - Define `g_x = acc(LYNX, c*) - acc(x)` on the paired `n=1,319`.

### M4. s6.3 Go/No-Go: the backstop's trigger and its data source exclude each other (review 31 M3, marked "Accepted")

- **Claim:** "the `300+300` backstop (300 train + 300 calib items from minimal's shards; labelled reduced scale) starts at Tue Dec 8 12:00 only if minimal has no shards written, and runs alongside it".
- **What is wrong:**
  - If minimal has no shards written, there are no "minimal's shards" to draw from, so the backstop can never produce data.
  - If the cause is that G1-L has not happened, no LYNX job may launch anyway.
  - "Alongside" adds W2 GPU spend with no cap or ledger row.
  - The spec says neither per-category nor total; 300 is not divisible by 7.
  - Since minimal is a strict prefix design (same seed and item order), a separate backstop build duplicates work.
- **Minimal fix (about 200 B; net negative):** "If minimal `build-math` is unfinished at Tue Dec 8 12:00, `train-calib-eval` runs on the completed prefix of minimal's shards: at least 40 train + 20 calib items per category, labelled reduced scale. Minimal continues and supersedes it only if minimal finishes before Wed Dec 9 12:00." Delete the "alongside" backstop.

---

## 3. SHOULD-FIX

### S1. s6.1, s6.3, s7, T2: the cap-matched DEER arm (the primary verdict arm) is only half-integrated (review 31 S7, marked "Accepted")

- **What is wrong:**
  - **No time and no GPU-h.** The s6.1 LYNX row lists 5 jobs (`build-math`, `deer-eval`, `deer-eval-cm`, `cot-eval`, `train-calib-eval`) against 4 GPU-h values (`8.0; 1.0; 1.5; 2.0`) and 4 end times, so `deer-eval-cm` has neither. Run serially before `cot-eval` in one container, it pushes `cot-eval`, and with it "LYNX minimal done G1-L + 4.25 h", to about +4.6 h or later.
  - **Filed under "gates".** It is in the W2 "gates `$10.51`". Yet s6.3 gives "Gate cost (expected) LYNX `$3.3-4.3`", which plainly excludes it.
  - **Stale expected figures.** W2 expected `$34-38` is stale: 12.5 A100-h x `$2.69` = `$33.63`, plus gates `$3.3-4.3`, plus the arm (up to `$5`) is about `$37-43`. Modal core `~$121-141` does not sum either: `87+34 = 121`, `100+38 = 138`.
  - **T2 names no arm.** T2 still says "20 DEER", so "does not fit its budget at T2" cannot be evaluated for the cap-matched arm.
- **Fix (about 120 B):**
  - Move the arm into minimal ("`deer-eval-cm` 1.9 A100-h; minimal 14.4 A100-h; cap `$45`" or keep `$40` with the stated headroom), and give it a time slot.
  - T2: "10 items per DEER arm; project each".
  - Update W2 expected and the core total.

### S2. s3.2: the `c*` grid can miss the 50-60% band (review 31 S1, open decision)

Unchanged.
- Table 2 savings are 39.5%, 54.8% and 66.2% at c = 0.95, 0.90 and 0.80 (verified).
- Our label-0-only rule exits at least as often as upstream's set rule, so a shift of about 10 pp leaves no grid point in the band. The result would be INCONCLUSIVE on a technicality.
- Pre-register now (it costs `$0` and uses no accuracy labels): "else `c` in 0.80-0.99, step 0.01, savings closest to 54.8% inside the band."

### S3. s3.2, T2: the grader patch is still underspecified (review 31 S2, "Not changed")

Re-verified at `c9dd19fb`:
- `utils/grader.py` imports `parse_latex` (line 18), `.parser` and `.math_normalization` (lines 21-24).
- `symbolic_equal._parse` (line 359) tries `[parse_latex, parse_expr, latex2sympy]` behind bare excepts. `parse_expr` therefore runs before `latex2sympy2`, and T2's "parses through `latex2sympy2`" does not describe what actually happens.

Fix:
- Vendor the three files with the MIT notice, and publish a diff that drops `parse_latex` and `parse_expr` from `_parse`.
- Pin the grading venv's `sympy`.
- State that GSM8K gold is the text after `####`, and that the same grader labels the MATH forced exits.
- Reword T2 as "20 fixture pairs give the expected equal/unequal results".

### S4. s10: the disclosure list omits v30-v31 deviations (review 31 S4, "Not changed")

Add to the `REPORT.md` list (about 170 B):
- the exit-rule reading and its per-cue, nominal guarantee;
- the two DEER arms and their caps;
- the line-434 greedy patch;
- the DEER system-to-user prompt move;
- the forced-exit strings vs paper Sec. 3.2 (M1);
- the code-derived layers (9, 16);
- the grader patch;
- trial-answer token counting, reporting both counts.

### S5. Size: 14 B of headroom, and M1-M4 add about 900 B

Offsetting cuts with no lost pin or gate (LF bytes measured this round):
- s9 heading plus its one-line pointer (about 200 B). s3.1, s6.4, s7 and s8 already carry it.
- s6.1 "Speedup" bullet (147 B).
- s1.3 "Agent hours" line (164 B).
- s3.3 org-card quote (101 B).
- s7 hard stops (2), (3) and (5) (about 376 B; they restate s3.1, s6.3 and s7).
- The orphan "**Why packed:**" (16 B).

Total about 1.0 KB. Also split line 81 (4,538 B) into labelled sub-bullets: labels/decoding, DEER, grader, data/SHAs.

---

## 4. Nits

1. **T4-B and T1-W:** 0.35 H100-h x `$4.29` = `$1.5015`, but the caps are `$1.50`. Response-31 fixed only T4-A (`$1.51`).
2. **s3.2:** the citation "docs/09 line 224" for 25 events points to a line that proposes 40. Write "ours (docs/09 line 224 proposed 40)". Carried.
3. **s7:** the orphan "**Why packed:**" label is still there. Carried.
4. **s6.2 step 1:** stray "reserve) ;". Carried.
5. **s4.3:** unbalanced parenthesis after "`torch==2.4.0`;". Carried.
6. **s3.2:** "(disclosed); The paper's": capital after a semicolon. Carried.
7. **s3.2:** "literal Eq. 12 rises with `c`" should read "literal Eq. 12's exit rate rises with `c`". Carried.
8. **s1.3 and s6.1:** s1.3 cites a "13 h slot (s6.1)" that s6.1 does not contain. The "~41 h serial" residual figure cannot be derived, because rows A-D are exclusive. Carried.
9. **R-WF-01 (s3.3)** is not in docs/13. Carried.
10. **T8:** add the control-byte check (bytes `< 0x20` other than LF and CR). Carried.
11. **s1.2:** "MVP frozen Dec 11 passing `T1-T10`", but T10 is the G5 (Dec 12) gate. Carried.
12. **Licences:** MATH-500 has no licence tag (HF API, re-confirmed). The E3 card needs the Qwen2.5 Apache-2.0 notice. Carried.
13. **s7 Rule A:** it can fire with `R >= S1 + $60` even when no single workspace holds a row. The per-row fit check covers this, but the fallback (B or C?) is unstated.
14. **s6.1 Rule D row:** "4.4 each" is wall time, not GPU-h. One C-GRPO-only seed is 3.8 + 1.25 = 5.05 H100-h, about `$21.66`, so the expected cost is about `$43`, not `~$38`. The `$27.50` cap still holds (1.1 x = `$23.83`).
15. **s6.1:** the same eval workload is budgeted at 1.25 H100-h for the C-GRPO arm and 1.67 for the G=32 arm. Explain the difference (per-shard load overhead?) or equalise.
16. **s6.1 slip rule:** it says "three LYNX cutoffs" but lists one. **s6.3:** the "checks at G1-L + 9 h and + 33 h" have no pass/fail action.
17. **s3.2:** "The paper counts CoT plus final answer (Sec. 4.2, App. E.1)". Sec. 4.2 says it counts "trial answers" but that DEER's "coincides with visible tokens"; App. E.1 says "CoT + final answer". Cite App. E.1 alone, or quote both.
18. **s2.1 and s2.2:** they contain a personal Modal profile name and a local user path. Keep `docs/` out of every public repo, or scrub them before T8. Carried.

---

## 5. What response-31 claimed vs what v31 contains

- **Landed as claimed:** S3 (line-434 patch, verified), S5 (s6.2 step 1), S6 (T3).
- **Only partly landed:** M1 (arm named, rules outside the partition: M2, M3), M2 (forced exit misattributed: M1), M3 (backstop: M4), S7 (S1), T4-A (T4-B and T1-W: nit 1).

---

## 6. Verified claims (this round)

| Claim (PLAN v31) | Source checked | Result |
|---|---|---|
| DEER flags: `--threshold 0.95 --think_ratio 0.6 --policy avg1`, script 16000, argparse 16384; `--points`, `--max_judge_steps 10`, `--prob_check_max_tokens 20`, `--temperature 0.0` default | `bashes/bash-vllm-deer.sh`, `vllm-deer.py` lines 164-179 @ `c9dd19fb` | Correct |
| Line 434 `temperature` commented out; vLLM default T=1.0 | `vllm-deer.py` lines 432-437 | Correct (the vLLM default was verified in review 31) |
| `--think_ratio 1.0` gives a 13,000 thinking cap | line 275 `int(max_len * think_ratio)` | Correct. But the answer budget is then 0-50 tokens (lines 455-466, 634) (M2) |
| Forced exit "DEER's code": `\n</think>\n\n` + `\n**Final Answer**\n\boxed` | lines 445, 449, 415, 486 | **Wrong.** The forced exit appends `\n</think>\n\n` only; the answer prompt is used in the prob check and with `--af 1` (M1) |
| DEER template: system message with the same instruction, `add_generation_prompt=True` | lines 225, 279-283 | Correct. The plan moves it to a user message (disclose, S4) |
| R1-Distill template suffix and layers | HF `tokenizer_config.json`, `config.json` @ `ad9f0ae` | Generation prompt opens the think block; 28 layers, hidden 1536, bf16. Index 28 = final layer is consistent |
| Paper forced exit: prefix excludes the cue; `</think> Final Answer: \boxed{` | arXiv HTML Sec. 3.2, Alg. 1 lines 8-9 | Correct as paper text. Not what the plan pins (M1) |
| Table 2 GSM8K R1-1.5B: CoT 0.7597 / 1751.23; DEER 0.6914 / -59.1%; LYNX 0.90 0.7870 / -54.8%; 0.95 -39.5%; 0.80 -66.2% | arXiv HTML Table 2 | Correct |
| 13,000 matched cap; token counting | Sec. 4.2, App. B, App. E.1 | Correct. Sec. 4.2 vs App. E.1 wording (nit 17) |
| 400+200 per category; T=0.6; 1,470/4,200 = 35% | Sec. 4.1; Python | Correct |
| DEER grader imports and `_parse` order | `utils/grader.py` lines 17-24, 359 | `parse_latex, parse_expr, latex2sympy` (S3) |
| GitHub HEADs and licences | `gh api` | CGRPO `dd4af76` MIT; DEER `c9dd19fb` MIT; LYNX `e62c6c2`, licence 404. All match |
| Hub SHAs and licences | HF API | All 5 SHAs match; MIT except Qwen (Apache-2.0) and MATH-500 (no tag) |
| PyPI pins (s4.3) | PyPI JSON | All exist; vllm 0.34.0 and 0.6.1 torch pins, modal Py floors, latex2sympy2 antlr4==4.7.2 match |
| Modal preemption restarts the same input; timeout is per attempt | Modal docs (guide/preemption, guide/timeouts) via Context7 | Correct |
| W1 `$109.51`, W2 `$50.51`, core `$160.02`, full-rest threshold `$110.51` | Python | Correct |
| GPU-h to `$` vs caps (T1, T1b, T4-kill, T5a, arms, evals, T2, T4-L, T5a-L, minimal, full-rest) | Python | All within cap except T4-B and T1-W (`$1.5015` vs `$1.50`) |
| S1 `<= $95`, D1 `<= $27.50`, L7 5.37 node-h, `$54.50` cut | Python | 86.92; 23.83; 5.375; 60/1.1 = 54.55. Correct |
| Pool expected: W2 `$34-38`, core `~$121-141` | Python | Stale or mis-summed (S1) |
| Power 52%/95%; n=400 20%/51% | Python normal approx. | 0.520, 0.951, 0.197, 0.513. Correct |
| Day labels Dec 6-14; deadline Dec 14 17:29 IST | `datetime`; AoE = UTC-12 | All correct |
| Cited docs/08, docs/02, docs/00, docs/09 lines | Repo files | Match, except docs/09 line 224 (nit 2). Modal billing intervals and Team budgets not re-checked |

---

## 7. Recommendation

Start the C-GRPO runner and G0 now. Nothing in this review touches C-GRPO: its pins, verdict rule, power, caps, SHAs and day labels all re-check, and its cap arithmetic is exact apart from a one-cent nit. Do not push the LYNX pre-registration or run T2 until M1-M3 land: the forced-exit pin cites DEER code that does not do it and leaves the label exit unpinned; the cap-matched arm's 0-50 token answer budget can fire the `too_long` rule by construction; two rules sit outside the partition. M4's backstop cannot fire as written. All four are `$0` text edits of about 1 KB, paid for by the S5 cuts; freeze them before S_L (T2 asserts "JSON pins = pre-reg") and land S1-S4 in the same pass. With M1-M4 fixed, expect about 7. LYNX full-rest will very likely be cut by its Tue 04:00 IST G1-L requirement.
