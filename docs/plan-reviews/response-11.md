# Response to Review 11 (`docs/PLAN.md` v10 -> v11)

**Plan revised:** [docs/PLAN.md](../PLAN.md) (v11, 2026-12-05)
**Review addressed:** [review-11-haiku.md](review-11-haiku.md)

---

## 1. MUST-FIX Items

- **MF-1 (LYNX clean-room contamination by shared working tree) - FIXED:**
  - Updated Section 3.2, Section 4.1 (Deliverables Schedule), Section 5, Phase 1 step 3, and Section 9 (`R-LIC-01`) so `lynx_clean/` is specified and implemented inside a **fresh isolated git worktree/clone** containing only the `2512.05325` paper PDF, the paper-only spec, and the runner skeleton (no `docs/09`, no upstream-derived `docs/PLAN.md` sections, and no fetched `lynx/*.py`).
  - Gave `agy` the same restricted isolated-worktree view for its independent re-implementation code review, and required recording that isolated clone/worktree commit SHA in `REPORT.md`.
  - Kept the overall project disclosure `"paper-first protocol after prior code exposure, not clean-room"` in `lynx-repro/README.md`, E7 dataset card, and `REPORT.md`.

- **MF-2 (`$0` judge dry-run and G0 check are no-ops under `hf jobs uv run --dry-run`) - FIXED:**
  - Added `lynx-repro/dry_run.py` (lightweight local CPU check with no `vllm`/`torch` dependencies) as the `$0` judge dry-run for LYNX (Section 1.2, 3.2, 4.1, 4.4, Phase 1 step 3, T5, Section 10).
  - Replaced the outer `--dry-run` in G0 (Phase 0) with the real 5-min A100 smoke command `hf jobs uv run --flavor a100-large --timeout 6m --attempts 1 -s HF_TOKEN scripts/hf_a100_smoke.py` (expected `~$0.21` at `$2.50/h`, verified via `hf jobs inspect <id> --json`).
  - Removed `hf jobs uv run --dry-run` from Phase 1 step 3's validation path (noting it prints config only and submits nothing).

- **MF-3 (Log capture truncation and wrong JSON format) - FIXED:**
  - Updated Phase 2 step 1 and G2 criterion (v) to obtain `<cgrpo_app_id>` via `modal app list --profile <W1>` and capture full logs with `modal app logs <cgrpo_app_id> --profile <W1> --tail 1000000 --timestamps > cgrpo-repro/logs/train_eval_seed0.log` plus a line-count check.
  - Updated all `hf jobs inspect` redirects in Phase 0, Phase 1, and Phase 2 to pass `--json`.

- **MF-4 (HF `$20` credit called a "hard cap" without evidence) - FIXED:**
  - Marked the `$20.00` HF credit cap as `[UNVERIFIED - budget assumption, not a verified platform hard cap]` in Section 1.3, Section 2.1, Phase 0 Fallback, and Section 7.
  - Added a Phase 0 step 1 check on `huggingface.co/settings/billing` for card-on-file status and zero-balance behaviour, plus a Section 7 stop rule: read `hf jobs inspect <id> --json` after every HF Job and stop/ask the user if the running total exceeds **80% (`$16.00`)**.

- **MF-5 (C-GRPO cost projection gate & Modal UI spend cap) - FIXED:**
  - Added a T1 Go/No-Go gate in Phase 1 (and Section 7 Hard Stop Rule 1): extrapolate 300-step cost for both arms plus eval from T1's measured seconds/step; launch Seed 0 at 300 steps only if projected cost is `<= $84`, otherwise switch to the disclosed 100-step protocol (`~$22/seed`) and record the switch in `REPORT.md`.
  - Marked the Modal Billing UI spend cap as `[UNVERIFIED - check in the Modal dashboard; do not rely on as an automated control]` in Section 7 Hard Stop Rule 1.

