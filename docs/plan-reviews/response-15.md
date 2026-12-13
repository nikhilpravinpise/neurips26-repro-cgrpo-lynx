# Response to External Validator Review 15 (`docs/PLAN.md` v15)

**Target:** `docs/PLAN.md` revised from v14 (44,238 bytes) to v15 (**38,832 bytes**, LF-only, 0 em dashes, 0 en dashes).

---

## 1. MUST-FIX Items (`MF-1` to `MF-14`)

- **MF-1 (Size cap & false `<40 KB` claim):** Fixed. Trimmed `docs/PLAN.md` to **38,832 bytes** (under 40,000 B / 40 KB) by removing the redundant Decision Log (§12), tightening prose in §1, §3, §4, §6, §9-10, and cutting Trackio Spaces / staging bucket (`SF-8`). Updated the revision note at the top of `docs/PLAN.md`.
- **MF-2 (LYNX compute range misquoted & cap below upper bound):** Fixed. Updated §7 LYNX P2 row to cite `docs/09` s3.4 (`12-18 A100-h`), raised LYNX P2 cap from `$42` to **`$45.00`** (`<W2-profile>` total cap `$50.00`, Core total cap `$145.00`, expected `$111.81-$141.31`), noted `MATH-500` and ablations are optional, and kept the Mon Dec 7 12:00 IST / `>$35` cut as the controlling gate (§6 Phase 1, §7).
- **MF-3 (Second-seed cost understated & stretch bounds wrong):** Fixed. Added side-by-side GPU-only and all-in costs in §3.1, §6 Phase 2, and §7 (`~$61.23` GPU-only / `~$68-83` all-in per both-arms seed; `~$15.01` GPU-only / `~$22-25` all-in per C-GRPO-only seed). Recomputed Max Stretch bounds in §7 including `E4` (`$10-15`) and 3rd workspace prefetch (`~$1-2`): **`$166.81 - $324.31`** (cap `$328.00`).
- **MF-4 (`n_seeds` undefined per arm):** Fixed. Defined `n_seeds = min(n_seeds_cgrpo, n_seeds_g32)` in §3.1 and stated explicitly that Option (b) (C-GRPO-only 2nd seed) leaves `n_seeds = 1` and cannot yield accuracy `VERIFIED` or `FALSIFIED`.
- **MF-5 (`"34% power"` mislabeled & faithful run likely `INCONCLUSIVE`):** Fixed. Relabeled as `P(pass | D=0)` in §3.1, added the `P(pass | D=0)` table across `n_seeds in {1, 2}`, CI type (unpaired vs paired), and margin `M in {-3.0 pp, -5.0 pp}`, and added the `VERIFIED` margin choice (`-3.0 pp` paired at `n_seeds>=2` giving `~81%`, vs `-5.0 pp` giving `>90%`) as a Phase 0 step 5 user decision (§6, §10.3). Added `P(pass | D=0)` check to `T3` (§8).
- **MF-6 (Eval-cost gate cannot measure eval cost):** Fixed. Added a timed **50-item x 32-sample eval probe** (both arms, 256 & 512 tokens) to `T1` (§3.1, §6 Phase 1, §8) with linear extrapolation (`x 1319/50`) to `n=1,319`, writing the primary-metric choice into pre-registration before Seed 0.
- **MF-7 (`k_bar` defined on 4 prompts):** Fixed. Defined `k_bar` as mean **generated** rollouts/prompt over **steps 251-300 (`50 x 4 = 200` prompts)** with prompt-level bootstrap 95% CI `[L_k, U_k]`, while logging `k_bar_consumed` and mapping to the card's `10.4` per `docs/08` s2.4 (§3.1).
- **MF-8 (DEER pins conflict & `T2` skips DEER):** Fixed. Added a separate `deer_image` inside `repro_lynx.py` with DEER's pinned stack (`vllm<=0.6.1`, `sympy==1.12`, `antlr4-python3-runtime==4.11.1`, `latex2sympy2==1.9.1` at `c9dd19fb`) in §4.1 and §4.3, and added **"20 official DEER items"** to `T2` (§6 Phase 1, §8).
- **MF-9 (`T5` cannot fail on secrets):** Fixed. Added creation of a secret-free Modal environment `t5-clean` in Phase 0 step 2, and updated `T5` (§6 Phase 3, §7, §8) to run `modal run -e t5-clean ... --stage all --smoke --confirm-gpu-cost` with `HF_TOKEN`/`WANDB_API_KEY` unset.
- **MF-10 (`"One script from start to finish"` not met):** Fixed. Added `--stage all` (chaining full pipeline + `verdict.py`) to `repro_cgrpo.py` and `repro_lynx.py` in §4.1, §4.4, §6 Phase 1, and `T5` (§8), keeping individual stages for resumption.
- **MF-11 (Trace scope conflicts & scrub is partial):** Fixed. Unified trace scope in §5, §6 Phase 4, and `T8` (§8) to every paper-touching `.jsonl` across all hackathon slugs + `agy` listed in `traces/MANIFEST.csv`. Replaced partial 200-line read-through with a **full-text scan** (`gitleaks`, `.local-denylist.txt`, `C:\Users\`, email regex; 0 hits required) plus human review of the scan report and random lines.
- **MF-12 (Clean-room worktree not isolated):** Fixed. Changed `lynx-reimpl` in §3.2, §4.1, §5, §6 Phase 1, and §9 (`R-LIC-01`) to an **orphan branch** containing only the paper PDF, paper-only spec, and runner skeleton (no `docs/` tree), and required `REPORT.md` to disclose both prior code exposure and that global `Agents.md` and memory index were loaded.
- **MF-13 (3rd Modal workspace has no setup step):** Fixed. Added the 3rd workspace (if added, or before any Stretch run) to Phase 0 steps 1-2 (profile, `modal billing rates`, 1s `A10G`, `huggingface` secret) and costed its prefetch (`~$1-2`) in §7 Stretch row.
- **MF-14 (`E2` workflow lacks required `"side by side"` lane):** Fixed. Named the 3 lanes (`Base` | `Static G=32` | `C-GRPO Conformal`) running side by side on the same stored GSM8K input with rollout cost comparison in §1.2, §3.1, §6 Phase 3, and §10.1 (`docs/12` D3 Option 3A).

---

## 2. SHOULD-FIX Items (`SF-1` to `SF-13`)

- **SF-1 (CI scope & labels):** Fixed (§3.1). Clarified `[L_D, U_D]` is item-level (eval sampling only, excluding `~4 pp` run-to-run SE), specified pooled + per-seed CIs at `n_seeds >= 2`, and required `n_seeds >= 2` for both accuracy `VERIFIED` and `FALSIFIED`.
- **SF-2 (LYNX 1 probe seed):** Fixed (§3.2, §6 Phase 2, §7). Added 3-seed MLP probe retraining on saved features (`$0` CPU) before verdict, reporting spread.
- **SF-3 (Verdict value):** Fixed (§3.1, §6 Phase 2, §10.2). Seed 0 submits `"inconclusive"` with `"rollouts VERIFIED, accuracy INCONCLUSIVE"` in the reason text.
- **SF-4 (`R-CMP-01` fallback breaks timeout):** Fixed (§9 `R-CMP-01`). `A100-80GB` fallback sets `timeout=86400` (24h max) and splits arms into separate functions; bare `H100` allowed only with user waiver & disclosure.
- **SF-5 (Two CPU rates):** Fixed (§7). Standardized on 4 cores + 32 GiB = `~$0.45/h` across §7 header and Seed 0 row.
- **SF-6 (Caps checked only after job):** Fixed (§6 Phase 0, §7). Record starting balances and check Modal spend limits in G0; if a detached run overruns, halt further runs on that workspace and disclose.
- **SF-7 (`T4` tolerance & action):** Fixed (§6 Phase 1, §8 `T4`). Added `1e-4` tolerance on `k_bar` & loss over 5 steps; on failure, drop determinism claim from `REPORT.md` and disclose.
- **SF-8 (Simplest direct path):** Fixed (§4.2, §6 Phase 0). Cut the two Trackio Spaces (use local `trackio` + `trackio sync`) and cut `wip-neurips26-repro` staging bucket (use Modal Volumes `cgrpo-outputs`, `lynx-outputs`). Marked `E4`/`E6` clearly as optional.
- **SF-9 (`agy` review undefined):** Fixed (§6 Phase 1 step 3). Specified exact command `agy -p "Review lynx-repro/repro_lynx.py and verdict.py against paper-only-spec.md" --model gemini-4-hydrogen-medium --mode plan` and output `lynx-repro/logs/agy-review.md`.
- **SF-10 (No bug-fix E2E rule):** Fixed (§2.2 rule 5). Added that every bug fix starts from a failing E2E test (`T1`, `T2`, `T6`, or `T9`).
- **SF-11 (Schedule has one time-box):** Fixed (§6 Phase 1). Added Mon Dec 7 12:00 IST C-GRPO time-box with fallback (drop `T4` determinism claim or use disclosed 100-step protocol).
- **SF-12 (Public pre-reg Spaces trade-off):** Fixed (§6 Phase 0 step 5, §10.3). Flagged Space visibility timing (public Dec 5-6 vs private until Dec 9-10 seed post) as a Phase 0 user decision.
- **SF-13 (Unlabelled inference on LYNX Hub license):** Fixed (§3.2). Marked `(covers Hub README.md + PDF only [INFERRED])`.

---

## 3. Section 4 Implementation Notes

- Pinned `ruff==0.9.3` in `.venv-qa` (§6 Phase 0 step 3).
- Added `[--sdk static|gradio]` to `hf repos create` in §4.2.
- Added `--n-items` and `--c` to §4.4 CLI table.
- Added log line-count check to `T1` (§6 Phase 1, §8).
- Noted `cu121` wheel index for C-GRPO `torch==2.5.1` (§4.3).
- Aligned `T2` cost cap at `<= $3.00` (§7, §8) to cover `deer_image` build/run.
- Replaced unverified `lor session inspect` with `"native Lor export"` (§5).
- Clarified C-GRPO Seed 0 runs both arms **in parallel** (`11.7h` wall-clock, §3.1, §6 Phase 2).
