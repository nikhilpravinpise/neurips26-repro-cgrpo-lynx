# Review 19 (independent validator, Haiku) of docs/PLAN.md (v17)

Scope: docs/PLAN.md (39,163 bytes, under the 40 KB cap; 0 em dashes).
Ground truth: docs/sources/org-card-plaintext.md (v20).
Cross-checked: docs/00 s0, docs/08, docs/09, docs/10, docs/11, docs/12, docs/13, plus live sources (PyPI JSON, GitHub API, Hugging Face Hub, modal.com docs and pricing page, Context7 Gradio docs, gradio 6.33.0 and trackio 0.46.0 wheels, local modal 1.5.5, hf 2.2.0, agy 1.5.25, local Claude Code transcript slugs).
Fixed user decisions (credits, Modal primary, max parallelism, 40 KB cap) were not scored down.

## Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 6 | Submission runbook lists the Modal tick as a build category (SF7); LYNX rule attributed to docs/09 s3.6 but differs in two places (MF3). |
| b | Factual correctness | 4 | `trackio export` is lean-only in 0.46.0 and cannot write the JSON the plan relies on (MF1); the cap rate and the public pricing page are not reconciled (MF2). |
| c | Completeness, setup to promotion | 6 | Full chain is present; missing log capture that survives Starter log retention (MF4), an E6 Hub row (SF4), and a form-not-live fallback (SF5). |
| d | Feasibility (one person, time, budget) | 4 | About 25 gated deliverables and three Modal images before the Dec 7 12:00 IST decision; the C-GRPO budget has zero margin (MF2); no Phase 0 slip list (MF6). |
| e | Edge cases and exception handling | 6 | Good R-* register, but misses Starter 1-day log retention, the 10-GPU concurrency ceiling, and the workspace-budget maximum rule (SF10, SF11). |
| f | E2E tests exercise real paths and gate phases | 6 | T1, T2, T4, T5a, T6 and T9 exercise real code paths; T7 needs a JSON export that does not exist (MF1); G0 only checks `trackio export --help`. |
| g | Agent, tool, MCP, skill orchestration and trace publication | 5 | "Publish Trace" label does not match the code (SF1); agy transcript path unverified and agy weekly quota at 55% (SF2). |
| h | Compliance with the user's Agents.md rules | 7 | No em dash, no co-author lines, no CHANGELOG edits; the subagent fan-out is covered by fixed decision 2b, but needs a one-line approval record (SF6). |
| i | Win potential per targeted award (incl. demo, community) | 7 | Good fit for Best Reproduction on Modal, falsification and workflow; a point-estimate FALSIFIED is attack-prone (MF3); M=-5.0 pp makes the accuracy test nearly uninformative (SF7). |
| j | Clarity and actionability | 6 | Most commands check out, but there is no timed schedule table (MF5), IDs are mixed with category names (SF7), and two rate sets appear without reconciliation (MF2). |

Overall score = minimum of the ten criteria = **4** (driven by b and d).

---

## MUST-FIX (numbered)

**MF1. PLAN DEFECT - wrong command for the metrics JSON.**
- Location: s4.2 line 110 ("export `results/trackio_metrics.json` via `trackio export`"); s6.4 step 2 (line 188); s8 T7 (line 239); s10.2 checklist (line 275).
- Problem: In trackio 0.46.0 the `export` subcommand accepts only `--format lean` and writes a Lean 4 module (`trackio/cli.py`, `export` parser, `choices=["lean"]`; `trackio/lean_export.py`). It cannot produce `trackio_metrics.json`. The G0 gate (s6.2 step 3, line 167) only runs `trackio export --help`, so the error surfaces on Dec 8-11 in T7.
- Fix: Produce `results/trackio_metrics.json` with the 0.46.0 JSON commands `trackio list metrics --project <p> --run <r> --json` and `trackio get metric --project <p> --run <r> --metric <m> --json` (both flags verified in the wheel), or with trackio's Python API (`trackio/api.py`). Add to G0 a run of the JSON command on a throwaway project. Replace "trackio export" in lines 110, 188, 239 and 275. Keep "no trackio sync".

