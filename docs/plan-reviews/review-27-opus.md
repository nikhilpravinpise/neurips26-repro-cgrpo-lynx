# Plan Review 27 (Opus, independent external validator)

**Target:** `docs/PLAN.md` v26 (42,501 B by `wc -c`; under the 45 KB task limit, about 1.5 KB over the ~40 KB project guidance; 0 em dashes, 0 en dashes, 0 non-ASCII bytes). The file is CRLF (`file` reports it, `od -c` shows `\r\n`). Review 26's "0 CR" came from a Git Bash `grep -c $'\r'` artifact, and that grep also returns 0 here. **Date:** Sun 2026-12-06, 20:14 IST.
**Ground truth:** `docs/sources/org-card-plaintext.md`; docs/08, docs/09; primary sources fetched where in doubt (list at the end).
**Fixed user decisions respected and not scored down:** all credits usable now (three-account split included), Modal primary, maximum parallelism, C-GRPO on Modal, one runner pattern per paper, size under 45 KB, ASCII dashes. The `modal<1.7` / Py 3.10 choice from response-26 is also not re-opened. It appears only as an implementation note.

Overall: v26 lands every review-26 fix in the text, as response-26 says:
- s4.3 Modal pin;
- s3.2 pins and the 35% scale label;
- s10 disclosure list and P2 badge;
- `G-LM` and the G3/G4/G5 definitions in s6;
- the `300+300` definition;
- per-workspace fit and the Volume hand-off in s6.3 step 4 and s7;
- workspace budgets in s6.2 step 1;
- the E3 adapter folders;
- the `Publish Trace` tag dropped;
- the 9 h / 13 h LYNX runner wording;
- the T4-kill cap of 0.46 H100-h.

The budget arithmetic still adds up.

Three things keep the plan from a clean bet:
- **The new DEER pins are mislabelled and leave the verdict-deciding token rule open.** No GSM8K run script exists at `c9dd19fb`. The pinned `think_ratio` gives DEER a smaller thinking budget than LYNX and CoT, and the token rule leaves out inserted and trial text, which the plan's own source says to count.
- **The absolute schedule is already in the past.** No runner code exists yet, and the Mon Dec 7 12:00 full-rest cutoff now has little slack. Its interaction with the G1-C residual rule can strand money.
- **One v26 fix relies on a Modal feature the plan's tier lacks.** Environment budgets are Team/Enterprise only, and review 26 S5 was wrong to recommend them.

---

## 1. Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 8 | Reduced LYNX scale is now disclosed (s3.2, s10 badge), human prose is reserved, both submissions carry MVP build entries, and every run is logged "including runs that failed". The public pre-reg would, however, cite a "GSM8K run script" that does not exist (M1). |
| b | Factual correctness | 6 | Pins, dates, arithmetic and most citations check out. Wrong or unsupported: the DEER "repo GSM8K run-script values" (the script runs MATH on R1-Distill-14B, M1); the Lane M "own Modal Environment ... `$10` budget" (Environment budgets are Team/Enterprise only, S2); a ledger priced on GPU only, although Modal bills CPU and memory as well (S1); the docs/08 line citation for `--n-rollouts` (note). |
| c | Completeness end to end | 7 | The setup -> gates -> runs -> builds -> traces -> submit chain is complete. Gaps: the token rule's treatment of inserted and trial text (M1); the DEER image's `transformers` pin and Python version (S4); the DEER trial-answer temperature (M1). |
| d | Feasibility (one person, time, budget) | 7 | The budget fits with margin, and C-GRPO's critical path is independent of LYNX. But at 20:14 Sunday there is no runner code, so every s6.1 "realistic target" has passed. Seed 0 now lands around Tue 01:00, not Mon 02:00, and the LYNX full-rest cutoff is close to dead (M2). |
| e | Edge cases and exception handling | 7 | Preemption, the overrun menu, T1-W and the freeze backstops are strong. Weak spots: the stretch reservation is decided at G1-C against an absolute G1-L cutoff, so freed money is stranded (M2); the `$5` reserve cannot fund a preempted arm's rerun (note). |
| f | E2E tests gating each phase | 8 | T1/T1b/T2/T4-kill/T5a/T6/T9 are real-path gates, and the gate names are now consistent. T2's 20-DEER smoke would catch the DEER dependency break (S4), but only after the image is built, on the LYNX critical path. |
| g | Agent/tool orchestration and trace publication | 8 | Clear owner per workstream, a trace path per agent, the G0 (i) viewer check, an ML Intern `$0` analysis per paper, scrub plus overlap in T8. `agy` and `lor` traces remain `[UNVERIFIED until G0]`, which is honest. |
| h | Compliance with the user's agent rules | 9 | 0 em/en dashes; trailer hook plus `attribution.commit` with a scratch test; no CHANGELOG or lock edits; one swarm approval at runner start; the ledger is justified by a concrete blocker; bug fixes are E2E-first. |
| i | Win potential per award | 7 | Zero competition, public pre-registration, `$/verdict`, and Lane M as a true LoRA side-by-side are strong. The LYNX verdict's most likely route (DEER fairness, docs/09 s3.7 item 1) is open to challenge as pinned: DEER gets 7,800 thinking tokens against 13,000, its trial answers are sampled at T=1, and the token rule drops its trial text (M1). |
| j | Clarity and actionability | 8 | Names, caps, IDs, gates and dates are concrete; v26 fixed the undefined gates and `300+300`. The s6.1 absolute times are now stale, and "other argparse defaults as in the pre-reg" defers values that the plan could list in about 80 bytes. |

