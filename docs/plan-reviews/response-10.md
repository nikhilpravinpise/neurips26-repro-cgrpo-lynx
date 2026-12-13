# Response to External Review 10 (`review-10-haiku.md`)

**Target:** [docs/PLAN.md](../PLAN.md) (updated from v9 to **v10**)
**Date:** 2026-12-05

All 13 MUST-FIX items and all 13 SHOULD-FIX items were verified against primary sources in the repository (`docs/sources/claimlist-llm-candidates.jsonl` lines 80 and 617, `docs/sources/org-card-plaintext.md`, `docs/01-overview-rules-timeline-prizes.md`, `docs/02-tooling-ml-intern-sponsors-compute.md`, `docs/09-repro-dossier-lynx.md`) and addressed directly in `docs/PLAN.md` v10.

---

## 1. MUST-FIX Responses

| # | Review Item | Status | How Addressed in `docs/PLAN.md` (v10) |
|---|---|---|---|
| **MF-1** | C-GRPO verdict band (`-5.4 pp`) contradicts claim card (`~3 pp`) | **Fixed** | Section 3.1 & Phase 0 step 6: Set `VERIFIED` to `L_D > -3.0 pp` and `FALSIFIED` to `U_D < -3.0 pp` (matching `claimlist-llm-candidates.jsonl` line 617). Stated `n=1,319` single-seed power honestly (`~34%` unpaired / `~52%` paired at `D=0` `[INFERRED]`) and noted `INCONCLUSIVE` on `D` is possible. Removed `M = 5.4 pp` as the test threshold (kept only as a power-reference note). |
| **MF-2** | C-GRPO primary metric ambiguous under cost fallback | **Fixed** | Section 3.1 & Phase 0 step 6: Pre-registered **one** primary metric (`Ave@32 T=1` on `n=1,319`) and **one** named pre-registered cost-cap fallback (`greedy T=0` on `n=1,319`, triggered only if T1 extrapolated `eval_pareto.py` cost exceeds `$15`), with `Ave@32 T=1` on `n=400` as a secondary slice (`2.5-3.5 pp` per-arm SE). |
| **MF-3** | HF Jobs budget over-runs `$20` once G0, T5, and install overhead are counted | **Fixed** | Section 6 (Phase 0, 1, 2, 3) & Section 7: Added explicit ledger lines for G0 smoke (`6m` / `0.10h`, `$0.25` cap) and T5 LYNX smoke (`30m` / `0.50h`, `$1.25` cap), raised T2 to `45m` (`0.75h`, `$1.88` cap), set T4 to `24m` (`0.40h`, `$1.00` cap), and scoped `build-math` (`195m` / `3.25h`, `$8.12` cap) + `train-calib-eval` (`180m` / `3.00h`, `$7.50` cap) so all timeouts sum to **`8.00h` (`$20.00` exact)** including `~5-10 min` per-job `uv` install/download overhead. |
| **MF-4** | Ledger arithmetic does not match its own totals | **Fixed** | Section 1.3, Phase 2 Cost, & Section 7: Added T5 C-GRPO smoke (`$5.00` cap, `~$3.50-4.00`), T5 LYNX smoke (`$1.25` cap), and G0 checks (`$0.01` Modal / `$0.25` HF) to the ledger; moved `falsify_lynx.py` to CPU `--from-saved` (`$0`) or remaining HF Jobs cap. Recomputed totals: Default Core Hard Cap = **`$115.00`** (`$95.00` Modal + `$20.00` HF Jobs), Expected = **`$92.27-$111.27` (`~$92-111`)**; Conditional Core = `$142.00` (`$112-139`); Max Stretch = `$279.00` (`$142-276`). |
| **MF-5** | E4 gate threshold stated wrongly | **Fixed** | Phase 2 Dec 9 Go/No-Go & Section 7 Hard Stop 1: Stated explicitly that E4 is **GO only in the low-spend branch** where remaining verified Modal balance on `<W1>` is `>= $15.00` at Dec 9 (Seed 0 + smoke `<= $80`, reserving `~$5` for T5). |
| **MF-6** | G0 runs `lynx_hfjob.py` before it exists | **Fixed** | Section 4.1 (tree & Deliverables table), Phase 0 step 2 & G0, Section 4.4: Added minimal PEP 723 script `scripts/hf_a100_smoke.py` in Phase 0 step 2 for G0 (`--dry-run` + `6m` A100 smoke), and moved `lynx_hfjob.py -- --dry-run` to Phase 1 step 3 after it is written. |
| **MF-7** | Detached job logs are never captured | **Fixed** | Phase 2 steps 1-2 & G2 pass criterion (v): Added explicit `modal app logs <app_id> > cgrpo-repro/logs/<stage>.log`, `hf jobs inspect <job_id> > lynx-repro/logs/<stage>_inspect.json`, and `hf jobs logs <job_id> > lynx-repro/logs/<stage>.log` after every detached run (including failed runs). |
| **MF-8** | `falsify_lynx.py` has two conflicting launch paths and breaks one-platform rule | **Fixed** | Section 4.4, Phase 2 step 3, & Section 7: Removed the non-existent `modal run ... falsify_lynx.py` command. Default is CPU `--from-saved` (`$0`), with optional GPU DEER re-run on HF Jobs only if `<=$20` HF cap headroom remains. |
| **MF-9** | `c` used for two different quantities in LYNX pre-registered rule | **Fixed** | Section 3.2 & Phase 0 step 6: Renamed gap quantities to `g_deer` (`[L_deer, U_deer]`) and `g_cot` (`[L_cot, U_cot]`). Kept `c` exclusively for conformal confidence (`c = 0.90`). |
| **MF-10** | CLI contract claims completeness it does not have | **Fixed** | Section 4.4: Added rows for `scripts/hf_a100_smoke.py` (`--dry-run`), `scripts/scan_pii_and_hygiene.py` (`--denylist`, `--paths`), `scripts/test_fresh_clone.py` (`--space-url`, `--run-smoke`), and `tests/test_space_ui_playwright.py` (`--url`), and split `falsify_lynx.py` `--stage` and `--from-saved` into explicit rows. |
| **MF-11** | Research-phase transcripts would be published and reconciled only in prose | **Fixed** | Section 3.2, 4.2, 5, & Phase 4 step 1: Explicitly excluded all pre-Phase-0 research sessions (which read upstream `farukakgul/LYNX`) from `repro-2512.05325-lynx-traces` (documented in `REDACTIONS.md` and `REPORT.md`), ensured `docs/` is never in `--paths` for public uploads, and downgraded E7 / `lynx-repro/README.md` wording to **"paper-first protocol after prior code exposure, not clean-room"**. |
| **MF-12** | HF Jobs has no funded fallback | **Fixed** | Phase 0 step 1, G0, Fallback, & Section 7 Hard Stop 2: Specified exact G0 check (`huggingface.co/settings/billing` positive balance `>= $20.00` usable for HF Jobs) and added explicit `$0`/`<$5` balance fallback (reduced-scale LYNX if `>= $5`, or `INCONCLUSIVE` billing-gate disclosure if `$0`). |
| **MF-13** | Broken doc link `01-rules-judging-submission-requirements.md` | **Fixed** | Section 5: Replaced with `[docs/01](01-overview-rules-timeline-prizes.md)`. |

