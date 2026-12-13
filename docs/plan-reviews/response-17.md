# Response to Review 17 (`review-17-opus.md`)

**Updated plan:** `docs/PLAN.md` (v16)

All 5 must-fix items and all 13 should-fix items were verified against primary sources (`docs/08`, `docs/09`, `docs/13`, `docs/sources/org-card-plaintext.md`) and addressed in place.

## Must-Fix Items

| Item | Resolution | Location in `docs/PLAN.md` |
|---|---|---|
| **MF-1: LYNX operating-point condition** | Replaced fixed `c = 0.90` with the `docs/09` s3.6 selection rule: prefer `c = 0.90` if savings are in `50-60%`, else the single `c` in `{0.95, 0.90, 0.80}` in `50-60%`, else `INCONCLUSIVE` (report full curve). Applied `FALSIFIED` and `VERIFIED` only at matched `c*`. Added `49.9/50.0/60.0/60.1%` and no-match boundaries to `T3`. | s3.2, s8 (`T3`) |
| **MF-2: C-GRPO accuracy rule & misattributed `~4 pp`** | Adopted Option (A): at `n_seeds = 1`, decide accuracy via paired item-level CI on `n=1,319` (`VERIFIED` if `L_D > M`, `FALSIFIED` if `U_D < -3.0 pp`), labelled `"single training seed, as in the paper; training-seed variance unquantified"`. Corrected `docs/08` s3.7 citation (`~4 pp` is two-run binomial eval SE at `n=200-400`). Made optional Seed 1 (both arms) a cluster-level robustness check that can only downgrade to `INCONCLUSIVE`; dropped Option (b). | s3.1, Phase 2 step 3, s7, s10.2 |
| **MF-3: T5 scheduled after GPU spend** | Split into **T5a** (Phase 1, pre-G1: fresh clone, clean venv, `HF_TOKEN` unset, `$0` dry-run + `modal run -e t5-clean ... --stage all --smoke --confirm-gpu-cost`) and **T5b** (Phase 3, frozen commit: `$0` dry-run + `E2` `pip freeze`, re-running `-e t5-clean` only if runner code changed). Moved the `~$4.75-5.75` T5a spend into Phase 1; total budget unchanged. | Phase 1, Phase 3 step 5, s7, s8 (`T5a`/`T5b`), s10.2 |
| **MF-4: No LYNX slip/descope gate** | Added explicit latest starts (`build-math` by Tue Dec 8 12:00 IST, `train-calib-eval` by Wed Dec 9 12:00 IST), a 3-step descope ladder ((1) `1,000+500`, `25` events, no `MATH-500`; (2) `300+300` calib, full GSM8K `1,319`; (3) submit `P2` `INCONCLUSIVE`, keep paper-based `E5`, drop `E7`), and stated that C-GRPO never waits on LYNX. | Phase 1 Time-Box, Phase 2 steps 1-2 |
| **MF-5: Trace-viewer mechanism & `agy` fallback** | Replaced `viewer_mode: traces` with `"dataset shows the format:agent-traces tag and a sample row opens in the Data Studio trace viewer, logged out"`. Added STS-Format conversion for `agy` in G0 with fallback (exclude `agy` JSONL from trace datasets, publish `lynx-repro/logs/agy-review.md` as a log, list `agy` accordingly on the form). Added post-redaction Data Studio viewer check to `T8`. | s5, Phase 0 steps 3 & 6, s8 (`T8`), s10.2 |

## Should-Fix Items

| Item | Resolution | Location in `docs/PLAN.md` |
|---|---|---|
| **SF-1: Two submissions mapping** | Specified two separate form submissions (one per paper Space): C-GRPO (`E1`: `E2`, `E3`, [+`E4`]) and LYNX (`P2`: `E5`, `E7`, [+`E6`]). | s10.2 |
| **SF-2: E6 gate** | Gated `E6` on `P2`'s pre-registered verdict being `FALSIFIED` at matched `c*`, not on `F1-F3` audit outcomes alone. | s1.1, s3.2, Phase 2 step 3, s10.2 |
| **SF-3: Base-model sanity in T1/T2** | Added `T1` greedy base accuracy check (`52.2%`/`89.5%` within `+/-15 pp`, `n=50`) and `T2` CoT base sanity check (`>= 55%`, `n=20`). | Phase 1 steps 2 & G1, s8 (`T1`, `T2`) |
| **SF-4: 512-tok eval inside `$15` gate** | Clarified that `<= $15` and Seed-0 `$84` cover `256`-tok primary + `512`-tok secondary combined; if combined `T1` extrapolates `> $15`, drop `512`-tok `Ave@32` or switch to `greedy T=0` primary. | s3.1, Phase 1 step 2, Phase 2 step 2, s7 |
| **SF-5: LYNX cap margin** | Raised LYNX P2 cap from `$45` to `$50` (`<W2-profile>` core cap `$55`, Core Total cap `$150`, Max Stretch cap `$333`) and noted the `$35` `build-math` cut as the binding control. | s1.2, s7 |
| **SF-6: A100 fallback cost** | Added `~25-35h` / `~$63-88` (`G=32` alone) + checkpoint/resume across 24h calls and user OK requirement if `>$84`. | `R-CMP-01` |
| **SF-7: Per-workspace caps vs balances** | Required `sum(caps on workspace) <= balance - $5` and Modal spend limits set to caps in G0 before any launch. | Phase 0 step 1, s7 Hard Stop 1 |
| **SF-8: Code-derived values in LYNX spec** | Labelled `(9, 16, 28)`, `[256, 64]` `ReLU`, and `40` events as `"code-derived (read during research)"` in spec and `REPORT.md`. | s3.2 |
| **SF-9: Denylist & `--profile` in README** | Added real-name tokens and Modal workspace slugs to `.local-denylist.txt`; banned `--profile <personal slug>` from published README commands. | Phase 0 step 2 |
| **SF-10: Clarity fixes** | (a) Renamed Phase 2 `Gate G2` to `Gate G2b`; (b) removed `P1` from `T8` Gate column; (c) fixed Phase 2 low end to `$101-$132`; (d) removed bare `H100` waiver from `R-CMP-01`; (e) moved v15 revision bullets below. | Phase 2, s8 (`T8`), `R-CMP-01`, header |
| **SF-11: Stats table caveat** | Added eval-only / optimistic training-variance caveat and `Ave@32` conservative binomial-SE note; kept `n_seeds = 1` row only. | s3.1 |
| **SF-12: E4 held-out tasks** | Added explicit train/held-out task split for `E4` and `T3` disjointness check. | s3.1, Phase 3 step 4, s8 (`T3`) |
| **SF-13: Billing report granularity** | Updated to `modal billing report --for today -r h --show-resources` for hourly same-day visibility. | Phase 2 G2b, s7 Hard Stop 1 |

---

## Archived Revision History (moved from `docs/PLAN.md` v15 header per SF-10e)
- **v15 (review-15 fixes & <40 KB trim):** Addressed all 14 must-fix and 13 should-fix items from `docs/plan-reviews/review-15-haiku.md`, keeping `T1-T10` under 40 KB (`P(pass | D=0)` table, `n_seeds = min(arms)`, `k_bar` over steps `251-300`, `T1` 50-item eval probe, `deer_image` + 20-item DEER in `T2`, `--stage all`, `-e t5-clean` in `T5`, `12-18 A100-h` & `$45` LYNX cap, 3rd workspace setup, `E2` 3-lane DAG, unified trace scope + full-text scan, `lynx-reimpl` orphan branch, cut Trackio Spaces/staging bucket and old Decision Log).
