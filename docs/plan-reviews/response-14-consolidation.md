# Consolidation Response (v14): Mapping Reviews 06-13 Must-Fix Items

This document maps every MUST-FIX item from `review-06-haiku.md` through `review-13-haiku.md` to how `docs/PLAN.md` (v14 - consolidation rewrite) resolves it or why it is moot under the fixed user decisions:
- **Fixed User Decision 1:** User is solo and all `~$350` of Modal credits across 3 workspaces (`<W1>`, `<W2-profile>`, 3rd reserve) are usable now; no Discord eligibility gating or eligibility discussion.
- **Fixed User Decision 2:** Both papers run on Modal using one shared image/runner pattern (`cgrpo-repro/repro_cgrpo.py` on `<W1>`, `lynx-repro/repro_lynx.py` on `<W2-profile>`); HF Jobs/Lor/Maritime are overflow only.
- **Fixed User Decision 3:** `docs/PLAN.md` stays concise (<40 KB), stating decisions, gates (`T1-T10`), and acceptance criteria rather than inline implementation code.

---

## Review 06 (`review-06-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **1** | Eligibility of pooled credits | **Moot (Fixed User Decision 1)** | Per lead's verified decision, all `~$350` Modal credits across the 3 workspaces are usable now without Discord gating; removed `"Zero disqualifiers"` and all eligibility gating. |
| **2** | Wrong Modal rates (`$4.29`/`$2.69`) | **Resolved** | Section 7 uses live `modal billing rates` (`H100!` `$3.95/h`, `A100-80GB` `$2.50/h`) with 2026-12-05 date and recomputed totals. |
| **3** | Broken Phase 0 MCP commands | **Resolved** | Section 6 Phase 0 step 3 removes `mcp-modal` and specifies `-t http` for `agy mcp add` (`hf-mcp-server`, `context7`). |
| **4** | HF token printed / on CLI | **Resolved** | Phase 0 step 2 uses `--from-dotenv` in `try/finally` with zero stdout/CLI token printing, `hf auth whoami --format json`, and `T8` `gitleaks` scan + token revocation rule. |
| **5** | LYNX verdict bands overlap | **Resolved** | Section 3.2 defines a strictly ordered, disjoint 4-step partition (`INCONCLUSIVE` on failed baseline -> `FALSIFIED` -> `VERIFIED` -> `INCONCLUSIVE`). |
| **6** | Misattributed judging quote | **Resolved** | Section 1.2 item 2 cites org card for *"clean, complete and easy to re-run"* and attributes *"most science per fixed GPU budget"* to Modal office hours `[UNVERIFIED]`. |
| **7** | CLI commands mismatch | **Resolved** | Section 4.4 defines the exact CLI contract (`--seed`, `--stage`, `--smoke`, `--confirm-gpu-cost`, etc.) and `T7` checks Section 6/8 against it. |
| **8** | `--smoke` ambiguity / judge GPU cost | **Resolved** | Section 4.4 and `T5` separate `$0` local dry-run (`--stage none` default) from `--smoke --confirm-gpu-cost` (real GPU smoke). |
| **9** | LYNX time-boxed cut | **Resolved** | Section 6 Phase 1 and Section 7 Hard Stop 3 set Mon Dec 7 12:00 IST / `>$35` cut (`1,000+500` MATH, `--events-per-rollout 25`, drop `MATH-500`, keep GSM8K full). |
| **10** | Trace-repo creation & visibility | **Resolved** | Section 4.2 and Phase 4 step 1 require explicit `hf repos create ... --no-private` before `hf upload`, verified by `T9`. |

