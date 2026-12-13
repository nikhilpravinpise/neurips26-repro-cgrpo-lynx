# Review 22 (independent validator, Haiku): docs/PLAN.md

**Audited file:** `docs/PLAN.md` at git HEAD (commit `97e6198`, "Plan revision 21"), 44,150 bytes.
**Method:** read PLAN.md in full; read the org card (`docs/sources/org-card-plaintext.md`) as ground truth; grep-checked the cited dossiers (docs/00, 02, 08, 09, 10, 12); checked primary sources (PyPI JSON for every pin, GitHub API for SHAs and licences, HF API for model revisions and tags, modal.com/pricing HTML, Modal and Harbor and Gradio docs via Context7, trackio 0.46.0 wheel, local `hf` 2.2.0 `--help`). Scratch files are in `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan`. Earlier reviews were not used as evidence.

## 1. Criterion scores

| Criterion | Score | Justification |
|---|---:|---|
| (a) Rule compliance and eligibility | 7 | Public-Hub, scrub, and submission rules are followed; no em dash (0 found); co-author guard present. Deduction: the E2 "runs the paper's method" wording is met by a precomputed replay by default (SF-5). |
| (b) Factual correctness | 7 | Pins, SHAs, licences, prices, CLI flags and org-card numbers verify (section 4). Errors: config.py defaults misattributed (SF-3); verdict power assumes D=0 as "faithful" (SF-2). |
| (c) Completeness, setup to promotion | 7 | Every phase, submission, trace and promotion step is present. Gaps: residual seeds and LYNX full upgrade are unscheduled (MF-3); the live E2 lane is a cut-ladder item (SF-5). |
| (d) Feasibility in time and budget | 5 | The Seed 0 "hard cap" of $95 cannot hold under the stated mechanism (MF-2). About $197 of Modal credits is not on the timeline (MF-3). Runners by Sun 08:00 for two papers is aggressive for one person. |
| (e) Edge cases and exception handling | 6 | Good risk table (s9) with fail branches for T4 resume, LYNX slip, and H100 to H200. Weak where the fail branch needs money the cap no longer allows (MF-2 note). |
| (f) E2E tests that exercise real paths and gate phases | 6 | T1 is a real Modal run, T2 a real vLLM run, and T5a a fresh clone. T6 Playwright covers E2 and E5 but not the E1 or P2 Space pages. The T10 form dry-run cannot run until the form opens. |
| (g) Agent, tool, MCP and skill orchestration; trace publication | 6 | Agent matrix is clear and traces are scrubbed and staged. The `agy` transcript path is UNVERIFIED until G0. ML Intern, which the org card calls the main focus, has a minor role (SF-8). |
| (h) Compliance with the user's Agents.md rules | 8 | Plain dash only (0 em dashes); co-author hook and check; no hand-edited CHANGELOG or generated files; swarm approval; E2E-first bug fixes; lint and flakiness zero tolerance. |
| (i) Win potential per award, including demo and community choice | 6 | Two-paper thesis, verdict rules and the Modal award are strong. E2 replay weakens the workflow entry. Community choice rests on Space likes, which is an [INFERRED] mechanism. |
| (j) Clarity and actionability | 6 | Commands, names, dates and gates are concrete. The header revision label is stale (SF-7). The file is 44 KB against a 40 KB cap (MF-1). Many [UNVERIFIED] flags remain, but each has a G0 gate. |

**Overall score = minimum of the ten = 5.**

## 2. MUST-FIX (plan defects)

**MF-1. Plan exceeds the size cap.**
- Location: whole file. The header and s1 say the plan is capped at about 40 KB; the reviewer cap is 40,960 bytes.
- Problem: `docs/PLAN.md` is 44,150 bytes (`wc -c`, 2026-12-05 23:16 file time). That is about 3.2 KB over the cap.
- Fix: cut at least 3,300 bytes. Candidates with no loss of gates: (i) s7 "Rates" and "Balances" paragraphs restate s2.1 and s6.2 step 1 (merge them); (ii) s6.2 step 4 (trailer mechanics) can be one sentence plus a pointer to T8; (iii) s9 rows R-CMP-01 and R-BUD-02 repeat s7 hard stops (keep the risk ID, delete the prose); (iv) s10.3 item 4 repeats s5. Re-run `wc -c docs/PLAN.md` and confirm `<= 40960`.