**MF2. PLAN DEFECT - the C-GRPO budget has no margin, and the rate source is not reconciled.**
- Location: s7 ledger rows lines 213-215 and workspace row total (line 224 and hard stops line 225); s6.2 step 1 cap rule (line 165); s2.1 line 37 and s7 line 209 (rates).
- Problem (primary): The `<W1>` workspace budget of $95 equals the sum of its three row caps ($6 + $5 + $84) exactly, so there is no headroom. Seed 0 at the `modal billing rates` rate (H100 $3.95/h) is 15.5 x $3.95 = $61.2 GPU, plus about $6.9 CPU (about $0.45/h per container at 3.8 h and 11.7 h), plus the $15 eval gate, which gives about $83.1 against an $84 cap (under $1 of headroom). Any overrun anywhere in the 11.7 h G=32 run, including the eval, hits the workspace budget near the end of the run.
- Problem (secondary): docs/00 s0, docs/08 (price table) and docs/09 s3.4 use $4.29/h (H100) and $2.69/h (A100-80GB) from the public pricing page. Modal's pricing-page example uses $3.95, so the two sources differ and the plan does not say which it bills. At $4.29, Seed 0 is about $88, over the cap. docs/08 puts smoke + seed 0 + eval + CPU at $90-100, above the $95 workspace budget.
- Fix: Set each cap at the higher rate ($4.29 and $2.69), or add a G0 canary that measures the billed GPU-hour cost (`modal billing report --for today -r h --show-resources`) and fixes caps from that measurement before Seed 0. Give the `<W1>` workspace budget at least 10% headroom over the sum of its row caps (for example $105, keeping the `balance >= cap + $5` rule), or move smoke and prefetch rows to a workspace with room. Re-total the core Modal cap and expected range (s1.2, s7) on the same rate, and name the rate source in s7.

**MF3. PLAN DEFECT - the LYNX verdict departs from docs/09 s3.6 in two places, and the plan does not say so.**
- Location: s3.2 lines 78-83 ("Pre-registered verdict rule (per docs/09 s3.6)").
- What matches: rule (2)'s FALSIFIED-on-V1 test (`g_deer < 3.0 pp`) is the docs/09 s3.6 rule ("Falsified if the gap is under 3 points"), and the plan cites it correctly.
- What departs: (a) docs/09 s3.6 says INCONCLUSIVE when "the paired CI is wide enough to cross both thresholds". The plan has no such branch, so a point gap of 2.9 pp with a CI of [-4, +9] is called FALSIFIED. (b) rule (3) adds `L_deer > 0` to VERIFIED. (c) rule (1) adds a 10 pp savings-parity clause. Items (b) and (c) are stricter additions, and the plan does not label them as additions. The falsification award (E6, Lor $1,000) rests on this rule, and a judge can attack a FALSIFIED that depends on a point estimate.
- Fix: State the departures explicitly (label `L_deer > 0` and the 10 pp parity clause as "plan additions, not in docs/09 s3.6"). Recommended, as a robustness choice: FALSIFIED on V1 only if `U_deer < 3.0 pp`; if the point gap is under 3.0 but the CI crosses 3.0, the verdict is INCONCLUSIVE. Keep V2 as written. Keep `g_deer` as a diagnostic in REPORT.md.

**MF4. PLAN DEFECT - log capture does not survive Modal Starter log retention.**
- Location: s6.3 step 1 (line 174: "saves `modal app logs --tail 1000000 --timestamps` to `logs/<run>.log`"); s6.4 step 1 (line 186).
- Problem: The Modal pricing page lists "Log retention 1 day" for the Starter plan. docs/09 s3.4 describes Starter ($30/month) and Team ($100/month) but the repo does not record the user's tier, so the Starter limit applies [INFERRED] until G0 confirms it. A log fetched after the first day is gone. The org card requires full logs, including failed runs ("What to submit", Logs row). A post-hoc fetch after an 11.7 h run is therefore fragile.
- Fix: Start a logged stream for each detached run at launch (`modal app logs <app-id> --timestamps -f > logs/<run>.log`, kept running until the app stops), and have the container also write its stdout to the Modal Volume. Add to G2b: each `logs/<run>.log` is non-empty and contains the run's final line. Record the Modal plan tier in G0.

