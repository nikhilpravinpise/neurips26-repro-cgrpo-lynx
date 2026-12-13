# Response 12: Addressing `review-12-haiku.md` in `docs/PLAN.md` (v12)

Every MUST-FIX (MF-1 to MF-4) and SHOULD-FIX (SF-1 to SF-14) item from [review-12-haiku.md](review-12-haiku.md) was accepted and fixed in [docs/PLAN.md](../PLAN.md) (v12). No items were rejected.

---

## MUST-FIX Items

| ID | Decision | How Addressed in `docs/PLAN.md` (v12) |
|---|---|---|
| **MF-1** | **Fixed** | Removed all pre-Phase-0 session exclusions across §3.2, §4.2 (`P2 Traces`), §5 (Claude Code row), §6 (Phase 0 objective/Q2/Go-No-Go, Phase 1 step 3c, Phase 4 step 1), §9 (`R-LIC-01`), and §11.2 (T8). All agent sessions for each paper are now published; any `farukakgul/LYNX` code payloads inside tool outputs are redacted and replaced with a pointer to upstream commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f` and logged in `REDACTIONS.md` (matching [org card](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/sources/org-card-plaintext.md) L15, L227). Discord Q2 is now a confirmation request, not a gate. |
| **MF-2** | **Fixed** | Added the mechanical one-sided 10 pp token-parity clause directly into §3.2 step 3 (`VERIFIED`): if LYNX's token savings are `>10 pp` below DEER's, `VERIFIED` is unavailable and the verdict is capped at `INCONCLUSIVE`, while step 2 `FALSIFIED` clauses still apply first, unchanged. Recorded in `lynx-repro/README.md` pre-registration (Phase 0 step 6). |
| **MF-3** | **Fixed** | Added `cgrpo-repro/verdict.py`, `lynx-repro/verdict.py`, and `tests/test_verdict.py` to §4.1 (tree and Deliverables Schedule), Phase 1 step 1/3/4, G2(iii), T3 (3x pytest + `ruff`), T7, and §11.2. Named explicit boundary cases for both papers (`U_k=16`, `L_k=16` vs `>16`, `U_D=-3.0`, `L_D=-3.0`, `k_bar=7`/`12.4`/`12.5` for C-GRPO; `g_deer=6.56`/`12.56`, `L_deer=0`, `g_cot=0`/`5.73`, failed `c=0.90`/DEER/CoT runs, and 10 pp token-parity cap for LYNX). |
| **MF-4** | **Fixed** | Added an explicit G0 gate in §6 (Phase 0 step 7 and G0) to run one ML Intern session per paper, click `"Publish Trace"` / `"Push trace to a dataset"`, and verify the resulting dataset renders in the Hub `viewer_mode: traces` viewer. Defined the 2-step fallback before G0 (§5 ML Intern row, Phase 0 step 7, §9 `R-HUB-02`, §11.2): (1) `"Download trace"` + minimal converter gated at G0; (2) if both fail, omit ML Intern from the form's `"agent used"` field and publish Claude Code + `agy` traces (any agent is eligible per org card L225). |

---

## SHOULD-FIX Items

| ID | Decision | How Addressed in `docs/PLAN.md` (v12) |
|---|---|---|
| **SF-1** | **Fixed** | Disambiguated timeouts in Phase 1 step 1: `timeout=21600` (6h) on the smoke function and `timeout=64800` (18h) on the `train-eval` function. Verified via `modal.com` docs search that Modal's maximum function timeout is 24h (`86400`s). |
| **SF-2** | **Fixed** | Named the GSM8K `T=0.0` baseline rollout (`n=1,319`, `max_new_tokens=13000`) as the full-CoT output recorded in `lynx-repro/results/paper_vs_ours.json` (§3.2, §4.1, G2(i), Phase 0 step 6), and added `"or the full-CoT baseline run fails"` to partition step 1 (`INCONCLUSIVE`). |
| **SF-3** | **Fixed** | Reworded §3.2 `VERIFIED-strong` from `k_bar within 10.4 +/- 2.0 (<= 12.4...)` to `k_bar <= 12.4 (matching the paper's 10.4 +/- 2.0 / ~68% reduction claim)`. |
| **SF-4** | **Fixed** | Explicitly noted in §3.1 and Phase 0 step 6 that moving C-GRPO's primary eval from `n=200-400` ([docs/08](../08-repro-dossier-cgrpo.md) s3.7 L277) to `n=1,319` is a deliberate pre-registered deviation to reduce per-arm binomial SE to `1.36 pp`, to be recorded in `cgrpo-repro/README.md` before Seed 0. |
| **SF-5** | **Fixed** | Added a visible `[single-seed: eval variance only; ~4 pp run-to-run SE per docs/08 s3.7]` flag to `cgrpo-repro/REPORT.md`, `README.md`, and the submission form verdict/takeaway text (§3.1, Phase 0 step 6, §11.2) whenever C-GRPO `VERIFIED` comes from Seed 0 only. |
| **SF-6** | **Fixed** | Labelled the `~52%` paired power figure in §3.1 and Phase 0 step 6 as `"conditional on an assumed paired SE of 1.5 pp [INFERRED]"` (to be replaced by Seed 0's measured paired bootstrap SE). |
| **SF-7** | **Fixed** | Added an `if __name__ == "__main__":` argparse path to `cgrpo-repro/repro_cgrpo.py` (`python cgrpo-repro/repro_cgrpo.py`) that validates config and committed `results/` without calling any Modal function or requiring Modal credentials. Updated §1.2, §3.1, §4.1, §4.4, Phase 1 step 1, Phase 3 step 6 (T5), §8 (T5), §10, and §11.2. |
| **SF-8** | **Fixed** | Deleted `scripts/hf_a100_smoke.py` and the `scripts/` folder from §4.1, §4.4, Phase 0, Phase 1, Phase 4, and §7. Replaced the G0 HF Jobs billing check with a direct 1-line `hf jobs run --flavor a100-large --timeout 6m --attempts 1 -s HF_TOKEN python:3.11-slim python -c "print('hf_jobs_ok')"` (verified `hf jobs run` exists via `hf jobs --help`). |
| **SF-9** | **Fixed** | Renamed `lynx_clean/` to `lynx_reimpl/` throughout `docs/PLAN.md` (§3.2, §4.1, §4.2, §5, Phase 1 step 3, §9, §13), specified that `lynx_reimpl/` is implemented in a fresh agent session with no access to `docs/09` or earlier transcripts, and retained the explicit `"paper-first protocol after prior code exposure, not clean-room"` caveat. |
| **SF-10** | **Fixed** | Corrected `"remaining 33 risk IDs"` to `"remaining 28 risk IDs"` in §9 (verified 43 unique `R-*` IDs in [docs/13](../13-risk-register-edge-cases-testing.md), 15 mapped in the table, 28 remaining). |
| **SF-11** | **Fixed** | Added an explicit row in §7's Per-Spend-Line Ledger for agent-side token spend (`User subscriptions + Maritime ($50, unused) | Agent token spend (Claude Code, agy, codex, ML Intern) | $0.00 extra | Not budgeted`). |
| **SF-12** | **Fixed** | Updated E2 (`cgrpo-workflow`) in §1.2, §3.1, and Phase 3 step 1 to state clearly that `"live"` means live conformal threshold/allocation/coverage arithmetic over stored 7B rollouts, and added a live custom reward-vector / custom-`delta` input path. Upgraded ML Intern in §5 and Phase 0 step 7 from triage-only to triage plus a concrete claim-card / `config.py` verification subtask with its trace published. |
| **SF-13** | **Fixed** | Removed SHA-256 hashes of unredacted transcripts from public `REDACTIONS.md` across §3.2, §4.2, Phase 4 step 1, §8 (T8), and §11.2; public `REDACTIONS.md` now records only file, line count removed, and reason, while unredacted files and their SHA-256 hashes stay in private staging (`wip-neurips26-repro`) only. |
| **SF-14** | **Fixed** | Pinned the org-card version once in §2.1 (`v20, 4 Dec 2026`, [org-card-plaintext.md](../sources/org-card-plaintext.md)) and ensured org-card line citations keep the quoted topic/phrase alongside the line number. |