**MF-2. The Seed 0 "hard cap" of $95 cannot hold under the stated mechanism.**
- Location: s7, Modal ledger row "Modal (rule 1) Seed 0: $95.00 hard cap, $77-90 expected"; s6.1 row "Seed 0 C-GRPO arm; eval" and "Seed 0 G=32 arm; eval"; s3.1 "Eval ladder (`<= $15` per arm)"; s7 hard stop 2 ("a container at its cap is stopped").
- Problem: the training arms have no dollar cap, only wall-clock timeouts. At the plan's own rate ($4.29/h, pricing page `0.001192 $/s`, checked):
  - C-GRPO arm timeout `21600 s` = 6 h x $4.29 = **$25.74**;
  - G=32 arm timeout `64800 s` = 18 h x $4.29 = **$77.22**;
  - sum of arm timeouts = **$102.96**, already above the $95 row cap before any eval.
  - Eval rungs add up to $15 per arm, i.e. up to $30. Worst case is about **$133**, against the $107 rule-1 workspace assumption.
  - Even if the evals run to their caps and the arms run to expected length: $66.49 (15.5 H100-h, docs/08 s6 line 245) + $30 = $96.49, already above $95.
- Fix: replace the timeout-only mechanism with per-arm dollar caps that sum to the row cap, and set each Modal timeout to `cap / $4.29`. Proposed: C-GRPO arm cap **$20.00** (timeout 16,800 s; expected $16.30); G=32 arm cap **$60.00** (timeout 50,400 s; expected $50.19, 20% headroom); each eval shard set cap **$7.50** (expected about $5.36 per arm). Sum: 20 + 60 + 7.50 + 7.50 = **$95.00**. State the consequence in s3.1 and s9: the G=32 no-resume branch (T4 fail) can no longer rerun the arm in full after a late crash; the claim then becomes INCONCLUSIVE, not a rerun. Update the s3.1 eval ladder to the per-arm cap and re-check that `T1` extrapolations fit $7.50 per arm, or move the eval ladder to a cap that does.

**MF-3. Residual Modal credits and their workloads are not scheduled; the fixed "maximum parallelism" decision is not met.**
- Location: s6.1 table row "Seed 1 full or C-GRPO-only extra seeds (conditional) | residual workspace | only after the G2 pass"; s6.4 step 1 ("Seed 1 ... only if a workspace residual after G2 is `>= $95`"); s7 rows "Seed 1 full" ($95), "C-GRPO-only extra seeds 1 and 2" ($25 each), "LYNX full upgrade" (~$60, "takes what is left after LYNX minimal").
- Problem: these rows total about **$205**, and none has a start time, end time or critical-path entry. The plan's core Modal spend is $152.51 of the ~$350 total, so about **$197** of Modal credit is not on the timeline. The fixed decisions require every seed and both C-GRPO arms as concurrent containers, and the LYNX stages that do not depend on each other to run in parallel. The LYNX full upgrade needs `2,800+1,400` build shards, which do not depend on the minimal run, but the plan queues them behind it. "Maximise useful compute" is not met.
- Fix: (i) at G0, decide the residual placement from the measured balances (the decision needs no later data). (ii) Add explicit s6.1 rows: C-GRPO-only extra seeds 1 and 2 on the residual workspace at **Sun 10:15 IST**, each with its 3.8 H100-h arm and its eval, and their end times; Seed 1 full at the same 10:15 start if a workspace holds `>= $95` at G0, else drop it at G0 (not on Monday). (iii) LYNX full `build-math` shards start with the minimal shards on `<W2-profile>` or the residual workspace, gated on T2 only, with a cap set at G0. (iv) Recompute the critical path with these rows; if they fit the same 14.3 h window, say so; if not, say which row moves. Leave any residual unused only with a named trigger and a reason.

## 3. SHOULD-FIX

**SF-1. The G=32 arm waits for G2 (10:00); it could start after T1.**
- Location: s6.1 "Fan-out ... 10:15"; s6.3 Go/No-Go; s6.1 critical path.
- Problem: the plan's own rule says a T4 determinism failure "drops the determinism claim" and the T4 resume fail branch "relies on the timeout". Neither requires waiting for G2. T1 ends about 09:00. Starting the G=32 arm at T1 green saves about 45-75 minutes of the 14.3 h critical path.
- Fix: start the G=32 arm at T1 green (`T1 <= $6.50`, rung logged), and keep T4 as a gate on the claim, not on the launch. State the saving.