**Overall = min = 6.**

---

## 2. MUST-FIX (plan defects)

### 1. The LYNX DEER pins are mislabelled and incomplete [PLAN DEFECT; incomplete review-26 M2 fix]

**Location:** s3.2 "Protocol pins", the "one token rule" and the "DEER (`iie-ycx/DEER` `c9dd19fb`)" sentences; also s6.2 step 7 (pre-reg), s8 T2/T7, s10 disclosure list.

**Problem and evidence:** all from the GitHub API at `c9dd19fbffa27f841cfe47502d015b63811b4d1b`.

- **There is no GSM8K run script.** The repo's only DEER run scripts are:
  - `bashes/bash-vllm-deer.sh`;
  - the README section "For Most Reasoning Models".

  Both run `--dataset "math"` on `./DeepSeek-R1-Distill-Qwen-14B` with `--threshold 0.95 --max_generated_tokens 16000 --think_ratio 0.6 --policy avg1`. The Qwen3 variant uses `--think_ratio 0.8`. The plan's "the repo GSM8K run-script values" would put a false provenance claim into a public pre-registration. The values themselves (0.95, 0.6) are the repo's recommended run settings. The only problem is the label.
- **The thinking budget is asymmetric.** `vllm-deer.py` line 275 sets `think_limit_tokens = int(args.max_len * args.think_ratio)`. With the pinned `13000` and `0.6`, DEER may think for at most 7,800 tokens, while CoT and LYNX get 13,000. Any GSM8K trace longer than 7,800 tokens is cut for DEER only. The cut lowers DEER's accuracy, which widens `g_deer`: the direction that turns FALSIFIED into VERIFIED. docs/09 s3.7 item 1 ranks DEER fairness first among falsification sources. Neither the pre-reg nor s10 states the asymmetry.
- **The token rule is ambiguous where it matters.** The plan's rule is "generated tokens up to and including the final answer, one tokenizer". It does not say whether two kinds of text count:
  1. Harness-inserted text. DEER inserts `Wait` (line 249), `\n**Final Answer**\n\boxed` (line 252) and `\n</think>\n\n` (lines 445-450) into the saved response. LYNX inserts its exit cue `</think> Final Answer: \boxed{` (docs/09 line 33). None of this is model-generated, yet all of it appears in the saved text.
  2. DEER's trial answers. These are generated (`prob_check_max_tokens` 20 per attempt, up to `max_judge_steps` 10) and then discarded: `output_dict` keeps only `generated_thinking_history + generated_answer_history`. Re-tokenizing the saved output therefore drops them.

  The plan's own source, docs/09 line 286 (s3.7 item 2), says to count "completion tokens of the reasoning trace plus any exit or trial text". LYNX's code also counts its cue (`cue_len`). As written, the rule conflicts with that source. Savings feed both the `c*` 50-60% band and the 10 pp parity clause, so the rule decides INCONCLUSIVE vs a verdict.
