# Response to Review 13 (Haiku 5.5) - docs/PLAN.md v13

**Date:** 2026-12-05
**Plan updated:** [docs/PLAN.md](../PLAN.md) (`v12` -> `v13`)
**Review addressed:** [review-13-haiku.md](review-13-haiku.md)

Every MUST-FIX (`MF-1`..`MF-3`) and SHOULD-FIX (`SF-1`..`SF-12`) item from Review 13 was accepted and integrated into the relevant sections of `docs/PLAN.md` (`v13`).

## MUST-FIX Items

| ID | Decision | How Addressed in `docs/PLAN.md` (v13) |
|---|---|---|
| **MF-1** | **Accepted** | Chose Preferred Option 1: made `lynx-repro/lynx_hfjob.py` **self-contained** (inlining cue, probe, conformal, replay, and `compute_lynx_verdict` directly inside `lynx_hfjob.py`, removing separate `lynx_reimpl/` and `lynx-repro/verdict.py` runtime imports so `hf jobs uv run` ships everything; `dry_run.py` and `tests/test_verdict.py` import `compute_lynx_verdict` directly from `lynx_hfjob.py` to avoid code duplication). Added an explicit `git clone https://github.com/iie-ycx/DEER /tmp/DEER && git -C /tmp/DEER checkout c9dd19fbffa27f841cfe47502d015b63811b4d1b` step and `git rev-parse HEAD` assertion inside `lynx_hfjob.py`. Added a `$0.01` `cpu-basic` `--import-check` gate in §4.4, §6 Phase 1 step 3, and T2 before any A100 spend. |
| **MF-2** | **Accepted** | Named all three Claude project slugs explicitly in §5 and §6 Phase 4 step 1 (`C--Dev-NeuripsXMLIntern`, `C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research`, and `C--Dev-NeuripsXMLIntern--claude-worktrees-lynx-reimpl`) and switched to recursive `**/*.jsonl` globbing so depth-2 subagent transcripts are included. Added `traces/MANIFEST.csv` (`session_id, slug, date, papers, redaction_count`) with per-paper mapping (shared sessions published to both datasets and recorded in the manifest), plus a Phase 0 step 7 user-decision checkpoint (recommended default: include only sessions that worked on C-GRPO or LYNX, documented in `REDACTIONS.md`). Replaced `<untracked-denylist>` with `.local-denylist.txt` (gitignored), extended to cover full personal email address + local-part, unrelated project names, and injected-rules markers (`global agent instructions`, `Agents.md` reference lines, memory-index headers, handoff headers). Added a T8 human read-through gate (first and last 200 lines of each scrubbed transcript before upload). |
| **MF-3** | **Accepted** | Updated §3.1, §6 Phase 0 step 6, §6 Phase 2 Dec 9 gate, T3, and §11.2 item 3 so the overall C-GRPO verdict is the weakest of its two components (`k_bar` and `D`), and `VERIFIED` on the accuracy component requires **`n_seeds >= 2`**. With Seed 0 only (`n_seeds == 1`), `verdict.py` returns `INCONCLUSIVE` (unless `FALSIFIED` triggers), or the user may document a split statement (`"rollouts VERIFIED, accuracy INCONCLUSIVE"`) in `cgrpo-repro/README.md` and the form takeaway. Surfaced the second-seed budget trade-off explicitly for user decision at the Dec 9 gate (`~$61` for both arms vs `~$15` for a C-GRPO-only second seed). |

## SHOULD-FIX Items

| ID | Decision | How Addressed in `docs/PLAN.md` (v13) |
|---|---|---|
| **SF-1** | **Accepted** | Updated §4.1 `tasks/adaptive-budget-math/` comment to `# Our name; the example uses tasks/faq-adaptive-eval/`. |
| **SF-2** | **Accepted** | Verified `--image TEXT` in `hf jobs uv run --help` and added `--image ghcr.io/astral-sh/uv:python3.11-bookworm` to all `hf jobs uv run` commands in §4.4, §6 Phase 1-2, and §8 (T2, T4, T5), matching `requires-python = "==3.11.*"` in `lynx_hfjob.py` and eliminating runtime Python 3.11 download overhead. |
| **SF-3** | **Accepted** | Specified in §4.1, §4.3, §4.4, and §6 Phase 1 step 3 that the PEP 723 `# /// script` dependency pins in `lynx_hfjob.py` are generated directly from `requirements-container.lock` so runtime installs match the audited lockfile 1:1. |
| **SF-4** | **Accepted** | Marked `"Publish Trace"` / `"Push trace to a dataset"` as `[UNVERIFIED in live UI until G0]` in §5, and updated §6 Phase 0 step 7 and Phase 4 step 1 so G0 records the exact live button label once in pre-registration and Phase 4 uses only that recorded label. |
| **SF-5** | **Accepted** | Explicitly stated in §4.1, §6 Phase 1 step 1, Phase 2 G2(iii), and Phase 4 step 2 (T7) that `cgrpo-repro/verdict.py` and `lynx_hfjob.compute_lynx_verdict` run **locally** on the downloaded `results/paper_vs_ours.json` files (no Modal `.add_local_python_source` needed). |
| **SF-6** | **Accepted** | Added a mandatory registration-account check in §6 Phase 0 step 4 and G0: the user confirms that `hf auth whoami --format json` (`T0X1N`) is the exact Hugging Face account used at hackathon registration. |
| **SF-7** | **Accepted** | Extended Discord Q2 in §6 Phase 0 step 1 and G0 Go/No-Go to ask organisers explicitly whether they accept an independent paper-first re-implementation (`lynx_hfjob.py`) after prior code exposure to `farukakgul/LYNX`, with the reply recorded in `REPORT.md`. |
| **SF-8** | **Accepted** | Marked `trackio sync` and `TRACKIO_DIR` as `[UNVERIFIED until G0]` in §6 Phase 2 step 3, and added `trackio sync --help` + `TRACKIO_DIR` source inspection inside `.venv-qa` to §6 Phase 0 step 3 and G0. |
| **SF-9** | **Accepted & Verified** | Ran `agy mcp add --help` directly (`-t` is the documented short alias for `--type`, accepting `'stdio'` or `'http'`), and marked `agy mcp add -t http` as `[VERIFIED 2026-12-05]` in §5 and §6 Phase 0 step 3. |
| **SF-10** | **Accepted** | Added an E2E `modal app logs <smoke_app_id> --profile <W1> --tail 1000000 --timestamps > cgrpo-repro/logs/smoke.log` capture and dashboard line-count/tail comparison to T1 (§6 Phase 1 step 2 and §8 T1). |
| **SF-11** | **Accepted** | Marked `viewer_mode: traces` and `format:agent-traces` as `[UNVERIFIED until G0 live check]` in §5 and §6 Phase 0 step 3, and `[verified in G0]` at Phase 4 upload time (§6 Phase 4 step 1, §11.2). |
| **SF-12** | **Accepted** | Added a 150-minute throughput gate to T2 (§6 Phase 1 step 3, §6 Phase 2 step 2, §8 T2): T2 logs measured `tokens/s` and extrapolates `train-calib-eval` wall-clock runtime; if projected runtime exceeds 150 minutes (inside the 180m timeout), the plan cuts secondary `c` sweep / `MATH-500` before launching `train-calib-eval`. |
