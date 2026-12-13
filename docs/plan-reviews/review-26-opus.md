# Plan Review 26 (Opus, independent external validator)

**Target:** `docs/PLAN.md` v25 (40,843 B, under the ~40 KB cap; 0 em dashes, 0 en dashes, 0 CR). **Date:** 2026-12-06 IST.
**Ground truth:** `docs/sources/org-card-plaintext.md` (v20); docs/00, docs/02, docs/08, docs/09, docs/13; primary sources fetched where in doubt (list at the end).
**Fixed user decisions respected:** all credits usable now (three-account split included), Modal primary, maximum parallelism, C-GRPO on Modal, one runner pattern per paper, ~40 KB cap, ASCII dashes. None is scored down.

Overall: v25 closes all five review-25 must-fixes, and every one of the review-25 fixes I checked is present and correct in the plan text (s6.1 split gates; s3.1 C-GRPO pins; s7 residual at G1-C with an overrun menu; s8 T4-kill at step 6 with `recalibrate_every=4`; trackio wording, power assumption, Lor rate, form fallback, Lane M). Budget arithmetic still adds up. Two new defects keep it from a bet:
- a toolchain break released on Dec 1 that the Dec 5 PyPI check missed: Modal 1.7.0 no longer supports Python 3.10 Function images, and the C-GRPO image is Python 3.10;
- the LYNX pre-registration (review-25 M3 fix) still leaves the DEER baseline settings, the token-count rule and the cue set open. Together these decide the FALSIFIED clause.

---

