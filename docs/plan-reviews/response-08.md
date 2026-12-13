# Response to External Validation Review 08 (docs/PLAN.md v8)

**Plan revised:** `docs/PLAN.md` (v7 -> v8)
**Review addressed:** `docs/plan-reviews/review-08-haiku.md`

Every must-fix item (MF1-MF6) and every should-fix item (SF1-SF14) was accepted and fixed directly in the relevant sections of `docs/PLAN.md` (v8). No review item was rejected.

---

## 1. MUST-FIX Items (MF1-MF6)

- **MF1 (LYNX `VERIFIED` overlap rule -> point-estimate tolerance):** **Fixed** in Section 3.2 and Phase 0 step 6. Replaced the interval-overlap `VERIFIED` clause with point-estimate tolerance: `VERIFIED` iff `|d - 9.56| <= 3.0` AND `L_d > 0` AND `|c - 2.73| <= 3.0` AND `U_c >= 0` (where `d`, `[L_d, U_d]` are `LYNX - DEER` and `c`, `[L_c, U_c]` are `LYNX - CoT` paired-bootstrap 95% CIs at `n=1,319`). Kept `FALSIFIED` (`U_d < 3.0 pp` OR `U_c < 0`), preserving disjointness by construction, and required writing these inequalities into `lynx-repro/README.md` before any GPU run.
- **MF2 (Default LYNX runner not executable & HF credit unchecked):** **Fixed** in Sections 4.1, 4.2, 4.4, Phase 0 steps 2 & Gate G0, Phase 1 step 3, Phase 2 steps 1-2, and Section 8 (T2, T4). Added `lynx-repro/lynx_hfjob.py` as a PEP 723 `uv` script implementing the same LYNX CLI contract, added exact `hf jobs uv run --flavor a100-large ... -s HF_TOKEN ...` commands for T2, T4, `build-math`, and `train-calib-eval`, and added a Phase 0 gate to verify the `$20` HF credit balance, `--dry-run`, and a 5-min A100 smoke check (`~$0.20`) before Dec 7.
- **MF3 (Budget ledger inconsistent, double-counts headroom, uncosted items):** **Fixed** in Sections 1.3, 2.1, Phase 0 Fallback, Phase 2 Cost & Dec 9 Go/No-Go, and Section 7.
  - Unified all totals to **`$94-108` (Default Core Total)** (`$76-88` C-GRPO on `<W1>` + `$18-20` LYNX on HF Jobs) and **`$108-135` (Conditional Core Total)** (`ONLY IF <W2-profile> = yes`).
  - Removed Maritime LLM (`$50`) from GPU Compute Budget into a separate `"Non-GPU LLM API Credits"` line in Section 2.1.
  - Eliminated splitting LYNX across HF Jobs and `<W1>`: on the default path, LYNX runs **exclusively** on HF Jobs `a100-large` hard-capped at `8.0 A100-h` (`$20.00`).
  - Explicitly costed all 4 previously uncosted items: (i) C-GRPO T4 `--verify-seed --steps 5` (`~$0.3` `[INFERRED]`), (ii) LYNX T4 `--verify-replay --n-items 20` (`~$0.5` = `0.2 A100-h`), (iii) C-GRPO 512-token sensitivity eval (included inside the `<= $15.0` combined eval cap), and (iv) LYNX T2 + T4 (`~$1.75` = `0.7 A100-h`) broken out within the `8.0 A100-h` HF Jobs cap.
  - Gated E4 (`$10-15`) strictly on `>=$15` remaining `<W1>` headroom **after** C-GRPO (`$76-88`) and any `falsify_lynx.py` GPU run (`$0-3`), removing headroom double-counting.
- **MF4 (One-workspace-per-paper rule contradicted):** **Fixed** in Section 2.1, Phase 2 Dec 9 Go/No-Go 1, Section 7 ledger row, and Hard Stop Rule 2 by adding the explicit single exception: optional C-GRPO Seeds 1-2 on a 3rd Modal account if triggered on Dec 9, and only after written Discord confirmation recorded in `REPORT.md`.
- **MF5 (C-GRPO `VERIFIED` condition asymmetric):** **Fixed** in Section 3.1. Tightened `VERIFIED` to require `95% CI upper bound of k_bar <= 16` (`U_k <= 16`) **AND** `95% CI lower bound of D > -3.0 pp` (`L_D > -3.0 pp`), keeping `FALSIFIED` unchanged and disjoint.
- **MF6 (E2 `cgrpo-workflow/requirements.txt` incomplete pins):** **Fixed** in Sections 4.1, 4.3, 8 (T5), and 11.2. Pinned `gradio[oauth,mcp]==6.33.0`, `pandas==3.1.2`, and `plotly==7.2.0` (verified via `uv pip compile --python-version 3.11`) and added a T5 check that `cgrpo-workflow/requirements.txt` uses exact `==` pins matching `pip freeze`.

