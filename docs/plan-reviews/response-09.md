# Response to External Audit (Review 09 - Haiku)

**Plan revised:** `docs/PLAN.md` (v8 -> v9, 2026-12-05)
**Audit addressed:** [review-09-haiku.md](review-09-haiku.md)

Every Must-Fix item (1-10) and Should-Fix item (SF-1 to SF-12) was verified against the primary sources and addressed in `docs/PLAN.md` (v9), with one explicit scope note on `docs/12` (see MF-1).

---

## 1. MUST-FIX Items

1. **MF-1 (E1 is not a build entry; "5 core build entries" count is wrong) - FIXED in `docs/PLAN.md` (scope note for `docs/12`).**
   - Verified against `docs/sources/org-card-plaintext.md` L79-81, L115-125: the 5 build categories are RL environment, workflow app, explainer, falsification, and open artifact; reproduction Spaces (`E1` `repro-2611.05591-cgrpo` and `P2` `repro-2512.05325-lynx`) are required reproductions, not build entries.
   - Updated `docs/PLAN.md` Sections 1.1, 1.3, 3.1, 3.2, and 12 (Decision 2) to state **4 core build entries (E2, E3, E5, E7) plus 2 core reproduction Spaces (E1, P2)**.
   - *Scope note:* `docs/12-demo-build-entries-debate.md` was left untouched because the task instructions explicitly restrict edits to `docs/PLAN.md` and `docs/plan-reviews/response-09.md`.

2. **MF-2 (Unsourced LYNX DEER `6.5-7.3h` figure and job timeouts `1+1+8+4=14h` exceeding 8.0 A100-h cap) - FIXED.**
   - Verified against `docs/09-repro-dossier-lynx.md` L243-252 (which estimates full MATH build `7-11h`, GSM8K `1-2h`, DEER `0.5-1h`, total `12-18 A100-h`).
   - Replaced the unsourced `6.5-7.3h` DEER figure with scaled `[INFERRED]` per-stage estimates in Section 7 and Phase 2: T2 `~0.5h` (`~$1.25`), T4 `~0.2h` (`~$0.50`), scoped `build-math` (`1,000 + 500`, `events=25`) `~2.5-3.7h` (`~$6.25-9.25`), `train-calib-eval` (probe + GSM8K `1,319` + MIT DEER) `~1.5-3.0h` (`~$3.75-7.50`), totaling `~4.7-7.4 A100-h` (`~$11.75-18.50`).
   - Set job `--timeout` bounds so their sum is `0.5 + 0.5 + 4.0 + 3.0 = 8.0h <= 8.0 A100-h` cap, with `train-calib-eval` set to exact remaining cap. Added an explicit **T2 Projection Gate** in Phase 1 step 3 and Section 7 Hard Stop Rule 5.

3. **MF-3 (C-GRPO `VERIFIED` accuracy leg coin-flip power & looser `k` threshold) - FIXED.**
   - Verified against `docs/sources/claimlist-llm-candidates.jsonl` line 617 (`10.4` rollouts vs `32`, 68% reduction; `pass@1` `57.2%` vs `54.8%`) and `SE(D) = 1.93 pp` unpaired at `n=1,319`.
   - Updated Section 3.1 to pre-register non-inferiority margin **`M = 5.4 pp`** (`>= 2.80 * 1.93 pp`, giving `>=80%` power at `D = 0`), with disjoint `VERIFIED` (`L_D > -5.4 pp`) and `FALSIFIED` (`U_D < -5.4 pp`, also flagging `U_D < -3.0 pp` as a claim-card note).
   - Added two claim-match tiers: **VERIFIED-strong** (`k_bar <= 12.4`, matching `10.4 +/- 2.0`) and **VERIFIED-weak** (`k_bar > 12.4` with `U_k <= 16`), and required quoting the exact claim-card text in `cgrpo-repro/README.md`.

4. **MF-4 (LYNX `VERIFIED` admits results below full CoT & data-dependent `c` selection) - FIXED.**
   - Verified against `docs/sources/claimlist-llm-candidates.jsonl` line 80.
   - Pre-registered **`c = 0.90`** as the single primary operating point in Section 3.2 (reporting `0.97, 0.95, 0.80, 0.70` as sensitivity analysis only), required **`c > 0`** (`0 < c <= 5.73`) for `VERIFIED` so "beats full CoT" holds strictly, and required committing/pushing the pre-registration SHA in Phase 0 **before any GPU run**.

5. **MF-5 (RL-env reference tree in Section 4.1 is wrong) - FIXED.**
   - Updated `cgrpo-rl-env/` in Section 4.1 and Phase 3 step 4 to match the verified `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` layout (`README.md`, `.gitattributes`, `make_variants.sh`, `baselines/`, `tools/`, `runs/`, and `tasks/adaptive-budget-math/` renamed from `tasks/faq-adaptive-eval/` with `environment/{Dockerfile, data/history.npz}`, `instruction.md`, `solution/{estimator.py, fit_faq.py, solve.sh}`, `task.toml`, `tests/{Dockerfile, agent_runner.py, hidden_test.npz, test.sh, verifier.py}`).
   - Updated Open Question 5 (Section 13) to note verification on 2026-12-05 and re-check on Dec 9 if E4 is GO.