## 1. Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 7 | Every org-card Space item has an owner, human prose is reserved, and both submissions carry an MVP build entry. But the MVP LYNX verdict uses ~35% of the paper's probe data and the s10 disclosure list does not name it (org card: "Be honest about scale"; M3). |
| b | Factual correctness | 7 | Dates, deadline, pins, CLI flags and arithmetic check out (s5 below). Wrong: the `modal>=1.5.5,<2.0` range is presented as compatible with a Py 3.10 image, but modal 1.7.0 (Dec 1) requires Py >= 3.11 and drops Py 3.10 images (M1). Two `[UNVERIFIED]` tags are already settled by primary sources. |
| c | Completeness end to end | 7 | Setup -> gates -> runs -> builds -> traces -> submit is complete. Missing: the DEER settings, token-count rule and cue set in the LYNX pre-reg (M2); G4/G5 never defined; `300+300` undefined; no Volume hand-off for full-rest on W3. |
| d | Feasibility (one person, time, budget) | 7 | Budget fits with margin; the critical path is independent of LYNX; ~4.5 days buffer. But M1 breaks any fresh install (T1 lock compile, T5a, a judge's re-run) on the critical-path paper. |
| e | Edge cases and exception handling | 7 | Preemption, overrun menu, workspace preflight, freeze backstops and form fallback are strong. Gaps: residual rows are tested against aggregate R, not per-workspace fit at arm granularity; the T4-kill restart mechanism and `modal.Retries` are unstated. |
| f | E2E tests gating each phase | 7 | T1/T1b/T2/T4-kill/T5a/T6/T9 are real-path gates and the T4-kill redesign is correct. No gate asserts the DEER run settings (M2). T5a would catch M1, but only at G2, after Seed 0 has launched. G3 is both the Lane M smoke and a gate for T3/T5b/T8. |
| g | Agent/tool orchestration and trace publication | 8 | Clear matrix, a trace path per agent, a G0 (i) viewer check, an ML Intern `$0` analysis per paper, scrub plus overlap in T8. The ML Intern button is still tagged `[UNVERIFIED label]` although the org card names it. |
| h | Compliance with the user's agent rules | 9 | 0 em/en dashes; trailer hook plus `attribution.commit` with a scratch test; no CHANGELOG edits; one swarm approval at runner start; ledger justified by a concrete blocker; bug fixes E2E-first. |
| i | Win potential per award | 8 | Zero competition; public pre-registration; `$/verdict`; Lane M is now a true LoRA side-by-side. With DEER settings unpinned, a LYNX FALSIFIED (the most likely falsification route, docs/09 s3.7 item 1) can be challenged as a tuned baseline. |
| j | Clarity and actionability | 7 | Names, caps, IDs and dates are concrete. Undefined or overloaded terms: G3/G4/G5, `300+300` calib; LYNX runner "~9 h" (s1.3) vs a 13 h slot (s6.1). |

**Overall = min = 7.**

---

## 2. MUST-FIX (plan defects)

1. **s4.3 "Local `modal>=1.5.5,<2.0`" with "C-GRPO Py 3.10"; s4.1 "lockfile via `uv pip compile`"; s8 T5a "fresh clone, clean venv" - the C-GRPO image breaks on any fresh install. [PLAN DEFECT]**
   - Problem: modal 1.7.0 was released 2026-12-01. Its changelog says: "The Modal SDK now requires Python 3.11 or later, and Function Images using Python 3.10 are no longer supported." PyPI shows `requires_python >=3.11` for 1.7.0 (1.5.5-1.6.x: `>=3.10`). The plan's range `>=1.5.5,<2.0` resolves to 1.7.0. The C-GRPO image follows upstream on Python 3.10 (docs/08 s2.3: "Python 3.10.19").
   - Effect:
     - Locally it works only by accident: the installed client is 1.5.5.
     - These pull 1.7.0 and fail at image definition: any fresh local venv, T5a's clean venv, and a judge's re-run ("we re-run your code", org card). The same applies to T1's lock if that lock includes `modal`; the plan does not say. Lor does not run Modal, so LT1 is unaffected.
     - "Easy to re-run" is the Best Reproduction on Modal criterion, and C-GRPO is the critical-path paper.
     - The s4.3 header says PyPI was checked Dec 5, after the 1.7.0 release, so the check missed it.
   - Fix (preferred):
     - Build the C-GRPO image on Python 3.11 with the same pins. I checked that `torch==2.5.1+cu121` has a cp311 wheel and that `uv pip compile` of the upstream pins plus `trackio==0.46.0` for Py 3.11 linux resolves (`transformers==5.1.0`, `huggingface-hub==1.33.0`, `numpy==1.26.4`).
     - Disclose the change as "Python 3.11 instead of upstream 3.10 (Modal 1.7 dropped 3.10 images)".
     - Set local `modal>=1.7,<2.0` and pin the exact version in the lock.
   - Fallback: pin `modal>=1.5.5,<1.7` in the lock and the README, and disclose that a newer client will not run the image.
   - Either way: T1 records the client version; T5a must pass from a fresh venv before G2 closes.
   - Both LYNX images should state their Python version explicitly. The vLLM 0.34.0 image already needs Py >= 3.11. The DEER image can move too: `vllm==0.6.1` ships a `cp38-abi3` manylinux wheel (PyPI), so it installs on 3.11. The Py 3.11 fix therefore covers all three images, and the `modal<1.7` pin is only a fallback.

2. **s3.2 "Protocol pins" ("prompt style `zst`, grader `zst`, identical for LYNX, DEER and CoT"), s6.2 step 7, s4.1 run records, s8 T2/T7 - the LYNX pre-registration still leaves verdict-deciding DEER and counting choices open. [PLAN DEFECT; incomplete review-25 M3 fix]**
   - Problem: the FALSIFIED clause `U_deer < 3.0 pp` and the INCONCLUSIVE parity clause `|savings(LYNX)-savings(DEER)| > 10 pp` both turn on how DEER is run and how tokens are counted. docs/09 s3.7 ranks "DEER baseline fairness" first and "token-counting conventions" second among falsification sources, and says to check DEER's threshold and think ratio before running. docs/13 R-MIS-07 rates it High. None of these is pinned:
     - **DEER settings** (`vllm-deer.py` at `c9dd19fb`, argparse):
       - `--threshold` 0.95;
       - `--think_ratio`: argparse default 0.9, but `bashes/bash-vllm-deer.sh` passes 0.6;
       - `--policy avg1`; `--points 1` ("Wait" as the transition point); `--max_judge_steps 10`; `--prob_check_max_tokens 20`;
       - `--max_generated_tokens`: default 16384, against the plan's 13,000.
     - **DEER prompt:** `vllm-deer.py` hard-codes a system-role message ("Please reason step by step, and put your final answer within \boxed{}."). "zst, identical for DEER" therefore needs a code patch that the plan neither names nor discloses.
     - **Token-count rule for savings:** LYNX code counts reasoning tokens + exit cue + forced answer (docs/09 s3.7 item 2). DEER's count of trial answers differs. The 50-60% band and the 10 pp parity depend on this.
     - **Cue set and features:** the cue set (`hmm`, `wait`, `alternatively`, docs/09 s3.7 item 5), feature layers `(9, 16, 28)` (docs/09 s2.5 item 4) and the forced-exit cue text are not pinned.
     - **"zst" is defined only in unlicensed code:** the prompt and grader are named after `--prompt-style`/`--eval-policy` options in `farukakgul/LYNX` (no LICENSE). A zero-copy re-implementation needs a behavioural definition, for example "user-only message; last `\boxed{}`; numeric equivalence via DEER's MIT `utils/grader.py`".
   - Fix:
     - Add one s3.2 line that fixes each value with its source, using DEER's official GSM8K run settings where the DEER repo or paper gives them, else argparse defaults, with `--max_generated_tokens 13000`.
     - Publish the DEER prompt patch as a diff.
     - State one token-count rule applied to all three systems (generated tokens up to and including the final answer, one tokenizer).
     - Push these with the s6.2 step 7 pre-reg; add them to the s4.1 run-record fields, the T2 "JSON pins = pre-reg" check and T7; add "DEER prompt patch, DEER settings" to the s10 disclosure list.

3. **s3.2 "Minimal" (`140+70` per category), s1.2 MVP ("`P2` LYNX Space (minimal verdict)"), s10 pre-submit disclosure list - the MVP LYNX scale reduction is not in the disclosure list. [PLAN DEFECT; rule]**
   - Problem: the org card rule is "Be honest about scale. If you trained for fewer steps or used less data than the paper, say so." The MVP verdict uses 980+490 problems, against the paper's 2,800+1,400 (docs/09 line 48), i.e. 35% of the probe data, with no MATH-500. The `300+300` calib backstop (s6.3) is smaller still.
   - s10 says `REPORT.md` "discloses every s3 deviation (...)", but that catch-all does not clearly reach this case:
     - s3.2 presents minimal as a scope tier, not a deviation;
     - the enumerated list (binary reward, eval `T=1.0`, training `T`, 25 events, ...) omits it;
     - the P2 verdict badge (s10 "Landing pages") has no scale line.
   - This is the most likely P2 verdict path, so the gap would be published.
   - Fix:
     - Add "LYNX probe/calibration data at 35% of the paper (or the backstop size), no MATH-500" to the s10 list and to the P2 verdict badge.
     - Pre-register that a minimal-only verdict carries the label "at reduced probe scale". The label matters most if the verdict is FALSIFIED (E6 / Best falsification).

---

## 3. SHOULD-FIX

1. **Gate names (s3.3, s6.3 step 5, s8 Gate column).**
   - Problem: G3 is defined as the Lane M smoke (stretch 7, s3.3), yet T3 ("G1-C, G1-L, G3"), T5b ("G2, G3") and T8 ("G0, G3, G4") use it as a phase gate. If Lane M is cut, those rows lose a gate.
   - G4 (T6, T7, T9) and G5 (T10) are never defined in s6.
   - Fix: rename the Lane M gate (for example "G-LM"). Define G3 = builds done (Thu), G4 = freeze (Fri Dec 11 EOD, s6.5 step 4), G5 = submit (Sat Dec 12, s6.6 step 3).
2. **s6.3 Go/No-Go and s9 "`300+300` calib" is undefined.** Minimal is `140+70` per category (980+490 total). State what `300+300` means (total or per category, train or calib), and which stages it reruns.
3. **s7 "Placement" - the residual rule tests aggregate R, not per-workspace fit.**
   - Problem: R sums balances across W1-W3. Arms are unsplittable: the G=32 arm (`$60`) and its eval are one container each. If the spend limit is reached mid-run in a workspace whose credits are exhausted, Modal "stops workloads that would incur additional out-of-pocket charges" (guide/budgets), leaving a half-trained arm.
   - Fix: a row fires only if each arm plus its eval cap fits inside one workspace's measured balance after its T1-W. Shards (LYNX full-rest) may split.
4. **s7 Placement "LYNX full-rest ... else W3" - no Volume hand-off.** Volumes are workspace-scoped. The full `train-calib-eval` needs minimal's `build-math` outputs, which live on W2's Volume. Also, T1-W as written smokes the C-GRPO path, not the vLLM/DEER images. Fix: if full-rest runs on W3, copy minimal's NPZ to W3 (`modal volume get` / `put`, hash-checked), and T1-W smokes the LYNX image there.
5. **s2.1 / G0 (a) - add workspace budgets as the outer cap.** Modal guide/budgets: a Workspace budget caps "total usage ... before credits are applied", and Environment budgets cap usage per Environment.
   - The plan sets only spend limits, which stop out-of-pocket charges but not credit burn.
   - Set each workspace budget to its planned total (core + fired rows + reserve). This gives a platform-enforced backstop under the per-run ledger.
   - Put Lane M in its own Environment with a `$10` budget: it is public and runs unattended through late-December judging.
   - The ledger stays for graceful exit (results written, overshoot `<=` one step).
   - Caveats from the same doc:
     - the maximum Workspace budget "depends on prior successful charges", so a fresh account may not accept the planned value; G0 (a) should record what was allowed;
     - Volumes and secrets are Environment-scoped, so a Lane M Environment needs its own `huggingface` secret and Volume.
6. **s3.3 Lane M and s4.2 E3.**
   - vLLM multi-LoRA is documented: `vllm serve <base> --enable-lora --lora-modules a=<path> b=<path>`, with `--max-lora-rank` set to the largest adapter rank (16 here). Narrow `[UNVERIFIED until G3]` to the cold start.
   - E3's repo ID (`...-qwen2.5-7b-lora`, singular) does not say it holds both adapters. Lane M, E-ML and any judge checking D need the G=32 LoRA too. Fix: E3 holds `cgrpo/` and `grpo-g32/` subfolders (or two repos) with cards. Name Lane M's workspace.
7. **s5 "`Publish Trace` `[UNVERIFIED label]`".** The org card's "What to submit" table says: "ML Intern has a 'Publish Trace' button for this." Drop the tag.
8. **s1.3 vs s6.1 LYNX runner time.** s1.3 says ~9 agent-h; s6.1 schedules Sun 01:00-14:00 (13 h). State that the extra 4 h is buffer, or align the two.

---

## 4. Implementation notes (caught by a named gate or harmless; not must-fix)

- **T4-kill mechanism.**
  - Modal ships `modal.exception.simulate_preemption(wait_seconds)`: SIGINT first, then a SIGKILL-like second interrupt 30 s later. Using it at step 6 exercises the graceful path (ledger `vol.commit()` on SIGINT).
  - The docs do not say it causes a same-input restart. Either keep the `[INFERRED]` tag and relaunch with the same `--run-id`, or set `retries=modal.Retries(initial_delay=0.0, max_retries=N)`. Modal's long-training example uses Retries "for immediate restart on pre-emption or timeout", and guide/functions says Modal retries inputs whose container failed (preemption, OOM).
  - With Retries set, a timeout also restarts. The ledger, not the timeout, is the cap, which matches s3.1.
- **T4-kill cap:** 0.47 H100-h x `$4.29` = `$2.02` against a `$2.00` cap. Use 0.46 H100-h or `$2.02`.
- **Balances:** `modal billing summary --profile <p> --json` exists (CLI help) and suits G0 (a) and the G1-C R measurement. `--profile` is an alternative to `MODAL_PROFILE`.
- **G0 (f):** `trackio export` exists in the `trackio==0.46.0` wheel (`cli.py`, `export` subparser with `--project`), so the primary path should pass.
- **E-ML budget:** the ML Intern guard reserves `price x ceil(timeout/60)` per dispatch, and the `a100-large` sandbox that lifts the first-GPU-Job guard also costs money (docs/02 lines 66, 71). Size both timeouts to fit `$5`.
- **DEER script vs argparse:** whichever `think_ratio` is chosen (M2), record that the official bash script (0.6) and the argparse default (0.9) differ.
- **Review cadence:** S_C is defined by the runner commit, so every further review round before the runner starts delays Seed 0 hour for hour.

---

## 5. Facts verified (source)

| Claim in PLAN.md | Result | Source |
|---|---|---|
| Deadline Dec 13 23:59 AoE = Dec 14 17:29 IST; Dec 6 Sun, Dec 7 Mon, Dec 9 Wed, Dec 11 Fri, Dec 12 Sat, Dec 14 Mon | Correct | org card; computed weekday |
| Space items, "including runs that failed", human takeaway, "Be honest about scale", form is an MCP server, "Publish Trace" button | Correct (the button is in the org card) | org card plaintext lines 201-237 |
| `modal>=1.5.5,<2.0` works with a Py 3.10 image | **False** for 1.7.0 (2026-12-01): "Function Images using Python 3.10 are no longer supported"; `requires_python >=3.11` (M1) | `modal changelog --newer`; pypi.org/pypi/modal/json |
| `torch==2.5.1+cu121` on Py 3.11; upstream pins + `trackio==0.46.0` resolve on Py 3.11 linux | Wheel exists; resolves (`transformers 5.1.0`, `huggingface-hub 1.33.0`) | download.pytorch.org/whl/cu121/torch; `uv pip compile` (scratch) |
| `gradio 6.33.0`, `trackio 0.46.0`, `harbor 0.28.0` (Py `>=3.12`), `transformers 5.1.0`, `vllm 0.34.0` (Py `>=3.11`, `torch==2.14.0`, `transformers>=5.16.1,<5.23`), `vllm 0.6.1` (`torch==2.4.0`) | All exist; pins match PyPI metadata | pypi.org JSON |
| `trackio export` | Exists in 0.46.0 | `trackio/cli.py` in the wheel |
| Preemption restarts "on the same input"; Modal retries failed inputs (preemption, OOM); `simulate_preemption` exists | Correct | modal.com/docs/guide/preemption, guide/functions, sdk exception (Context7) |
| Spend limit stops out-of-pocket only; Workspace and Environment budgets cap usage before credits | Correct; budgets are unused by the plan (should-fix 5) | modal.com/docs/guide/budgets (Context7) |
| `modal billing report` full intervals only; `modal billing summary --profile --json` | Correct | Context7; local `modal billing summary --help` |
| `hf upload ... --type space`, `hf repos create --type --sdk --public` | Exist | local `hf` 2.2.0 `--help` |
| vLLM serves multiple LoRAs on one base (`--enable-lora --lora-modules`, `--max-lora-rank`) | Correct (should-fix 6) | docs.vllm.ai features/lora (Context7) |
| DEER at `c9dd19fb`: threshold 0.95, think_ratio 0.9 (script 0.6), policy avg1, points 1, max_judge_steps 10, max tokens 16384, hard-coded system prompt | As listed; none pinned in PLAN (M2) | GitHub API, `vllm-deer.py`, `bashes/bash-vllm-deer.sh` |
| Budget: T1 1.5 x 4.29 = 6.44; T4-A/B 0.35 x 4.29 = 1.50; T5a 0.46 x 4.29 = 1.97; W1 gates `$14.50`; Seed 0 `$95`; W1 `$109.50`; W2 `$5.51 + $40 = $45.51`; core `$155.01`; LYNX minimal 12.5 x 2.69 = `$33.63`; full-rest 18.7 x 2.69 = `$50.30`; Lor A `$18 + $172 + $10 = $200`; Lor `$290` | All add up (except T4-kill, note) | PLAN s6.1, s7 (recomputed) |
| Speedup: serial `5.4 + 18.4 + 12.5 = 36.3 h` vs `1.25 + 12.1 = 13.4 h` | Correct (gates 5.37; Seed 0 18.42; LYNX 12.5) | recomputed |
| Seed 0 done ~Mon 02:00 (G1-C 13:45 + 12.1 h); LYNX minimal done ~Sun 19:45 (G1-L 15:30 + 4.25 h) | Correct | recomputed |
| Minimal is 35% of the paper's LYNX probe data (`1,470 / 4,200`) | Correct; not in the s10 list (M3) | docs/09 line 48 |
| Review-25 fixes M1-M5 and S1-S8 present in the v25 text | Present; M3 incomplete (M2 here) | PLAN s3.1, s3.2, s3.3, s4.2, s4.3, s6.1-s6.4, s7, s8, s10 |
| Em dash / en dash in PLAN.md | 0 / 0 | grep |

SCORE: 7/10
