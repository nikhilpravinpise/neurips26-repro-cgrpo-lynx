# Response to Review 21 (`review-21-haiku.md`)

**Plan updated:** `docs/PLAN.md` v19 -> v20 (edited in place, whole document restructured where the review required). **Size:** 44,150 bytes after the final edits (checked with `wc -c`). This is **over** the reviewer's 40,960-byte figure and the project context's "about 40 KB", and **under** the 45 KB limit set in this task. The extra bytes are the must-fix content (per-account ledger, container-level schedule, verdict-power and k-bar text). If the 40 KB cap is binding, the candidates to move out are s3.2 scope detail and s4.4 CLI table; that is a user decision. 0 em dashes and 0 en dashes (checked with a UTF-8 grep).

**Commits:** none. Only `docs/PLAN.md` and this file were edited.

## Must-fix items

| ID | Review item | Outcome | How it was addressed, or why rejected (evidence) |
|---|---|---|---|
| **MF-1** | T1, T4, T5a serialised on one GPU; 2.0 h block | **Fixed** | s6.1 now lists each check as its own container: T1, T4-A, T4-B, T4-kill and T5a on `<W1>` (5 H100 in the gate phase); T2, T4-L and T5a-L on `<W2-profile>`. Prefetch runs first on CPU. Costs are summed container GPU-hours, each with a cap (s7). G1/G2 wait on the slowest container. Critical path and speedup recomputed: ~14.3 h, ~2.5x (35.4 h sequential). **Partial rejection:** I first kept T4-L and T5a-L waiting for T2 green; I then changed them to run alongside T2 and stop if T2 fails. The reviewer's point stands; the residual cost of a failed T2 is at most `$2.00`, which is the stated trade-off. |
| **MF-2** | k-bar point estimate and CI come from different samples | **Fixed** (accepted the reviewer's recommended estimand) | Primary k-bar = mean generated rollouts over steps 251-300 (200 prompts, prompt-level bootstrap CI). Stated as a labelled deviation from the literal step-300 reading. Evidence: docs/08 s3.7 (line 276-282) keys VERIFIED and FALSIFIED to a CI, and one step is 4 prompts. Literal step-300 value and consumed count reported as secondary (docs/08 line 176). T3 boundary tests use the window mean. Stability inside the window is marked `[INFERRED]`, to be checked in the G2 log. The `recalibrate_every=50` alignment was not checked upstream and is not claimed. |
| **MF-3** | Credit ledger ignores the three accounts; credits unused | **Fixed, with one correction to the reviewer** | s7 replaced with per-pool, per-account rows, each with a sink, hard cap, expected spend and trigger. Modal assignment rule runs at G0 and G2. HF E4 runs on the account with the largest balance, using a `T0X1N` write-token job secret (proved by a G0 test upload). Maritime sinks are E4 hosting and judges. Lor: L2 is an independent blind re-run of the LYNX cell from `paper-only-spec.md` on `1x L4`; L6 takes any unspent Lor balance on Thu. Modal residual: Seed 1 full, else C-GRPO-only extra seeds (docs/08 line 261). "All used" header and "unused balance kept" / "stranded reserve" wording removed. Starter's `$30/mo` credit is a separate G0 line, not counted in caps. The "splitting one seed's arms across workspaces is not allowed" rule had no source in docs; it is removed, and a split is allowed and disclosed. **Correction:** the review says "the user holds three Modal workspaces" and asks for a row per Modal workspace. **Rejected as a fact.** The project context lists two configured Modal profiles (`<W1>`, `<W2-profile>`) and says a third "may be added"; the plan keeps the third as conditional (s6.2 step 1). The HF, Maritime and Lor pools are planned across three accounts, as the review asks. |
| **MF-4** | "Spaces have no private option" is wrong | **Fixed** | Sentence removed in s4.2 (and the "no private option" claim in SF4 / s10.2 no longer appears; grep = 0). Evidence: `hf repos create --help` (hf 2.2.0, run locally) prints `--private / --no-private` for every repo type. Plan now says create with `--no-private`; T9 verifies `private==False`. |
| **MF-5** | No check that agent commits carry no co-author trailer before agents commit | **Fixed**, with an added enforcement layer | s6.2 step 4: (a) Claude Code `attribution.commit` setting. Evidence: the Claude Code settings reference (code.claude.com/docs/en/settings-reference) lists `attribution.commit` as "Change or hide the trailer Claude Code adds to commits" and `includeCoAuthoredBy` as deprecated. The value that hides the trailer is **not** verified from the primary page (third-party blogs say an empty string); the plan makes G0's scratch-repo test decide it. (b) A global `commit-msg` hook via `core.hooksPath` rejects any `Co-Authored-By` line, covering `agy`, `codex` and the `lynx-reimpl` worktree (`[INFERRED]`: worktrees share repo config). (c) Hub-side check before every Space push via `HfApi.list_repo_commits` (`T8`). Settings were **not** changed and nothing was committed (outside this task's allowed files). Note for the user: the session's own system instructions ask for a Co-Authored-By trailer on commits; the user's CLAUDE.md forbids it. The plan follows the user's rule. |

