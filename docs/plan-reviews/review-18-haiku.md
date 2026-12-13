# Review 18 (independent validator, Haiku) of docs/PLAN.md

**Target:** `docs/PLAN.md`, 41,995 bytes, revision v16 (HEAD `ba9f748`).
**Method:** I did not use earlier review conclusions. I checked the plan against the org card (`docs/sources/org-card-plaintext.md`, ground truth), docs/00, 08, 09, 10, 11, 12, 13, the pinned upstream repos (GitHub API), PyPI, the Hub, and the locally installed `modal 1.5.5`, `hf`, `agy`, and `trackio 0.46.0` CLIs.
**Classes:** PLAN DEFECT (wrong fact, wrong decision, rule violation, missing phase or gate, broken budget, infeasible schedule). IMPLEMENTATION DETAIL (exact flags, imports, pins). Only implementation details that no named gate would catch before GPU spend are must-fix.

---

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 6 | Solo, 5-paper, Space, verdict and prose rules match the org card. But the Modal fallback breaks the user's fixed `H100!` rule, trace scope is incomplete, the README sections are under-listed, and the file is over the 40 KB cap. |
| b | Factual correctness | 5 | Most numbers and pins check out. But `trackio sync` creates a Hub Space (the plan says "no Trackio Spaces"), the Modal spend control is misdescribed, `--events-per-rollout 40` is mislabelled "code-derived", and one LYNX cost bound contradicts its own arithmetic. |
| c | Completeness, setup to promotion | 5 | Every phase exists. But there is no workable spend-cap mechanism, no log-retention step, no trace completeness check, no action if T1 overruns, and no consistent Space-visibility step. |
| d | Feasibility for one person | 4 | Phase 1 (Sun Dec 6 to Mon Dec 7 AM) needs two runners, two smoke tests, two fresh-clone tests, a LYNX clean-room spec, an agy review, and Phase 0 setup. The eval gate will probably trigger on cost. |
| e | Edge cases and exception handling | 5 | Slip ladders exist, but the C-GRPO ladder breaks the pre-registered step-300 rule. There is no recovery if a budget cap cannot be set. The A100 fallback can proceed without approval below $84. |
| f | E2E tests and phase gates | 6 | T1 to T10 exercise real paths. But T8 cannot detect missing traces, no test covers the LYNX rule as docs/09 states it, and T7 compares against a Trackio dashboard the plan does not host. |
| g | Agent, tool, MCP, skill orchestration and trace publication | 4 | The agent matrix is sensible. But the Claude transcript slugs do not match disk and have no completeness gate, the agy scope is unfiltered, and the Trackio route creates Spaces. |
| h | Compliance with the user's Agents.md | 7 | No em dash in PLAN.md (0 hits). 0 `Co-Authored-By` trailers in the last 20 commits on this branch. No CHANGELOG edits planned. Gaps: no generated-file rule, and no trailer check in T8. |
| i | Win potential per award (incl. demo, community) | 5 | Best Reproduction on Modal and the Explainer are strong. E6 (Falsification) is nearly unreachable under the plan's FALSIFIED rule. E2 may be judged as not running the method. |
| j | Clarity and actionability | 5 | Mostly exact commands. But the Modal control has no UI path, the Phase 0 step 3 "check" is not a check, the T1 failure path is missing, and the file is 41,995 bytes. |

**Overall score = minimum = 4 (criteria d and g).**

---

## 2. MUST-FIX (numbered)