- **MF-6 (DEER baseline unpinned) - FIXED:**
  - Ran `git ls-remote https://github.com/iie-ycx/DEER HEAD` and pinned `iie-ycx/DEER` to commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b` in Section 3.2, Phase 0 step 6, Phase 1 step 3, and Phase 2 step 2.

- **MF-7 (E2E tests not end-to-end; UI gate missing zero-scroll & screenshot evidence) - FIXED:**
  - Renamed T7's pytest check to `"fixture unit check"` and added a real E2E check running the verdict function on the actual `results/paper_vs_ours.json` files from Seed 0 and LYNX and comparing rendered Space `inner_text` (Playwright) against the JSON values (Phase 4 step 2, Section 8 T7, Section 11.2).
  - Added `document.documentElement.scrollHeight <= window.innerHeight` at `1440x900` for `lynx-explainer` to T6 (Phase 3 step 5, Section 8 T6, Section 11.2).
  - Added `tests/evidence/` to Section 4.1, T6, and G4 for saved desktop (`1440x900`) and mobile (`375x812`) screenshots.

- **MF-8 (Unjustified wrappers and custom control layer per `Agents.md`) - FIXED:**
  - Cut `scripts/scan_pii_and_hygiene.py` (replaced by `gitleaks detect --source . --no-git -v` plus one `rg -n -F -f <denylist>` command, explicitly justified because `gitleaks` does not detect user PII denylist strings or `farukakgul/LYNX` identifiers in traces).
  - Cut `scripts/test_fresh_clone.py` (replaced by documented hand-run commands in T5).
  - Cut `scripts/convert_trace_to_sts.py` by default (added a G0 check uploading one small native `.jsonl` to a throwaway private `viewer_mode: traces` dataset; only build a converter if the Hub viewer rejects native JSONL).
  - Trimmed Section 4.4 CLI contract to the flags actually invoked in Sections 6 and 8, stating the concrete-blocker justification for `--confirm-gpu-cost`.

- **MF-9 (Budget totals and timeouts disagree internally) - FIXED:**
  - Reconciled all cumulative default core totals to **`$92-111`** (`$92.27 - $111.27` = Phase 0 `$0.22` + Phase 1 `$6.05-6.55` + Phase 2 `$81.50-99.25` + Phase 3 `$4.50-5.25`) in Section 1.3 and Phase 2 Cost, and conditional core total to `$112-139` in Section 1.3 and Phase 2.
  - Updated Phase 2 Fallback from `4h` to `195m (3.25h)` to match the `--timeout 195m` command.

---

## 2. SHOULD-FIX Items

- **S1 (LYNX token parity) - FIXED:** Added `LYNX_tokens / DEER_tokens` token-parity reporting and a pre-registered caveat/`INCONCLUSIVE` rule if LYNX uses `>10 pp` fewer token savings than DEER (Section 3.2 V1, Phase 0 step 6).
- **S2 (Discord question names personal handles) - FIXED:** Removed `<W2-profile>`, `<W2-workspace>`, and `<W1>` from the Discord draft in Phase 0 step 1, using generic wording (`"a second or third Modal workspace held by the same solo participant"`).
- **S3 (HF token temp file across two commands) - FIXED:** Wrapped temp file write, `modal secret create`, and `Remove-Item` inside a single PowerShell `try { ... } finally { ... }` block (Phase 0 step 2).
- **S4 (Outward-facing actions need explicit user approval) - FIXED:** Added explicit *"user approves the exact text before posting"* gates to Discord (Phase 0 step 1), the `farukakgul/LYNX` GitHub issue (Phase 0 step 5), and Dec 9-10 / Dec 12 promotion posts (Phase 3 step 6, Phase 4 step 7, Section 10, Section 11.1).
- **S5 (No figures or plots deliverable) - FIXED:** Added one static figure per paper generated from `results/` (`cgrpo-repro/assets/paper_vs_ours_rollouts.png` and `lynx-repro/assets/paper_vs_ours_calibration.png`) in Section 4.1, Phase 2 step 2, Phase 3 step 1-2, T7, and Section 10.
- **S6 (Judges' re-run path) - FIXED:** Clarified in Section 1.2, Phase 3 step 6, and Section 10 that Space READMEs state the `$0` dry-run validates config/committed results only, while `--smoke --confirm-gpu-cost` runs real GPUs on the runner's own Modal/HF account.
- **S7 (Fallback cost formula when H100 unavailable) - FIXED:** Added the `A100-80GB` fallback cost formula (`$2.50/h * (1.5 to 2.0) * 15.5h = ~$58-78` for Seed 0 training) in Section 9 `R-CMP-01`.
- **S8 (Trace format verified against Hub viewer) - FIXED:** Added a G0 check uploading one small native `.jsonl` to a throwaway private `viewer_mode: traces` dataset before deciding whether any converter is needed (Section 5, Phase 0 step 3, Phase 4 step 1).
- **S9 (C-GRPO verdict power statement) - FIXED:** Kept `[INFERRED]` on the `~1.5 pp` paired SE assumption and stated that it will be replaced by the measured paired bootstrap SE from Seed 0's `n=1,319` identical GSM8K items (Section 3.1).
- **S10 (Modal app ID capture) - FIXED:** Added `modal app list --profile <W1>` before `modal app logs` in Phase 2 step 1.
- **S11 (E2 creativity) - FIXED:** Added a live empirical calibration check across the 200 replay items (empirical violation rate vs target `delta`) alongside live `q` and `k` in Section 1.2 and Phase 3 step 1.
- **S12 (Human-written posts) - FIXED:** Added explicit user authorship/approval for Dec 9-10 and Dec 12 posts in Phase 3 step 6, Phase 4 step 7, Section 10, and Section 11.1.
- **S13 (Pre-Phase-0 research sessions excluded) - FIXED:** Documented the org card L211 vs L227 ambiguity in `REPORT.md`, required disclosing excluded session count/dates in `repro-2512.05325-lynx-traces/REDACTIONS.md` and `README.md` (never calling the set "all sessions"), and added the question to the Phase 0 Discord message (Section 3.2, 4.2, 5, Phase 0 step 1, Phase 4 step 1).
- **S14 (Lor credit check & `8x H100 80GB`) - FIXED:** Updated Section 2.1, Phase 0 step 1 & Go/No-Go, and Section 7 Hard Stop Rule 2 to note Lor's `8x H100 80GB` and `1x L4` (`docs/02` L601), private beta invite-only status (`docs/10` L99), and a Phase 0 user coupon/access check recorded in `REPORT.md`.
- **S15 (C-GRPO VERIFIED tiers ambiguous) - FIXED:** Stated `U_k <= 16` explicitly in **VERIFIED-strong** (`U_k <= 16` AND `k_bar <= 12.4` AND `L_D > -3.0 pp`) in Section 3.1 and Phase 0 step 6.
- **S16 (Outer `--timeout` values sum to full cap) - FIXED:** Paired with MF-4 (`$20` cap marked `[UNVERIFIED]`, 80% / `$16.00` stop rule via `hf jobs inspect --json` after every job, and 30m reserved for T5 smoke) in Section 7 Hard Stop Rule 2.