## Should-fix items

| ID | Review item | Outcome | How it was addressed, or why rejected |
|---|---|---|---|
| **S1** | Eval cost unmeasured; T1 must time the eval at the real batch size | **Fixed** | s3.1: `eval_pareto.py` `BATCH_SIZE = 4` prompts per batch, one batch = 4 x 32 samples (line 44; `generate_n` at line 234). T1 measures seconds per batch and logs each rung's extrapolated cost to `logs/G1` before the rung is chosen. Rung ladder kept. |
| **S2** | <W2-profile> budget row contradicts its schedule | **Fixed** | Cost is now the sum of container GPU-hours with a cap per container: LYNX gates `$5.51` (T2 `$3.50`, T4-L `$1.00`, T5a-L `$1.00`, canary `$0.01`); LYNX minimal `$40.00` (12.5 A100-h at `$2.69`). The "2.0 h wall" figure no longer drives the cap. The full upgrade has its own cap set at Mon 18:00 (scale 2.8x, ~$60 [INFERRED]). |
| **S3** | Verdict power; decide the verdict rule before Seed 0 | **Fixed** | s3.1 "Verdict power": primary is the CI rule (docs/08 s3.7 uses CI bounds); `P(VERIFIED)` at `D=0` is ~34% to ~52% (SE arithmetic, `[INFERRED]`); INCONCLUSIVE is a normal outcome of a faithful run and `REPORT.md` says so. I rechecked the arithmetic: unpaired SE 1.93 gives ~34%; paired SE 1.50 gives ~52%. |
| **S4** | E6 trigger stated three ways | **Fixed** | One rule everywhere: `E6` only if `P2` FALSIFIED (docs/12 line 39 and line 65). A C-GRPO falsification goes in `E1`. |
| **S5** | "10 GPUs per workspace verified in G0" | **Fixed** | Relabelled `[UNVERIFIED until G0]` (s6.1), citing docs/02 line 452 as secondary; G0 records the ceiling. The plan's fallback (serialise shards in row order) is stated. |
| **S6** | Budget mechanism stated as fact | **Fixed** | s6.2 step 1 labels the mechanism `[INFERRED]`, cites Modal's budgets page for what it does say, and adds a `$0.01` A10G canary that must show `$0` out-of-pocket. |
| **S7** | Outward actions need user approval | **Partly accepted, partly rejected** | **Accepted:** the LYNX licence GitHub issue posts to a third party and now needs explicit user approval (s6.3 item 3). **Rejected for the post-commit audit:** reading a public repo publishes nothing. The audit is read-only, feeds `REPORT.md` only, and makes no copies (R-LIC-01). Requiring approval for a read would add a gate with no outward effect. |
| **S8** | T6 pixel-level criteria | **Fixed** | s8 T6 names checks at `1440x900` and `375x812`: no clipped or overlapping text, consistent gutters and alignment, no horizontal scroll at `375x812`, 0 console errors, zero scroll for `lynx-explainer`; the user signs off the final PNGs before freeze (s6.5 item 5). |
| **S9** | Promotion conflicts with docs/12 Decision 7 | **Fixed** | Dec 9-10 seed post removed everywhere (grep = 0). One launch on Sat Dec 12 across X, HF Blog/Posts and Discord (docs/12 line 299-300, Decision 7); owner is the user; the agent prepares a fact-check outline only. Community-choice unit kept `[INFERRED]` (docs/10 s3). |
| **S10** | Runners must exist by Sun 08:00; who writes them; slip rule | **Fixed** | Claude Code writes both runners directly in Phase 0 (no subagent), by Sun 08:00 (s4.1, s6.2 step 7). Slip rule: every hour of slip moves the fan-out and done time one-for-one (s6.1). |
| **S11** | Size: 16 bytes under cap; fixes add text | **Partly fixed, conflict flagged** | The file is now 44,150 bytes. This is over the reviewer's 40,960 and the project context's "about 40 KB", and under the task's 45 KB. Trimming further would cut must-fix content; the user should decide which section to move out (see top). |
| **S12** | Add a sentence on the H100 rate (CLI $3.95 vs pricing $4.29) | **Fixed** | s7 "Rates": caps use the pricing-page rate; the CLI rate is shown; G0 records the rate shown. |
| **S13** | Open trace-format question | **Fixed** | s10.3 item 3: open question, source docs/10 s4 and discussion #10; raw-trace path and omit-ML-Intern fallback stand. |

