# Independent review 11 of docs/PLAN.md (v10)

**Reviewer:** external validator (Haiku 5.5, did not write the plan)
**Scope:** docs/PLAN.md v10 audited against the org card (docs/sources/org-card-plaintext.md, treated as ground truth), docs/00, 02, 08, 09, 10, 11, 12, 13, the claim-card lines for both papers, and the user's agent rules (Agents.md as restated in the project context and CLAUDE.md).
**Method:** full read of PLAN.md (601 lines); live CLI help checks for hf, modal 1.5.5, claude, agy, gitleaks, uv, codex; `modal billing rates` on profile <W1>; `pip download trackio==0.46.0` and inspection of its metadata and CLI source; `modal` SDK signatures via `inspect`; Hub queries via huggingface_hub (example Space metadata, RL-env dataset tags, `format:agent-traces` filter); grep for em dashes in all docs; cross-check of review-07 and review-10 positions.
**Not re-checked in this review:** the Modal `H100!` syntax and the six `hf skills` marketplace names (carried from earlier sessions), the `agy` transcript path, the `Publish Trace` button, the `farukakgul/LYNX` GitHub 404, and the vLLM/torch pin resolution. These are flagged where they matter.

---

## 1. Criterion scores (0-10)

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| (a) | Rule compliance and eligibility | 5 | Second-account spend is correctly gated on written Discord confirmation. Open items are disclosure issues rather than clear breaks: the trace set omits pre-Phase-0 sessions (S13), the Lor credit is not checked (S14), and the Discord text names personal handles (S2). No em dashes, no co-author lines, swarm approval respected. |
| (b) | Factual correctness | 5 | Most verified facts hold (deadline, Modal rates, claim-card numbers, power math, most CLI flags, gradio 6.33.0 Space pin, trackio extras). But the outer `hf jobs uv run --dry-run` submits nothing, so the "validates pinned env" claim is a no-op (MF-2), `modal app logs` truncates to 100 lines (MF-3), and the budget total is inconsistent (MF-9). |
| (c) | Completeness end to end | 6 | Covers Discord and billing gates, pre-registration, both papers, build entries, Hub repos, T5 judge re-run, form, and promotion. Gaps: no real G0 smoke command (MF-2), no DEER commit pin (MF-6), no figure or plot deliverable (S5), no C-GRPO cost projection gate (MF-5). |
| (d) | Feasibility for one person in time and budget | 4 | LYNX needs a clean-room spec, implementation, T2 and T4 smokes, a 3.25h build and a 3h train-calib-eval, all inside Dec 6-7 with no pilot gate. The HF `$20` "hard cap" is unverified (MF-4). C-GRPO cost uses paper GPU-hours with no extrapolation gate (MF-5). |
| (e) | Edge cases and exception handling | 5 | Good coverage of H100 capacity, Discord silence, HF balance and LYNX cut-downs. Missing: a C-GRPO overrun trigger (MF-5), what happens at zero HF balance (MF-4), and no stored app ID when a detached Modal run is not captured (S10). |
| (f) | E2E tests that exercise real code paths and gate each phase | 4 | T3 and T7 are unit or fixture tests on JSON, labelled as end-to-end (MF-7). The judge `$0` "dry-run" gate does not check anything (MF-2). T6 has no zero-vertical-scroll check for the 1440x900 explainer and no screenshot evidence, although Agents.md requires pixel review (MF-7). |
| (g) | Agent, tool, MCP and skill orchestration, plus trace capture and publication | 4 | Trace path is long and partly unverified (Publish Trace, STS conversion, S8). The clean-room LYNX protocol is undermined because the implementing agent works in the same repo as docs/09 and PLAN.md, which contain upstream-derived details (MF-1). |
| (h) | Compliance with the user's Agents.md rules | 5 | No em dashes in any doc (verified by grep). No co-author lines. Swarm approval respected. But the plan builds several wrappers (scanner duplicating gitleaks, trace converter, fresh-clone tester, a ~20-flag CLI contract, a fixture verdict pipeline) without the concrete-blocker justification that Agents.md requires for one-off operational work (MF-8). |
| (i) | Win potential per award, including demo and Community Choice | 6 | Clear narrative and a strong "no build entry, no award" compliance story. Weaknesses: E2's live computation is one quantile over 32 stored rewards (S11), no figures or plots (S5), and Community Choice depends on a pre-freeze post whose content is not specified. |
| (j) | Clarity and actionability (commands, names, dates) | 5 | Dates and file names are concrete. But several commands are wrong or misleading (MF-2, MF-3), the same budget appears with three different totals (MF-9), and the document is dense enough that an operator would have to reconcile sections 2, 4.4, 6, 7 and 8 before running anything. |