**MF-1. Spend control uses a mechanism that does not do what the plan assumes.**
- *Location:* PLAN.md L154 (Phase 0 step 1), L160 (G0 gate), L207 (ledger row), L222 (Hard Stop 1).
- *Class:* PLAN DEFECT (wrong fact; missing gate).
- *Problem:* The [Modal budgets doc](https://modal.com/docs/guide/budgets) says: a Workspace budget is set on the Usage & Billing page by Owners or Managers only (no CLI or API is documented). The maximum settable value "depends on prior successful charges", so a new or credit-funded workspace may refuse a $95 or $55 value. A spend limit "stops workloads that would incur additional out-of-pocket charges". Credit-covered work keeps running until the usage limit is reached, so the budget must equal the cap, not the balance. G0 says "spend-limits verified" but names no check, so it can pass while the cap is unset. Timeouts do not bound spend either: the C-GRPO G=32 arm at 64800 s is 18 h x $3.95 = $71.10 alone; with both arms at the plan's timeouts, the worst case is about $105 (GPU plus CPU) before eval, above the $84 cap.
- *Exact fix:*
  1. Replace "set Modal workspace spend limits" with: "In the Modal dashboard (Usage & Billing, Owner or Manager), set the **Workspace budget** to the planned cap for each workspace. Save a screenshot and `modal billing summary` output to `logs/`. G0 fails if the dashboard rejects the value."
  2. Set per-arm timeouts to 1.5x paper wall-clock: C-GRPO arm `21600` s, G=32 arm `64800` s.
  3. Add a pre-launch gate: `modal billing report --for today -r h --show-resources` must show remaining Workspace budget of at least the planned spend. (The report covers full intervals only, per its help text, so run it after the previous job ends.)
  4. Record in G0 that each workspace balance is at least cap + $5 (the C-GRPO workspace >= $100, the LYNX workspace >= $60).
  5. Decide explicitly: either the Seed 0 cap stays at $84 (accepting that a worst-case run can exceed it), or it is raised to about $105 with user approval.

**MF-2. `trackio sync` creates a public Hub Space, contradicting "no Trackio Spaces".**
- *Location:* PLAN.md L105 (Section 4.2 intro) and L156 (Phase 0 step 3).
- *Class:* PLAN DEFECT (wrong fact).
- *Problem:* The installed-version help for `trackio sync` (0.46.0 wheel, `deploy.sync`) says: "Sync a local project's database to a Hugging Face Space. If the Space does not exist, it will be created." The default is public unless `--private`. The plan's G0 check "verify `trackio sync --help`" would pass anyway. The auto-created Space would also sit outside the T8 and T9 scans.
- *Exact fix:* Delete `trackio sync` from the plan. Keep Trackio local and export metrics with `trackio export` (subcommand exists in 0.46.0; add `trackio export --help` to G0). Write the export to `results/trackio_metrics.json`. Change T7 to compare JSON, export, README, REPORT and figures. If a Trackio Space is ever created, add it to the Hub table and to the T8 and T9 scans.

**MF-3. LYNX verdict rule departs from docs/09 s3.6 without disclosure, making E6 nearly unreachable.**
- *Location:* PLAN.md L74 (`tolerance T = 3.0 pp`), L77 (disjoint partition).
- *Class:* PLAN DEFECT (wrong decision; undisclosed deviation).
- *Problem:* docs/09 s3.6 (made operational from the card) says: "Falsified if the gap is under 3 points" (point estimate), "REPRODUCED if V1 gap >= 3 points and V2 is not falsified", otherwise INCONCLUSIVE. The plan instead uses (a) `FALSIFIED iff U_deer < 3.0` (upper CI bound), and (b) `VERIFIED` only if `g_deer` is in [6.56, 12.56] plus extra conditions (`g_cot` in (0, 5.73], savings within 10 pp). With a paired SE of about 1.0 to 1.5 pp [INFERRED], the plan's FALSIFIED fires only when `g_deer` < about 0.1 to 1.0 pp. A real 2 pp gap, falsified under docs/09, becomes INCONCLUSIVE. A 4 pp gap, REPRODUCED under docs/09, also becomes INCONCLUSIVE. E6 (Falsification, $1,000 Lor) is the most likely route to that award, so this matters.
- *Exact fix:* Adopt docs/09 s3.6 as written, or keep a deliberate deviation. If deviating, label it as such in `lynx-repro/README.md`, put the user's decision in Phase 0 step 5, and add T3 boundary cases for every threshold the plan uses (for example `g_deer` = 2.9 and 3.0, `U_deer` = 3.0).

**MF-4. C-GRPO slip ladder breaks the pre-registered step-300 rule.**
- *Location:* PLAN.md L169 (C-GRPO time-box) against L55 (k_bar over steps 251-300) and L63-L66 (verdict rules).
- *Class:* PLAN DEFECT (broken pre-registration).
- *Problem:* "Switch to disclosed 100-step protocol (~$22/seed)" produces a run that the pre-registered rules cannot score, since they are defined on steps 251-300 at step 300. The card's falsification clause also refers to step 300 (docs/08 L33).
- *Exact fix:* Remove the 100-step option from the claim path. If C-GRPO misses Mon Dec 7 12:00 IST, the only options are: (i) drop the T4 determinism claim, or (ii) run a 100-step exploratory job labelled "not the claim; cannot emit VERIFIED or FALSIFIED", and report the Seed 0 verdict as INCONCLUSIVE with a protocol-deviation note.

**MF-5. A GPU-type fallback conflicts with a fixed user rule and can happen without approval.**
- *Location:* PLAN.md L38 (Modal GPU Rule, fixed decision), L251 (R-CMP-01 recovery).
- *Class:* PLAN DEFECT (fixed decision conflict).
- *Problem:* The fixed decision is "Always `gpu="H100!"` (never bare `H100`) for C-GRPO". R-CMP-01 falls back to `A100-80GB` and asks for user OK only "if >$84". Below $84 the switch would proceed automatically. The paper's hours are 1x H100, so the cost and time basis would change.
- *Exact fix:* Any change of GPU type for C-GRPO requires explicit user approval before launch, whatever the cost. If approved, label the run "hardware deviation (A100-80GB, not H100)" in REPORT.md, and recompute the cost table on A100 hours. The plan's own A100 numbers (G=32 alone, 25 to 35 h, $63 to $88 at $2.50/h) already exceed $84, so approval is needed anyway.

**MF-6. Trace scope names the wrong directories, is incomplete, and has no completeness gate.**
- *Location:* PLAN.md L144 (Claude row), L145 (agy row), L189 (Phase 4 step 1), L239 (T8).
- *Class:* PLAN DEFECT (missing gate; wrong fact for slugs).
- *Problem (verified on disk):*
  - The plan's slug `C--Dev-NeuripsXMLIntern` contains 0 `.jsonl` files.
  - The hackathon worktree folder is `C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research` (22 `.jsonl` files, including `<session>/subagents/`). The plan writes `...--hackathon-research` in an abbreviated form.
  - The `C--Dev` project folder holds 2 top-level sessions and 1 subagent transcript (about 2.3 MB, 30.9 MB, and 16.3 MB) that match the paper IDs or keywords. The plan does not list it.
  - The agy `brain` folder (`%USERPROFILE%\.gemini\antigravity-cli\brain\<id>\.system_generated\logs\transcript.jsonl`, path confirmed) holds conversations for all agy use, not only these papers.
  - "Touching either paper" has no mechanical definition. Keyword hits also reach unrelated folders (a keyword hit in `C--Dev-Wedding-Invite-Bride` and a `Pramana` worktree), so an unreviewed grep would include personal or unrelated transcripts.
  - No gate asserts that the MANIFEST matches the files on disk.
- *Exact fix:*
  1. List exact on-disk slug folders and agy conversation IDs in `traces/MANIFEST.csv`.
  2. Define inclusion by one fixed grep (for example `2611\.05591|2512\.05325|CGRPO|cgrpo|lynx-repro|lynx-reimpl|neurips26`). Save its hits to `traces/scan-hits.txt`.
  3. T8 asserts that MANIFEST rows equal the scan-hit files, per slug, by count and by name.
  4. Human review removes any unrelated project session, even if a keyword matches.
  5. Budget the HF upload size of the scrubbed 30.9 MB transcript.

**MF-7. Phase 1 is infeasible for one person without a go/no-go, and LYNX descope starts too late.**
- *Location:* PLAN.md L162-L170 (Phase 1), L170 (descope ladder start on Tue Dec 8 12:00).
- *Class:* PLAN DEFECT (infeasible schedule; missing gate).
- *Problem:* Sunday Dec 6 to Monday Dec 7 AM requires: C-GRPO `repro_cgrpo.py`, `verdict.py`, tests, lock, `$0` dry-run, prefetch, T1, T4, and T5a in a fresh clone; LYNX orphan branch, spec commit, `repro_lynx.py`, `verdict.py`, a `deer_image` build (vLLM and DEER pins), T2 with 20 DEER items, T4, T5a, and an agy review. Phase 0 adds Spaces, MCP registration, a trace trial, gitleaks, and secrets. The descope ladder only starts at Tue Dec 8 12:00, after most of this work is due.
- *Exact fix:*
  1. Add a go/no-go for LYNX on Sun Dec 6 18:00 IST. If T2 is not green by Mon Dec 7 18:00 IST, apply descope step (1) (MATH 1,000+500, 25 events, no MATH-500) immediately.
  2. Make the minimal LYNX path the default, and treat the full 2,800+1,400 build as the upgrade.
  3. Treat the clean-room spec commit as a disclosure step with its own time box, not as a gate that blocks C-GRPO.

**MF-8. PLAN.md is over the user's 40 KB cap.**
- *Location:* whole file; L3 (revision log text).
- *Class:* PLAN DEFECT (violates a fixed constraint).
- *Problem:* 41,995 bytes. This is over 40,000 bytes and over 40,960 bytes (40 KiB), so it fails either reading of "about 40 KB".
- *Exact fix:* Cut at least 1.1 KB, targeting 39,000 bytes or less. Remove the revision-log narrative in L3 and merge the duplicated descope text at L170 with the cost text at L213 to L215. Keep the decisions, gates and acceptance criteria.

---

## 3. SHOULD-FIX (numbered)

**SF-1. `--events-per-rollout 40` is labelled "code-derived".** (L72, L90 area.) docs/09 s3.3 step 5 calls it "decide: 40 per rollout to keep budget; paper's events count not stated [UNVERIFIED]". This is a budget decision. The plan's own rule requires code-derived values to be labelled as such, so relabel it "budget decision (docs/09 s3.3 step 5)" in the spec and REPORT.md.

**SF-2. LYNX low-end cost is below its own arithmetic.** (L211.) 12 A100-h x $2.50 = $30, not $29. Change "$29.00-48.00" to "$30.00-48.00".

**SF-3. Stretch funding assumes a workspace that may not exist.** (L213, L219-L220.) The user says a third workspace "may be added". $168 on it breaks the plan's own rule `sum(caps) <= balance - $5` unless it holds at least $173. State where Seeds 1-2 money comes from if no third workspace exists, or drop Seeds 1-2 and keep only E4.

**SF-4. The C-GRPO eval gate will probably trigger.** (L53, L164, L167, L209.) The pinned upstream `eval_pareto.py` uses HF `generate` with `BATCH_SIZE = 4` prompts and `num_return_sequences` chunks (verified at `dd4af76`). It does not use vLLM. Roughly 1,319 prompts x 32 samples at 256 and at 512 tokens, for two arms, is likely near or above $15 [INFERRED from typical step times; not measured]. Decide now whether the primary is greedy T=0 with Ave@32 at n=400 (the plan's own fallback), or whether a vLLM path is worth the pinned-commit deviation. T1 must record tokens per second so that the extrapolation is computed by a stated formula.

**SF-5. E2 may be judged as not running the paper's method.** (L17, L181.) E2 replays 200 stored reward vectors and applies the conformal rule. The card says a workflow "runs the paper's method side by side with earlier work on the same input" (org card L117). docs/12 D3 argues the replay is compliant. Judges look mainly at creativity and design, but the wording is literal. Add a live single-prompt lane on the trained adapter, or state the replay openly in the README and get the user's decision.

**SF-6. README section checklist under-lists the card's requirements.** (L272, L17.) The card requires E2 "why you built this workflow and why it helps the ML community" (L117). It requires E5 "why you chose this concept, what was confusing about it and how your Space explains it" (L119). L272 names only "why". List all of them in L272 and in the T7 or T9 checklist.

**SF-7. Agents.md coverage gaps.** (Section 2.2, T8 at L239.) (a) Add a generated-file rule: `workflow.json` and `*.lock` are generated and must not be hand-edited. (b) T8 must grep Hub-bound commit messages for `Co-Authored-By`. The branch is clean now, but the harness can add trailers, so the gate must enforce it.

**SF-8. T1 has no failure path.** (L167, L232.) If T1 exceeds $6, or throughput is too low to extrapolate, the plan says nothing. Define the action: stop, do not run the 300-step job, re-scope (drop the 512-token eval, or drop the secondary), and get user approval if it is still over cap.

**SF-9. Accuracy verdict odds are not put in front of the user.** (L58-L61, L53.) With M = -3.0 pp and one seed, the table shows about 34% (unpaired) or 52% (paired) chance of VERIFIED even if the paper is right. The plan labels this but does not show these odds in the Phase 0 step 5 decision. Show them there, and move the second-seed decision earlier (Mon Dec 7) so it can be funded. docs/08 s3.7 makes the same point.

**SF-10. Space visibility is inconsistent.** (L106 and Section 4.2 say `--no-private`; L158 offers "private until Dec 9-10".) State the creation flag for each option and add a visibility-flip check to T9. The card requires public Spaces at submission and judges "your Space as it was at your last submission".

**SF-11. Modal log retention is unverified.** (L173, L167.) `modal app logs --tail 1000000` is the only log source. Retention is not verified [UNVERIFIED]. At the end of each function call, write `modal app logs --timestamps` to `logs/<run>.log` in the repo or a Volume, and gate on the file being present.

**SF-12. Accuracy-based headline numbers should be checked against the pinned code.** The plan's T1 sanity check uses greedy values (52.2% at 256 tokens, 89.5% at 512), which docs/08 L175 says are "not re-verified". Make the T1 gate say "reproduced or flagged", not "matches".

---

## 4. Implementation notes (not must-fix)

Each of these is caught by a named gate before GPU spend, so it is listed here rather than as a must-fix.

- **DEER image pins.** `deer_image` in PLAN.md L90 lists four pins. DEER's `requirements.txt` at `c9dd19fb` also lists `flash_attn`, `python_dateutil`, `word2number`, `Pebble`, and `timeout-decorator`. T2 (20 DEER items) catches a missing dependency.
- **`t5-clean` environment.** T5a runs `modal run -e t5-clean`, but the plan never says `modal environment create t5-clean`. T5a catches it.
- **agy invocation.** L165 has `agy -p ... --mode plan` with a stdout redirect. The flag `--dangerously-skip-permissions` (used in docs/11) is absent, and plan mode may not write the file. A G0 agy smoke test catches it.
- **`repro_cgrpo.py` stage table.** The L129 table merges LYNX stage names into the C-GRPO CLI. T7 (CLI check against Section 4.4) catches it, but the table should be split.
- **Parallel arms.** "Both arms in parallel" under one `--detach` call needs two spawned functions. T1 or T4 catches a serial run.
- **A100 fallback checkpointing.** A G=32 arm at 25 to 35 h exceeds the 24 h Modal timeout, so the fallback needs checkpoint and resume across calls. Covered by MF-5 once approved.
- **Harbor layout.** The example RL environment `neurips26-rl-env-faq-2601.20251` uses `tasks/<name>/{environment/ (Dockerfile, data/), instruction.md, task.toml, tests/ (Dockerfile, test.sh, verifier.py)}`. The plan's L98 layout matches, but it should add `tests/Dockerfile` and `environment/data/`. Open question L289 item 5 can be closed on this evidence.
- **`ruff==0.9.3` pin.** It exists on PyPI but is old (latest 0.17.6). Acceptable if pinned on purpose.

---

## 5. Verified facts checked

All checks were run in this session unless marked otherwise.

1. **Deadline and calendar.** Org card L145 and L237: Dec 13, 23:59 AoE. Dec 13 23:59 UTC-12 = Dec 14 11:59 UTC = Dec 14 17:29 IST. Correct. Weekdays Sat Dec 5 to Mon Dec 14 are correct (`date`).
2. **Org card rules matched by the plan.** Solo or team, one submitter per Space, 5 papers per person, one public Space per paper with code, environment, results, logs, verdict, and trace (L195-L211). Form fields (L213). "The experiments ran on Modal" tick (L125). Award categories and prizes (L255-L275). RL env format: Harbor or OpenEnv dataset, tags `rl-environment` plus `harbor` or `openenv`, plus a model with base versus trained reward (L115). Plan matches all of these.
3. **Form Space.** The org has 111 Spaces (listed without token). None is a submit or form Space, so the form is still not live.
4. **C-GRPO commit and license.** `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` exists (2026-09-30, MIT).
5. **C-GRPO pins.** `requirements.txt` at `dd4af76` pins torch 2.5.1, transformers 5.1.0, peft 0.18.1, datasets 4.5.0, accelerate 1.12.0, safetensors 0.7.0, numpy 1.26.4, tqdm 4.67.3, tensorboard 2.20.0. The plan matches. It adds `trackio==0.46.0` on top.
6. **C-GRPO claim numbers.** docs/08 s1.1 and Table 7: 57.2 vs 54.8, 10.4 vs 32 rollouts, 3.8 vs 11.7 H100-h. The falsification clause quoted at docs/08 L33 matches the plan's quotation (L51).
7. **Binomial SEs.** SE = sqrt(0.57 x 0.43 / 1319) = 1.36 pp. Unpaired SE(D) = sqrt(2) x 1.36 = 1.93 pp. The P(VERIFIED | D = 0) table at L59-L61 reproduces: M = -3.0 gives 34% (unpaired) and 52% (paired); M = -5.0 gives 74% and 92%. Arithmetic correct.
8. **LYNX commit and license.** `e62c6c2f...` exists (2025-12-24). GitHub LICENSE endpoint returns 404 (confirmed). Hub model `farukakgul/LYNX` carries tag `license:apache-2.0` (confirmed).
9. **DEER commit and license.** `c9dd19fb...` exists (2025-07-07, MIT). Its requirements pin `vllm<=0.6.1`, `sympy==1.12`, `antlr4-python3-runtime==4.11.1`, `latex2sympy2==1.9.1`. The plan's pins match; `flash_attn` is omitted (see Section 4).
10. **LYNX Table 2.** docs/09 s1.3: LYNX c=0.90 78.70%, 792.24 tokens, -54.8%; DEER 69.14%, 716.45 tokens, -59.1%; CoT 75.97%, 1,751.23 tokens. The plan's numbers at L74 and L77 match. Gap 78.70 - 69.14 = 9.56 (correct).
11. **LYNX MATH build sizes.** 2,800 train and 1,400 calibration problems, 13,000-token cap, T = 0.6 (docs/09 s1.2, s3.3 step 5). The plan matches. The 40-event value is a budget decision (SF-1).
12. **Model pins.** `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28` exists on the Hub. `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B` is tagged MIT.
13. **PyPI pins.** Every pinned version in PLAN.md L120-L124 and L154-L156 exists on PyPI: vllm 0.34.0 and 0.6.1; torch 2.14.0 and 2.5.1; transformers 5.22.2 and 5.1.0; scikit-learn 1.9.1; datasets 5.2.0 and 4.5.0; accelerate 1.16.0 and 1.12.0; sympy 1.14.0 and 1.12; numpy 2.3.5 and 1.26.4; tqdm 4.70.1 and 4.67.3; trackio 0.46.0; gradio 6.33.0; pandas 3.1.2; plotly 7.2.0; ruff 0.9.3; peft 0.18.1; safetensors 0.7.0; modal 1.5.5; tensorboard 2.20.0; antlr4-python3-runtime 4.11.1; latex2sympy2 1.9.1.
14. **Internal LYNX consistency.** `vllm==0.34.0` requires `torch==2.14.0` and `transformers>=5.16.1,<5.23.0` (PyPI metadata). The plan's torch 2.14.0 and transformers 5.22.2 are consistent.
15. **trackio 0.46.0.** Extras `gpu` and `mcp` exist. `trackio sync` creates a Space if none exists (CLI help text and the `deploy.sync` docstring). `trackio export` subcommand exists. `trackio dashboard`, `trackio status` exist.
16. **gr.Workflow.** `class Workflow` is defined in `gradio/workflow.py` of the 6.33.0 wheel, and exported from `gradio/__init__.py`. The plan's top-level `gr.Workflow` is real.
17. **Modal live rates.** `modal billing rates` (run locally): H100 $3.95/h, A100 80 GB $2.50/h, CPU $0.0473/core-h, memory $0.008/GiB-h. The plan's figures are current. docs/08 and docs/09 use stale $4.29 and $2.69.
18. **Modal budgets.** [Modal budgets doc](https://modal.com/docs/guide/budgets) (read via a subagent): dashboard-only setting by Owners or Managers; maximum depends on prior successful charges; spend limit stops only out-of-pocket charges; environment budgets need Team or Enterprise plans. Basis for MF-1.
19. **Modal CLI flags.** `modal billing report --for ... -r h --show-resources`, `modal app logs --tail N --timestamps`, `modal run --detach -e --profile`, `modal secret create --from-dotenv`, `modal volume create`, `modal environment create`, `modal profile list` all exist in 1.5.5. Reports cover full intervals only.
20. **hf CLI.** `hf repos create --type space --sdk static --no-private` is valid. `hf auth whoami --format json` is valid. `hf upload`, `hf download`, and `hf skills add` exist.
21. **agy CLI.** `agy -p`, `--model`, `--mode plan` exist. `agy mcp add -t http` is valid, and http URLs are auto-detected. `--dangerously-skip-permissions` exists. The agy transcript path `brain/<id>/.system_generated/logs/transcript.jsonl` exists on disk.
22. **Hub trace tag.** The public dataset `Karthur/hf-chat-traces` carries `format:agent-traces` and `agent-traces`, so the plan's G0 tag check is feasible.
23. **C-GRPO eval generator.** Pinned `eval_pareto.py`: `BATCH_SIZE = 4`, HF `generate`, `num_return_sequences` chunks; no vLLM (SF-4).
24. **Transcript slugs on disk.** Worktree slug: 22 `.jsonl` files. `C--Dev-NeuripsXMLIntern`: 0. `C--Dev`: paper-matching files of about 2.3 MB, 30.9 MB, and 16.3 MB (MF-6).
25. **gitleaks** is installed (scoop shim).
26. **Em dashes.** 0 occurrences of U+2014 in PLAN.md.
27. **Co-Authored-By.** 0 in the last 20 commits on this branch.
28. **No Hub submit or form Space** under the org at review time (see item 3).

---

## 6. What I did not check

- Modal's 24 h maximum timeout: carried from earlier reviews, not re-fetched this session.
- Individual claim cards for the 2,075-paper list: out of scope.
- docs/00 section 0, docs/10 section 1 and docs/13 were spot-checked, not read in full.
- The LYNX numbers were checked against docs/09 (which records the arXiv HTML fetch), not against the paper PDF.
- Lor, Maritime, Codex exports, and `agy` transcript contents beyond path existence.
- Whether the trace privacy scan (gitleaks and the denylist) detects every secret class, since I did not run it on the transcripts.

---

## 7. Bottom line

The plan is well organised and most of its pins, commands, and rule readings hold up against primary sources. Eight must-fix items block a bet on it as written: the Modal cap mechanism (MF-1), the Trackio Space claim (MF-2), the LYNX falsification rule (MF-3), the C-GRPO step-300 slip path (MF-4), the GPU fallback without approval (MF-5), the trace scope and completeness (MF-6), the Phase 1 schedule (MF-7), and the 40 KB cap (MF-8). Each has a concrete fix above.

SCORE: 4/10
