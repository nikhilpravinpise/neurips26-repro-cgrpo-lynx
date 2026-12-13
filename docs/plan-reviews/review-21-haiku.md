# Review 21 (independent validator): docs/PLAN.md v19

Scope: `docs/PLAN.md` (40,944 bytes; cap 40,960). Checked against `docs/sources/org-card-plaintext.md` (ground truth), docs/00 s0, docs/02, docs/08, docs/09, docs/10, docs/11, docs/12, docs/13, the user's agent rules, and primary sources (PyPI JSON, GitHub API, HF Hub API, Modal and Gradio docs, upstream `CGRPO` code at the pinned commit, local `hf`, `modal`, `trackio`, `harbor`, `gitleaks` CLIs). Fixed user decisions (about $350 Modal across 3 workspaces, other pools usable, maximum parallelism, 40 KB cap) are applied as stated and not re-opened.

Bottom line: the plan is well organised and most pins, commits, licences and CLI flags check out. It is not bettable as written. The k-bar verdict uses a point estimate and a confidence interval from different samples, the test phase is serialised against fixed decision (2b), the credit ledger ignores the three accounts, one Hub fact is wrong, and the agent-commit rule has no test before agents commit.

A correction from my first pass: I had assumed the C-GRPO eval runs about 4 sequences at a time. The pinned upstream code does not do that (section 5), so the eval budget is plausible and is now a should-fix, not a must-fix.

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 6 | No em or en dashes (counted: 0). Agent co-author trailer has no test before agents commit (MF-5). Credits left unused against fixed decision (2) (MF-3). |
| b | Factual correctness | 6 | Pins, commits, licences, CLI flags, rates and the deadline check out. Wrong: "no private option" for Spaces (MF-4). k-bar point estimate and CI use different samples (MF-2). "10 GPUs ... verified in G0" is not verified (S5). |
| c | Completeness, setup to promotion | 6 | Setup, gates, submission and traces are covered. Missing: per-account credit plan, a named promotion plan that matches docs/12, and approval steps for outward actions. |
| d | Feasibility (time and budget) | 5 | T1, T4 and T5a are serialised on one GPU, so the 10:15 fan-out waits on a 2.0 h block that is too long for its contents (MF-1). The <W2-profile> budget row contradicts its own schedule (S2). Credits sit unused, so the funded compute is less than the budget allows. |
| e | Edge cases and exception handling | 7 | Resume fail branch, eval ladder terminal rung, LYNX slip ladder and cut ladder are concrete. Gap: no rule for an eval overrun found during the run. |
| f | E2E tests and phase gates | 6 | Named gates T1-T10 with pass criteria. T1 does not time the eval at the real batch size before the rung is chosen. T6 has no pixel-level criteria. |
| g | Agent, tool and trace orchestration | 6 | Trace path per agent with fallbacks is concrete. ML Intern "Publish Trace" and the agy transcript path are flagged unverified (good). Trailer gap affects every agent commit. |
| h | Compliance with the user's Agents.md | 6 | Plain dash used. Swarm approval rule embedded. Co-author rule has no enforcement before agents commit. Pixel-perfect rule only partly covered by T6. |
| i | Win potential per award | 6 | Two reproductions and a Modal entry are a strong set. Falsification path is conditional. Unused credits weaken the Modal story. Promotion timing differs from the docs/12 decision. |
| j | Clarity and actionability | 7 | Commands and names are concrete and correct. Some rules conflict (E6 trigger, "verified in G0"). |

Overall score = minimum of the ten scores = **5**.

## 2. MUST-FIX (PLAN DEFECTs)

**MF-1. T1, T4 and T5a (and T2, T4, T5a for LYNX) are serialised on one GPU, against fixed decision (2b).**
- Location: s6.1 row "T1 + T4 + T5a (C-GRPO)" (1x H100!, 08:00-10:00, 2.0 h) and row "T2 + T4 + T5a (LYNX)" (1x A100-80GB, same window); s6.3 items 1 and 3; the G2 gate.
- Problem: one block contains a 20-step run, a 50 x 32 eval, two 5-step determinism runs, a kill-and-resume test and a clean-clone GPU smoke. The 10:15 fan-out waits on all of them. This is the opposite of the required maximum parallelism, and 2.0 h is tight for that sequence on one GPU.
- Fix: run T1, T4 and T5a as three concurrent containers on <W1> (3 H100 GPUs, within the Starter ceiling that S5 says must be confirmed in G0), and T2, T4 and T5a as three concurrent containers on <W2-profile>. Give each job its own wall-clock estimate, let G1 and G2 wait for the slowest, and show the revised critical path in s6.1 with the speedup recomputed.