**MF5. PLAN DEFECT - the required parallel schedule is not shown.**
- Location: s6.1 lines 159-163.
- Problem: The fixed requirement (decision 2b) asks for the parallel schedule (what runs concurrently, on which workspace, the critical path, and how wall-clock shrinks). s6.1 gives one chain and "about 20 h vs about 40 h+ serial" with no table and no derivation. The serial figure cannot be checked.
- Fix: Add a table with one row per job: job | workspace | GPUs | start (clock time) | end | GPU-h | runs concurrently with. Compute the serial sum and the critical path from the same rows and state the ratio. Keep it under 2 KB so the 40 KB cap holds.

**MF6. PLAN DEFECT - Phase 0-1 has no clock-time slip list for the first 36 hours.**
- Location: s6.2 (lines 164-171), s6.3 (lines 173-181).
- Problem: Before the Mon Dec 7 12:00 IST C-GRPO decision, the plan requires about 25 gated deliverables: user decisions and Modal caps (G0), MCP, trace and QA venv setup, the LYNX GitHub issue, Spaces created, pre-registration committed, `repro_cgrpo.py` with `.spawn`, `verdict.py` and a Py 3.10 / torch 2.5.1 image (T1, T4, T5a), plus `repro_lynx.py`, `verdict.py`, a vLLM 0.34.0 A100 image, a paper-only spec, an agy review, a farukakgul/LYNX audit, prefetch, T2 (20 DEER items), T4 and T5a. Line 180 already gives the C-GRPO option at Mon 12:00 and the LYNX slip ladder at Sun 18:00 and Mon 18:00, so the gap is narrower: nothing says which Phase 0 items may slip to Sunday evening, and the LYNX cut order is not ranked with hours. The plan date is Dec 5 22:00 IST, so "Sat Dec 5 PM" is effectively already past.
- Fix: (1) Add a Phase 0 slip list: name which items (LYNX issue, ML Intern trace test, Spaces creation, third workspace, agy test) may move to Sunday evening, and which may not (G0 budget and dashboard checks, pre-registration). (2) Rank the LYNX cuts with hours: drop E5 live numbers first (about 1 h), then E7 probe (about 2 h), then the full-size P2 upgrade (about 6 h GPU). (3) State that no LYNX GPU job starts before T2 is green.

---

## SHOULD-FIX