## Review 07 (`review-07-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **1** | LYNX container pins unresolvable | **Resolved** | Section 4.3 pins `vllm==0.34.0`, `torch==2.14.0`, `transformers==5.22.2`, etc., locked via `uv pip compile` in Phase 1 (with fallback note if 5.x quirk hits in `T2`). |
| **2** | LYNX gated on Discord eligibility | **Moot (Fixed User Decision 1 & 2)** | All `~$350` Modal credits are usable now; LYNX runs directly on Modal `--profile <W2-profile>`. |
| **3** | Budget cannot fund both papers on 1 account | **Moot (Fixed User Decision 1 & 2)** | C-GRPO runs on `<W1>` (`$79.81-92.31`, cap `$95`) and LYNX runs on `<W2-profile>` (`$32-46`, cap `$47`), well within `~$350`. |
| **4** | C-GRPO power / SE mismatch | **Resolved** | Section 3.1 states `n=1,319` per-arm SE `1.36 pp`, unpaired `SE(D) = 1.93 pp`, paired `~1.5 pp [INFERRED]`, and `~34%`/`~52%` power honestly, separate from `n=200-400` (`2.5-3.5 pp`). |
| **5** | LYNX `VERIFIED` too loose | **Resolved** | Section 3.2 requires `|g_deer - 9.56| <= 3.0`, `L_deer > 0`, `g_cot > 0`, and `|g_cot - 2.73| <= 3.0`. |
| **6** | False "clean-room" claim for LYNX | **Resolved** | Section 3.2 and Phase 1 step 3 state `"paper-first protocol after prior code exposure, not clean-room"` and use isolated `lynx-reimpl` worktree + ordered spec-commit-audit protocol. |
| **7** | Traces may republish `farukakgul/LYNX` | **Resolved** | Section 3.2, Phase 4 step 1, and `T8` grep for `farukakgul/LYNX` code payloads and replace with `e62c6c2` pointer logged in `REDACTIONS.md`. |
| **8** | Unscheduled repo files / `falsify_lynx.py` | **Resolved** | Section 4.1 includes a Deliverables Schedule; `falsify_lynx.py` uses `--from-saved` (`$0` CPU default in Section 7). |
| **9** | CLI `--stage` default / `--confirm-gpu-cost` | **Resolved** | Section 4.4 sets `--stage` default to `"none"` (`$0` dry-run) and requires `--confirm-gpu-cost` on all GPU stages. |
| **10** | Invalid `hf auth whoami --json` | **Resolved** | Phase 0 step 1 uses `hf auth whoami --format json`. |
| **11** | Container Python version unset | **Resolved** | Section 4.1 specifies Python 3.10 (C-GRPO) and Python 3.11 (LYNX) Modal images with startup assertions verified in `T1`/`T2`. |
| **12** | E2 stored-output replay | **Resolved** | Section 1.2 and Phase 3 step 1 require live `q`, `k`, and empirical coverage calculation over stored reward vectors or custom input, labeled `"Stored rollouts, live conformal rule"`. |
| **13** | T5 judge re-run only dry-run | **Resolved** | `T5` runs BOTH `$0` dry-run AND `--smoke --confirm-gpu-cost` from a fresh Hub clone; Space README documents who pays for GPU runs. |
| **14** | Private IDs missing from T8 denylist | **Resolved** | Phase 0 step 2 and `T8` require gitignored `.local-denylist.txt` with local username, `C:\Users\...`, Modal/Lor IDs, full email & local-part, unrelated projects, and injected-rules markers. |

