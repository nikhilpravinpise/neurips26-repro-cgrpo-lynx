# Response to External Plan Audit (`review-03.md`)

**Target:** [PLAN.md](../PLAN.md) (revised to **v4**, 2026-12-05)
**Review:** [review-03.md](review-03.md)

Every MUST-FIX and SHOULD-FIX item in `review-03.md` was accepted and integrated into `docs/PLAN.md` (v4).

---

## 1. MUST-FIX Items

1. **C-GRPO `n_eval` ambiguity (`n=1,319` vs `n=200-400`) & Seed 0 eval budget (`PLAN.md` s3.1, s6 Phase 1, s7):**
   - **Action:** Accepted and fixed. Pre-registered **`n=1,319` (full GSM8K test) at `max_new_tokens=256`** as the primary eval set for `D` (with `n=200-400` at `256` tokens as secondary, and `512`-token sensitivity scoped to `n=200-400` or `T=0` greedy on `n=1,319`). Added `eval_pareto.py` seconds/item logging and `n=1,319` cost extrapolation to Phase 1 T1 (`--smoke`), added a `$15` eval cap (falling back to `Ave@32` on `n=400` + `T=0` greedy on `n=1,319` if extrapolated eval exceeds `$15`), and updated Section 7 Seed 0 (`~$75-92`, `$97` cumulative on `<W1>`) and Core Total (`$119-147`).

2. **Split `requirements.txt` (local Modal runner) from `requirements-container.txt` (`PLAN.md` s4.1, s4.2, s4.3, s6 Phase 1, s8 T5):**
   - **Action:** Accepted and fixed. Put `modal>=1.5.5,<2.0` in `cgrpo-repro/requirements.txt` and `lynx-repro/requirements.txt` (Python 3.11+ compatible for judges and T5), moved all container ML pins (`torch==2.5.1`, `transformers`, `vllm`, etc.) into `requirements-container.txt` loaded via `modal.Image.pip_install_from_requirements(...)`, and specified `modal`-only top-level imports in `repro_cgrpo.py` and `repro_lynx.py`.

3. **Explicit `--repo-type dataset` / `--repo-type space` on `hf upload` (`PLAN.md` s5, s6 Phase 3-4, s9 R-HUB-02):**
   - **Action:** Accepted and fixed. Added `--repo-type dataset` to every dataset and trace `hf upload` command, `--repo-type space` to Space deploys, and `--repo-type model` to model uploads.

4. **Trackio single-Space SQLite overwrite risk (`PLAN.md` s4.2, s6 Phase 2 Step 3, s11.2):**
   - **Action:** Accepted and fixed. Replaced the single shared Space with one public Space per paper: `T0X1N/neurips26-cgrpo-trackio` and `T0X1N/neurips26-lynx-trackio`, and added both to the T9 logged-out `private=False` verification checklist.

5. **LYNX V1/V2/INCONCLUSIVE verdict threshold ambiguity (`PLAN.md` s3.2):**
   - **Action:** Accepted and fixed. Specified that V1 is falsified if `LYNX - DEER` **point estimate `< 3.0 pp`** (matching [09-repro-dossier-lynx.md](../09-repro-dossier-lynx.md) s3.6), V2 is falsified if `LYNX - CoT` **point estimate `< 0` and 95% CI excludes `0`**, `VERIFIED` requires savings match + V1 `>= 3.0 pp` (95% CI lower bound `> 0`) + V2 not falsified, and `INCONCLUSIVE` covers savings-match failure, DEER failure, or a 95% CI spanning `0`.

---

## 2. SHOULD-FIX Items

1. **E4 (`cgrpo-rl-env/`) Harbor directory layout (`PLAN.md` s4.1, s4.2, s6 Phase 3 Step 4):**
   - **Action:** Accepted and fixed. Updated `cgrpo-rl-env/` layout to match `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (`tasks/adaptive-budget-math/{task.toml, instruction.md, environment/Dockerfile, solution/solve.sh, tests/test.sh}` and `runs/`, with the trained 3B model in a separate model repo).

2. **E2 (`cgrpo-workflow/`) frontmatter and `gradio` extras (`PLAN.md` s4.1, s4.2, s4.3, s6 Phase 3 Step 1):**
   - **Action:** Accepted and fixed. Updated `cgrpo-workflow/requirements.txt` to `gradio[oauth,mcp]==6.33.0` and `cgrpo-workflow/README.md` frontmatter to `sdk: gradio`, `sdk_version: 6.33.0`, `tags: [gradio-workflow, neurips-2026]` matching `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber`.

3. **Phase 0 + Phase 1 Dec 5-6 timeline compression (`PLAN.md` s6 Phase 1):**
   - **Action:** Accepted and fixed. Pre-authorized Phase 1 T2/T4 (LYNX smoke + replay check) to spill into **Mon Dec 7 AM** without slipping the Dec 11 freeze.