**Overall score = minimum of the ten criteria = 4.** Criteria (d), (f), (g) are at 4. This is not a plan to bet on as written.

---

## 2. MUST-FIX (numbered; each has location, problem, exact fix)

**MF-1. The LYNX clean-room protocol is contaminated by the shared working tree.**
- Location: L92-95 (ordered protocol), L347 (Phase 1 step 3), L279 (agy "independent re-implementation code review").
- Problem: step 2 says implement `lynx_clean/` "without reading `farukakgul/LYNX`", but the implementing Claude Code session runs in this repository, where `docs/09` s2 was written from upstream code and `docs/PLAN.md` itself names upstream-derived details (the `{1}` class-conditional rule in L95 and L347, and grep targets `conformal_quantile`, `get_exit_cue`, `build_event_features` in L531-534). An implementer who reads the repo has the code-derived content in context. The label "paper-first protocol after prior code exposure, not clean-room" is honest, but the process does not enforce what it says.
- Fix: implement `lynx_clean/` in a fresh clone or worktree that contains only the paper PDF, a paper-only spec file (written and committed first, with timestamp), and the public runner skeleton. The implementing session must not have `docs/09`, the upstream-derived parts of `docs/PLAN.md`, or any fetched `lynx/*.py` in context. Record that clone's commit SHA in `REPORT.md`. Give agy the same restricted view for L279. Keep the `{1}` rule and upstream identifiers out of any file the implementer can see before step 3 is done.

**MF-2. The "$0 judge dry-run" and the G0 check do not do what the plan says.**
- Location: L249 (CLI contract, `--dry-run` row: "`$0` GPU: validates pinned env, startup assertions, and re-renders..."), L333 (G0 command), L350 (Phase 1 LYNX command), L423 and L511 (T5 and T6 scope). L333 also names a "5-min A100 smoke (`--timeout 6m`)" but no runnable command for it appears anywhere in the plan.
- Problem: `hf jobs uv run --dry-run` only "Print[s] the resolved Job configuration without submitting the Job" (verified with `hf jobs uv run --help`). With the outer flag, nothing is submitted, so the inner `-- --dry-run` (for example `scripts/hf_a100_smoke.py -- --dry-run`) never runs. The G0 and Phase 1 commands therefore validate nothing. Without the outer flag, the same command submits a job on `--flavor a100-large` and bills it. So the claim "LYNX judge default is `$0`" is false in both cases. [INFERRED, not executed: running the PEP 723 script locally with `uv run` would resolve its pinned `vllm==0.34.0` and `torch==2.14.0` first, which are Linux/CUDA wheels, so a local Windows dry-run is unlikely to work as-is.]
- Fix: (1) Create a separate dry-run entrypoint with light dependencies only (no vLLM or torch) that validates config, startup assertions and the committed `results/` rendering, and make that the `$0` judge path. Or, if a single script is kept, run the `--dry-run` job with `--flavor cpu-basic` and measure its billed cost with `hf jobs inspect`. (2) Replace the outer `--dry-run` in G0 and Phase 1 with the real smoke command: `hf jobs uv run --flavor a100-large --timeout 6m --attempts 1 -s HF_TOKEN scripts/hf_a100_smoke.py`, and state its expected billed cost. (3) Rewrite the L249 row and the T5/T6 scope lines to match.