## Review 08 (`review-08-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **MF1** | LYNX `VERIFIED` interval-touching | **Resolved** | Section 3.2 uses point-estimate bands (`|g_deer - 9.56| <= 3.0`, `|g_cot - 2.73| <= 3.0`) plus `L_deer > 0` and `g_cot > 0`. |
| **MF2** | Default LYNX runner (`lynx_hfjob.py`) not executable | **Moot (Fixed User Decision 2)** | LYNX runs on Modal (`<W2-profile>`) via `lynx-repro/repro_lynx.py` sharing the unified Modal runner pattern; HF Jobs is overflow only. |
| **MF3** | Budget ledger inconsistent / double-counted | **Resolved** | Section 7 has one unified ledger table with explicit rows for G0, T1/T2/T4, P2, T5, and `falsify_lynx.py`, unambiguous totals, and Maritime on a separate overflow row. |
| **MF4** | One-workspace-per-paper contradiction | **Resolved** | Section 2.1 explicitly assigns C-GRPO Seed 0 to `<W1>`, LYNX to `<W2-profile>`, and optional C-GRPO Seeds 1-2 to the 3rd Modal workspace. |
| **MF5** | C-GRPO `VERIFIED` asymmetric (`k_bar` vs `U_k`) | **Resolved** | Section 3.1 requires `U_k <= 16` for rollout `VERIFIED` and `L_D > -3.0 pp` (with `n_seeds >= 2`) for accuracy `VERIFIED`. |
| **MF6** | E2 unpinned `pandas`/`plotly` | **Resolved** | Section 4.3 pins `gradio[oauth,mcp]==6.33.0`, `pandas==3.1.2`, `plotly==7.2.0`, verified against `pip freeze` in `T5`. |

## Review 09 (`review-09-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **1** | E1 is not a build entry ("5" vs "4") | **Resolved** | Section 1.1 and Section 12 explicitly count 4 core build entries (`E2`, `E3`, `E5`, `E7`) separately from the 2 reproduction Spaces (`E1`, `P2`). |
| **2** | LYNX HF Jobs budget & timeouts | **Moot (Fixed User Decision 2)** | LYNX runs on Modal `<W2-profile>` (`$32-46`, cap `$47`), with timeouts and `build-math` cut (`1,000+500`, `25` events) defined in Section 7 Hard Stop 3. |
| **3** | C-GRPO coin-flip power & `k_bar` threshold | **Resolved** | Section 3.1 quotes the claim card verbatim, distinguishes `VERIFIED-strong` (`k_bar <= 12.4`) vs `VERIFIED-weak` (`> 12.4`), and states single-seed power honestly. |
| **4** | LYNX `VERIFIED` below CoT / post-hoc `c` | **Resolved** | Section 3.2 pre-registers `c = 0.90` as primary (`0.97/0.95/0.80/0.70` sensitivity only) and requires `g_cot > 0`. |
| **5** | RL-env reference tree wrong | **Resolved** | Section 4.1 mirrors `neurips26-rl-env-faq-2601.20251` (`README.md`, `make_variants.sh`, `baselines/`, `tools/`, `runs/`, `tasks/adaptive-budget-math/`), and Section 13 item 5 marks it verified. |
| **6** | ML Intern trace flow format | **Resolved** | Section 5 uses live `"Publish Trace"` / `"Push trace to a dataset"` (Session Traces `.jsonl`) into private staging -> scrub -> public `*-traces`, with G0 fallbacks. |
| **7** | C-GRPO upstream install path missing | **Resolved** | Section 3.1 and Section 4.1 pin `AryaFayyazi/CGRPO` via `git clone` at `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` inside the Modal image. |
| **8** | Two LYNX runners & 6 QA scripts | **Resolved** | Ship one LYNX runner (`repro_lynx.py`) and only the QA scripts required by gates (`test_verifier_and_env.py`, `test_verdict.py`, `test_space_ui_playwright.py`); use `gitleaks` + `rg` + manual checks elsewhere (`Agents.md`). |
| **9** | Phase 2 has no pass criterion / gate | **Resolved** | Section 6 Phase 2 defines Gate `G2` on JSON schema, git SHA + lock hash, local `verdict.py` execution, `modal billing report` reconciliation (within 10%/`$2`), and detached log capture. |
| **10** | Budget ledger conflicting totals | **Resolved** | Section 7 provides one ledger table and one Scenario Totals table (`$142.00` Core cap, `$111.81-$138.31` expected; `$279.00` Max Stretch cap). |