- **The DEER trial answers are sampled.** Line 432 comments out `temperature` ("`#temperature=args.temperature, # Greedy decoding`"). vLLM v0.6.1 `SamplingParams` defaults to `temperature: float = 1.0` and `seed: Optional[int] = None` (`vllm/sampling_params.py` lines 124 and 128 at `v0.6.1`). The confidence that drives DEER's exit is therefore computed from T=1 samples with no seed. The plan's "GSM8K eval `T=0.0` ... identical for LYNX, DEER and CoT" does not hold for DEER, and a re-run will not reproduce DEER's numbers.

**Fix:** edit s3.2 (about 400 bytes) and push it with the s6.2 step 7 pre-reg.

1. Relabel the provenance: "DEER README/`bash-vllm-deer.sh` 'most reasoning models' settings (MATH, R1-Distill-14B): `--threshold 0.95 --think_ratio 0.6 --policy avg1`; no GSM8K or 1.5B script exists". List the remaining values explicitly: `--points 1`, `--max_judge_steps 10`, `--prob_check_max_tokens 20`, `--temperature 0.0`, `--top_p 1.0`.
2. Choose and pre-register one of two options for the thinking budget:
   - (a) `think_ratio 0.6` with the 7,800-token cap disclosed, and DEER's per-item `too_long` flag (already in its output JSONL) reported;
   - (b) `--max_generated_tokens` set so the think cap equals CoT's, disclosed.

   Either way, add the item to s10.
3. Token rule: "count = model-generated tokens (reasoning + final answer) + harness-inserted cue/answer-prompt tokens + DEER trial-answer tokens, one tokenizer". The published DEER diff then also logs per-item trial-token counts. Report the count without trial and inserted tokens as a `$0` secondary.
4. DEER trial answers: either patch `temperature=0.0` into the prob-check `SamplingParams` (disclosed as a deviation from code but matching its comment), or keep T=1 with a fixed `seed=` and disclose that. Add the choice to the s4.1 run record, the T2 "JSON pins = pre-reg" check and T7.

### 2. The absolute schedule has passed, and the Mon Dec 7 12:00 full-rest cutoff can strand the G1-C reservation [PLAN DEFECT]

**Location:** s6.1 "Realistic target" and "Critical path"; s1.2 stretch item 4; s6.3 step 3; s7 "Modal residual" (Rules A/C, "freed money returns to the reserve") and hard stop 5.

**Problem and evidence:**

- **The repo has no runner code.** The worktree holds only `README.md` and `docs/`. `git log --all` has no `repro_cgrpo*` or `repro_lynx*` path, and the only other worktree is `main`. The clock reads Sun Dec 6 20:14 IST.
- **The s6.1 targets have already passed.** They were runners Sun 01:00-08:00 / 01:00-14:00, G0 10:00-12:30, G1-C ~13:45 and G1-L ~15:30. The plan expects G0 to log the re-based table, but G0 has not happened either.
- **Re-based from now with the plan's own durations** (C-GRPO runner 7 h, LYNX runner 9 h + 4 h buffer, G0 2.5 h with the user, G1 = S + 1.25 h):
  - best case, with G0 done tonight: S_C ~Mon 03:15, G1-C ~04:30; S_L ~05:15-09:15, G1-L ~06:30-10:30;
  - if G0 waits for the user's morning (for example 09:00-11:30): G1-C and G1-L fall around Mon 12:45, past the cutoff.

  The cutoff was sized against G1-L at Sun 15:30, about 20.5 h of slack. Now the slack is 0 to 5.5 h.
- **The residual rule fires at G1-C, before G1-L is known.** Rules A and C reserve `$60` for full-rest. If G1-L then misses Mon 12:00, "freed money returns to the reserve". The rules are "exclusive, first match wins" and are evaluated once. Under Rule C (`$60 <= R < S1`), Rule D (`R >= 2 x D1`, about `$38` expected) is never funded, although it would have fit.
- **Seed 0 still fits.** It completes about G1-C + 12.1 h, around Tue 01:00 instead of Mon 02:00, so the "~4.5 days of build buffer" in s6.1 is about one day shorter.

