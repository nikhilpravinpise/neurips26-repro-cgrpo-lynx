# Independent Plan Audit: `docs/PLAN.md` (v3)

**Auditor role:** External validator (senior ML reproducibility researcher + staff engineer)
**Target:** [PLAN.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/PLAN.md) (v3, 2026-12-05)
**Ground truth checked:** [org-card-plaintext.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/sources/org-card-plaintext.md), [00-README-winning-strategy.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/00-README-winning-strategy.md) (section 0), [08-repro-dossier-cgrpo.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/08-repro-dossier-cgrpo.md), [09-repro-dossier-lynx.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/09-repro-dossier-lynx.md), [10-final-logistics-and-submission.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/10-final-logistics-and-submission.md), [11-toolchain-agentic-stack.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/11-toolchain-agentic-stack.md), [12-demo-build-entries-debate.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/12-demo-build-entries-debate.md), [13-risk-register-edge-cases-testing.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/13-risk-register-edge-cases-testing.md), `%USERPROFILE%\Agents.md` rules, plus live Hub/PyPI/CLI spot-checks.

---

## 1. Criteria Scorecard

| Criterion | Score (0-10) | One-line Justification |
|---|---:|---|
| (a) Rule compliance & eligibility | 9 | Both papers are on the claim list with >=1 build entry each, Modal isolation, human-only prose, and public/scrubbed rules, with only minor E4/E2 schema details to align. |
| (b) Factual correctness | 8 | Prices, dates, licenses, PyPI packages, and `agy`/`modal` flags match primary sources, but `hf upload` omits `--repo-type dataset` and T5 conflates Python 3.10 container pins with local `modal`. |
| (c) Completeness end to end | 8 | Covers Phase 0 setup through Dec 13 buffer and post-freeze promotion, but syncing two separate `TRACKIO_DIR`s to one Trackio Space risks overwriting the first project. |
| (d) Feasibility (1 person, time, budget) | 7 | Core budget ($119-135) fits the ~$350 pool, but running HF `Ave@32` on full `n=1,319` GSM8K at 256 and 512 tokens risks blowing past the $75-80 Seed 0 estimate and $100 workspace cap. |
| (e) Edge cases & exception handling | 7 | Strong risk register and fallbacks, but C-GRPO's verdict rule leaves `n_eval` (`1,319` vs `200-400`) ambiguous and LYNX's V1 rule mixes 95% CI with a point-estimate threshold. |
| (f) Real-code E2E tests & gates | 8 | G0-G5 and T1-T10 exercise real GPUs, Playwright viewports, and logged-out Hub URLs, except T5 will fail if `test_fresh_clone.py` installs `cgrpo-repro/requirements.txt` without `modal`. |
| (g) Agent/tool/MCP/skill orchestration & traces | 9 | Clean non-overlapping split across ML Intern, Claude Code, `agy`, Lor, `codex`, and human, with concrete STS-Format conversion and private-trace-dataset handling. |
| (h) Compliance with `Agents.md` rules | 10 | Zero em dashes (verified), no agent git co-authors, minimal direct QA scripts, E2E bug reproduction, pixel-perfect UI checks, and swarm-approval guard all embedded. |
| (i) Win potential per targeted award | 9 | Zero Hub competition on both papers, unified "Conformal Compute Budget" narrative, `$/verdict` ledger for Modal, DEER fairness audit for Mirendil, and safe precomputed demos. |
| (j) Clarity & actionability | 8 | Concrete PowerShell commands, pinned commits/snapshots, AoE/IST timestamps, and Go/No-Go tables, needing only the CLI/eval/Trackio fixes listed below. |

**Overall Score (minimum of the 10 criteria): 7/10**

---

## 2. MUST-FIX Items