**SF-2. The verdict-power figures use D=0 as the "faithful run"; the paper's own gap is +2.4 pp.**
- Location: s3.1 "Verdict power".
- Problem: the paper and card report 57.2 vs 54.8, a paired gap of +2.4 pp (docs/08 line 33, Table 2). Arithmetic check: unpaired SE 1.93 and paired SE 1.50 are correct for `p=0.57, n=1,319`. At D=0 the plan's 34% and 52% are right. At D=+2.4 pp (normal approximation, ignoring the k-bar clause): unpaired `P(L_D > -3.0) ~ 80%`, paired `~ 95%`. The metric conflict (docs/08 s2.4) makes D uncertain, so report both.
- Fix: state the power at D=0 and D=+2.4, say which is the prediction, and say that INCONCLUSIVE at D=0 is a real possibility. Also say that P(VERIFIED) needs the k-bar clause too, so the figures are upper bounds on the D clause alone.

**SF-3. The `config.py` defaults list is misattributed.**
- Location: s3.1, "Startup `assert`s block the `config.py` defaults (`3B`, `K={2..16}`, `4000`, `100` steps, `16` rollouts)".
- Problem: docs/08 line 148 says `config.py` defaults to **300 steps**; the 100-step value is the REPRODUCTION.md example (docs/08 line 148, line 190). docs/08 line 162 gives 16 rollouts for the REPRODUCTION baseline example, not `config.py`. `3B` (line 143) and `n_train 4000` (line 149) are correct. `K={2..16}` is not verified here.
- Fix: rewrite as "`config.py` defaults: `qwen2.5-3b`, `n_train 4000`, `n_cal 400`, `steps 300`; the REPRODUCTION.md example uses 100 steps and 16 rollouts; the asserts block the defaults at their correct values." Gate: `T7` CLI check.

**SF-4. Stated T4 caps do not match the stated time estimates.**
- Location: s6.2 Phase 1 step 1 and s7 row "T4-A `$1.00`, T4-B `$1.00`"; s6.1 "`<= 0.25 each`".
- Problem: `0.25 x $4.29 = $1.07`, above the `$1.00` cap. Either the estimate or the cap is wrong.
- Fix: set the cap to `$1.10`, or the estimate to `<= 0.23 h`, and keep the ledger sums consistent (`$12.00` total becomes `$12.20`; re-check against the rule-1 threshold).

**SF-5. E2 default is a precomputed replay; the org card says the workflow "runs the paper's method".**
- Location: s1.1 (E2 entry), s6.2 step 6 ("the `E2` replay default (live lane only if HF Inference works within `$5`)"), s6.5 step 1 ("Logged-out replay works"), s7 HF row.
- Problem: org card (What each entry needs, Workflow app): "A public gr.Workflow Space ... that runs the paper's method side by side with earlier work on the same input." The replay was a deliberate choice (docs/12 Option 3A, "Reliability beats live GPU fragility", line 369), but it is a judgement call against the card's wording. The live lane is also the first cut.
- Fix: decide now whether the default is live or replay. If replay, state in the Space README and the form text that outputs are precomputed by the same method on the same 200 items, and make the live lane a G4 gate with a named cap, not a cut item. Either way, the org-card sentence should be quoted in s1.1 so the reviewer can see the compliance argument.

**SF-6. Verdict power and the pre-registered rung.**
- Location: s3.1 eval ladder, rung (b) "`Ave@32` n=400 (primary)".
- Problem: the verdict rule is defined on `n=1,319`, but rung (b) moves the primary metric to `n=400`. That lowers power and makes INCONCLUSIVE much more likely. The rung is chosen by T1 before Seed 0, so it is pre-registered, but its effect on the verdict is not stated.
- Fix: state, for each rung, the expected verdict power (SF-2 arithmetic with `n=400`), and whether rung (b) changes the "primary" definition in the verdict section.

