# Response to External Review 07 (`review-07-haiku.md`)

**Plan updated:** [docs/PLAN.md](../PLAN.md) (v6 -> v7, 2026-12-05)
**File scope note:** Per task instructions, only `docs/PLAN.md` and this response file were modified.

---

## MUST-FIX Items

1. **LYNX container pins unresolvable (`vllm==0.34.0` vs `transformers<5.0`):**
   - **Addressed.** Ran `uv pip compile --python-version 3.11 --python-platform x86_64-manylinux_2_28` in scratch; `vllm==0.34.0` resolved cleanly with `torch==2.14.0`, `transformers==5.22.2`, `scikit-learn==1.9.1`, `datasets==5.2.0`, `accelerate==1.16.0`, `sympy==1.14.0`, `numpy==2.3.5`, `tqdm==4.70.1`, `trackio==0.46.0`. Updated `PLAN.md` Sections 4.1 and 4.3, scheduled `requirements-container.lock` as a T2 artifact, and added a fallback to an older `vllm` accepting `transformers<5.0` if `DeepSeek-R1-Distill-Qwen-1.5B` hits any `transformers` 5.x quirk.
   - **Note on `docs/09` s3.2 and `docs/11` s5.2:** Left untouched per the task's strict file-modification scope (`docs/PLAN.md` and `response-07.md` only); noted this explicitly in `PLAN.md` Section 4.3.

2. **LYNX path gated on unanswered eligibility question, yet commands written unconditionally on `<W2-profile>`:**
   - **Addressed.** Replaced `"guaranteed eligible"` with `"credited to the primary account (<W1>); organisers decide eligibility (org card L357)"` in Sections 1.3 and 2.1. Added `"written organiser reply recorded in REPORT.md, or zero spend on any non-primary Modal profile"` to Phase 0 Go/No-Go. Marked all `<W2-profile>` commands across Phases 0, 1, 2 and Section 8 as `ONLY IF written organiser reply = yes`, and made HF Jobs `a100-large` + `<W1>` headroom the default path if no reply arrives by Dec 6.

3. **Budget shortfall on primary account ($100) and unexecutable Lor fallback:**
   - **Addressed.** Removed Lor as a default (since [docs/02](../02-tooling-ml-intern-sponsors-compute.md) s9 lists it as invite-only private beta with no A100-80GB). Set the executable default (when `<W2-profile>` is unconfirmed) to **HF Jobs `a100-large` (`$2.50/h`, `$20` HF credit = ~8 A100-hours) + remaining `<W1>` headroom (`$11-25`)** with scoped MATH (`1,000 + 500`, `--events-per-rollout 25`), keeping total non-conditional spend at `$95-114`. Updated Sections 1.3, 2.1, 6, 7, 9, and 11.2 (do not tick `"ran on Modal"` for HF Jobs runs).

4. **C-GRPO power statement uses conflicting SE values and misapplies `n=200-400` SE to `n=1,319`:**
   - **Addressed.** Added an explicit SE breakdown in Section 3.1 (`n=1,319`: `1.36 pp` per-arm, `~1.9 pp` unpaired `SE(D)`, `~1.5 pp [INFERRED]` paired `SE(D)`; `n=200-400`: `2.5-3.5 pp` per-arm) and rewrote the `INCONCLUSIVE` rationale so it applies to the `n=200-400` slice while `n=1,319` is expected to be decisive or near-decisive.

5. **LYNX `VERIFIED` band does not require reproducing the paper's claim:**
   - **Addressed.** Kept Band 2 (`FALSIFIED`) unchanged and tightened Band 3 (`VERIFIED`) in Section 3.2 to require that the 95% CI of `(LYNX - DEER)` contains `+9.56 pp` within `T = 3.0 pp` (overlaps `[6.56, 12.56] pp`) AND the 95% CI of `(LYNX - CoT)` contains `+2.73 pp` within `T = 3.0 pp` (overlaps `[-0.27, 5.73] pp`). Pre-registered `T = 3.0 pp` in Phase 0 step 6.

6. **"Clean-room" claim for LYNX is not true as described:**
   - **Addressed.** Removed `"clean-room"` throughout `PLAN.md` and renamed it `"independent re-implementation from the paper, with no code text copied"`. Added the ordered 3-step protocol (paper-only spec committed with timestamp -> implement `lynx_clean/` -> only then audit `lynx/` and record in `REPORT.md`) in Sections 3.2 and Phase 1 step 3.

7. **Trace publication may republish fetched LYNX source:**
   - **Addressed.** Added a mandatory `farukakgul/LYNX` source-string grep (`lynx/`, `conformal_quantile`, `get_exit_cue`, `build_event_features`) to `scan_pii_and_hygiene.py`, T8 (run at end of Phase 1 and in Phase 4), and Risk `R-LIC-01`, replacing any fetched `lynx/*.py` tool outputs with a pointer to commit `e62c6c2`.

8. **Required files not in repo and not scheduled (`scripts/`, `tests/`, `falsify_lynx.py`, `index.html`):**
   - **Addressed.** Added a **Deliverables Schedule Table** in Section 4.1 assigning owner, phase written (including `scan_pii_and_hygiene.py` in Phase 0 step 1 before G0), and gate served for every uncreated file. Added explicit `falsify_lynx.py` commands (`--from-saved` `$0` CPU or GPU DEER re-run with `--confirm-gpu-cost`) in Phase 2 step 3 and a `$0-3` cost row in Section 7.