---

## 2. SHOULD-FIX Items (SF1-SF14) & Section 4 Notes

- **SF1 (Incomplete LYNX license facts):** **Fixed** in Section 3.2, Phase 0 step 6, and Section 13 (#2). Stated both GitHub `farukakgul/LYNX/LICENSE` 404 (`license: null`) and Hub model repo `farukakgul/LYNX` `license:apache-2.0` tag, and explained why the conservative no-copy decision is kept and recorded in `REPORT.md`.
- **SF2 ("Independent re-implementation" caveat):** **Fixed** in Section 3.2 (including E7), Phase 0 step 6, and Phase 1 step 3. Renamed to "paper-first re-implementation" and required placing the prior-code-read caveat (`docs/09` s2) in the first lines of `lynx-repro/README.md`, the E7 dataset card, and `REPORT.md`.
- **SF3 (Em-dash check too broad):** **Fixed** in Section 4.1 (`scan_pii_and_hygiene.py`), Phase 4 step 1, Section 8 (T8), and Section 11.2. Restricted em-dash and CRLF checks to authored files only; `.jsonl` transcripts are left verbatim except for disclosed redactions.
- **SF4 (C-GRPO Seed 0 cost not derived):** **Fixed** in Phase 2 Cost and Section 7 ledger row, showing `15.5 H100!-h * $3.95/h = $61.2` + combined eval cap `<= $15.0` + CPU/RAM `~$7.0` (`docs/08` L250 `[INFERRED]`; noting `docs/08` L243-245 `$4.29/h` is stale).
- **SF5 (T3 labeled end-to-end):** **Fixed** in Phase 1 step 4 and Section 8 (T3, T7). Relabeled T3 as a unit gate and added a fixture E2E verdict-pipeline check (`--fixture tests/fixtures/results`) to T7.
- **SF6 (No H100 capacity-failure fallback):** **Fixed** in Section 9 (`R-CMP-01`), adding a 30-minute queue fallback to `A100-80GB` (`$2.50/h`) after re-estimating runtime/cost (`~1.5-2x` wall-clock) and disclosing the hardware change in `REPORT.md` and `README.md`.
- **SF7 (T5 ignores `git-lfs`):** **Fixed** in Section 4.1 (`.gitattributes`), Section 8 (T5), and Section 11.2, adding `git-lfs` tracking for `*.mp4`, `*.gif`, `*.npz`, `*.safetensors` and `git lfs install` + `git lfs ls-files` verification to T5.
- **SF8 (`agy` transcript path unverified):** **Fixed** in Phase 0 step 3 and Gate G0, adding a trivial `agy -p "hello" --model gemini-4-hydrogen-medium` run to confirm `%USERPROFILE%\.gemini\antigravity-cli\brain\<id>\.system_generated\logs\transcript.jsonl` and inspect its schema before relying on it.
- **SF9 (Community choice seed post has no fixed pre-freeze template):** **Fixed** in Phase 0 step 6, pre-writing the Dec 9-10 seed post's preliminary verdict/cost table columns in `docs/seed-post-template.md` (owner: User).
- **SF10 (Budget number drift):** **Fixed** alongside MF3 (one unified `$94-108` Default Core Total and `$108-135` Conditional Core Total used everywhere).
- **SF11 (Trace redaction undisclosed):** **Fixed** in Sections 4.2, Phase 1 step 3(c), Phase 4 step 1, Section 8 (T8), and Section 11.2. Required publishing `REDACTIONS.md` (file, line count removed, reason, SHA-256 of private unredacted file) in each trace dataset, stating total redaction counts in both paper `README.md`s, and never fetching upstream `lynx/*.py` inside trace-captured sessions after Phase 1 step 3(c).
- **SF12 (No lint/format/flakiness gate):** **Fixed** in Phase 1 step 4, Phase 4 step 1, Section 8 (T3, T8), and Section 11.2, adding `uv run --with ruff ruff check` / `ruff format --check` at G1 and G4 and running `pytest -q tests/test_verifier_and_env.py` 3 times at G1.
- **SF13 (LYNX `VERIFIED` tightening vs `docs/09` s3.6 unrecorded):** **Fixed** in Section 3.2 and Phase 0 step 6, explicitly recording the tightening in `lynx-repro/README.md` as grounded in `org-card-plaintext.md` L73 (`"verified = you got the same result"`).
- **SF14 (Section 9 covers 10 of 43 risk IDs):** **Fixed** in Section 9, adding an explicit accounting note mapping the remaining 33 risk IDs in `docs/13` Part 1 to the sections/gates where they are handled.
- **Section 4 L111 (Adjacent Hub GGUF models):** **Fixed** in Section 1.2 and Phase 0 step 4, noting `BoldingBuilds/Qwen3.8-*-GGUF` as adjacent non-reproduction references.