**Fix:**

1. Re-base the s6.1 "Realistic target" line now: start the runners immediately, or state the new S_C/S_L.
2. Replace the absolute "G1-L by Mon Dec 7 12:00" with a condition tied to what the cutoff protects, evaluated at G1-C from the G1-L ETA. For example: "full-rest launches only if `G1-L + 1.1 x 8 h` is before Tue Dec 8 12:00 (the `300+300` backstop)". Keep the value in s1.2, s6.3 step 3 and hard stop 5 identical.
3. At G1-C, if that condition already fails, skip Rules A and C, so that B, then D, can fire.
4. If full-rest is cut at G1-L, re-run the rule once, restricted to Rule D on freed money, instead of returning the money to the reserve.

---

## 3. SHOULD-FIX

### 1. s3.1 ledger and s7 "Rates": the ledger prices GPU time only

- **Problem:** Modal bills CPU and memory on GPU containers in addition to the GPU. The pricing page says so, with a floor of 0.125 cores / 128 MiB, billed at the higher of requested or used. `modal billing rates --json` gives `cpu_hour_cost 0.04730`, `mem_gib_hour_cost 0.00800`, `gpu_hour_cost_h100 3.95000`, `gpu_hour_cost_a100_80gb 2.50000`.
- **Why it partly works today:** the plan's "caps use the higher" (`$4.29`, `$2.69`) leaves `$0.34/h` and `$0.19/h` of headroom. That absorbs about 1 core + 36 GiB on H100 and about 1 core + 18 GiB on A100. This works by accident and is not stated.
- **Where it fails:** a vLLM or 7B-training container above those levels makes the ledger under-count. That affects the full-rest `$54.50` cut line and the workspace budget, which is set to the sum of ledger caps: the platform could kill an arm before the ledger exits gracefully.
- **Fix:**
  - Set explicit `cpu=` and `memory=` in each `@app.function`.
  - Price the ledger as `GPU rate + cores x $0.0473 + GiB x $0.008`, using the higher of requested and the measured peak.
  - T1 and T2 record peak host memory.
  - G2b already reconciles against `modal billing report`.

### 2. s3.3 Lane M "own Modal Environment on W1, `$10` budget": unavailable on Starter

- **Problem:** Modal guide/budgets: "Environment budgets are available on the Team and Enterprise plans". s6.1 plans on Starter (10-GPU concurrency). Review 26 S5 recommended this budget, and that recommendation was wrong.
- **Placement:** placing Lane M on W1 also ignores the s7 per-workspace fit rule. W1 holds `$109.50` of core caps against "~$100-130 per account", so W1 may not have `$10` left.
- **Billing cycle:** budgets are monthly per billing cycle, and Lane M runs through late-December judging.
- **Fix:**
  - On Starter, Lane M's platform backstop is the host workspace's budget, so raise that workspace budget by `$10`.
  - Host Lane M on the workspace with the most measured leftover after Seed 0 settles.
  - Keep the endpoint ledger as the primary kill switch.
  - Re-check the cap at the billing-cycle boundary.
  - An Environment is still fine for scoping its secret and Volume.

### 3. s6.2 step 1 and s7 "R": budget timing and headroom

- **Timing:** step 1 sets each workspace budget at G0 to "core + fired rows + reserve", but rows fire only at G1-C, and the overrun menu (i) can raise an arm's cap by 1.25x. If the budget is not raised in step with them, the platform cap fires before the ledger.
- **Headroom:** the guide says the maximum budget "depends on prior successful charges", and the default spend limit is "usage limit minus credits". A fresh account's maximum may sit below its credit balance.
- **Fix:**
  - At G0, set the budget to core + reserve.
  - At G1-C, raise it to include fired rows and any overrun raise, and log the new value.
  - Compute R and the per-workspace fit from `min(credit balance, budget headroom)`, not from the balance alone.

### 4. s4.3 DEER image: an unpinned `transformers` breaks a fresh lock