- **SF1. Trace button label (s5 table row 1; s6.2 step 6 line 170; s9 R-HUB-02 line 259; s10.2).** The org card calls it "Publish Trace". docs/10 s4 says the in-app button is not in the chat-ui code. The chat-ui share modal (per docs/10 s4) shows "Download trace" and "Push trace to a dataset", which creates `<user>/hf-chat-traces` private when new. Write both labels, and have G0 record a screenshot of the label the account actually shows.
- **SF2. agy details (s5 row "Code review"; s6.2 step 3).** The transcript path `brain\<id>\.system_generated\logs\transcript.jsonl` is not verified (the local `brain` directory is empty). Mark it [UNVERIFIED] until the G0 test. `agy usage` shows the weekly Gemini limit at 55% remaining, resetting 2026-12-09T15:47Z; add that to the budget and name codex CLI as the overflow for review.
- **SF3. Workflow Space access (s6.5 step 1, E2).** Gradio's Workflow guide says that without `hf_oauth: true` the deployed workflow is run-only, and that other visitors run it through their OAuth identity or an HF token. Set `hf_oauth: true`, make sure the stored-vector lane runs with no login, and add a logged-out run to T6 (T9 checks Hub URLs only).
- **SF4. No E6 row (s4.2).** The falsification entry needs "the script in your Space". Add a row: E6 = `falsify_lynx.py` plus a FALSIFICATION section in the P2 Space `repro-2512.05325-lynx`, with Lor cross-check outputs in `repro-2512.05325-lynx-outputs`.
- **SF5. Form not yet live (s10.3 Q1; s6.6 step 3).** No fallback if the submission form is not open by Dec 10. Add: if the form is not live by Dec 10 EOD, keep a filled checklist ready (Space URLs, arXiv IDs, verdicts, trace URLs, category links) and submit within 2 h of opening. Do not gate Space work on the form.
- **SF6. Subagent fan-out approval (s2.2 rule 7 line 48; s6.4 step 1 line 187; s6.5 step 1).** Fixed decision 2b approves parallel agents in principle. The global CLAUDE.md still asks for the trade-offs to be explained and explicit approval before a harness feature spawns a large swarm, and rule 7 says the same. Add a one-line approval record: name the agent count (for example at most 4 concurrent subagents: E2, E5, T6, E4), state the trade-offs (token cost, merge conflicts, review load), and record the user's yes before Phase 3.
- **SF7. Submission runbook uses IDs and lists the Modal tick as a category (s10.2 lines 280-281).** Submission 1 lists "Best Reproduction on Modal" among categories, and Submission 2 does the same. The org card makes Reproduction on Modal a form tick ("The experiments ran on Modal"), not a build category. Entries are given as IDs (E2, E3, E5, E7), not the five category names. Rewrite each submission as: Modal tick = YES; then one line per build category with its link (for example "Best workflow app: E2 <URL>", "Open artifact: E3 <URL>", "Best explainer: E5 <URL>", "Open artifact: E7 <URL>", "Best falsification: E6 <URL> (only if FALSIFIED)", "RL environment: E4 <URL> (only if GO)").
- **SF8. LYNX transformers pin (s4.3 line 127; s6.3 step 3).** vLLM 0.34.0 requires `transformers>=5.16.1` (PyPI metadata), so the plan's 5.22.2 pin is forced. docs/09 s2 says the authors' code targets 4.43+ and uses `torch_dtype=`, and docs/09 s5 says to avoid 5.x until tested. State the trade-off, make T2 the gate, and name the fallback (HF-only forced-exit path, or a vLLM release that allows 4.x) with its cost.
- **SF9. DEER settings not pinned (s3.2 line 77; s9 R-MIS-07).** DEER's README (`vllm-deer.py`, pinned commit) uses threshold 0.95, think_ratio 0.6, policy avg1, dtype bfloat16 and max_generated_tokens 16000. The plan uses a 13000 cap. Pin these flags in s3.2, cite the README, and state the 13000 deviation in REPORT.md. docs/09 s3.7 item 1 names DEER fairness as the most likely falsification route, so the baseline settings must be explicit.
- **SF10. Workspace budget ceiling (s6.2 step 1; s7 hard stops).** Modal's budget docs say the maximum Workspace budget "depends on prior successful charges", and both workspaces show $0.00 billed this month (`modal billing summary`). If the dashboard refuses $95 or $55, G0 fails with no path. Add the fallback: reduce Seed 0 scope (drop the 512-tok eval, or run the arms in two windows).
- **SF11. GPU concurrency (s6.1 line 162).** The Starter plan allows 10 GPU concurrency per workspace. The plan says "respect per-workspace GPU concurrency limits" without a number. State 10, the planned peak per workspace (C-GRPO 2; LYNX up to about 6 with 4 shards, DEER and CoT), and check it in G0.
- **SF12. Third Modal workspace (s3.1 line 71; s6.4 step 1; s7 row 219).** docs/00 s0 asks each paper's jobs to run from one Modal workspace and to say so in the README. Seeds 1-2 would split C-GRPO across workspaces, and the third workspace is not configured (`modal profile list` shows two). Add a Phase 0 task to configure it and disclose the split in REPORT.md.
- **SF13. Accuracy test power (s3.1 lines 62-66).** The table is correct: with unpaired SE 1.93 pp, P(VERIFIED | D=0) is about 34% at M=-3.0 and about 74% at M=-5.0; with paired SE about 1.50 pp it is about 52% and 92%. At M=-5.0, a zero-gap result passes about 3 times in 4, so the accuracy verdict is nearly uninformative. Recommend M=-3.0 pp (the card's own margin) in the Phase 0 step 5 decision, and state the power in the README.
- **SF14. ML Intern role (s5 table).** ML Intern is used only for triage. The org card calls it the hackathon's main focus. Not a rule problem, but it weakens the story. Either run one paper's full session in ML Intern, or state the trade-off in REPORT.md.

---

## Verified facts (checked against primary sources)

1. Deadline: 2026-12-13 23:59 AoE = 2026-12-14 11:59 UTC = 2026-12-14 17:29 IST. Weekdays: Dec 5 Sat, Dec 7 Mon, Dec 12 Sat, Dec 13 Sun, Dec 14 Mon (org card; computed).
2. Award rules (org card, "Award categories" and "What each entry needs"): five build categories (RL environment, workflow app, explainer, falsification, open artifact); Reproduction on Modal is a form tick; "No build entry, no award". Prizes match s1.1.
3. Credit pools (org card): Modal $100 per first 1000 eligible, Lor $200/$100, Maritime $50, HF $20. The plan's ~$350 Modal is the user's fixed decision.
4. RL environment layout (org example `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251`, Hub): `tasks/<name>/{environment/Dockerfile, environment/data/, instruction.md, solution/, task.toml, tests/{Dockerfile, test.sh, verifier.py}}`; tags `rl-environment`, `harbor`, `reproduction`, `neurips-2026`. The plan's s4.1 E4 tree matches. The Harbor repo templates use the same `environment/Dockerfile`, `tests/test.sh`, `solution/solve.sh`, `instruction.md` and `task.toml` layout.
5. `gr.Workflow` exists in gradio 6.33.0 (the wheel contains `gradio/workflow.py`, `class Workflow`). Context7 (Gradio docs): it must be created at top level, not inside `gr.Blocks`. The plan's "top-level, never gr.Blocks" is correct.
6. Pip extras: `gradio[mcp,oauth]` (6.33.0) and `trackio[gpu,mcp]` (0.46.0) exist.
7. Pinned versions exist on PyPI: torch 2.14.0, 2.5.1; transformers 5.22.2, 5.1.0; peft 0.18.1; datasets 4.5.0, 5.2.0; accelerate 1.12.0, 1.16.0; safetensors 0.7.0; numpy 2.3.5, 1.26.4; tqdm 4.67.3, 4.70.1; tensorboard 2.20.0; ruff 0.9.3; vllm 0.34.0; vllm 0.6.1; sympy 1.12, 1.14.0; antlr4-python3-runtime 4.11.1; latex2sympy2 1.9.1; scikit-learn 1.9.1; trackio 0.46.0; gradio 6.33.0; gradio_client 2.0.0; pandas 3.1.2; plotly 7.2.0; modal 1.5.5.
8. vLLM 0.34.0 metadata requires `torch==2.14.0` and `transformers>=5.16.1,<5.23`. The plan's LYNX pins (torch 2.14.0, transformers 5.22.2) are consistent with it.
9. Modal CLI (local modal 1.5.5): `billing report --for ... -r h --show-resources` (valid); `billing summary --for`; `billing rates`; `app logs --tail/-n ... --timestamps -f`; `secret create --from-dotenv`; `environment create`; `run -e`; `profile list`. Profile `<W2-profile>` maps to workspace `<W2-workspace>`; profile `<W1>` maps to workspace `<W1>`. Both show $0.00 billed this month.
10. Modal GPU docs (modal.com/docs/guide/gpu): `gpu="H100!"` avoids the automatic H200 upgrade. Confirmed.
11. Modal timeouts (modal.com/docs/guide/timeouts): default 300 s; maximum 24 h. The plan's 21600 s and 64800 s values are within range.
12. Modal budgets (modal.com/docs/guide/budgets): Workspace budget = monthly cap on usage before credits, set by Owner/Manager; maximum depends on prior successful charges. Spend limit = cap on net charges. Environment budgets are Team and Enterprise only.
13. Modal Starter (modal.com/pricing): GPU concurrency 10; containers 250; log retention 1 day; $30/month included compute.
14. Modal rates: `modal billing rates` gives H100 $3.95/h and A100-80GB $2.50/h. The public pricing page gives H100 SXM5 $0.001192/s (about $4.29/h) and A100 80GB $0.000747/s (about $2.69/h), and its worked example uses $3.95/GPU-h. docs/00 s0, docs/08 and docs/09 use $4.29/$2.69. The plan's caps use the CLI rate (MF2).
15. trackio 0.46.0 CLI: `export` only `--format lean`; `list metrics --json`; `get metric --json`; `sync` pushes to a Space (the plan correctly excludes it).
16. hf 2.2.0: `hf repos create <id> --type space --sdk gradio|static` with `--private`/`--no-private`; `hf auth whoami --format json`. The plan's syntax is correct.
17. Hub Session Trace Simple Format (STS) exists: huggingface.co/docs/hub/session-traces-format.
18. ML Intern trace (docs/10 s4 and docs/02): share modal labels "Download trace" and "Push trace to a dataset"; new datasets are created private; default name `<user>/hf-chat-traces`.
19. C-GRPO (AryaFayyazi/CGRPO): MIT (GitHub API). Commit `dd4af76dc3...` exists (2026-09-30). Upstream requirements.txt pins are exactly those in s4.3 (torch 2.5.1, transformers 5.1.0, peft 0.18.1, datasets 4.5.0, accelerate 1.12.0, safetensors 0.7.0, numpy 1.26.4, tqdm 4.67.3, tensorboard 2.20.0).
20. `eval_pareto.py` at that commit: `BATCH_SIZE = 4` prompts per batch, and K samples per prompt via `num_return_sequences` (chunked). So the eval is not the 10x-cost risk one might assume; the $15 gate is plausible but unmeasured (T1 measures it).
21. C-GRPO numbers (docs/08; paper Tables 2 and 7): 10.4 vs 32 rollouts (68% fewer); pass@1 57.2 vs 54.8; GPU-h 3.8 vs 11.7; `K_MAX` default 64 (the plan passes `--k-max 32`).
22. Qwen2.5-7B-Instruct revision `a09a35458c702b33eeacc393d103063234e8bc28` exists on the Hub (matches s3.1). DeepSeek-R1-Distill-Qwen-1.5B is MIT (Hub).
23. DEER (iie-ycx/DEER): MIT (GitHub API). Commit `c9dd19fbff...` exists. requirements.txt: `vllm<=0.6.1`, `sympy==1.12`, `antlr4-python3-runtime==4.11.1`, `latex2sympy2==1.9.1` (the plan's deer_image matches). DEER also lists unpinned `flash_attn`, which the plan omits (see notes). `data/gsm8k/test.jsonl` is in the repo.
24. farukakgul/LYNX: `LICENSE` returns 404 (GitHub API). Commit `e62c6c2f1b...` exists. Consistent with s3.2.
25. LYNX Table 2 (docs/09 line 19 and table lines 64-68): LYNX c=0.90 78.70% (792 tokens, -54.8% vs CoT); DEER 69.14% (716 tokens, -59.1%); CoT 75.97% (1,751 tokens). g_deer = 9.56 pp; g_cot = 2.73 pp. The plan's numbers are correct.
26. Accuracy-test table (s3.1): unpaired SE = sqrt(2 x 0.57 x 0.43 / 1319) = 1.93 pp; the table values are reproduced (SF13).
27. Trace slugs (s5 row "Runners", `~/.claude/projects/`): `C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research` holds 14 transcripts (current work); `C--Dev` holds 37 transcripts, the paper-matching slug the plan names; `C--Dev-NeuripsXMLIntern` holds no transcripts (memory only), so omitting it does not drop trace content. The `--lynx-reimpl` slug does not exist yet. The plan's slug list is correct for now.
28. agy 1.5.25: `--model gemini-4-hydrogen-medium` is listed by `agy models`; `-p` and `--dangerously-skip-permissions` exist. Weekly Gemini quota 55% remaining (resets 2026-12-09) (`agy usage`).
29. Plan hygiene: 39,163 bytes (under the 40 KB cap); 0 em dashes; no co-author lines; no CHANGELOG edits.
30. Not verifiable from here: Modal dashboard budget fields, the Hub submission form (not yet live), Lor and Maritime credit terms (user-provided), Discord-only answers.

## Implementation notes (not must-fix; each is caught by a named gate)

- `torch==2.5.1` with `transformers==5.1.0` on Python 3.10: no declared conflict found; T1 catches a runtime failure.
- LYNX code uses `torch_dtype=` and `trust_remote_code=True` (docs/09 s2); transformers 5.x may warn or fail. T2 catches it (SF8).
- DEER requirements list `flash_attn` unpinned; the plan's `deer_image` omits it. T2 (20 DEER items) catches a missing dependency.
- Modal profile names differ from workspace names (`<W2-profile>` maps to `<W2-workspace>`). Use profile names in commands and workspace names in READMEs, and say which is which.
- `gitleaks` is not installed locally (inventory); s6.2 step 3 installs it. Gate G0 catches a missing tool.
- `gr.Workflow` `bind=` and `workflow.json` handling: T6 catches a broken canvas.
- Lock files: `uv pip compile` is available (uv 0.11.29); the plan's lock steps are fine.

SCORE: 4/10