**SF-7. Header revision label is stale.**
- Location: line 3 ("Revision: v20 (HEAD is v19)").
- Problem: git HEAD is commit `97e6198` ("Plan revision 21"), and the file's text cites `review-21-haiku.md`. The label does not match the commit log.
- Fix: set the label to the revision of the committed file and remove "HEAD is v19".

**SF-8. ML Intern has a minor role for an agent the org card calls the main focus.**
- Location: s5 matrix; s6.2 step 1; s10.2 "Agents" entry.
- Problem: ML Intern is used for paper triage, `config.py` and setup, and a screenshot. The reproduction runs are done by Claude Code, and the LYNX and C-GRPO runners are written by Claude Code. Judges read "ML Intern is the main focus" (org card FAQ). A thin ML Intern role may score poorly on the agent criterion and makes the ML Intern trace a small artifact.
- Fix: give ML Intern one real reproduction stage with its own trace (for example, the LYNX baseline run or the C-GRPO eval-only rerun), or write down why it is not.

## 4. Implementation notes (not must-fix; each is caught by a named gate or is minor)

- **N-1. Eval `K_MAX` default is 64.** docs/08 line 161 says `eval_pareto.py` `K_MAX` defaults to 64; the plan's eval assumes 32 samples per prompt (s3.1, "4 prompts x 32 samples") and passes no `--k-max 32`. Caught by T1 only if T1 uses the same eval flags. Add `--k-max 32` to the eval CLI in s4.4 and to T1.
- **N-2. Trackio CLI names.** The trackio 0.46.0 wheel has `list`, `get`, `metric`, `metrics`, `export` subcommands, `--format lean` and `--json`. The plan's commands exist; G0 runs them.
- **N-3. Modal CLI names not checked.** `modal profile list` and `modal environment create` were not verified here; `modal billing report` (`--for`, `--json`, `--show-resources`), `modal billing rates`, `modal app logs -f --timestamps`, and `modal run --detach` were. G0 runs the rest.
- **N-4. `agy` transcript path** is marked UNVERIFIED in s5 and is gated at G0. Fine as written.
- **N-5. LYNX probe activation** ReLU (code) vs GELU (paper App. B) is unresolved (docs/09 line 169). The plan discloses this; no gate can resolve it without the PDF. Acceptable.
- **N-6. Modal pricing-page vs `modal billing rates`.** The page gives $0.001192/s (H100 SXM5) and $0.000747/s (A100 80GB). The plan's caps use these, and it records that the CLI showed $3.95/h and $2.50/h. That discrepancy is correctly flagged; G0 records the shown rate.
- **N-7. Starter concurrency 10 GPUs.** Supported by docs/02 line 452; Modal's own pricing page was not re-checked for the GPU concurrency line. G0 records it.
- **N-8. Harbor.** `harbor run -p <task> -a oracle -e docker` and the `nop` agent match the current Harbor docs; the task layout (`instruction.md`, `task.toml`, `environment/`, `solution/`, `tests/`) matches. T3 needs Docker running locally.
- **N-9. Gradio `gr.Workflow`.** `gr.Workflow(graph="workflow.json", bind=...)` exists in the docs. Bound functions get one output port; media ports must be typed in JSON. The plan's constraint (single-output text or number; no hand-edit of multi-output ports) matches the docs.

## 5. Verified facts checked

All checked on 2026-12-05 unless noted.