1. **Location:** `PLAN.md` Section 3.1 (lines 72-78) and Section 7 (line 371).
   **Problem:** Two coupled issues:
   - Section 3.1 line 72 says to evaluate *"full GSM8K test + paper's 200-400 view, report both Ave@32 T=1 (primary) and greedy T=0 (secondary), plus 512-token sensitivity"* without specifying which eval set (`n=1,319` or `n=200-400`) drives the pre-registered `VERIFIED/FALSIFIED/INCONCLUSIVE` CI test for `D`. At `n=200-400` and 1 seed (`SE(D) ~4 pp`, 95% CI half-width `~7.8 pp`), even an exact reproduction of `+2.4 pp` gives a lower bound of `-5.4 pp < -3.0 pp`, forcing `INCONCLUSIVE` instead of `VERIFIED` [INFERRED].
   - Section 7 line 371 budgets `~18.0 H100!` (`~$75-80`) for Seed 0 training (`15.5h = $66.49`) + CPU/RAM (`~$7`) + ALL evals, leaving `<1.5 H100-h` (`~$1.50-6.50`) for eval. Running `Ave@32 T=1` with HF `generate` (no vLLM in `AryaFayyazi/CGRPO`) on `n=1,319` for both arms at both 256 and 512 tokens (`4 * 1,319 * 32 = 168,832` completions) will exceed 1.5 H100-h and could exhaust `<W1>`'s $100 workspace cap mid-eval (`docs/08` s3.4 already estimated `$10-25` just for `n=200-400`).
   **Exact Fix:**
   - Pre-register **`n=1,319` (full GSM8K test)** as the primary dataset for `D` at `max_new_tokens=256` (where paired `SE(D) ~1.5 pp` allows a 1-seed `+2.4 pp` result to clear `> -3.0 pp`), and scope the `512`-token sensitivity check to the `n=200-400` paper view (or `T=0` greedy on `n=1,319`).
   - In T1 (`--smoke`), log `eval_pareto.py` seconds-per-item on 20 items and extrapolate the `n=1,319` `Ave@32` cost before launching Seed 0; increase the Seed 0 budget line in Section 7 to reflect the measured eval cost (or cap `Ave@32` to `n=400` + `T=0` greedy on `n=1,319` if eval extrapolates above `$15`).

2. **Location:** `PLAN.md` Section 4.1 (lines 126-127, 148-151), Section 4.3 (lines 186-187), and Section 8 Test T5 (line 395).
   **Problem:** `cgrpo-repro/requirements.txt` (Python 3.10, `torch==2.5.1` cu121) and `lynx-repro/requirements.txt` omit `modal`, yet Test T5 (`test_fresh_clone.py --space-dir ./cgrpo-repro`) is supposed to install from the Space's pinned requirements in a clean venv and run `modal run repro_cgrpo.py --smoke`. Moreover, `modal>=1.5.5` requires Python `>=3.11,<3.16` (`docs/09` s3.2) and cannot be installed in a Python 3.10 venv alongside `torch==2.5.1+cu121`.
   **Exact Fix:** Split the container pins from the local Modal runner pins in both `cgrpo-repro/` and `lynx-repro/`:
   - Put `modal>=1.5.5,<2.0` in `requirements.txt` (for judges running `modal run repro_*.py --smoke` on Python 3.11+), and put the container-only ML stack (`torch==2.5.1`, `transformers==5.1.0`, etc.) in `requirements-container.txt` (loaded inside `modal.Image.pip_install_from_requirements(...)` and documented in `README.md`).
   - Ensure `repro_cgrpo.py` and `repro_lynx.py` only import `modal` at module top-level (lazy-importing `torch`/`vllm`/`transformers` inside Modal functions) so T5 passes in a clean Python 3.11+ venv.

3. **Location:** `PLAN.md` Section 5 (lines 198-201), Section 6 Phase 3 Step 3 (line 323), and Phase 4 Step 1 (line 336).
   **Problem:** All `hf upload` references for traces and datasets omit `--repo-type dataset` (e.g., `hf upload T0X1N/<repo>-traces`). Per `hf upload --help` (verified on local `hf 2.2.0`), `--repo-type` defaults to `model`, so running those commands literally will upload trace JSONLs and datasets to model repos instead of the intended dataset repos.
   **Exact Fix:** Explicitly write `--repo-type dataset` on every dataset/trace upload command (and `--repo-type space` for Space uploads), e.g., `hf upload T0X1N/repro-2611.05591-cgrpo-traces ./traces --repo-type dataset`.

4. **Location:** `PLAN.md` Section 6 Phase 2 Step 3 (lines 302-308).
   **Problem:** The two commands sync separate `TRACKIO_DIR` directories (`./tmp/trackio-cgrpo` and `./tmp/trackio-lynx`) to the **same** `--space-id T0X1N/neurips26-conformal-trackio`. Syncing a second separate SQLite `TRACKIO_DIR` to the same Space risks overwriting the first project's uploaded snapshot [INFERRED].
   **Exact Fix:** Either use one Trackio Space per paper (`T0X1N/neurips26-cgrpo-trackio` and `T0X1N/neurips26-lynx-trackio`), or verify locally that both projects are written/merged into a single `TRACKIO_DIR` before running a single `trackio sync --space-id T0X1N/neurips26-conformal-trackio`. Also verify logged-out (`T9`) that the created Space has `private=False`.