**MF-2. The k-bar point estimate and its CI come from different samples.**
- Location: s3.1 "k-bar" bullet; the VERIFIED and FALSIFIED lines.
- Problem: the point estimate is "mean generated rollouts per prompt at step 300". With batch size 4, step 300 is 4 prompts. The CI uses steps 251-300 (200 prompts). VERIFIED ("step-300 mean k-bar <= 16") and falsification clause (a) (L_k > 16) are keyed to a point estimate from 4 prompts, while the bootstrap CI uses 200. The paper's wording is "mean rollouts/prompt at step 300" (paper text, k̄_train definition, line 1154). Its own figures show k̄ moving over hundreds of steps (line 1557), so the single-step reading is the literal estimand but a noisy one. Either way the point and the CI must estimate the same quantity.
- Fix: choose one estimand and state it as a labelled deviation from the paper's literal definition. The recommended choice: primary point estimate = mean over steps 251-300 (200 prompts, generated count), with the same bootstrap CI. Report the literal step-300 value as secondary, and say so in `REPORT.md`. Update the T3 k-bar boundary tests to the window mean.

**MF-3. The credit ledger ignores the three accounts and leaves credits unused (fixed decision 2).**
- Location: s1.2 "Success" (HF $20, Maritime $50, Lor $90 caps); s2.1 row "Credit pools (all used)"; s7 ("Floors", pool table, "Unused balance kept", "stranded reserve", "Why Seed 2 is not funded").
- Problem: the ledger uses one-account floors from docs/02 lines 33-36 (Lor $200 floor, Modal $100, Maritime $50, HF $20). The user holds three accounts, and all received credits are usable now. By the plan's own caps, about $60 of <W2-profile>'s ~$116 [INFERRED] is unused, the HF pool is capped at one account's $20, and most Maritime and Lor balances are unspent. The header "all used" contradicts the "unused balance kept" rows. Starter's recurring $30/month Modal credit (docs/02 line 452; Modal pricing page) is not counted. The "~$9, ~$60, ~$21" leftovers do not reconcile with the stated per-workspace figure.
- Fix:
  1. In G0 (s6.2 steps 1-2), record the balance of every pool for every account (three Modal workspaces, three HF accounts, three Maritime, three Lor) in `logs/credits.txt`.
  2. Replace the pool table with one row per account and pool, using the G0 numbers.
  3. Assign workloads explicitly. For example: Seed 1 may run on whichever workspace has at least $95 after G2, not only on "the 3rd"; the LYNX full upgrade or a second LYNX probe seed may use <W2-profile>'s residual; E4's HF Jobs run uses the HF account with the largest balance; Maritime covers E4 hosting and judges from each account; Lor L3 and L5 caps are raised to measured balances with a recorded hourly price (s7 hard stop 6 already requires this).
  4. Rewrite the s2.1 header so it matches the ledger.

**MF-4. Wrong Hub fact: Spaces do have a private option.**
- Location: s4.2, paragraph under the Hub repos table: "Spaces are public from creation; there is no private option." (The same claim recurs in SF4 / s10.2 as "no private option remains".)
- Problem: `hf repos create --help` (hf 2.2.0, run locally) lists `--private / --no-private` for every repo type, Spaces included. The public requirement is met by `--no-private` plus the T9 check (`private==False`), not because Spaces lack the option.
- Fix: write "Create with `--no-private`; T9 verifies `private==False` after creation." Delete the "no private option" sentence.

**MF-5. No test confirms that agent commits carry no co-author trailer before agents start committing.**
- Location: s2.2 rule 2 ("Never add an agent as Co-Authored-By"); s8 T8 (gates G0 and G4; the trailer check runs over existing history).
- Problem: T8 runs at G0, before any agent commits, and at G4, after the commits have been made. Nothing in Phase 1 to Phase 3 checks the trailer, so a trailer can enter public repos (Spaces pushed for the Dec 9-10 post) and only be found at G4, when fixing it means rewriting history. docs/11 line 239 states the rule as a guideline only. The session's system instructions can request a trailer, and the user's CLAUDE.md forbids it, so the harness setting must be controlled deliberately.
- Fix: add to G0 (s6.2 step 4): turn off Claude Code's commit-attribution trailer for every repo the agents commit in (look up the exact setting key in the Claude Code docs or with the update-config skill). Make a test commit in a scratch repo; `git log -1 --format=%B` must contain no `Co-Authored-By`. Then run the same check before every push to a Space in Phase 2-3. Keep T8 as the backstop.