- **Problem:** `vllm==0.6.1` declares `transformers>=4.43.2` with no upper bound (PyPI JSON), and DEER's `requirements.txt` pins neither `transformers` nor `torch` (it lists `vllm<=0.6.1`, `flash_attn`, `sympy==1.12`, `latex2sympy2==1.9.1`, `antlr4-python3-runtime==4.11.1`). `uv pip compile` of `vllm==0.6.1` for Py 3.11 linux resolves `transformers==5.26.0` and `tokenizers==0.23.3`, a major version vLLM 0.6.1 predates. T2's 20-DEER smoke would catch the break, but on the LYNX critical path.
- **Fix:**
  - Pin `transformers` to a 4.4x release contemporary with vLLM 0.6.1, for example `<4.46`, and confirm it in T2.
  - State the DEER image's Python version.
  - Record `flash_attn` handling: it is in DEER's requirements, but vLLM does not need it.

### 5. s6.1 table, T1-W row: timing impossible for a LYNX-image smoke

- **Problem:** the row schedules T1-W on "W3/W2, S_C+0.5 -> S_C+1". A LYNX-image T1-W (s6.3 step 4: "1-step `--smoke` of the image the row uses") cannot run before the LYNX runner exists at S_L, about 1.75 h after S_C in the plan's own times.
- **Fix:** split the row into "C-GRPO image: S_C+0.5" and "LYNX image: S_L -> G1-L+0.25".

---

## 4. Implementation notes (caught by a named gate or harmless; not must-fix)

- **Citation:** s3.1 cites "REPRODUCTION.md uses 16, docs/08 line 163". The `--n-rollouts` row is docs/08 line 162; line 163 is `max_new_tokens`. The same pin appears at line 182.
- **Py 3.10 / `modal<1.7` (not re-opened):** two points:
  - The s4.3 "Py 3.11 C-GRPO image is the fallback" has no trigger. The org card says "we re-run your code" (line 245), and a judge who runs `pip install modal` today gets 1.7.0, which refuses Py 3.10 Function images (changelog 1.7.0). The E1 README should give the exact client command, for example `uv run --with modal==<locked> modal run ...`, and the plan should name what triggers the fallback.
  - Response-26 declined the 3.11 switch because it "would need an untested image rebuild". No image or runner exists yet, so the switch costs about the same now as keeping 3.10.
- **Reserve:** the `$5.00` reserve funds T1-W, and up to three T1-Ws across W2 and W3 (`<= $1.50` each) use `$4.50`. It cannot fund a preempted arm's rerun (G=32 cap `$60`). The s3.1 "reruns only from the reserve or an unused residual row" is in practice "from an unused residual row".
- **DEER data:** DEER's `data/gsm8k/test.jsonl` at `c9dd19fb` has 1,319 rows with `problem`/`answer` fields. Map them to `openai/gsm8k` test items by index plus a question hash, so the paired bootstrap pairs the same items.
- **`300+300` backstop:** state that the 300 calib items stay stratified by MATH category (about 43 per category), as minimal is.
- **Live vs list rates:** `modal billing rates` gives L4 at `$0.80/h`, above the pricing page's `$0.74/h`. The `$0.01` canary is unaffected.

---

## 5. Facts verified (source)

