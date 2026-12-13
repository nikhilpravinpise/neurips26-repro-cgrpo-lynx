# Response to Review 18 (Haiku) of `docs/PLAN.md`

**Target:** `docs/PLAN.md` revised to **v17** (**39,163 bytes**, under both the 40 KB and 45 KB caps; 0 em dashes).

---

## 1. MUST-FIX Items

| ID | Status | How Addressed in `docs/PLAN.md` (v17) |
|---|---|---|
| **MF-1** | **Fixed** | Replaced CLI spend-limit assumption with Modal dashboard **Workspace budget** setup (Usage & Billing, Owner/Manager) + screenshot + `modal billing summary` saved to `logs/`, with G0 failing if the dashboard rejects the cap (`Section 6.2` step 1, `Section 7`). Set per-arm timeouts to 1.5x wall-clock (`21600s` C-GRPO, `64800s` `G=32`). Added pre-launch & post-job `modal billing report --for today -r h --show-resources` check and `balance >= cap + $5` requirement. Explicitly kept Seed 0 cap at `$84.00` (acknowledging worst-case 1.5x timeout `~$105` and halting workspace + disclosing if overrun). |
| **MF-2** | **Fixed** | Removed `trackio sync` completely (`Section 4.2`, `Section 6.2` step 3, `Section 6.4` step 2). Trackio stays local and exports metrics via `trackio export` to `results/trackio_metrics.json` (verified via `trackio export --help` in G0). Updated `T7` (`Section 8`) to diff `paper_vs_ours.json`, `trackio_metrics.json`, `README`, `REPORT`, and figures. |
| **MF-3** | **Fixed** | Adopted `docs/09` s3.6 as written (`Section 3.2`): at matched `c*`, `FALSIFIED` if `g_deer < 3.0 pp` OR (`g_cot < 0` AND `U_cot < 0`); `VERIFIED` iff `g_deer >= 3.0 pp` AND `L_deer > 0` AND NOT (`g_cot < 0` AND `U_cot < 0`); `INCONCLUSIVE` otherwise (or if `c*`/baseline fails or savings differ by `> 10 pp` from DEER). Added secondary diagnostic `|g_deer - 9.56| <= 3.0` and `T3` boundary cases (`g_deer=2.9/3.0`, `L_deer=0.0`, `g_cot=-0.1`, `U_cot=-0.1/0.0`, `49.9/50.0/60.0/60.1%`, `10 pp` parity). |
| **MF-4** | **Fixed** | Removed the 100-step protocol from the C-GRPO claim path (`Section 6.3` slip ladder, `Section 4.4`). If C-GRPO misses Mon Dec 7 12:00 IST, the only options are dropping `T4` determinism or running a 100-step exploratory job labelled `"not the claim; cannot emit VERIFIED or FALSIFIED"` while reporting Seed 0 as `INCONCLUSIVE` with a protocol-deviation note. |
| **MF-5** | **Fixed** | Updated `Section 2.1` and `R-CMP-01` (`Section 9`) so any GPU-type change for C-GRPO requires explicit user approval before launch regardless of cost. If `A100-80GB` is approved (`25-35h`, `$63-88` for `G=32`), it must be labelled `"hardware deviation (A100-80GB, not H100)"` in `REPORT.md`, cost table recomputed, and checkpoint/resume used across Modal's `86400s` (24h) max timeout. |
| **MF-6** | **Fixed** | Replaced `C--Dev-NeuripsXMLIntern` with exact on-disk slugs (`C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research`, `C--Dev` paper-matching sessions, `...--lynx-reimpl`, and matching `agy` `brain/<id>` transcripts) (`Section 5`). Defined inclusion by fixed grep (`2611\.05591\|2512\.05325\|CGRPO\|cgrpo\|lynx-repro\|lynx-reimpl\|neurips26`) -> `traces/scan-hits.txt` -> human exclusion of unrelated sessions -> `traces/MANIFEST.csv`. Updated `T8` (`Section 8`) to assert `MANIFEST.csv == scan-hits.txt` per slug by count/name, plus HF upload size budgeting for large (~30.9 MB) transcripts. |
| **MF-7** | **Fixed** | Added LYNX Go/No-Go gates on **Sun Dec 6 18:00 IST** and **Mon Dec 7 18:00 IST** (`Section 6.3`). Made the minimal LYNX path (`1,000+500`, `25` events, no `MATH-500`) the default and the full `2,800+1,400` + `MATH-500` build the upgrade if `T2` is green early with headroom. Time-boxed the `lynx-reimpl` spec commit independently so it never blocks C-GRPO. |
| **MF-8** | **Fixed** | Trimmed `docs/PLAN.md` from 41,995 bytes to **39,163 bytes** (under 40 KB = 40,000 / 40,960 bytes and under 45 KB) while retaining all decisions, gates, acceptance criteria, and adding the multi-credit-pool ledger and parallel schedule. |