**MF-3. Log capture commands truncate or emit the wrong format.**
- Location: L379 (`modal app logs <cgrpo_app_id> > ...`), L383 and L390 (`hf jobs inspect ... > ...json`), L412 (G2 criterion v).
- Problem: `modal app logs --help` states it "fetches the last 100 log entries and exits" by default. The plan's "full Modal app log" would therefore be a 100-line tail, which fails G2 criterion (v). `hf jobs inspect` without `--json` uses the `auto` format, which is not JSON when redirected, so the file named `.json` would hold a table.
- Fix: `modal app logs <id> --tail 1000000 --timestamps > cgrpo-repro/logs/train_eval_seed0.log`, and add a line-count check against the job's own output. Use `hf jobs inspect <id> --json > ...json`. Add `modal app list` as the step that provides `<cgrpo_app_id>`, since the plan never says where that ID comes from.

**MF-4. The HF `$20` credit is called a "hard cap" without evidence.**
- Location: L47 ("`8.0 A100-h` max"), L335 (fallback), L473-476 (ledger rows), L493 (hard stop 2).
- Problem: no source in docs/02 says HF Jobs credit is enforced as a hard cap, or what happens at zero balance (job killed, or billed to a card on file, if one is attached). The plan's ledger assumes the first and never checks the second. The cap is therefore a budget assumption, not a control.
- Fix: mark the "hard cap" as `[UNVERIFIED]` in L47 and L493. Before Dec 6 EOD, run the G0 smoke and read `hf jobs inspect` for the billed amount, and check the billing page for the zero-balance behaviour and whether a card is attached. Add a stop rule: after each job, compare the `hf jobs inspect` cost with the ledger; if the running total exceeds 80% of the credit, stop and ask the user before launching the next job.

**MF-5. C-GRPO has no cost projection gate, and the cost model rests on paper GPU-hours.**
- Location: L367 (T1 Go/No-Go: "20 steps + eval <= $6"), L411 and L469 (`15.5 H100!-h * $3.95/h = $61.2`), L492 (Modal spend caps "in the Billing UI").
- Problem: the $61 Seed 0 line uses the paper's reported H100-hours (3.8 and 11.7, claim card line 617, Table 7 "one H100"). Those hours came from the authors' implementation on their hardware. The plan's own throughput is not measured until T1, and T1 only checks a 20-step cap. No rule cancels or shrinks the 300-step run when the extrapolated cost exceeds the $84 line. The "Modal spend caps" in L492 were not verified (`modal billing --help` lists `report`, `summary`, `rates` only).
- Fix: add a Go/No-Go line after T1: "extrapolate the 300-step cost for both arms plus eval from measured seconds per step; launch Seed 0 only if the projection is at most $84; otherwise switch to the disclosed 100-step protocol before launch (about $22 per seed per L413), and record the switch in `REPORT.md`". Mark the Billing UI spend cap as `[UNVERIFIED - check in the Modal dashboard]` and do not rely on it as a control.

**MF-6. The DEER baseline is not pinned to a commit.**
- Location: L91 (DEER baseline "`https://github.com/iie-ycx/DEER` is MIT"), L347 (`official MIT iie-ycx/DEER`), L350 and L389 (runs that depend on it).
- Problem: every other upstream dependency has a pinned SHA (C-GRPO `dd4af76`, LYNX `e62c6c2`), but the verdict-bearing DEER baseline does not. The org card requires "the exact software versions you used" (L203). A DEER change between Dec 5 and the run would silently move the V1 and V2 comparison.
- Fix: run `git ls-remote https://github.com/iie-ycx/DEER HEAD` during Phase 0, write the SHA into L91, L347, the pre-registration README and the LYNX container lock, and verify it is checked out in the job.