| Claim in PLAN.md | Result | Source |
|---|---|---|
| Review-26 M1-M3 and S1-S8 fixes present in the v26 text | Present (s3.2, s3.3, s4.2, s4.3, s5, s6 header, s6.1, s6.2 step 1, s6.3 steps 4-5 and Go/No-Go, s7, s10); the S5 Environment-budget part rests on an unavailable feature (S2) | `git diff` v25 -> v26 |
| `modal` 1.7.0 (2026-12-01) requires Py >= 3.11 and drops Py 3.10 Function images; 1.6.4 warns | Correct; `requires_python <3.16,>=3.11`; 1.6.x last release 1.6.4 (2026-11-12) | pypi.org/pypi/modal/json; `modal changelog --newer` |
| DEER "repo GSM8K run-script values (`--threshold 0.95`, `--think_ratio 0.6`)" | Values exist, label wrong: the script and README run `--dataset "math"` on R1-Distill-14B, `--max_generated_tokens 16000` (M1) | GitHub API, `bashes/bash-vllm-deer.sh`, `README.md` at `c9dd19fb` |
| DEER argparse: threshold 0.95, think_ratio 0.9, max tokens 16384, policy avg1, points 1, max_judge_steps 10, prob_check_max_tokens 20, temperature 0.0, top_p 1.0 | Correct | `vllm-deer.py` lines 155-179 |
| DEER think cap = `max_len x think_ratio` | Correct: 13000 x 0.6 = 7,800 (M1) | `vllm-deer.py` line 275 |
| DEER hard-coded system prompt | Correct: "Please reason step by step, and put your final answer within \boxed{}." | `vllm-deer.py` lines 225, 280 |
| DEER trial answers sampled at the vLLM default | `temperature` commented out; vLLM 0.6.1 default 1.0, `seed=None` (M1) | `vllm-deer.py` line 432; `vllm/sampling_params.py` at `v0.6.1` lines 124, 128 |
| DEER `utils/grader.py` exists (MIT) | Correct; `math_equal`, `numeric_equal`; LICENSE MIT | GitHub API |
| DEER GSM8K test set | 1,319 rows, fields `problem`, `answer` | `data/gsm8k/test.jsonl` |
| docs/09 token-count guidance | "plus any exit or trial text" (line 286); LYNX counts `cue_len` | docs/09 lines 33, 286 |
| `vllm==0.6.1` deps | `torch==2.4.0`, `transformers>=4.43.2` (unbounded), Py >= 3.8; fresh compile picks `transformers==5.26.0` (S4) | PyPI JSON; `uv pip compile` (scratch) |
| Modal pricing: H100 `$4.29/h`, A100-80GB `$2.69/h`, Starter 10 GPUs | Correct (`$0.001192/s`, `$0.000747/s`) | modal.com/pricing |
| Modal bills CPU and memory on GPU containers | Correct; not in the ledger (S1) | modal.com/pricing; `modal billing rates --json` (`cpu_hour_cost 0.0473`, `mem_gib_hour_cost 0.008`, H100 `3.95`, A100-80GB `2.50`, L4 `0.80`) |
| Environment budgets | Team and Enterprise plans only (S2) | modal.com/docs/guide/budgets (Context7) |
| Workspace budget max "depends on prior successful charges"; spend limit default = usage limit minus credits | Correct (S3) | modal.com/docs/guide/budgets (Context7) |
| `gradio 6.33.0`, `trackio 0.46.0`, `harbor 0.28.0` (Py >= 3.12), `transformers 5.1.0`, `vllm 0.34.0` (Py >= 3.11, `torch==2.14.0`, `transformers>=5.16.1,<5.23.0`), `ruff 0.9.3`, gitleaks `v8.30.1` | All exist; pins match | PyPI JSON; GitHub releases API |
| docs/08 lines 33, 159, 161, 165, 166, 176, 261, 339; docs/09 lines 48, 224 | Match the plan's use | repo files |
| docs/08 line 163 for "REPRODUCTION.md uses 16" | Off by one: line 162 (note) | repo file |
| Arithmetic: W1 gates `$14.50` (6.50+1.00+1.50+1.50+2.00+1.99+0.01); Seed 0 `$95`; W1 `$109.50`; W2 `$45.51`; core `$155.01`; T4-kill 0.46 x 4.29 = `$1.97`; arms 3.8 x 4.29 = `$16.30`, 11.7 x 4.29 = `$50.19`; minimal 12.5 x 2.69 = `$33.63`; full-rest 18.7 x 2.69 = `$50.30`; Lor A `$200`, Lor `$290`; Maritime `$45` | All add up | PLAN s6.1, s7 (recomputed) |
| Power: SE 1.5 pp -> 52% / 95%; n=400 SE 2.72 pp -> 20% / 51% | Correct | recomputed |
| Speedup 36.3 h vs 13.4 h = 2.7x; W2 peak 9 GPUs | Correct | recomputed |
| Runner code exists; s6.1 target times still ahead | **False**: no runner paths in any branch; clock Sun 20:14 IST (M2) | `git log --all`, `git worktree list`, `date` |
| "Be honest about scale"; "we re-run your code"; Best Reproduction on Modal "easy to re-run" | Correct | org card lines 105, 229, 245 |
| Em dash / en dash / non-ASCII in PLAN.md | 0 / 0 / 0 | grep |

SCORE: 6/10