6. **MF-6 (ML Intern trace flow produces wrong format & skips named button) - FIXED.**
   - Verified against `docs/02` L92-93 and `docs/01` L327.
   - Updated Section 5, Phase 4 step 1, and Risk `R-HUB-02` to use `"Push trace to a dataset"` (`"Publish Trace"` button, `[UNVERIFIED in live UI until Phase 0]`) into a private staging dataset -> download Session Traces Format `.jsonl` -> scrub locally -> upload to public `*-traces` repo with `viewer_mode: traces` + `format:agent-traces` card -> delete private staging dataset.

7. **MF-7 (C-GRPO upstream code has no install path into Modal image or Space) - FIXED.**
   - Adopted Option A in Section 4.1 and Phase 1 step 1: `repro_cgrpo.py` clones and checks out `AryaFayyazi/CGRPO` at `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` into `/opt/cgrpo` inside the Modal image, documented in `cgrpo-repro/README.md` and `REPORT.md` (with T5's GitHub clone network dependency noted).

8. **MF-8 (Two LYNX runners and six QA scripts break `Agents.md` "simplest direct path" rule) - FIXED.**
   - Removed `lynx-repro/repro_lynx.py` and `lynx-repro/requirements.txt` from core deliverables, repo tree, CLI contract, and Phase 1/2/8 commands; kept `lynx_hfjob.py` as the single core LYNX runner and moved `repro_lynx.py` to a short conditional note in Section 7 (written only if Discord confirms `<W2-profile>`).
   - Trimmed `scripts/` to `scan_pii_and_hygiene.py`, `test_fresh_clone.py`, and `convert_trace_to_sts.py`, replacing `check_results_consistency.py` and `check_links_logged_out.py` with direct T7/T9 checks (fixture pytest + manual diff, and `HfApi(token=False)` one-liner).

9. **MF-9 (Phase 2 has no pass criterion and no gate) - FIXED.**
   - Added **G2 (Main Runs)** gate in Phase 2 with 4 pass criteria: schema validation of `results/paper_vs_ours.json`, git SHA + container lock hash recorded in JSON, verdict computed by the T3-tested function, and Section 7 cost row matching `modal billing report` / HF Jobs usage within 10% (`$2`).

10. **MF-10 (Budget ledger has conflicting totals) - FIXED.**
    - Replaced Section 7 with a per-spend-line table (Hard Cap, Expected Cost, Source of Estimate) and a Scenario Summary table with unambiguous totals (`$88-107` Default Core expected within `$110.00` cap; `$108-135` Conditional Core; `$138-275` Max Stretch), reconciled with Phase 2 and Section 1.3.

---

## 2. SHOULD-FIX Items

- **SF-1 (`HF_TOKEN` env var for `-s HF_TOKEN`):** Added `$env:HF_TOKEN = python -c "from huggingface_hub import get_token; t=get_token(); assert t; print(t)"` in Phase 0 step 2 so `-s HF_TOKEN` reads from the environment without printing the token.
- **SF-2 (Reconcile Phase 2 cost line):** Phase 2 HF Jobs cost (`~$10.00-16.75` Phase 2 + `~$1.75` Phase 1 = `~$11.75-18.50` total) now matches Section 7 exactly.
- **SF-3 (`farukakgul/LYNX` license wording):** Updated Section 3.2 to state that Hub `license:apache-2.0` applies to the files in that Hub repo (`README.md` and `lynx_arxiv.pdf` only), GitHub returns 404, and no code or weights are in the Hub repo; removed "metadata".
- **SF-4 (`viewer_mode: traces` dataset card before upload):** Added explicit requirement in Section 5, Phase 4 step 1, `R-HUB-02`, and Section 11.2 T9 to create the `viewer_mode: traces` + `format:agent-traces` `README.md` card before/with trace `.jsonl` upload.
- **SF-5 (E2 wording):** Updated Section 3.1 E2 title/description to explicitly state `"Three-Lane Budget Dial: Stored Rollouts, Live Conformal Rule"` in both Space title and `README.md`.
- **SF-6 (C-GRPO primary metric mapping):** Explicitly mapped `Ave@32 T=1` (primary) and `greedy T=0` (secondary) to the claim card's `pass@1` (`57.2%` vs `54.8%`) in Section 3.1 and Phase 0 step 6.
- **SF-7 (Discord question wording):** Added the exact question in Phase 0 step 1 asking whether credits on `<W2-profile>` (`<W2-workspace>`) and a 3rd account are eligible for the same solo person and whether each was registered before Nov 29.
- **SF-8 (`agy` transcript path as explicit G0 item):** Listed the `agy -p "hello"` transcript path & schema check explicitly in Phase 0 step 3 and the **G0** gate.
- **SF-9 (Upstream license notices):** Specified exact files in Section 11.2: `AryaFayyazi/CGRPO` MIT `LICENSE` (in `/opt/cgrpo` clone) and `iie-ycx/DEER` MIT `LICENSE`, plus 0 `farukakgul/LYNX` files.
- **SF-10 (`gpu="H100!"` fallback hardware note):** Updated `R-CMP-01` (Section 9) to state that the Modal-eligibility tick still holds on `A100-80GB`, and the hardware change must be disclosed in `README.md`, `REPORT.md`, and the claim-match column.
- **SF-11 (Phase 0 overloaded):** Split Phase 0 step 1 into **Step 1 (Immediate Dec 5 - Dec 6 AM: Discord eligibility question & Modal/HF billing check)** and **Step 2 (T8 script, secrets, skills & bucket)**.
- **SF-12 (`tests/fixtures/results/`):** Added `tests/fixtures/results/` to `tests/` in Section 4.1 and Deliverables Schedule.