**MF-7. The "E2E" tests are not end to end, and the UI gate is missing two checks Agents.md requires.**
- Location: L512 (T7 "fixture E2E verdict-pipeline check"), L508 (T3 unit gate), L419 (E5 "zero vertical scroll at 1440x900"), L422 and L511 (T6 criteria: HTTP 200, 0 console errors, 0 horizontal overflow).
- Problem: T7 runs `pytest -k fixture` on JSON fixtures (L198, `tests/fixtures/results/`) and calls that end to end. The E5 zero-scroll requirement is in the build spec but not in the T6 pass criteria, so a page that scrolls would pass. Agents.md requires pixel-by-pixel inspection of desktop and mobile renders; L422 says to do it, but no evidence artifact exists that a gate can check.
- Fix: (1) Rename T7 to "fixture unit check" and add a real E2E check: run the verdict function on the actual `results/paper_vs_ours.json` produced by Seed 0 and by the LYNX run, then compare rendered Space text (Playwright `inner_text`) with the JSON values. (2) Add to T6: `document.documentElement.scrollHeight <= window.innerHeight` at 1440x900 for `lynx-explainer`. (3) Save the desktop and mobile screenshots to `tests/evidence/` and list them in the G4 gate.

**MF-8. Wrappers and a custom control layer, without the justification Agents.md requires.**
- Location: L131-134 (`scan_pii_and_hygiene.py`, `test_fresh_clone.py`, `convert_trace_to_sts.py`), L249-268 (the ~20-flag CLI contract with a `--stage` multiplexer and `--from-saved` mode), L278 (trace conversion), L435 and L567 (the custom scanner, a second scanner beside gitleaks).
- Problem: Agents.md says "Do not build wrappers, control planes, policy layers, custom verifiers, or automation unless a concrete blocker or repeated need justifies it." The plan does not state the blocker for each. `gitleaks` is already installed (`gitleaks version` = 8.30.1). `convert_trace_to_sts.py` has no verified target format (see S8). `test_fresh_clone.py` duplicates T5 as a documented command list. The `--stage` contract is justified for the GPU cost guard, but not for the other flags.
- Fix: for each item, either write the concrete blocker in the plan (for example "the LYNX-source grep is needed because the traces contain upstream code that gitleaks cannot detect"), or cut it. Concretely: keep `gitleaks detect --no-git` plus one `rg` denylist command; drop `convert_trace_to_sts.py` unless the Hub trace viewer rejects the native JSONL (test one upload first); replace `test_fresh_clone.py` with a short documented command sequence run by hand; keep the `--confirm-gpu-cost` guard and cut the other flags to those used by a command in Sections 6 and 8.

**MF-9. Budget totals and timeouts disagree internally, and the plan's own numeric-match gate depends on them.**
- Location: L29 and L411 ("$92-114 cumulative"), L485 ("$92.27 - $111.27"), Go criterion at L451 ("0 numeric mismatches"), and L413 ("approaches its `4h` timeout") against L381 (`--timeout 195m`).
- Problem: summing the Phase 2 and Phase 3 rows gives $92.26 to $111.26 (`81.50 + 0.21 + 6.05 + 4.50` low; `99.25 + 0.21 + 6.55 + 5.25` high). The "$114" upper bound is not derived from anything in the document. Separately, L413 gives build-math a 4h timeout while L381 sets 195m (3.25h), so the fallback trigger refers to a limit that does not exist.
- Fix: replace "$92-114" in L29 and L411 with "$92-111", or show the arithmetic that produces $114. Change L413 to the 195m limit (or change L381 and recompute the ledger). Recompute after MF-4 and MF-5 change the HF and C-GRPO lines.

---

## 3. SHOULD-FIX