---

## 2. SHOULD-FIX Items

| ID | Status | How Addressed in `docs/PLAN.md` (v17) |
|---|---|---|
| **SF-1** | **Fixed** | Relabelled `--events-per-rollout` (`25`/`40`) as `"budget decision (docs/09 s3.3 step 5)"` instead of `"code-derived"` (`Section 3.2`). |
| **SF-2** | **Fixed** | Updated LYNX Phase 2 / `Section 7` cost arithmetic (`12-15 A100-h * $2.50 = $30-39` full, `$14-18` minimal; no `$29` discrepancy). |
| **SF-3** | **Fixed** | Clarified Stretch Seeds 1-2 funding (`Section 3.1`, `Section 7`): uses 3rd workspace or remaining balance on existing workspaces if `sum(caps) <= balance - $5`; otherwise dropped. |
| **SF-4** | **Fixed** | Noted `eval_pareto.py` uses HF `generate` (`BATCH_SIZE=4`, no vLLM), added `tok/s` recording and explicit formula `cost_1319 = cost_50 * (1319 / 50)` in `T1` (`Section 3.1`, `Section 6.3`), with pre-registered fallback to `greedy T=0` (`n=1,319`) + `Ave@32` (`n=400`) if `256`-tok `Ave@32 > $15`. |
| **SF-5** | **Fixed** | Added Phase 0 step 5 user decision for `E2` (`Section 1.1`, `Section 6.2`): optional live single-prompt lane via HF Inference/CPU vs disclosed 200-item stored-rollout replay. |
| **SF-6** | **Fixed** | Listed full org-card required prose sections in `Section 10.2`: E2 (`"Why I built this workflow and why it helps the ML community"`) and E5 (`"Why I chose this concept, what was confusing about it, and how my Space explains it"`). |
| **SF-7** | **Fixed** | Added generated-file rule (`workflow.json`, `*.lock`, and auto-generated files never hand-edited) to `Section 2.2`, and added `git log` `Co-Authored-By` grep to `T8` (`Section 8`, `Section 10.2`). |
| **SF-8** | **Fixed** | Added explicit `T1` failure path (`Section 6.3` step 2): if `T1 > $6` or `tok/s` cannot extrapolate, stop, do not launch 300-step job, re-scope, and get user approval if still over cap. |
| **SF-9** | **Fixed** | Surfaced `P(pass | D=0)` odds (`~34%/~52%` at `M=-3.0 pp` vs `~74%/~92%` at `M=-5.0 pp`) in Phase 0 step 5 (`Section 6.2`) and moved the 2nd-seed decision earlier to Mon Dec 7 (`Section 3.1`, `Section 6.4`). |
| **SF-10** | **Fixed** | Made Space visibility flags explicit (`--no-private` vs `--private` in `Section 4.2`, `Section 6.2` step 5) and added visibility-flip verification to `T9` (`Section 8`, `Section 6.5`). |
| **SF-11** | **Fixed** | Added explicit saving of `modal app logs --tail 1000000 --timestamps` to `logs/<run>.log` for every Modal run, gated in `T1`/`T2` (`Section 6.3`, `Section 6.4`, `Section 8`). |
| **SF-12** | **Fixed** | Changed `T1` base greedy sanity (`52.2%`/`89.5%`) from `"matches"` to `"reproduced or flagged"` (`Section 6.3`, `Section 8`). |

---

## 3. Implementation Notes & Fixed User Decisions Addressed

- **Implementation notes fixed:** Added `modal environment create t5-clean` (`Section 6.2` step 2); fixed `agy` CLI to `--dangerously-skip-permissions` (`Section 5`, `Section 6.2`, `Section 6.3`); split `repro_cgrpo.py` and `repro_lynx.py` rows in `Section 4.4`; specified `.spawn()` for concurrent C-GRPO arms (`Section 6.1`, `Section 6.3`, `Section 6.4`); added `tests/Dockerfile` and `environment/data/` to `cgrpo-rl-env` layout (`Section 4.1`).
- **Fixed User Decisions (Credit Pools & Maximum Parallelism):**
  - Replaced `"Overflow only"` with active workload assignments across all 4 credit pools (`Section 2.1`, `Section 7`): **Modal (`~$350`)** as primary compute for C-GRPO & LYNX; **HF (`$20`)** for Space hardware / Inference Providers / HF Jobs; **Lor (up to `$200`)** for independent re-runs, `E6` falsification probes, and parallel agent work; **Maritime (`$50`)** for LLM judges and `E4` RL env rubric/data generation.
  - Added `Section 6.1` (**Maximum-Parallelism Schedule & Critical Path**) detailing cross-workspace paper concurrency, intra-paper `.spawn()` / `.map()` container fan-out (`build-math` shards + `deer-eval` + `cot-eval`), parallel agent build streams, and critical-path wall-clock compression (`~20h` active compute vs `~40h+` serial).