## Implementation notes (N1-N8)

| ID | Outcome | Evidence / change |
|---|---|---|
| **N1** torch 2.5.1 with transformers 5.1.0 | **No change to the pins**; clarified | s4.3 now says the transformers extra needs torch 2.6; T1's import smoke gates it. |
| **N2** `harbor run` flags | **Verified by the reviewer; no change** | Plan keeps `-p`, `-a oracle|nop`, `-e docker`. |
| **N3** `trackio` JSON commands | **Verified; no change** | Plan keeps `trackio list metrics --json`; `--format lean` only. |
| **N4** `-e t5-clean` ambiguous | **Fixed** | Written as `modal run --env t5-clean ... --stage all --smoke --confirm-gpu-cost` (s8 T5a, s6.1). |
| **N5** `hf-mcp-server` not a PyPI package | **Fixed** | Described as a hosted MCP registration (s5, s6.2 step 5). |
| **N6** Modal and HF CLI flags | **Verified by the reviewer; no change** | None needed. |
| **N7** `gr.Workflow` behaviour | **Verified by the reviewer; no change** | None needed. |
| **N8** Pinned versions resolve | **Verified by the reviewer; no change** | None needed. |

## Criterion-level gaps the reviewer named (not numbered items)

- **Edge cases: no rule for an eval overrun found during a run.** Added row `R-BUD-02` (s9): per-shard cap, billing check every 2 h of a run, stop at cap, keep partial output labelled, move down the ladder, disclose.
- **Completeness: per-account credit plan.** s7 (see MF-3).
- **Completeness: promotion plan matching docs/12.** s10.1 (see S9).
- **Compliance: pixel-perfect rule.** s8 T6 (see S8).
- **Compliance: co-author rule enforced before agents commit.** s6.2 step 4 (see MF-5).

## Checks run

- `wc -c docs/PLAN.md` (44,150 after the final edits).
- UTF-8 count of U+2014 and U+2013 in `docs/PLAN.md`: 0 and 0.
- Grep for `Dec 9-10`, `private option`, `verified in G0`, `stranded`, `all used`, `Seed 2`: 0 hits. `unused` appears once, in the closing check, with a required reason. `Co-Authored` appears in rules and tests only.
- `hf repos create --help` (local, hf 2.2.0): `--private / --no-private` confirmed.
- Claude Code settings reference (web-fetch of code.claude.com/docs/en/settings-reference): `attribution.commit` and deprecated `includeCoAuthoredBy` confirmed; the hiding value not confirmed (left to the G0 test).
- docs/02 lines 33-36, 452; docs/08 lines 33, 176, 260-261, 276-282; docs/12 lines 39, 269-300; docs/10 s3-s4: read for this revision.

## Not done

- No Modal, HF, Maritime or Lor balance was checked (no access in this task). Every balance figure is a planning cap or `[INFERRED]`; G0 replaces them.
- The Modal concurrency ceiling (`10` GPUs) is unverified; G0 records it.
- Nothing was committed or pushed.