- **Deadline:** Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST (org card; docs/00 s1).
- **Pins (PyPI JSON):** every pinned version in s4.3 exists, including `modal 1.5.5`, `gradio 6.33.0`, `pandas 3.1.2`, `plotly 7.2.0`, `torch 2.5.1` and `2.14.0`, `transformers 5.1.0` and `5.22.2`, `peft 0.18.1`, `datasets 4.5.0` and `5.2.0`, `accelerate 1.12.0` and `1.16.0`, `safetensors 0.7.0`, `numpy 1.26.4` and `2.3.5`, `tqdm 4.67.3` and `4.70.1`, `tensorboard 2.20.0`, `trackio 0.46.0`, `scikit-learn 1.9.1`, `sympy 1.14.0` and `1.12`, `ruff 0.9.3`, `vllm 0.34.0`, `latex2sympy2 1.9.1`, `antlr4-python3-runtime 4.11.1`.
- **vLLM dependencies:** `vllm 0.34.0` requires `torch==2.14.0` and `transformers<5.23.0,>=5.16.1`. The plan's `transformers==5.22.2` and `torch==2.14.0` satisfy this.
- **Gradio extras:** `gradio 6.33.0` provides `oauth` and `mcp`, matching `gradio[oauth,mcp]`.
- **trackio extras:** `trackio 0.46.0` provides `gpu` and `mcp`, matching `trackio[gpu,mcp]`.
- **CGRPO:** `AryaFayyazi/CGRPO` commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` exists; repo licence MIT (GitHub API).
- **LYNX repo:** `farukakgul/LYNX` commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f` exists; `LICENSE` returns 404 and the repo licence is null (GitHub API). The Hub model tag reads `license:apache-2.0` (HF API). The plan states both facts correctly.
- **DEER:** `iie-ycx/DEER` commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b` exists; licence MIT (GitHub API).
- **Qwen2.5-7B-Instruct:** HF revision `a09a35458c702b33eeacc393d103063234e8bc28` matches the plan.
- **DeepSeek-R1-Distill-Qwen-1.5B:** HF tag `license:mit`, matching s3.2.
- **Modal rates (modal.com/pricing):** H100 SXM5 `$0.001192/s` = $4.29/h; A100 80GB `$0.000747/s` = $2.69/h. Both match the plan's caps. Starter: "$30 of compute per month", matching the plan.
- **Modal `gpu="H100!"`:** avoids the automatic H200 upgrade (Modal GPU docs). Function timeout range 1 s to 24 h; the plan's 64,800 s is in range.
- **Modal CLI:** `modal billing report` (`--for`, `--json`, `--show-resources`), `modal billing rates`, `modal app logs -f --timestamps`, `modal run -d/--detach`, `-e/--env` all exist.
- **Harbor CLI:** `harbor run -p <path> -a oracle -e docker` and `-a nop` are current; task directory layout matches.
- **Gradio Workflow:** `gr.Workflow(graph=..., bind=...)`; signature inference gives text, number and boolean ports; media ports must be declared in JSON (Gradio workflows guide).
- **`hf` 2.2.0:** `hf repos create` accepts `--private / --no-private` for all repo types, so the plan's `--no-private` flag is correct. `hf auth whoami --format json` exists.
- **Trace privacy:** new datasets created by the ML Intern export start PRIVATE (docs/02 line 96; docs/10 s7). The plan's staging path is correct. The share-menu label is "Push trace to a dataset" (docs/10 line 64); the plan's `[UNVERIFIED label]` caution is right.
- **Credits:** Lor $200 then $100, 1 month, no card; Modal $100 with card; Maritime $50, 1 year; HF $20 then $10 (org card; docs/02 lines 33-36). Lor pricing `$4/GPU-hr` per whole 8x H100 node (docs/02 line 609) matches the plan.
- **Modal concurrency:** Starter `10 GPU` concurrency (docs/02 line 452; consistent with the search results, not the live page).
- **Paper numbers:** C-GRPO claim 10.4 vs 32, 68% reduction, 57.2 vs 54.8, 300 steps (docs/08 lines 33, 46-49, 57-63); GPU-h 3.8 (C-GRPO) and 11.7 (G=32) (docs/08 line 101); LYNX c=0.90 78.70 / 69.14 / 75.97, g_deer 9.56, g_cot 2.73 (docs/09 lines 19, 72).
- **Arithmetic checked:** 18.0 H100-h x $4.29 = $77.2; 12.5 A100-h x $2.69 = $33.6; <W2-profile> gates $5.51; core Modal caps $152.51; the 14.3 h critical path (08:00 to 22:20); serial sum 35.4 h; 35.4 / 14.3 = 2.5x. All correct. The Seed 0 row cap is not (MF-2).
- **Em dash:** 0 in `docs/PLAN.md`.

## 6. Notes on what I did not verify

- The three Modal workspace balances and the Starter GPU concurrency on each account: G0 items; not checkable from here.
- The form is not yet live; the T10 dry-run and the Dec 5-10 timing are not checkable.
- The ML Intern "Publish Trace" flow and the agy transcript path were not exercised.
- P(VERIFIED) figures are normal-approximation estimates from the plan's own SE values, not simulations.

SCORE: 5/10