- **S1. LYNX token parity is not checked.** The claim card (line 80) says LYNX is ~9.6 points above DEER "at a similar token budget" (792 vs 716 tokens; -54.8% vs -59.1%) and falsified if the gap is under about 3 points "at similar token savings". PLAN L102-108 compares accuracy only. Add a reported token-parity ratio and a pre-registration note saying whether a savings mismatch above 10 points is recorded as a caveat or as INCONCLUSIVE.
- **S2. The Discord question names the user's Modal and HF handles.** L291 includes `<W2-profile>` (`<W2-workspace>`) and `<W1>` in text to be posted to an outside service. Per the rule against putting personal details in outside requests, use a generic description ("a second Modal workspace under the same person") and ask the user before posting.
- **S3. The HF token is written to a temp file across two commands.** L298-300 writes `hf_secret.env`, calls `modal secret create`, then deletes the file in a separate command. If the middle command fails, the token stays on disk. Put create, use and delete in one `try/finally` block.
- **S4. Outward-facing actions need explicit user approval of the text.** L328 (a public GitHub issue on `farukakgul/LYNX` via `gh`), L291 (Discord), L549 (Dec 9-10 and Dec 12 posts). Add "user approves the exact text before posting" to each.
- **S5. No figures or plots deliverable.** The org card says "Figures and plots: scored with a rubric, by AI judges and then by people" (L247). The plan has Trackio dashboards and the `paper_vs_ours` JSON but no paper-vs-ours figure, no LYNX calibration curve, and no C-GRPO accuracy-vs-rollouts plot in either Space README. Add one static figure per paper, generated from `results/` by a single documented command.
- **S6. Judges' re-run path.** The org card says "we re-run your code and compare" (L245). The default judge path (`--stage none`, `$0`) re-renders committed results and does not re-run anything. State this in each Space README and make the reproduction path the `--smoke` path, with its approximate cost and the fact that it charges the judge's own account.
- **S7. Fallback when H100 is unavailable.** L525 falls back to `A100-80GB` and says "re-estimate `~1.5-2x` wall-clock" but gives no cost. At $2.50/h versus $3.95/h the cost may fall while the run gets longer. Give the cost formula in the fallback row.
- **S8. Trace format is not verified against the Hub viewer.** `viewer_mode: traces` and `format:agent-traces` are used throughout (L227, L433). A Hub search for `format:agent-traces` returns existing datasets (for example `cfahlgren1/oneshot-3d-bench-traces`), but I did not verify the viewer contract or the card fields. Before building `convert_trace_to_sts.py`, upload one small native JSONL to a throwaway private dataset and confirm the viewer renders it.
- **S9. C-GRPO verdict power statement.** L77 says "power ~34% unpaired, ~52% paired [INFERRED]". I recomputed both (threshold `-3.0 + 1.96 * SE`; `P(Z > 0.40) = 0.34` unpaired; `P(Z > -0.04) = 0.52` paired at SE 1.5). These are correct, but the paired SE of 1.5 pp is an assumption, not a measurement. Keep the `[INFERRED]` tag and say which measurement would replace it.
- **S10. Modal app ID capture.** L377-379 use `<cgrpo_app_id>` without saying where it comes from. Add `modal app list --profile <W1>` as the step that provides it.
- **S11. E2 creativity.** The live computation in E2 is one conformal quantile over 32 stored rewards per item. The org card scores "creativity and design of the pipeline" (L117). Consider a visible calibration check (for example, empirical coverage over the 200 replay items) so the workflow does more than one lookup.
- **S12. Human-written posts.** L549 and L552 describe launch and seed posts but do not say who writes them. The human-prose rule (L231) covers the takeaway field, not promotion, but the user should write or approve every outward-facing post. Say so in Section 11.1.
- **S13. Pre-Phase-0 research sessions are excluded from the public trace set.** L92, L278, L433 and L532 exclude sessions that read upstream LYNX code. The org card is ambiguous: L211 asks for "the log of your AI agent session", while L15 and L227 say "agent trace" must be public. The plan discloses the exclusion, and review-10 MF-11 offered exclusion as an acceptable option. The fix is to state the ambiguity explicitly in `REPORT.md`, disclose the excluded session count and dates in the trace card, and ask the organisers on Discord whether a partial session set is acceptable. Do not describe the excluded set as "all sessions".
- **S14. The Lor credit is not checked, and the stated reason is incomplete.** L47 excludes Lor because it is "private beta by invite only with no A100-80GB listed". That is true but incomplete: docs/02 L601 says Lor provisions `8x H100 80GB`, and docs/02 L609 describes a competitor running a LoRA repro on that hardware. The org card says Lor credits ($200 for the first 500 eligible participants, valid one month, no card) were emailed (L285, L311). Whether the user's coupon works is a user-side check. Add a Phase 0 step for the user to claim and test it, record the result in `REPORT.md`, and rewrite L47, L335 and L493 to match. (This downgrades the Lor finding in review-07 from must-fix to should-fix. The invite-only status it cited is confirmed by docs/10, but the H100 availability in docs/02 L601 was not part of that review's reasoning, so the exclusion may still stand on different grounds.)
- **S15. C-GRPO VERIFIED tiers are ambiguous.** L79-81 defines VERIFIED-strong with a point estimate of `k_bar` (`<= 12.4`), while the VERIFIED rule above it uses the upper bound `U_k <= 16`. The tiers are nested under VERIFIED, so this is an ambiguity rather than a contradiction, but a pre-registered rule should have one test statistic. Restate `U_k <= 16` explicitly in the strong tier, or define the strong tier on `U_k <= 12.4`. (This downgrades review-10 MF-9 to should-fix.)
- **S16. Outer `--timeout` values sum to the full cap.** L386 sets `--timeout 180m` for train-calib-eval, and the cap arithmetic (L386, L493) sums to exactly 8.00h with no slack for a retry or a slow install. This is consistent, but it leaves no room for T2 overrun. Fine if MF-4 is resolved; otherwise reserve 30 minutes explicitly.