---

## 2. SHOULD-FIX Responses

| # | Review Item | Status | How Addressed in `docs/PLAN.md` (v10) |
|---|---|---|---|
| **S1** | `docs/09` uses stale `$2.69/h` A100 price | **Fixed** | Section 3.2 & Section 7: Noted `docs/09` L243-252 used `$2.69/h` (`$32-48`), whereas live `modal billing rates` and `hf jobs hardware` are `$2.50/h` (used throughout v10). |
| **S2** | Upstream C-GRPO README now says `pip install trl-cgrpo` | **Fixed** | Section 3.1 & Phase 1 step 1: Referenced `AryaFayyazi/CGRPO` (`dd4af76`) `REPRODUCTION.md` as the reference runbook and explicitly excluded PyPI `trl-cgrpo` 0.2.0. |
| **S3** | C-GRPO container pins not jointly resolved for py3.10 | **Fixed** | Section 4.3 & Phase 1 step 1: Added `uv pip compile cgrpo-repro/requirements-container.txt --python-version 3.10 --python-platform x86_64-manylinux_2_28 -o cgrpo-repro/requirements-container.lock` before Modal image build. |
| **S4** | LYNX container pins verified consistent | **Fixed** | Section 4.3: Marked LYNX container pins as `[VERIFIED 2026-12-05]`. |
| **S5** | `trackio[gpu,mcp]==0.46.0` verified | **Kept** | Section 6 Phase 2 step 3: Retained `check TRACKIO_DIR` note. |
| **S6** | `hf skills add` flag text inconsistent (`--dest` vs `--global`) | **Fixed** | Phase 0 step 2: Standardized prose to `--global` matching the commands. |
| **S7** | ML Intern trace download command missing | **Fixed** | Section 5, Phase 0 step 2 (`hf download --help`), & Phase 4 step 1: Added `hf download T0X1N/hf-chat-traces --repo-type dataset --local-dir ./traces/raw/ml-intern`, `private==True` check, and note distinguishing `"Push trace to a dataset"` (STS `.jsonl`) from `"Download trace"`. |
| **S8** | T2 smoke timeout (`30m`) tight with install overhead | **Fixed** | Phase 1 step 3, Section 7, & Section 8 (T2): Raised T2 `--timeout` to `45m` (`0.75h`) and accounted for `~5-10 min` install/download overhead per job within the `8.00h` HF Jobs cap. |
| **S9** | E2 may not satisfy "runs the paper's method side by side" | **Fixed** | Phase 3 step 1: Clarified that E2 README explicitly documents which part is live (conformal threshold `q` and allocation `k` computation over user-selected items and `delta`) and why 7B `G=32` rollouts are stored. |
| **S10** | Verdict mapping to submission form | **Fixed** | Section 3.1: Explicitly stated `VERIFIED-strong` and `VERIFIED-weak` both map to `"verified"` in the submission form and are recorded in `cgrpo-repro/REPORT.md`. |
| **S11** | T3 is unit-only | **Fixed** | Phase 2 G2 pass criterion (iii): Added T3-style fixture check on the real `paper_vs_ours.json` schema (`pytest -q tests/test_verifier_and_env.py -k fixture`) inside G2 as well as G4. |
| **S12** | Phase 0 `$env:HF_TOKEN` stdout note | **Fixed** | Phase 0 step 2: Clarified that PowerShell captures `python -c` stdout directly into `$env:HF_TOKEN` without displaying it to the terminal. |
| **S13** | Repeat competitor check on Dec 11 and Dec 12 | **Fixed** | Section 13 (Open Question 4): Updated to re-run competitor checks on both Dec 11 and Dec 12 before submission. |