## Review 10 (`review-10-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **1** | C-GRPO verdict contradicts claim card (`-5.4` vs `-3.0`) | **Resolved** | Section 3.1 uses the claim card's `-3.0 pp` threshold (`U_D < -3.0 pp` falsified, `L_D > -3.0 pp` with `n_seeds >= 2` verified) and states single-seed power honestly. |
| **2** | C-GRPO primary metric ambiguous under fallback | **Resolved** | Section 3.1 pre-registers `Ave@32 T=1` on `n=1,319` (`1.36 pp` SE) as primary and `greedy T=0` on `n=1,319` (`1.36 pp` SE) + `Ave@32` on `n=400` as named fallback if `Ave@32` eval > `$15`. |
| **3** | HF Jobs budget over-runs `$20` | **Moot (Fixed User Decision 2)** | LYNX runs on Modal `<W2-profile>`; HF Jobs `$20` is overflow only. |
| **4** | Ledger arithmetic mismatches | **Resolved** | Section 7 totals (`$95` + `$47` = `$142` cap; `$111.81-$138.31` expected) match row-by-row sums. |
| **5** | E4 gate threshold stated wrongly | **Resolved** | Phase 2 Dec 9 gate and Section 7 state `E4` is `GO` only if `>=$15` remains on `<W1>` (or 3rd workspace). |
| **6** | G0 runs uncreated `lynx_hfjob.py` | **Resolved** | G0 no longer runs `lynx_hfjob.py`; `repro_lynx.py` is created and tested (`T2`/`T4`) in Phase 1. |
| **7** | Detached job logs never captured | **Resolved** | Phase 1, Phase 2 (`G2`), and `T1`/`T2` require `modal app logs <id> --tail 1000000 --timestamps` saved in `logs/` for all runs including failed ones. |
| **8** | LYNX falsifier conflicting launch paths | **Resolved** | `falsify_lynx.py --from-saved` runs on CPU (`$0` default); any optional GPU F2 re-run uses Modal `--profile <W2-profile>` (same platform as LYNX). |
| **9** | `c` overloaded in LYNX verdict rule | **Resolved** | Section 3.2 uses `g_deer` and `g_cot` for accuracy gaps and reserves `c` strictly for conformal confidence level. |
| **10** | CLI contract missing QA script flags | **Resolved** | Section 4.4 includes `test_space_ui_playwright.py --url`; removed unneeded wrapper scripts (`scan_pii_and_hygiene.py`, `test_fresh_clone.py`). |
| **11** | Research transcripts & clean-room wording | **Resolved** | Section 3.2 and Phase 4 step 1 publish all paper-relevant sessions with `farukakgul/LYNX` code payloads redacted to `e62c6c2` pointer (`REDACTIONS.md`), and E7/README state `"paper-first protocol after prior code exposure, not clean-room"`. |
| **12** | HF Jobs zero-balance fallback | **Moot (Fixed User Decision 2)** | LYNX runs on Modal `<W2-profile>` (`~$350` pool), not HF Jobs `$20` credit. |
| **13** | Broken `docs/01` link | **Resolved** | All doc links point to `01-overview-rules-timeline-prizes.md` (no broken `01-rules-...` link). |