---

## 4. Verified facts (what I checked, and the result)

| Claim in plan | Check | Result |
|---|---|---|
| Deadline 2026-12-13 23:59 AoE = 2026-12-14 17:29 IST | Arithmetic (AoE = UTC-12; IST = UTC+5:30) and org card L145, L237 | Correct |
| Modal H100 $3.95/h, A100-80GB $2.50/h, H200 $4.54/h | `modal billing rates --profile <W1>` | Correct (live output) |
| Modal profiles `<W1>` and `<W2-profile>` (`<W2-workspace>`) | `modal profile list` | Correct |
| C-GRPO claim: 10.4 vs 32 rollouts, pass@1 57.2 vs 54.8, falsified if k above 16 or pass@1 about 3 pp below G=32 | claim card line 617 | Correct; the plan's thresholds match |
| C-GRPO Table 7: C-GRPO 3.8 H100-h, G32 11.7, G128 44.5 | claim card line 617 | Correct |
| LYNX claim: 78.70 vs DEER 69.14 (gap 9.56) vs CoT 75.97 (gap 2.73), 792/716/1751 tokens, falsified if gap under about 3 points | claim card line 80 | Correct; the plan's gap arithmetic is right |
| Binomial SE at p=0.57, n=1,319 = 1.36 pp; unpaired SE(D) = 1.93 pp | Recomputed | Correct |
| Power 34% unpaired / 52% paired at D=0; 80% power needs M = 5.4 pp (unpaired) or 4.2 pp (paired) | Recomputed | Correct (the paired SE is an assumption; see S9) |
| `hf jobs uv run` has `--dry-run`, `-d`, `--timeout`, `--attempts` (default 1), `--flavor a100-large`, `-s` | `hf jobs uv run --help` | Flags exist; `--dry-run` submits nothing (MF-2) |
| `hf jobs logs` non-blocking by default; `hf jobs inspect` takes `--json` | `hf jobs logs --help`, `hf jobs inspect --help` | Correct; redirect without `--json` is an issue (MF-3) |
| `hf repos create --type space --sdk static --no-private` | `hf repos create --help` | Correct |
| `hf buckets create --private`; `hf skills add --global`; `hf upload` | help output | Correct |
| `modal volume get --profile ...`, `modal secret create --from-dotenv ... --force`, `modal billing report --for today --show-resources`, `modal run --profile` | help output | Correct |
| `modal app logs` returns the last 100 entries by default | `modal app logs --help` | Confirmed; the plan's full-log capture would truncate (MF-3) |
| `claude mcp add ... -t http <url>` | `claude mcp add --help` | Correct (`-t` = `--transport`) |
| `agy mcp add -t http <name> <url>` (flags before name) | `agy mcp add --help` | Correct; the earlier doubt is resolved |
| `agy -p`, `--model gemini-4-hydrogen-medium`, `--mode plan` | `agy --help`, `agy models` | Correct |
| `gitleaks` available | `gitleaks version` = 8.30.1 | Installed; the plan's "verify gitleaks" step is redundant with an install check |
| `uv` 0.11.29, `codex` 0.167.0 | `uv --version`, `codex --version` | Correct |
| `trackio[gpu,mcp]==0.46.0` extras exist; `Requires-Python >=3.10` | `pip download trackio==0.46.0` and metadata | Correct |
| `trackio sync --project ... --space-id ...` | `trackio/cli.py` lines 923-933 | Correct; `TRACKIO_DIR` defined in `trackio/utils.py:218` |
| trackio sync creates a public Space by default | `trackio/cli.py` (`--private` help) | Correct; T9 `private==False` is consistent |
| Modal SDK: `debian_slim(python_version=...)`, `pip_install_from_requirements(..., extra_index_url=...)`, `run_commands` | `inspect.signature` | Correct |
| Example Gradio workflow Space on Hub: `sdk: gradio`, `sdk_version: 6.33.0`, tag `gradio-workflow` | `HfApi.space_info` on `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` | Correct; the plan's pin matches the org's own example |
| RL-env dataset tags `rl-environment` and `harbor`, public | `HfApi.dataset_info` on `neurips26-rl-env-faq-2601.20251` | Correct |
| LYNX Hub repo `farukakgul/LYNX` tagged apache-2.0 | Earlier session (not re-checked) | Carried; plan records it |
| DEER repo MIT | docs/09 L12, L97 (GitHub API cited there) | Carried; not re-checked here |
| Lor provisions 8x H100 80GB | docs/02 L601 | Source says so; the plan omits it (S14) |
| Lor is private beta, invite only | docs/10 L99 | Source says so; the plan's reason is true but incomplete (S14) |
| No em dash in any doc | `grep` for U+2014 across docs/PLAN.md and docs/00-13 | 0 occurrences |
| Plan's "$92-114" total | Summed rows at L411 and L485 | Inconsistent; correct total is about $92-111 (MF-9) |