5. **Location:** `PLAN.md` Section 3.2 (lines 91-95).
   **Problem:** Line 93 says *"V1 (vs DEER): Paired bootstrap 95% CI (n=1,319) of LYNX - DEER ... Falsified if gap < 3.0 pp"*, without stating whether `< 3.0 pp` is evaluated on the **point estimate** or the **95% CI upper bound** (compare line 94 for V2, which explicitly specifies *"point estimate < CoT and 95% CI excludes 0"*). Line 95 also mentions *"CI spans thresholds"* for `INCONCLUSIVE` without defining what triggers it for V1.
   **Exact Fix:** State explicitly: V1 `Falsified` if `LYNX - DEER` point estimate `< 3.0 pp` (matching `docs/09` s3.6 and the claim card's `"gap is under ~3 points"`), or `Falsified` if 95% CI upper bound `< 3.0 pp` and `INCONCLUSIVE` if the 95% CI spans `3.0 pp` - pick one exact rule before Phase 2.

---

## 3. SHOULD-FIX Items

1. **E4 (`cgrpo-rl-env/`) Harbor directory layout** (`PLAN.md` Section 4.1 lines 139-143): The listed layout (`task.toml`, `Dockerfile`, `tests/test_outputs.py`, `train_grpo_3b.py` at root) does not match the official org Harbor example `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (verified via Hub API), which uses `tasks/<task-name>/task.toml`, `tasks/<task-name>/instruction.md`, `tasks/<task-name>/environment/Dockerfile`, `tasks/<task-name>/solution/solve.sh`, `tasks/<task-name>/tests/test.sh`, and `runs/`, with the post-trained model in a separate model repo. Update Section 4.1 if E4 is triggered on Dec 9.
2. **E2 (`cgrpo-workflow/`) frontmatter and `gradio` extras** (`PLAN.md` Section 4.2 line 172, Section 4.3 line 188): The official org workflow example `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` uses `gradio[oauth,mcp]==6.33.0` in `requirements.txt` and `sdk: gradio`, `sdk_version: 6.33.0`, `tags: [gradio-workflow, neurips-2026]` in `README.md`. Mirror those exact frontmatter keys in `cgrpo-workflow/README.md`.
3. **Phase 0 + Phase 1 Dec 5-6 timeline compression** (`PLAN.md` Section 6 lines 209-286): Given current time is `2026-12-05 ~18:30 IST`, completing all CLI/MCP/skill installs, 3 Modal billing checks, 2 ML Intern sessions, writing `repro_cgrpo.py`, clean-room `lynx_clean/` + `repro_lynx.py`, `tests/test_verifier_and_env.py`, `scripts/scan_pii_and_hygiene.py`, prefetching models, and passing T1-T4 by Sunday Dec 6 EOD is aggressive for 1 person. Pre-authorize allowing Phase 1 T2/T4 to spill into Monday Dec 7 AM without slipping the Dec 11 freeze.

---

## 4. Verified Facts Checked

- **Live Hub competition & claim list (`huggingface_hub` `2.2.0`, logged in as `T0X1N`):** `arxiv:2611.05591` returned 0 Spaces, 0 models, 0 datasets; `arxiv:2512.05325` returned 0 Spaces, 0 datasets, and only `farukakgul/LYNX` + 2 unrelated GGUF models. Both arXiv IDs are present in `docs/sources/claimlist-llm-candidates.jsonl`.
- **Live org README (`Neurips-2026-MLIntern-Repro/README`):** Verified `"Opens Dec 5"` is still present (submission form not yet linked).
- **Org reference repos (`HfApi`):** Verified `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` Harbor layout and `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` (`gradio[oauth,mcp]==6.33.0`, `sdk_version: 6.33.0`).
- **PyPI availability:** Verified HTTP 200 on `https://pypi.org/pypi/<pkg>/json` for `mcp-modal`, `trackio`, and `gradio`.
- **Local CLIs:** Verified `modal 1.5.5` profiles (`<W1>`, `<W2-profile>` = `<W2-workspace>`), `modal billing report --for today --show-resources`, `modal secret create ... --force`, `hf 2.2.0` skills list (all named skills in Phase 0 exist), `hf buckets create --private`, `hf upload` (`--repo-type` defaults to `model`), and `agy mcp add` flag-before-name syntax.
- **Em-dash check on `PLAN.md`:** Verified `0` occurrences of `\u2014` and `0` occurrences of `\u2013`.

SCORE: 7/10