## 3. SHOULD-FIX

- **S1. Eval cost is unmeasured; the rows may be right.** The upstream code (`eval_pareto.py` at `dd4af76`, `BATCH_SIZE = 4` prompts per batch, `generate_n(model, tok, prompts, K_MAX=32, ...)` at line 234; `generation.py` chunks `num_return_sequences` per prompt) generates all 32 samples for each of 4 prompts in one call, about 128 sequences per batch. At 1,319 items that is ~330 batches. At ~256 steps per batch and an assumed ~30 ms per decode step [INFERRED], that is ~0.7-1.0 H100-h per arm, which fits the plan's 1.25 h rows and rung (a) under the $15 cap. docs/08 s3.4's $10-25 is an unmeasured estimate for both arms at n_eval 200-400. Action: keep the ladder, but have T1 measure per-batch time at the real batch size and write the rung's extrapolated cost, with the file and line cited, into the G1 log. Record in the plan that the rung decision is taken on that measurement.
- **S2. <W2-profile> budget row contradicts its schedule.** s6.1 row "T2 + T4 + T5a (LYNX)" is 2.0 h wall on A100-80GB, which is 2.0 x $2.69 = $5.38 before prefetch and the G0 canary. s7 gives the expected $3.30-4.30 against a $6.00 hard cap, leaving $0.62 headroom. The `2.0 wall` figure includes build time, so the T2 gate and the hard cap are the controls and nothing is spent unseen. Fix the arithmetic: expected ~$5.4 plus prefetch and canary, raise the hard cap to at least $7 (or cut the block and say so), and state the same numbers in the G1 gate.
- **S3. Verdict power.** With D = 0 (a faithful reproduction), VERIFIED passes only ~34% (unpaired SE 1.93) to ~52% (paired SE ~1.50) of the time, by the plan's own arithmetic. Decide before Seed 0 whether the primary verdict is the CI rule or the card's point reading, and state the expected verdict distribution in `REPORT.md` so INCONCLUSIVE is not read as a failed reproduction.
- **S4. E6 trigger is stated three ways.** s1.1 says "only if P2 FALSIFIED or on a C-GRPO clause (a) audit"; s4.2, s5 and s7 L3 say "only if FALSIFIED". Pick one rule and use it everywhere.
- **S5. "Modal Starter ceiling: 10 GPUs per workspace (verified in G0)" (s6.1).** The only source is docs/02 line 452 (secondary). The Modal scaling docs say the limit depends on plan and give no number (Context7, `/websites/modal`, scaling-limits section). Relabel as `[UNVERIFIED until G0]` and make G0 record the number from the dashboard or CLI.
- **S6. Budget mechanism (s6.2 step 1).** "A budget at or below the balance gives $0 out-of-pocket" is stated as fact. Modal's budgets page says the default spend limit is the usage limit minus credits; it does not say the workspace budget equals that usage limit, or how a monthly budget interacts with credits that may not be monthly. Label it `[INFERRED]` and add a G0 canary that proves it.
- **S7. Outward-facing steps need explicit user approval.** The LYNX licence GitHub issue (s6.2 "slippable") and the audit of a third party's repo after commit (s6.3 item 3) are outward or third-party actions. Mark both as user-approved steps.
- **S8. Pixel-level QA (s8 T6).** "PNGs ok" is not a pixel criterion. Add named checks at 1440x900 and 375x812 (no clipped or overlapping text, consistent gutters and alignment, no horizontal scroll, 0 console errors), plus a user review of the PNGs before freeze, to match the user's pixel-perfect rule.
- **S9. Promotion plan conflicts with docs/12.** s10.1 and s6.5 add a Dec 9-10 "seed update" and a Dec 12 launch. docs/12 Decision 7 selected Option 7A: a single post-freeze, value-first launch on Dec 12 across X, HF Blog/Posts and the hackathon Discord, with no pre-freeze posts. Name the channels and audience for each post, reconcile the Dec 9-10 post with Decision 7 (or drop it), and name the owner of each post. The plan's note that community choice may be Space likes is correct to keep as `[UNVERIFIED]` (docs/10 section 3).
- **S10. Runner readiness (s6.2 item 6).** The runners must exist by Sun 08:00, and it is Sat night now. Name who writes them (Claude Code directly or subagents, within the 4-subagent cap) and state the slip rule: every downstream time moves one-for-one with the runner slip.
- **S11. Size.** The plan is 40,944 bytes, 16 bytes under the 40,960 cap. The fixes above add text. Trim s4.4 or s9 to make room and re-check `wc -c`.
- **S12. Modal H100 rate note.** The plan caps on the pricing-page rate ($4.29/h), which is the conservative choice and correct. Add one sentence that the CLI shows $3.95/h for H100 and why the cap uses the higher figure.
- **S13. Open trace-format question.** docs/10 section 4 and discussion #10 ask whether a labelled summary can replace a raw trace. No answer has been published. The plan's raw-trace path with the omit-ML-Intern fallback is correct. Add one line saying the format question is open and where the answer will be checked.