**Not verified in this review (keep as-is or verify before relying on them):** Modal `H100!` syntax; the six `hf skills` marketplace names (earlier session); Modal billing-UI spend caps (no CLI check found); HF Jobs credit behaviour at zero balance (MF-4); the `Publish Trace` button and ML Intern trace format; the `agy` transcript path and schema; the claim that vLLM 0.34.0 requires torch 2.14.0 and transformers >=5.16.1,<5.23.0 (earlier session); C-GRPO pin resolution on Python 3.10 (the plan defers it to Phase 1 step 1, which is correct).

---

## 5. Bottom line

The plan is far more careful than most drafts. Its structure (pre-registration, a cost ledger, gates, and an honest scope cut) is sound. As written, though, it would (1) make a `$0` judge check and a G0 check that do not check anything, (2) truncate the logs it is required to keep in full, (3) leave the verdict-bearing LYNX baseline unpinned, (4) rely on an HF credit "hard cap" and a C-GRPO cost model it never tested, (5) claim a clean-room protocol that the shared working tree cannot enforce, and (6) add wrappers the user's rules do not justify. The trace-set exclusion and the Lor handling are real disclosure and feasibility questions, and the plan should resolve them in the open. Fix MF-1 through MF-9 and re-review.

SCORE: 4/10