9. **CLI contract ambiguous and allows ~$76 run without confirmation:**
   - **Addressed.** Changed `--stage` default to `"none"` (bare run = `$0` dry-run), required `--confirm-gpu-cost` for **all** GPU stages (`--smoke`, `train-eval`, `build-math`, `train-calib-eval`, `full`, and GPU `falsify_lynx.py`), added `--confirm-gpu-cost` to all Phase 2 GPU commands and T4, and updated T7's grep check.

10. **Invalid CLI flag `hf auth whoami --json` in G0:**
    - **Addressed.** Changed to `hf auth whoami --format json` in Phase 0 G0.

11. **Container Python version never set in Modal Image:**
    - **Addressed.** Specified `modal.Image.debian_slim(python_version="3.10")` for C-GRPO and `python_version="3.11"` for LYNX in Section 4.1 and Phase 1 steps 1 & 3, plus startup `assert sys.version_info[:2]` checks.

12. **E2 is a replay of stored outputs, may not meet "runs the paper's method side by side":**
    - **Addressed.** Updated E2 in Sections 1.2, 3.1, and Phase 3 step 1 so `gr.Workflow` computes conformal threshold `q` and allocation `k` **live** from stored per-prompt reward vectors for user-selected items and `delta`, visibly labeled `"Stored rollouts, live conformal rule"`.

13. **T5 does not exercise the published experiment, but judges re-run code:**
    - **Addressed.** Updated T5 (Phase 3 step 6, Section 8, Section 11.2) to run **both** `--dry-run` (`$0` GPU) and `--smoke --confirm-gpu-cost` (`~$4` / `~$1.50-2`) from the fresh Hub clone, and to document judge re-run payment and smoke path in Space READMEs.

14. **Private identifiers missing from T8 denylist:**
    - **Addressed.** Added a required untracked `--denylist` file (local username, Modal/Lor IDs, email local-part) to `scan_pii_and_hygiene.py`, Phase 0 step 1, end of Phase 1, Phase 4 step 1, and T8.

---

## SHOULD-FIX Items

1. **Card-on-file check:** Added 1s `gpu="A10G"` check (or billing UI screenshot) on `<W1>` to Phase 0 step 1, G0, and Hard Stop 1.
2. **Harbor example layout & E4 default:** Mirrored `neurips26-rl-env-faq-2601.20251` (`tools/`, `baselines/`, `tests/{test.sh, verifier.py, agent_runner.py, hidden_test.npz, Dockerfile}`) in Section 4.1 and set E4 default to **DROP**.
3. **`hf skills add` names:** Verified all 6 names (`huggingface-gradio`, `huggingface-spaces`, `huggingface-trackio`, `huggingface-datasets`, `huggingface-papers`, `trl-training`) install cleanly via `hf skills add <name> --dest ...` on 2026-12-05; noted in Phase 0 step 2.
4. **Competitor check method:** Specified `HfApi().list_models(filter="arxiv:...")` (plus spaces/datasets) in Phase 0 step 4 and Section 13 OQ 4.
5. **LYNX `--stage prefetch`:** Added CPU-only `--stage prefetch` before `--smoke` in Phase 1 step 3 and Section 4.4.
6. **`agy --dangerously-skip-permissions`:** Replaced in Section 5 with `--mode plan` for review-only tasks or running from a clean directory without credentials.
7. **Phase 0 objective contradiction:** Scoped Phase 0 objective to primary `<W1>` (conditional accounts only after written Discord reply).
8. **Form timing:** Updated Phase 0 step 4, Phase 4 step 6, and Section 13 OQ 1 to run form dry-run as soon as live (resubmission allowed).
9. **Modal volume names:** Explicitly named `cgrpo-vol` (Phase 1 step 2) and `lynx-vol` (Phase 1 step 3).
10. **`$env:TRACKIO_DIR`:** Added check against installed `trackio 0.46.0` source before use in Phase 2 step 3.
11. **Dataset tag `agent-traces`:** Removed unverified tag from Section 4.2 (plain `Dataset`).
12. **Modal "most science per fixed GPU budget":** Framed strictly as an `[UNVERIFIED second-hand]` hypothesis alongside org card `"Full judging criteria: TBD"` in Section 1.2.
13. **Community choice timing:** Added Dec 9-10 pre-freeze seed post ahead of the Dec 12 launch in Sections 1.2, Phase 3 step 6, Phase 4 step 7, and Section 10.
14. **Single seed & training variance:** Added explicit caveat next to the C-GRPO verdict rule in Section 3.1 that the 95% CI covers evaluation sampling variance only.
15. **LYNX operating point:** Clarified in Section 3.2 and Phase 2 step 2 that `c` matching `50-60%` savings uses DEER's **measured** savings from our own run, locked before full GSM8K verdict comparison.
16. **`hf repos create` flags:** Standardized on `--no-private` throughout, verified immediately with T9.
17. **Early T8 scrub gate:** Added end-of-Phase-1 T8 scrub check in Phase 1 step 4 and Section 8 T8.