## 4. Implementation notes (not must-fix; a named gate catches each one before GPU money)

- **N1.** C-GRPO pins `torch==2.5.1` with `transformers==5.1.0`. PyPI metadata for transformers 5.1.0 requires `torch>=2.6` only under its `torch` extra. T1's import smoke catches a runtime break.
- **N2.** `harbor run -p <task> -a oracle|nop -e docker` uses flags and values that exist in harbor 0.28.0 (`-p/--path`, `-a/--agent` with `oracle` and `nop`, `-e/--env` with `docker`, verified locally). T3 catches a wrong value.
- **N3.** `trackio list metrics --project P --run R --json` exists in 0.46.0. `trackio export` supports only `--format lean`, which writes a Lean 4 module, as the plan says. The plan is correct.
- **N4.** `-e t5-clean` in T5a is ambiguous next to the repro scripts' flags. Write it as the Modal environment flag explicitly. T5a catches a mistake.
- **N5.** `hf-mcp-server` is not a PyPI package (404). Treat it as a hosted MCP registration in G0.
- **N6.** `modal billing report --for today --resolution h --show-resources` is valid (`-r` is the short alias). `modal run --detach` (`-d`), `modal app logs --timestamps -f`, `modal profile list` and `hf auth whoami --format json` are valid.
- **N7.** gr.Workflow behaviour (top-level only, `hf_oauth: true` for owner editing, single-output default, media ports declared in JSON) matches the Gradio guide. E2 is designed so no hand edit is needed. Correct.
- **N8.** Pinned versions for the other packages resolve on PyPI (full list in the verified facts). vLLM 0.34.0 requires `torch==2.14.0` and `transformers>=5.16.1,<5.23`, which the plan's pins satisfy.

## 5. Verified facts (checked, with source)