## Review 11 (`review-11-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **MF-1** | Shared tree contaminates LYNX re-impl | **Resolved** | Section 3.2 and Phase 1 step 3 isolate implementation in `lynx-reimpl` worktree + fresh agent session seeing only paper PDF, paper-only spec, and runner skeleton. |
| **MF-2** | `$0` dry-run / G0 command broken | **Resolved** | Section 4.4 defines `$0` local dry-run (`python repro_*.py` with `--stage none` default); G0 no longer invokes `hf jobs uv run --dry-run`. |
| **MF-3** | Log capture truncates / wrong format | **Resolved** | Phase 1, Phase 2, and `T1` specify `modal app logs <id> --tail 1000000 --timestamps` with line-count verification. |
| **MF-4** | HF `$20` credit called hard cap | **Moot (Fixed User Decision 2)** | LYNX runs on Modal `<W2-profile>`; HF Jobs is overflow only. |
| **MF-5** | C-GRPO lacks 300-step projection gate | **Resolved** | Phase 1 step 2 and Section 7 Hard Stop 2 enforce the T1 300-step cost projection gate (`<= $84`, else disclosed 100-step protocol). |
| **MF-6** | DEER baseline not pinned to commit | **Resolved** | Section 3.2, Section 4.1, and Phase 0 step 5 pin `iie-ycx/DEER` to `c9dd19fbffa27f841cfe47502d015b63811b4d1b`. |
| **MF-7** | T7 not E2E; T6 missing zero-scroll & PNGs | **Resolved** | `T7` runs local `verdict.py` on actual `results/paper_vs_ours.json` and compares against Playwright `inner_text`; `T6` checks `scrollHeight <= innerHeight` at `1440x900` on `lynx-explainer` and saves desktop/mobile PNGs to `tests/evidence/`. |
| **MF-8** | Unjustified wrappers (`Agents.md` rule 4) | **Resolved** | Removed `scan_pii_and_hygiene.py`, `test_fresh_clone.py`, `convert_trace_to_sts.py` (unless G0 viewer rejects native JSONL); kept `gitleaks` + `rg` + manual checks + `--confirm-gpu-cost`. |
| **MF-9** | Budget totals / timeouts disagree | **Resolved** | Section 1.3, Phase 1/2/3, and Section 7 share exact reconciled figures (`$111.81-$138.31` expected, `$142.00` cap). |

## Review 12 (`review-12-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **MF-1** | Trace plan excludes research sessions | **Resolved** | Section 5 and Phase 4 step 1 publish all paper-relevant sessions (including research), redacting only `farukakgul/LYNX` code payloads to `e62c6c2` pointer in `REDACTIONS.md`. |
| **MF-2** | LYNX token-parity rule missing from partition | **Resolved** | Section 3.2 step 3 (`VERIFIED`) explicitly caps the verdict at `INCONCLUSIVE` if LYNX token savings are `>10 pp` below DEER's (`FALSIFIED` in step 2 still applies first). |
| **MF-3** | Verdict function has no module / boundary tests | **Resolved** | Section 4.1 defines `cgrpo-repro/verdict.py` and `lynx-repro/verdict.py`; `T3` and `T7` test all named boundary cases in `tests/test_verdict.py` (3x pytest). |
| **MF-4** | ML Intern trace path unverified / no fallback | **Resolved** | Section 5 and Phase 0 step 6 verify ML Intern trace export + Hub `viewer_mode: traces` in `G0`, with Fallback 1 (`"Download trace"` + converter) and Fallback 2 (omit ML Intern). |

## Review 13 (`review-13-haiku.md`)

| Item | Topic | Status in v14 | How Resolved / Why Moot |
|---|---|---|---|
| **MF-1** | `lynx_hfjob.py` missing modules / DEER clone | **Moot (Fixed User Decision 2)** | LYNX runs on Modal (`lynx-repro/repro_lynx.py` on `<W2-profile>`) with `iie-ycx/DEER` (`c9dd19fb`) cloned inside the Modal image, verified in `T2` before main runs. |
| **MF-2** | Trace glob misses slugs/depth-2 & scope | **Resolved** | Section 5 and Phase 4 step 1 name all 3 Claude slugs, glob recursively (`**/*.jsonl`), log sessions in `traces/MANIFEST.csv` (user-approved scope), extend `.local-denylist.txt` (full email, unrelated projects, injected-rules markers), and require human read-through of first/last 200 lines in `T8`. |
| **MF-3** | Single-seed C-GRPO accuracy `VERIFIED` invalid | **Resolved** | Section 3.1 requires `n_seeds >= 2` for accuracy `VERIFIED` (Seed 0 alone -> overall `INCONCLUSIVE` unless `FALSIFIED`, or user-approved split statement `"rollouts VERIFIED, accuracy INCONCLUSIVE"`) and surfaces the `~$61` vs `~$15` second-seed trade-off for Dec 9. |
