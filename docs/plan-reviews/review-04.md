# Independent Plan Audit: `docs/PLAN.md` (v4)

**Auditor role:** External validator (senior ML reproducibility researcher + staff engineer)
**Target:** [PLAN.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/PLAN.md) (v4, 2026-12-05)
**Ground truth checked:** [org-card-plaintext.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/sources/org-card-plaintext.md), [00-README-winning-strategy.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/00-README-winning-strategy.md) (section 0), [08-repro-dossier-cgrpo.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/08-repro-dossier-cgrpo.md), [09-repro-dossier-lynx.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/09-repro-dossier-lynx.md), [10-final-logistics-and-submission.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/10-final-logistics-and-submission.md), [11-toolchain-agentic-stack.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/11-toolchain-agentic-stack.md), [12-demo-build-entries-debate.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/12-demo-build-entries-debate.md), [13-risk-register-edge-cases-testing.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/13-risk-register-edge-cases-testing.md), `%USERPROFILE%\Agents.md` rules, plus live Hub and CLI spot-checks.

---

## 1. Criteria Scorecard

| Criterion | Score (0-10) | One-line Justification |
|---|---:|---|
| (a) Rule compliance & eligibility | 10 | Both papers are on the claim list with >=1 build entry each, Modal isolation, human-only prose, clean-room LYNX code, and public/scrubbed Hub artifacts. |
| (b) Factual correctness | 9 | Dates, GPU prices, licenses, CLI flags, and org reference layouts match primary sources, with only a minor `$114-147` vs `$119-147` lower-bound typo in Section 7. |
| (c) Completeness end to end | 10 | Covers Phase 0 setup through Dec 13 buffer, per-paper Trackio Spaces (`neurips26-cgrpo-trackio`, `neurips26-lynx-trackio`), submission, and post-freeze promotion. |
| (d) Feasibility (1 person, time, budget) | 9 | Fits the ~$350 Modal pool, caps C-GRPO `Ave@32` eval at `$15` after T1 extrapolation, pre-authorizes Mon Dec 7 AM spillover, and gates Seeds 1-2 and E4 on Dec 9. |
| (e) Edge cases & exception handling | 10 | All major compute, statistical, licensing, Windows, and Hub failure modes have prevention/recovery, and both verdict rules (C-GRPO `n=1,319`, LYNX V1/V2) are unambiguous. |
| (f) Real-code E2E tests & gates | 9 | G0-G5 and T1-T10 test real GPUs, split local/container deps for T5, Playwright viewports, and logged-out HTTP 200s; only `requirements-container.txt` path resolution needs care. |
| (g) Agent/tool/MCP/skill orchestration & traces | 10 | Clean non-overlapping roles across ML Intern, Claude Code, `agy`, Lor, `codex`, and human, with STS-Format conversion, scrubbing, and `--repo-type dataset` uploads. |
| (h) Compliance with `Agents.md` rules | 10 | Zero em dashes (verified), no agent git co-authors, minimal direct QA scripts, E2E bug reproduction, pixel-perfect UI checks, and swarm-approval guard all embedded. |
| (i) Win potential per targeted award | 9 | Zero Hub competition on both papers, unified "Conformal Compute Budget" narrative, `$/verdict` ledger for Modal, DEER fairness audit for Mirendil, and crash-proof demos. |
| (j) Clarity & actionability | 9 | Concrete PowerShell commands, pinned commits/snapshots, AoE/IST timestamps, and Go/No-Go tables ready for immediate execution. |

**Overall Score (minimum of the 10 criteria): 9/10**

---

## 2. MUST-FIX Items

None. All 5 blocking issues from `review-03.md` (C-GRPO primary `n=1,319` eval & `$15` cap, split `requirements.txt` vs `requirements-container.txt` for T5, `--repo-type dataset` on `hf upload`, separate Trackio Spaces per paper, and unambiguous LYNX V1/V2/INCONCLUSIVE thresholds) are cleanly resolved in v4.

---

## 3. SHOULD-FIX Items

1. **Core budget lower-bound arithmetic typo (`PLAN.md` Section 1.3 line 29, Section 6 Phase 2 line 321, Section 7 lines 378 & 380):**
   - Section 7 sums Row 1 (`~$5`) + Row 2 (`~$75-92`) + Row 3 (`~$2`) + Row 4 (`~$32-48`), which equals **`$114-147`** (and Row 2 cumulative is `$80-97`), whereas lines 29, 321, and 380 still print **`$119-147`** (carried over from v3). Update `$119-147` to `$114-147` (and Row 2 cumulative to `$80-97`) for exact internal consistency.
2. **`requirements-container.txt` relative path in T5 (`PLAN.md` Section 4.1 lines 128, 156 and Section 8 Test T5 line 402):**
   - Phase 1 launches `modal run ... cgrpo-repro/repro_cgrpo.py` from repo root, while T5 (`test_fresh_clone.py --space-dir ./cgrpo-repro`) runs inside the cloned Space directory (`cgrpo-repro/`). Ensure `repro_cgrpo.py` and `repro_lynx.py` resolve `Path(__file__).parent / "requirements-container.txt"` rather than `"cgrpo-repro/requirements-container.txt"` so `modal.Image.pip_install_from_requirements(...)` works from both working directories.
3. **`<W1>` single-workspace headroom (`PLAN.md` Section 7 lines 377-378):**
   - `<W1>` totals `$80-97` (`~$5` smoke + `~$75-92` Seed 0 + eval + CPU), leaving only `$3-20` margin if that workspace has `$100` total credit (without a `$30` Starter grant) [INFERRED]. Verify the exact remaining balance on `<W1>` in Phase 0 Task 1 and enforce the `$15` eval cap strictly if the workspace limit is `$100.00`.

---

## 4. Verified Facts Checked

- **Live Hub competition (`huggingface_hub`, logged in as `T0X1N`):** `list_spaces(search='2611.05591')` returned `[]`; `list_spaces(search='2512.05325')` returned `[]`.
- **Live org README (`Neurips-2026-MLIntern-Repro/README`):** Verified `"Opens Dec 5"` is still present (submission form not yet linked).
- **Org reference repos (`HfApi.list_repo_files`):** Verified `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` contains `app.py`, `workflow.json`, `requirements.txt`, `README.md`; verified `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` matches the layout referenced in `PLAN.md`.
- **Local CLIs (`hf 2.2.0`, `modal 1.5.5`, `agy 1.5.25`):** Verified `hf auth whoami --json`, `hf buckets create --private`, `hf skills add --global`, `modal skills install --global --claude --yes`, and `agy mcp add` flag-before-name syntax.
- **Em-dash & en-dash check on `PLAN.md`:** Verified `0` occurrences of `\u2014` and `0` occurrences of `\u2013`.

SCORE: 9/10