- **Deadline.** 2026-12-13 23:59 AoE = 2026-12-14 11:59 UTC = 2026-12-14 17:29 IST (arithmetic). Weekdays: Dec 5 Sat, Dec 9 Wed, Dec 11 Fri, Dec 12 Sat, Dec 13 Sun, Dec 14 Mon (computed for 2026).
- **Org card.** Deadline Dec 13 23:59 AoE; form "Opens Dec 5"; "No build entry, no award"; Best Reproduction on Modal needs the Modal tick and one build entry; RL environment must be a Harbor or OpenEnv dataset plus a post-trained public model; "Everything is public"; community choice is "the entry the community likes most".
- **PyPI (all exist).** gradio 6.33.0 (uploaded 2026-12-01), pandas 3.1.2, plotly 7.2.0, trackio 0.46.0 (2026-12-01), modal 1.5.5, vllm 0.34.0, torch 2.14.0, transformers 5.22.2 and 5.1.0, peft 0.18.1, datasets 4.5.0 and 5.2.0, accelerate 1.12.0 and 1.16.0, safetensors 0.7.0, numpy 1.26.4 and 2.3.5, tqdm 4.67.3 and 4.70.1, tensorboard 2.20.0, scikit-learn 1.9.1, sympy 1.14.0 and 1.12, antlr4-python3-runtime 4.11.1, latex2sympy2 1.9.1, ruff 0.9.3, torch 2.5.1. `hf-mcp-server`: 404 (not a package).
- **GitHub.** AryaFayyazi/CGRPO licence MIT; commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` exists. farukakgul/LYNX commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f` exists; `LICENSE` path returns 404. iie-ycx/DEER licence MIT; commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b` exists.
- **Upstream C-GRPO eval code (at `dd4af76`).** `eval_pareto.py`: `K_MAX = 64` default (plan passes `--k-max 32`), `BATCH_SIZE = 4` prompts per batch (line 44), greedy pass plus `generate_n(..., K_MAX, ...)` per batch (line 234). `generation.py`: `generate_n` uses `num_return_sequences` chunks per prompt. So one batch is about 4 x 32 sequences.
- **Paper definition of k̄_train.** Paper text (line 1154): "k̄_train: mean rollouts/prompt at step 300 (proxy for per-step training FLOPs)". Line 1557: k̄ moves over 1,000 steps (18.2 to 4.2), so the single-step reading is literal, not smoothed.
- **Hugging Face Hub.** `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28` (apache-2.0). `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B` (MIT). `farukakgul/LYNX` model tag apache-2.0 (matches the plan's note).
- **Modal.** `gpu="H100!"` is a valid value; `gpu="H100"` may auto-upgrade to H200 at the same cost (Modal GPU docs). Pricing page: H100 SXM5 $0.001192/s = $4.29/h; A100 80GB $0.000747/s = $2.69/h. CLI (`modal billing rates`): H100 $3.95/h, H200 $4.54/h, A100 80GB $2.50/h. Profiles: `<W1>` (workspace <W1>) and `<W2-profile>` (workspace <W2-workspace>). Budgets: a workspace budget caps total usage; the default spend limit is the usage limit minus credits (Modal budgets docs). Starter: $0 plus compute per month, $30/month free credits, 3 seats (pricing page).
- **Modal, unverified.** The Starter GPU concurrency number "10": docs/02 line 452 only (see S5).
- **hf CLI 2.2.0.** `hf repos create --type --sdk --private/--no-private --flavor` (flavor list includes `a100-large`); `hf auth whoami --format json`.
- **gitleaks.** `8.30.1` (local run).
- **Harbor 0.28.0.** `harbor run` with `-p/--path`, `-a/--agent` (values include `oracle`, `nop`), `-e/--env` (includes `docker`).
- **trackio 0.46.0.** `trackio list metrics --project --run --json`; `trackio get metric`; `trackio export --format {lean}` only.
- **Gradio guide.** gr.Workflow must be top level; `workflow.json` is created and autosaved by the canvas; `hf_oauth: true` lets the owner edit, visitors get read-only; media ports must be declared in the JSON; bound functions default to a single output.
- **docs/08.** C-GRPO 3.8 H100-h and G=32 11.7 H100-h (Table 2 and s3.4); k̄ 10.4; 57.2 vs 54.8 pass@1; s3.7 verdict rule matches the plan's VERIFIED and FALSIFIED text; s3.4 eval estimate $10-25 for n_eval 200-400, both arms (unmeasured); resume is `[UNVERIFIED]` (table row 12); base numbers 52.2% / 89.5% are not re-verified (line 175).
- **docs/09.** Table 2 at c = 0.90: LYNX 78.70% (792 tokens), DEER 69.14% (716), CoT 75.97% (1,751); s3.6 V1 and V2 rules match the plan's point-estimate statements; the plan's CI versions are labelled additions.
- **docs/02.** Lor $200 then $100 per participant, valid 1 month (line 33); Modal $100 with a card on file (line 34); Maritime $50 valid 1 year (line 35); HF $20 then $10 (line 36); `lor session inspect` (line 632); Lor $4/GPU-hr per 8x node (line 609); Lor `1x L4` about $0.85/run (line 659); new trace datasets created private (line 96); HF `a100-large` $2.50/h (line 197); Starter 10 GPU ceiling (line 452, secondary).
- **docs/10 and docs/12.** Community choice mechanism is `[INFERRED]` as Space likes, with 0 likes on all 110 org Spaces at check time (docs/10 section 3). Trace datasets created by the push path are private (docs/10 line 65-67). Decision 7 selects a single Dec 12 launch on X, HF Blog/Posts and Discord (docs/12 line 300).
- **docs/11.** Rule "never add an agent name as git co-author" stated (line 239); no enforcement step defined.
- **agy quota.** 55% remaining, resets 2026-12-09T15:47:27Z (inventory.txt line 50).
- **Style.** `docs/PLAN.md` contains 0 em dashes and 0 en dashes; 40,944 bytes (cap 40,960).

SCORE: 5/10
