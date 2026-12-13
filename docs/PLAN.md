# End-to-End Winning Plan: NeurIPS 2026 ML Intern Repro Hackathon

**Plan date:** 2026-12-06 | **Revision:** v34.2 (Dec 9: arm caps C-GRPO $45, G=32 $40, eval $18 per arm, rung (a) default, from measured gate costs; Dec 9: W1 raised to $130, LYNX full-rest cut; Dec 7 audit of v26-v33: LYNX exit and cue pins checked against the paper source, W4 seed count and T1-W rows re-costed, Lor moved to the web app, LYNX cutoffs re-based; no review round).

**Deadline:** Dec 13 23:59 AoE = **Dec 14 17:29 IST** (docs/00 s1). **Freeze:** Fri Dec 11 | **Submit:** Sat Dec 12 | **Dec 13:** link/bug fixes only.

Tags: `docs/NN sN` = repo file, section; `[INFERRED]` = our reasoning; `[UNVERIFIED]` = no primary source yet. Times IST.

---

## 1. Goal, Win Thesis, Scope Tiers

### 1.1 Goal & Win Thesis
Two zero-competition reproductions, solo: **2611.05591 C-GRPO** and **2512.05325 LYNX** (docs/00 s0, s4.3), under the story "Conformal Compute Budget" (docs/12 D6, D8):
- **Best Reproduction on Modal:** both core reproductions run on Modal (`$/verdict`, `$0` dry-run; docs/10 s7); C-GRPO seeds 2-7 run on Modal `W4` (replaces Lor L7; seeds 0-7 = L7's 8 seeds); E-ML is labelled "supplementary, not on Modal".
- **Pre-registered rigor:** split conformal for training rollouts and CoT tokens; verdict rules and protocol pins pushed publicly to the Hub before G1-C / G1-L (s6.2 step 7); mismatch disclosure (docs/05 s3).

### 1.2 Scope Tiers (MVP first), Success, Non-Goals
- **MVP (never cut):** `E1` C-GRPO Space (Seed 0 verdict) + `E3` (LoRA + rollouts, upload only); `P2` LYNX Space (minimal verdict) + `E5` Explainer. Two submissions, human takeaways, public traces.
- **Stretch, each gated (priority order; cut from the bottom):**
  1. `E2` Lane R - GO when Seed 0 vectors exist and `E1`/`P2` drafts pass T6 by Wed Dec 9 18:00.
  2. `E7` (probe + calib NPZ) - GO when `P2` is final.
  3. Seed 1 full (`W1` C-GRPO arm, `W2` G=32 arm) - T1-W green.
  4. ~~LYNX full (`W3`)~~ - **cut Dec 9 00:30**: its rule (`G1-L + 8 h` before Wed Dec 9 12:00) could not be met; no MATH-500; W3's `$59` is headroom (disclosed).
  5. Packed C-GRPO seeds 2-7 (`W4`, replaces Lor L7) - T1-W green on `W4`.
  6. `E6` / `E6-C` - only if a verdict is FALSIFIED.
  7. `E2` Lane M - G-LM passes. 8. `E4` RL env - GO Wed 18:00 (s6.4). 9. 90s MP4 (GIFs are MVP).
- **Success:** MVP frozen Dec 11 passing `T1-T10`; pools inside caps; repos public; 0 secrets, PII or LYNX code.
- **Non-goals:** no `E8`; no live GPU in CPU Spaces; no upstream LYNX copies (docs/09 s2.4); no multi-node or 32B.

### 1.3 Human-Hours Budget (user only) `[INFERRED]`
G0 and spend limits 2.5 h (before S_C); pre-reg, swarm approval, G1-C/G1-L go 0.75 h (before S_C); ML Intern sessions 1.0 h (before G1-C); daily checks 1.5 h; PNG and trace sign-off 1.5 h (Thu-Fri); human prose 3.5 h (Fri-Sat); GIFs, MP4, submissions, posts 3.0 h (Sat). **Total ~13.75 h.**

---

## 2. Fixed Constraints, Credit Pools, Agent Rules

### 2.1 Fixed Constraints (org card)
- **Account:** solo; HF login `T0X1N`; three user accounts, each pool planned across them.
- **Modal (four accounts; profile names only in the gitignored `.local-workspaces.txt`):** **W1** $130 (raised from $100 by the user Dec 9), C-GRPO; **W2** $130, LYNX + Seed 1 G=32; **W3** $130, Seed 0 G=32 + LYNX full-rest; **W4** $130 (fourth account, profile pending), seeds 2-7. Every command sets `MODAL_PROFILE=<p>` (checked with `modal profile current`); every workspace and Environment uses image builder `2025.06`; the workspace split is disclosed (docs/00 line 22).
- **Credits:** all received and claimed credits are usable now (s7 assigns each pool). **GPU:** `gpu="H100!"` for C-GRPO; LYNX `A100-80GB`. Any GPU change needs user approval.
- **Public & prose:** everything public (org card "Rules"); **human prose** (takeaways, `E2`/`E5` "Why", posts) is the user's; agents prepare evidence and outlines only.

### 2.2 Mandatory Agent Rules (user's global `Agents.md`)
1. Plain dash `-` only (never the em dash).
2. No `Co-Authored-By` (hook and `attribution.commit`, s6.2 step 5; `T8`). Never hand-edit `CHANGELOG.md`, `*.lock` or generated files; `workflow.json` may be agent-edited if unmarked, then re-validated in the canvas.
3. Quality over dev cost; simplest direct E2E path; no wrappers unless blocked (the GPU-seconds ledger exists because preemption is a concrete blocker, s3.1).
4. Bug fixes start from a failing E2E test (`T1`, `T2`, `T4`, `T6`, `T9`); pixel-perfect UI; zero-tolerance lint and flakiness fixes.
5. Ask before large swarms: **one user approval at runner start** covers every fan-out - the LYNX-runner subagent, up to `4` build subagents, Lor L1-L3 and L5, ML Intern sessions, Maritime jobs (logged in `logs/g0.txt`).

---

## 3. Final Selected Package

### 3.1 Paper 1: C-GRPO (`2611.05591`), Training-Time Conformal Budget
- **Upstream:** `AryaFayyazi/CGRPO` (MIT; `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05`) (docs/08 s2).
- **Claim card:** *"On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt vs 32 for static GRPO (G=32), a 68% reduction, reaching pass@1 57.2% vs 54.8%."* Falsification (docs/08 line 33): rollouts at step 300 "above 16", or pass@1 "more than about 3 pp" below G=32.
- **Scope:** `Qwen2.5-7B-Instruct` (`a09a35458c702b33eeacc393d103063234e8bc28`) + LoRA (`r=16, alpha=32, dropout=0.05`), `lr=2e-6`, `beta_kl=0.05`, `batch_size=4`, `steps=300`, `n_train=2000`, `n_cal=200`, `recalibrate_every=50`, `k_values=2,4,8,16,32`, `max_new_tokens=256`, `--k-max 32`; `openai/gsm8k` (`main`). Differing `config.py` defaults (docs/08 s2.4) are blocked by startup `assert`s.
- **Protocol pins (pre-registered, asserted at startup, recorded in the results JSON, checked by `T7`):** baseline `run_train_baseline.py --n-rollouts 32` (REPRODUCTION.md uses 16, docs/08 line 162); `--delta auto`, `epsilon 0.05` (`deltas` defaults to `(0.1,)`, docs/08 line 159); eval `Ave@32` sampled at `T=1.0, top_p=1.0` (upstream samples at `cfg.temperature`, default 0.7, docs/08 line 165; flag or one-line patch, diff published); training `T=0.7, top_p=0.9` (code values; disclosed).
- **Reward (pre-registered at G0):** the paper's binary reward (1 correct, 0 wrong, -1 degenerate). Upstream's `0.1` partial credit for wrong answers containing `####` (docs/08 line 166) is removed by a published one-line patch; `assert` and `T7` check the reward set `{1, 0, -1}` (docs/08 line 339).
- **Arms (concurrent, `H100!`):** C-GRPO cap `$45.00`; static G=32 cap `$40.00` (re-capped Dec 9 with user approval from measured gate costs: C-GRPO 55-100 s/step plus six calibrations of ~550 s at calibration batch 16, ~$26-43; G=32 59-95 s/step, ~$23-37; paper hours 3.8 / 11.7 were not predictive).
- **Spend under preemption** (Modal restarts preempted GPU Functions on the same input; the timeout is per attempt, not a spend cap; guide/preemption): each arm keeps a **GPU-seconds ledger** (GPU at the cap rate plus its pinned `cpu=4`, `memory=32 GiB` at `$0.0473`/core-h and `$0.008`/GiB-h, so no workspace budget fires first) on the Volume (`ledger/<run_id>/<container>.json`, summed, `vol.commit()`ed every step; exit at the arm cap, overshoot `<=` one step) and an **attempt marker**: a restart resumes from the last 5-step checkpoint if T4-kill passed, else writes `INCONCLUSIVE (preempted)` and exits. T4-kill is MVP-critical; until it passes, a preempted arm reruns only from its own workspace's headroom (s7).
- **Eval (`eval_pareto.py`):** GSM8K test `n=1,319`, `256` tokens, `--k-max 32` (upstream default 64, docs/08 line 161). Primary `Ave@32 T=1`; secondary `greedy T=0`. **Ladder (`<= $18.00` per arm (re-capped Dec 9, user-approved), rung fixed at G1-C from T1's batch time):** (a) `Ave@32` + greedy, n=1,319; (b) `Ave@32` n=400 + greedy n=1,319; (c) greedy only: primary verdict `INCONCLUSIVE`; a labelled greedy-metric verdict is secondary; (d) halt.
- **Verdict rule (docs/08 s3.7, operationalised; `verdict.py`):**
  - **k-bar (labelled deviation):** mean **generated** rollouts per prompt over steps **251-300** (prompt-level bootstrap 95% CI `[L_k, U_k]`); secondary: the literal step-300 value (docs/08 line 176).
  - **D:** `pass@1(C-GRPO) - pass@1(G=32)` on the same items; paired item-level bootstrap 95% CI `[L_D, U_D]` (*plan choice*).
  - **VERIFIED (against the card's falsification thresholds):** k-bar `<= 16` AND `L_D > -3.0 pp`. **FALSIFIED:** `L_k > 16` OR `U_D < -3.0 pp`. **INCONCLUSIVE:** otherwise, reason written.
  - **Magnitude line (always reported):** does the k-bar CI contain `10.4`; does the D CI contain `+2.4 pp`.
  - **Power** `[INFERRED]` (normal approx., `p=0.57`, paired SE ~1.5 pp at n=1,319, correlation ~0.4 assumed): `P(L_D > -3.0)` ~52% at D=0 and ~95% at D=+2.4 pp; at n=400, 20% and 51%. INCONCLUSIVE at D=0 is a normal outcome.
  - **Disclosed:** the CI is conditional on one training seed; the paper evaluates 200-400 items (docs/08 s2.4), we use 1,319.
- **Seeds:** Seed 0 primary; Seed 1 (paired, `W1` + `W2`) uses the same rule, disagreement = `INCONCLUSIVE`. Seeds 2-7 (`W4`, C-GRPO only) report k-bar across seeds 0-7 plus an unpaired, greedy-labelled D.
- **Falsification branch `E6-C`:** if C-GRPO is FALSIFIED, `$0` CPU probes from saved outputs (which clause failed, the k-bar trajectory, greedy vs `Ave@32`) feed a Sub 1 "Best falsification" entry; Lor L3 may audit it.
- **Artifacts:** `E1`, `E2`, `E3`, `E4` (s4.2).

### 3.2 Paper 2: LYNX (`2512.05325`), Inference-Time Conformal Budget
- **Upstream & licence:** `farukakgul/LYNX` (`e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f`): no `LICENSE` (Dec 5); zero-copy, disclosed as "paper-first after prior code exposure, not clean-room"; orphan branch `lynx-reimpl`, spec first, then a read-only audit. DEER `iie-ycx/DEER` MIT (`c9dd19fbffa27f841cfe47502d015b63811b4d1b`).
- **Scope:** `DeepSeek-R1-Distill-Qwen-1.5B` (MIT), `1x A100-80GB`, vLLM MATH rollouts `T=0.6`, `13000` cap, **`25` events per rollout for both builds and for GSM8K eval replay** (not in the paper; docs/09 line 224; disclosed).
  - **Minimal:** `140` train + `70` calib **per MATH category** x 7 = `980+490` (the paper samples per category, docs/09 line 48); no `MATH-500`; 35% of the paper's probe data (`1,470` of `4,200`), disclosed as reduced scale; 12.5 A100-h incl. eval, cap `$40.00`.
  - **Full (stretch, residual row):** `400+200` per category = `2,800+1,400` + `MATH-500`. Minimal is a strict subset (same seed, order, event cap), so full-rest adds `1,820+910` items: ~`14.9` + ~`3.8` A100-h = ~`$50`; cap `$59.00`, at G1-L `min($59, 1.1 x T2 projection)`; cut if the projection exceeds `$53.60`.
  - **Protocol pins (paper side primary, pre-registered; docs/09 s2.5, s3.7):** threshold population = incorrect cues (our rule below); probe MLP `[256, 64]` `GELU`, Adam `lr 1e-3`, `wd 1e-4`, class-weighted BCE, early stopping on a 20% stratified validation split grouped by problem, patience 5, batch 64, at most 50 epochs (four values beyond Adam and early stopping: ours, disclosed); **exit rule (our pinned reading):** with `m0` incorrect calibration cues, `k = ceil((m0+1)c)`; exit at cue `e` iff the probe logit exceeds the `k`-th smallest incorrect-cue logit (strict; `+inf` if `k > m0`, so no exit). Under exchangeability, `P(exit | incorrect cue) <= 1-c` per cue (not per trace; nominal on GSM8K after the MATH-to-GSM8K shift). It is not the paper's `Pr[y=1 | exit] >= 1-delta` guarantee, and its provenance is partly the upstream code's set rule (disclosed); The paper's set-collapse wording (Sec. 5.2) needs a class-0 threshold Eq. 11-12 do not define; literal Eq. 12 rises with `c`. Both are `$0` ablations; probe seed 0 decides, seeds 1-2 reported; GSM8K eval `T=0.0`, `13,000` max tokens; **one token rule** for all three systems: every generated token of the reasoning trace, including inserted cue and forced-answer text and DEER's trial answers, one tokenizer (docs/09 s3.7 item 2); cue set `hmm`, `wait`, `alternatively` (docs/09 s3.7 item 5); feature layers `(9, 16, 28)`, 0-based `output_hidden_states` index, 28 = final layer (docs/09 s2.5 item 4); prompt `zst` = user-only message (question, one space, `Please reason step by step, and put your final answer within \boxed{}.`), applied with the chat template and `add_generation_prompt=True` (template suffix kept; identical for all systems); **thinking cap and natural end** (DEER's code, all three systems): thinking capped at 12,740 tokens; at a natural `</think>` (a stop string, not kept) or the cap, append `\n</think>\n\n` and decode the answer freely to EOS inside the 13,000 total (no answer prompt; DEER switches up to 50 tokens early); **LYNX cue exit and probe labels** (paper Sec. 3.2, Alg. 1 lines 8-9, 30): the prefix ends before the cue's first sub-token; append the paper's prompt `</think> Final Answer: \boxed{` (one space after `</think>`), greedy, at most 32 answer tokens, stop at the brace closing `\boxed{` (budget and stop: ours); **cue** = every case-insensitive whole-word occurrence of a cue word in the decoded thinking text (the paper's Fig. 4 cues are "Hmm" and "Wait"); feature = hidden state at the cue's first sub-token (the paper's `h(t_e)`), from an HF re-forward of the saved ids in bf16 (ours), cast to fp32 (ours); grader `zst` = last `\boxed{}` with numeric equivalence from DEER's MIT `utils/grader.py`; identical for LYNX, DEER and CoT. **Data and revisions:** GSM8K (eval); MATH from `EleutherAI/hendrycks_math` (MIT mirror; canonical Hub repo disabled), `train` for probe and calib, MATH-500 from `HuggingFaceH4/MATH-500`; subset draw seed 0 and item-id order (ours); repo commit SHAs `ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562` (DeepSeek-R1-Distill-Qwen-1.5B), `740312add88f781978c0658806c59bc2815b9866` (`openai/gsm8k`), `21a5633873b6a120296cce3e2df9d5550074f4a3` (`EleutherAI/hendrycks_math`), `6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be` (MATH-500), asserted by `T7`. **DEER (`iie-ycx/DEER` `c9dd19fb`):** the repo's recommended MATH settings (`bashes/bash-vllm-deer.sh`: `--threshold 0.95 --think_ratio 0.6 --policy avg1`; no GSM8K script exists), `--points 1`, `--max_judge_steps 10`, `--prob_check_max_tokens 20`, `--max_generated_tokens 13000` (repo script 16000, argparse 16384; disclosed), `--temperature 0.0` (DEER's argparse default, used by its thinking and answer calls; the trial-answer call at line 434 omits it and samples at vLLM's T=1.0 unless the published patch uncomments it; disclosed); its system prompt is replaced by `zst` through a published diff. The repo-setting run caps DEER's thinking at `13000 x 0.6 = 7,800` (disclosed). **Primary DEER arm = total-cap-matched** (`--think_ratio 0.98`: 12,740 thinking + 260 answer tokens = 13,000 total, the same total as CoT and LYNX; the paper matches DEER's cap at 13,000, Sec. 4.2); the repo-setting run (7,800) is secondary and reported. `g_deer`, `L_deer`, `U_deer` and the parity check use the primary arm. `too_long` = no boxed answer by the 13,000 total cap, computed from saved text for all three systems; `error` rows count as wrong; if the primary arm's `too_long` rate exceeds CoT's by more than 5 pp, the verdict is `INCONCLUSIVE`. Saved features and per-cue `p` let the code-side variants (class-conditional thresholds, literal Eq. 12, `ReLU` probe) and the `strict`/`deer` graders run as `$0` ablations (`falsify_lynx.py --from-saved`), never the verdict. `T7` asserts these values from the results JSON. DEER's trial answers are logged by the published patch (DEER does not save them; else the DEER count is a lower bound). Sec. 4.2 counts trial answers for all methods but says DEER's count equals its visible tokens; we count DEER's trial answers explicitly (disclosed). One grader grades all three systems from saved text: `latex2sympy2` 1.9.1 with `antlr4-python3-runtime==4.7.2`; the vendored grader (MIT notice kept) drops `parse_latex` (ImportError under 4.7.2, tested) and `parse_expr` from `symbolic_equal._parse` by a published diff. `T2` asserts a 20-item fixture set parses through `latex2sympy2` with no string-equality fallback, and fails closed otherwise.
- **Verdict rule (docs/09 s3.6 + labelled additions):**
  - **Matched `c*`:** `c=0.90` if savings vs CoT are in `50-60%`; else the `c` in the paper's grid `{0.97, 0.95, 0.90, 0.80, 0.70}` (Sec. 4.1) with savings in `50-60%` closest to `54.8%` (ties: larger `c`; savings use no accuracy labels); else `INCONCLUSIVE`. Table 2 (`c=0.90`): LYNX `78.70%`, DEER `69.14%` (paper gap `+9.56 pp`, not our `g_deer`), CoT `75.97%` (paper gap `+2.73 pp`).
  - **V1 / V2 at `c*`:** paired bootstrap 95% CI (`n=1,319`, `zst`) `[L_deer, U_deer]`, `[L_cot, U_cot]`; savings parity `<= 10 pp` (*addition*).
  - **Partition** (`g_x = acc(LYNX) - acc(x)` at `c*`, paired CI `[L_x, U_x]`; rules in order, first match wins): (1) `INCONCLUSIVE` if `c*` fails, DEER/CoT fails, or `|savings(LYNX)-savings(DEER)| > 10 pp`, or savings not nonincreasing in `c` across that grid, or the `too_long` rule fires, or the cap-matched arm is not run; (2) `FALSIFIED` if `U_deer < 3.0 pp` OR (`g_cot < 0` AND `U_cot < 0`); (3) `VERIFIED` iff `g_deer >= 3.0 pp` AND `L_deer > 0` AND NOT (`g_cot < 0` AND `U_cot < 0`); (4) `INCONCLUSIVE` otherwise.
- **Artifacts:** `P2`, `E5`, `E7` (3-seed probe, calib NPZ, traces), `E6` (only if FALSIFIED).

### 3.3 `E2` Workflow App: Two Lanes (stretch 1 and 7)
Org card: a public `gr.Workflow` Space that "runs the paper's method side by side with earlier work".
- **Lane R (replay):** Seed 0 stopping rule from `repro_cgrpo.py` on 200 GSM8K items beside the static G=32 output; precomputed, labelled a replay (R-WF-01).
- **Lane M (live, stretch 7, G-LM; own Modal Environment on W1 for its `huggingface` secret and Volume; Environment budgets need Team, so its `$10` is the ledger kill switch, inside W1's `$100`):** a scale-to-zero Modal web endpoint serving both trained LoRAs from `E3` (C-GRPO and static G=32) on one base model `[UNVERIFIED until G-LM: cold start]` (multi-LoRA is documented) answers a typed GSM8K question side by side via a `gr.Workflow` bound function. **G-LM:** 5-item smoke `<= $1`, both answers, cold start `< 3 min`.
- **Kill switch:** endpoint token as a Space secret; the endpoint's Volume-persisted GPU-seconds ledger and a per-visitor rate limit refuse calls at `$10.00`, falling back to Lane R, through judging; T6 tests the cap and a forced restart.

---

## 4. Repository, Hub Layout, Environment

### 4.1 Local Repo (one shared runner pattern per paper)
`--stage none` `$0` dry-run; `--confirm-gpu-cost` on GPU stages; `--stage all` chains pipeline + `verdict.py`; lockfile via `uv pip compile`. Claude Code writes the C-GRPO runner (critical path); one Claude subagent writes the LYNX runner in parallel (s6.1).
- **Folders:** `cgrpo-repro/` (E1), `cgrpo-workflow/` (E2), `cgrpo-rl-env/` (E4), `lynx-repro/` (P2), `lynx-explainer/` (E5), `tests/`, `logs/` (with `logs/INDEX.md`). `docs/` stays out of `lynx-reimpl`.
- **Two LYNX images, one runner pattern:** the vLLM `0.34.0` image runs every LYNX stage; the DEER image (`c9dd19fb`, `vllm==0.6.1`) runs only the DEER baseline (R-MIS-07).
- **Packed seeds (`W4`):** a fresh Modal workspace runs `cgrpo-repro/` at the recorded commit with T1's lockfile (T1-W smoke).
- **Run records:** each results JSON holds workspace, run ID, attempts, SHA, lock hash and the protocol values actually used (C-GRPO: eval `T`, n-rollouts, delta, reward set; LYNX: population, exit rule, `T`, max tokens, prompt, grader, activation).

### 4.2 Hugging Face Hub Repos (`T0X1N/...`)
The runner-written per-step metrics JSON is the source of truth and Trackio is the dashboard: `results/trackio_metrics.json` comes from `trackio get metric --json` and must equal the runner JSON (`trackio export` 0.46.0 writes Lean only; checked Dec 7).

| Artifact | Hub repo ID (`T0X1N/...`) | Type |
|---|---|---|
| **E1 Repro** | `repro-2611.05591-cgrpo` | Space (`static`) |
| **E2 Workflow** | `neurips26-workflow-cgrpo-2611.05591` | Space (`gradio` 6.33.0) |
| **E3 Artifacts** | `repro-2611.05591-cgrpo-{qwen2.5-7b-lora,outputs}` (adapter folders `cgrpo/`, `grpo-g32/`, each with a card) | Model + Dataset |
| **E-ML** | `repro-2611.05591-cgrpo-ml-intern-eval` | Dataset |
| **Traces** | `repro-2611.05591-cgrpo-traces`, `repro-2512.05325-lynx-traces` | Dataset (`MANIFEST.csv`, `REDACTIONS.md`) |
| **P2 Repro** | `repro-2512.05325-lynx` | Space (`static`) |
| **E5 Explainer** | `neurips26-explainer-lynx-2512.05325` | Space (`static`) |
| **E7 Artifacts** | `repro-2512.05325-lynx-{probe-1.5b,outputs}` | Model + Dataset |
| **E6 / E6-C** | inside `P2` / `E1` (+ `-outputs`) | only if FALSIFIED |
| **E4 (stretch)** | `neurips26-rl-env-cgrpo-2611.05591` & `...-qwen2.5-3b` | Dataset + Model |

### 4.3 Binding Environment Constraints (PyPI JSON re-checked Dec 6)
Full pins live in each lockfile; `T1`-`T3` gate them. Local `modal>=1.5.5,<1.7` (1.7.0 requires Py >= 3.11; the Py 3.11 C-GRPO image is the fallback, disclosed); workflow `gradio[oauth,mcp]==6.33.0`; Harbor `harbor==0.28.0` (Py `>=3.12`, `.venv-harbor`); C-GRPO Py 3.10, `torch==2.5.1` (cu121 index), `transformers==5.1.0`, `trackio==0.46.0` (added by us, not upstream; resolves with the upstream pins, docs/08 s2.3); LYNX Py 3.11, `vllm==0.34.0` (`torch==2.14.0`, `transformers>=5.16.1,<5.23`); DEER `vllm==0.6.1` (`torch==2.4.0`; DEER's own `requirements.txt` does not resolve (`antlr 4.11.1` conflicts with `latex2sympy2 1.9.1`), so the DEER lock overrides `antlr4-python3-runtime==4.7.2` and pins `transformers==4.45.2` (checked at T2).

### 4.4 CLI Contract (checked in `T7`)
Both: `--stage` (`none` = `$0`, `all`, `prefetch`, per-paper), `--smoke`, `--confirm-gpu-cost`, `--run-id`, `--cap-usd`, `--seed`. C-GRPO: `--steps`, `--k-max`, `--ckpt-every`; LYNX: `--subset minimal|full-rest`, `--c`, `--events-per-rollout`, `--eval-policy`, `--shards`, `--verify-replay`. `falsify_*.py --from-saved` is `$0` CPU.

---

## 5. Agent and Tool Assignment Matrix

| Workstream | Primary agent | Trace capture, scrub, publish |
|---|---|---|
| **Triage, `config.py`, E-ML rerun, one `$0` analysis per paper** | **HF ML Intern** (HF Jobs `[INFERRED, docs/02 line 78]`); per paper one session that also runs a `cpu-basic` analysis (C-GRPO `falsify_cgrpo.py --from-saved`; LYNX grader ablation) | `"Publish Trace"` button (org card); private (docs/10 s4) -> staging -> scrub -> `*-traces`; fallback "Download trace". |
| **Runners, `gr.Workflow`, Explainer, QA, Hub** | **Claude Code** | Slug grep over `~/.claude/projects/*` -> `MANIFEST.csv`; scrub; convert if G0 (i) fails. |
| **Code review, docs** | **agy CLI** (`gemini-4-hydrogen-medium`); `codex` overflow | Transcript `[UNVERIFIED until G0]` -> scrub -> T8; else `logs/agy-review.md`. |
| **Lor audits, blind re-implementation** | **Lor web app** (L1, L2, L3, L5; one fresh chat per job; no `lor login` on this laptop) | chat export from the web app -> scrub -> T8 -> `*-traces`; listed on the form only if public. |
| **Verifier audit, `E4` judges** | **Maritime LLM** (OpenAI format, docs/02 line 585) | Prompts, answers, verdicts -> scrub -> `*-traces`. |
| **Pre-reg, UI sign-off, prose, submit** | **Human (user)** | N/A (prose is never agent-generated). |

---

## 6. Phased Execution Plan & Parallel Schedule (Dec 6 - Dec 14, 2026)
Gates: `G-LM` = Lane M smoke; G3 = builds done (Thu Dec 10); G4 = freeze (Fri Dec 11 EOD); G5 = submit (Sat Dec 12).

### 6.1 Parallel Schedule, Critical Path & Speedup
Modal Starter: 10 GPU concurrency per workspace (modal.com/pricing summary; tier checked at G0). Independent gates (C-GRPO never waits on LYNX): **Clock times void as of Sun 20:15 IST; the schedule is gate-relative.** **S_C = G0 end; G1-C = S_C + 1.5 h; S_L = LYNX runner commit + G0; G1-L = S_L + 1.25 h.** `logs/g0.txt` records the actual times and the re-based table.

| Job (one container each unless noted) | Ws | GPUs | Start -> end | GPU-h |
|---|---|---|---|---:|
| Prefetch (CPU); **T1** smoke; **T1b** G=32 probe (5 steps) | W1 | 1x `H100!` each | S_C -> S_C+1.5 | <= 1.5; <= 0.20 |
| **T4-A**, **T4-B** (10 steps); **T4-kill**; **T5a** | W1 | 1x each | S_C+0.5 -> S_C+1.5 | <= 0.35 each; <= 0.46; <= 0.46 |
| **T1-W** per workspace and image before its first row: W3 C-GRPO (before Seed 0 G=32), W2 C-GRPO, W3 LYNX, W4 | W2/W3/W4 | 1x | from S_C (W3 C-GRPO with T1) or G1-L | <= 0.35 |
| **T2** LYNX smoke; **T4-L**, **T5a-L** (stop if T2 fails) | W2 | 1x A100 each | S_L -> S_L+1.25 | <= 1.3; <= 0.37 each |
| **G1-C:** T1, T1b, W3 T1-W green; rung, ledger caps, workspace rows funded. **G1-L:** T2 green; LYNX caps. **G2:** claim gates | - | - | G1-C; G1-L | 0 |
| **Seed 0 C-GRPO arm**; eval (2 shards) | W1 | 1x; 2x `H100!` | G1-C -> +3.8; -> +4.4 | 3.8; <= 1.25 |
| **Seed 0 G=32 arm**; eval (4 shards, ~25 min) | W3 | 1x; 4x `H100!` | G1-C -> +11.7; -> +12.1 | 11.7; <= 1.67 |
| LYNX minimal `build-math` (4 shards); one container: `deer-eval`, `deer-eval-cm` (primary arm), `cot-eval`; `train-calib-eval` after `build-math` | W2 | 4x; 1x; 1x | G1-L+0.25 -> +2.25; -> +1.25, +2.75, +4.25; +2.25 -> +4.25 | 8.0; 1.0, 1.5, 1.5; 2.0 |
| **Stretch:** LYNX full-rest `build-math` (4 shards) + full `train-calib-eval` | W3 | 4x; 1x | G1-L+0.25 -> +4; -> +8 | ~18.7 |
| **Seed 1 full:** C-GRPO arm + eval on W1; G=32 arm + eval on W2 | W1, W2 | as Seed 0 | G1-C -> +4.4 (W1); G1-C -> +12.1 (W2) | 3.8 + 1.25 (W1); 11.7 + 1.67 (W2) |
| **Stretch, W4:** C-GRPO seeds 2-7, C-GRPO arm + greedy eval | W4 (new account) | 1x `H100!` each, up to 6 at once | after T1-W on W4 -> +4.4 each | 4.4 each (6 seeds) |
| **E-ML:** ML Intern greedy rerun of E3 LoRA (HF Jobs `a100-large`) | HF | 1x A100 | after Seed 0 C-GRPO eval (G1-C+4.4), user's next session | 1.25 |
| `E5`, `E3`, `E2`, `E7`, `T6`, `E4` env; Lor L1, L2, L3, L5; Maritime | CPU/Lor/Maritime | 0 Modal | G1-C -> Fri 18:00 | 0 |

- **Peaks vs the 10-GPU ceiling:** W1 max 4; W2 minimal 4 + `deer-eval` 1 + G=32 seed 1 4 = **9** (cap-matched DEER and `cot-eval` follow `deer-eval`); W3 G=32 seed 0 4 + full-rest 4 = **8**; W4 at most 6. All `< 10`.
- **Critical path:** C-GRPO runner (~7 agent-h) and G0 -> S_C -> G1-C (1.5 h) -> G=32 arm (11.7 h) -> eval (0.4 h) -> **Seed 0 done G1-C + 12.1 h**. A LYNX slip moves only LYNX rows. A preemption with resume adds ~0.5 h; without resume a full rerun (about 12 h more). LYNX minimal done G1-L + 4.25 h (with the cap-matched arm). Build buffer runs to the Fri Dec 11 freeze.
- **Slip rule:** pre-freeze gates are relative to G1-C or G1-L, so a slip moves only that paper's rows; only freeze, submit, the deadline and three LYNX cutoffs (s6.3 step 3 and Go/No-Go; re-based +24 h on Dec 7 because no runner had started) are absolute. A lower ceiling queues full-rest shards behind minimal.

### 6.2 Phase 0: Environment, Billing, Trailers, Pre-Registration (before S_C)
1. **Modal, per workspace (explicit profile):** balance and tier to `logs/credits.txt`; image builder `2025.06` on every workspace and Environment; in the dashboard (no CLI command) the **workspace budget** = its amount (`$130` each, W1-W4) and the **spend limit** = `$0`, recording what Modal allowed (its maximum depends on prior charges; if short, s7's overrun menu applies there); a `$0.01` `L4` canary shows `$0` out-of-pocket once its hourly interval closes.
2. **Other pools:** HF, Maritime, Lor balances; Lor `$100` (one account) and its redemption date (expires one month later); `hf auth whoami` == `T0X1N`; write token proven by a scratch private upload.
3. **Balances:** record them; each workspace's rows are funded from its own balance (s7).
4. **Secrets:** gitignored `.local-denylist.txt`; Modal `huggingface` secret; env `t5-clean`; `PYTHONUTF8=1`.
5. **Trailers:** `attribution.commit` hides Claude Code's trailer; a global `commit-msg` hook rejects `Co-Authored-By` for all agents; a scratch-repo test proves both.
6. **Venvs:** `.venv-qa` (`trackio==0.46.0`, `gradio==6.33.0`, `playwright`, `pytest`, `ruff==0.9.3`); `.venv-harbor` (Py 3.12). `gitleaks` `v8.30.1` from its GitHub release with checksum.
7. **Pre-registration, public before G1-C (C-GRPO) and G1-L (LYNX):** the user confirms `M = -3.0 pp`, the window, ladder and rung rule, binary reward, the s3.1 protocol pins, the residual overrun menu (s7), and the LYNX `c*` rule, event cap and s3.2 protocol pins; Claude Code pushes `README.md` (pre-reg), `verdict.py`, `test_verdict.py` to the public `E1` and `P2` Spaces; commit URLs go in `REPORT.md` (a repo commit, not a post; docs/12 Decision 7).
8. **Runners** before S_C / S_L. Slippable past G1-C: LYNX issue, `agy` throwaway, Lor S0 smoke (`$1`).
- **G0 checklist** (each item in `logs/g0.txt`; G0 passes only when all are logged):
  - (a) **Modal:** profiles, image builder, balances, tier and ceiling, spend limits, `$0` canaries, planned S_C/S_L times, re-based table.
  - (b) **Balances:** HF, Maritime, Lor (tier, expiry); `T0X1N` write-token test.
  - (c) **Maritime box test:** one 1 vCPU / 1 GB sandbox (`--idle 1m --time-limit 5m`), `echo`, `kill` (Dec 7: plan `growth`/`canceling`, `blocked: false`, cap `$20`, no trial). **Fail:** the `$30` line moves to LLM judges.
  - (d) **Lor (web app):** Settings > Computers shows a Lor Computer or Fresh computer (else chat-only: L2 and L3 drop); Billing shows `$100`, redemption date, spending limit; auto-approve compute off; S0 (`$1`) reads node prices (`lor compute`, `lor vm limits`; not in the docs).
  - (e) **ML Intern:** budget `$5` E-ML, `$1` per session (default `$0.00`, docs/02 line 71); `a100-large` sandbox guard lift recorded (docs/02 line 66); `cpu-basic` smoke.
  - (f) **Tooling:** `trackio get metric --json` on a scratch project (s4.2); `harbor run --help`.
  - (g) **Approval:** s2.2 rule 5. (h) **Hygiene:** gitleaks, denylist, trailer test.
  - (i) **Trace viewer:** a scrubbed 20-line Claude Code JSONL in a private test dataset renders in the Hub trace viewer (docs/10 s4); else T8 converts.

### 6.3 Phase 1: Smoke Tests, Preflight & Resume Gate (S_C -> G1-C, S_L -> G1-L, then G2)
1. **C-GRPO (W1):** `repro_cgrpo.py` (`H100!`, `dd4af76`, patches, pins, ledger, attempt marker, `modal run --detach`, Volume tee); `$0` dry-run and `--stage prefetch` first.
2. **G1-C:** `T1 <= $6.50`; `T1b <= $1.00`; rung from T1's batch time (each `<= $18.00`, Dec 9: rung (a) n=1,319 costs ~$14-22 per arm measured from T1); ledger caps; overrun menu (s7) if needed. On pass: launch Seed 0 and the workspace rows whose T1-W is green.
3. **LYNX (W2, `lynx-reimpl`):** spec, then `repro_lynx.py` (stratified subset, `.map()` shards, DEER image, pins, ledger) + `verdict.py`; `agy` review vs `paper-only-spec.md`. T2, T4-L, T5a-L start together at S_L; T2 failure stops the others. **G1-L** launches minimal; full-rest launches only if reserved at G1-C and `G1-L + 8 h` ends before Wed Dec 9 12:00.
   - **User approval required:** opening a licence issue on `farukakgul/LYNX`. Not required for the read-only audit (R-LIC-01).
4. **T1-W (before any residual or moved job):** explicit profile, `--stage none`, `prefetch`, secret present, 1-step `--smoke` of the image the row uses (C-GRPO or LYNX), `$0.01` canary; `<= $1.51`, funded in its workspace's row (s7). A moved LYNX row first copies minimal's outputs from W2's Volume (`modal volume get`/`put`, hash-checked).
5. **`T3`, `T8`:** `pytest`, `ruff`, gitleaks, denylist, trailer check per commit. **G-LM smoke** (s3.3) when Lane M is GO.
6. **W4 (packed seeds):** T1-W on `W4`; seeds 2-7 launch with `--detach`; each seed (arm + greedy eval, one ledger) capped at `$21.00`; the `W4` ledger stops at `$126.00`. If T1's `1.1 x` per-seed projection exceeds `$21`, only `floor($126 / projection)` seeds launch (last seeds cut).
- **Gate cost (expected):** C-GRPO `$10.5-12`, LYNX `$3.3-4.3`; caps `$14.52` (W1) and `$10.51` (W2).
- **G2 (claims, not launches):** T4 determinism and T4-kill (s8; same input and run ID, the path a preemption restart takes `[INFERRED]`), `>= 19/20` LYNX replay, T5a, T5a-L.
- **Go/No-Go (C-GRPO never waits on LYNX):** LYNX minimal checks at G1-L + 9 h and G1-L + 33 h. If minimal `build-math` is unfinished at Wed Dec 9 12:00, `train-calib-eval` runs on the completed prefix of its shards (at least 40 train + 20 calib items per category; labelled reduced scale) without cancelling the build; minimal supersedes it if done by Thu Dec 10 06:00. With no minimal verdict by Thu Dec 10 12:00, `P2` is `INCONCLUSIVE`, `E5` uses labelled paper numbers, `E7` is dropped.

### 6.4 Phase 2: Main Runs & Concurrent Builds (G1-C - Wed Dec 9)
1. **Fan-out at G1-C and G1-L** (s6.1): `modal billing report` first, per workspace; `modal app logs <app-id> --timestamps -f > logs/<run>.log` per `--detach` run. If a workspace balance is below its total, the overrun menu (s7) applies to that workspace's arms only. W4 seeds are labelled "single-baseline" (docs/08 line 261).
2. **Logs of every run** (org card: "including runs that failed"): each gate, canary, aborted, preempted or failed run gets a `logs/` file and a `logs/INDEX.md` row (run ID, workspace, status, cost).
3. **Parallel builds (max `4` subagents, approved at runner start):** `E5` from G1-L (paper numbers, updated when `P2` finishes); `E3` upload at Seed 0 end; `E2` and `T6` once Seed 0 vectors exist and the s1.2 gate passes; `E4` Harbor env on CPU from Monday.
4. **Lor (web app, from G1-C, s7):** one account, `$100`: S0, L1, L2 (**blind re-implementation** of the LYNX exit rule and `c=0.90` verdict by a fresh Lor agent from `paper-only-spec.md` over our saved per-cue features, labels and `p`), L5, then L3 only if FALSIFIED. A session starts only if the balance covers its cap plus reserved tokens.
5. **E-ML and LYNX triage:** the user opens ML Intern sessions: greedy `T=0`, `n=1,319`, `256` tokens, fixed batch size and left padding on `a100-large` (`$5` all-in), agree with Modal within 1 pp, else flag; and a `$1` LYNX triage session; each runs its `$0` `cpu-basic` analysis (s5).
6. **Maritime `M-audit` (after Seed 0 eval):** a Maritime LLM judge (not the policy model) grades 300 Seed 0 greedy answers; disagreement above 2% is disclosed.
7. **Tue-Wed:** `trackio_metrics.json`; `falsify_lynx.py --from-saved` (`$0` ablations, s3.2). **E4 GPU:** GO iff MVP core is done by Wed 18:00 and HF has `>= $15`.
- **G2b (before Phase 3):** `paper_vs_ours.json`, `trackio_metrics.json` valid; `logs/INDEX.md` complete; run records complete (s4.1); costs match `modal billing report` within 10% or `$2`.

### 6.5 Phase 3: Build Entries, Artifacts & UI QA (Thu Dec 10 - Fri Dec 11)
1. **E2:** top-level `gr.Workflow` (`gradio` `6.33.0`, `hf_oauth: true`), never inside `gr.Blocks`; bound functions single-output unless ports are declared (gradio.app/guides/workflows); `workflow.json` per s2.2 rule 2.
2. **E5:** static 1-screen HTML/JS (`1440x900`, zero scroll): traces, `c` slider, cue pills, probe bar, "What this does NOT promise". **E3 & E7:** public with cards.
3. **E4 (if GO):** disjoint splits, `harbor run` in `T3`, 3B GRPO on HF Jobs (`$15`); tags `rl-environment`, `harbor`.
4. **T6 & T5b:** Playwright QA (s8); T5b frozen `$0` dry-run + E2 `pip freeze`. The user reviews the final PNGs. Freeze **Fri Dec 11 EOD** (G4).

### 6.6 Phase 4 & 5: Freeze, Scrub, Prose, Launch, Submit (Fri Dec 11 PM - Mon Dec 14 17:29 IST)
1. **Traces (`T8`):** export every agent's trace; delete staging; scan and overlap check -> `MANIFEST.csv`; `REDACTIONS.md` justifies boilerplate hits; sign-off; upload.
2. **`T7`, prose & media:** `paper_vs_ours.json == trackio_metrics.json == README == REPORT == figures`. The user writes takeaways and "Why"; agents supply evidence bullets only. GIFs, then the MP4 if time allows.
3. **T9 & T10:** logged-out checks (s8). Submit Sat Dec 12; save receipts; re-run `T9` Dec 13; re-submit after edits before the deadline.

---

## 7. Per-Pool Budget Ledger & Hard Stops

**Rates.** H100 `$4.29/h`, A100-80GB `$2.69/h` (caps; live `modal billing rates`: `$3.95/h`, `$2.50/h`). HF `a100-large` `$2.50/h` (docs/02 line 197). Lor `lor compute` jobs bill whole nodes, `lor vm` GPU VMs bill per GPU until deleted (Lor docs, Compute > Cost); prices are not in the docs (`$4/GPU-h`, 8x H100 = `$32/h`, is a competitor report, docs/02 line 609), so S0 reads them first. Caps are enforced by the per-run ledger (s3.1); every Lor cap is all-in (compute + agent tokens). Modal also bills CPU and memory: gates compare `modal billing report` with the ledger and re-set caps if the gap exceeds `$2`.

**Modal core (fixed at G0):**
- **W1 gates + seed 0 and seed 1 C-GRPO arms + Lane M:** gates `$14.52` (T1 `$6.50`, T1b `$1.00`, T4-A `$1.51`, T4-B `$1.51`, T4-kill `$2.00`, T5a `$1.99`, canary `$0.01`) + C-GRPO arms `$20.00` x 2 with `$7.50` evals x 2 + Lane M `$10.00` = **`$79.52`** of `$130`.
- **W2 LYNX gates + minimal + seed 1 G=32 arm:** gates `$10.51` (T2 `$3.50`, T4-L `$1.00`, T5a-L `$1.00`, cap-matched DEER `$5.00`, canary `$0.01`) + minimal `$40.00` + T1-W `$1.51` + G=32 arm `$60.00` with `$7.50` eval = **`$119.52`** of `$130`.
- **W3 seed 0 G=32 arm + LYNX full-rest:** T1-W `$1.51` + `$67.50` + T1-W `$1.51` + `$59.00` = **`$129.52`** of `$130`; full-rest launches only if W3's balance covers the G=32 arm's remaining `1.1 x` projection plus `$59`.
- **W4 packed seeds 2-7:** 6 x `$21.00` + T1-W `$1.51` = **`$127.51`** of `$130`.
- **Modal planned total `$456.07` of `$520.00`** (four accounts). Unplanned headroom: W1 `$50.48`, W2 `$10.48`, W3 `$0.48`, W4 `$2.49`.

**Residual rows (fixed placement, no pooled residual).** Each row is funded by its own workspace, not a shared balance: it starts only if that workspace's T1-W is green and its arm plus eval fits the workspace's measured balance. If a workspace cannot hold its rows, cut in this order: `W4` seeds (last first), then LYNX full-rest, then Seed 1 full.
- **Overrun menu (an arm's `1.1 x` projection above its cap), in order:** (i) the cap becomes the `1.1 x` projection, at most `1.25x` (G=32 `$75`, C-GRPO `$25`), netted from its own workspace's headroom; where that is short, the workspace's stretch rows yield first (W3: full-rest; W2: Seed 1 G=32; W4: last seeds) (logged); (ii) above `1.25x`, or if the workspace cannot hold it, the user chooses fewer steps (labelled scale deviation) or `INCONCLUSIVE`.
- **Lane M (stretch 7):** `$10.00` inside W1's `$130`; built only if W1's gates and seed 1 C-GRPO arm are green.

Only shards may split across workspaces (disclosed); an arm and its eval stay in one workspace.

| Pool / account | Sink (workload) | Hard cap | Expected | Trigger |
|---|---|---:|---:|---|
| Modal W1 | Gates, seed 0 and seed 1 C-GRPO arms, Lane M | $130.00 | ~$70-85 | Ledger caps; overrun menu |
| Modal W2 | LYNX gates + minimal, seed 1 G=32 arm | $130.00 | ~$100-120 | Ledger caps |
| Modal W3 | Seed 0 G=32 arm, LYNX full-rest | $130.00 | ~$105-127 | Ledger caps; full-rest only if its T1-W is green |
| Modal W4 (new account) | C-GRPO seeds 2-7, C-GRPO arm + greedy eval | $130.00 | ~$100-127 | Per-seed cap; T1-W |
| **Modal total** | | **$520.00** | ~$300-400 | Four accounts |
| HF priority 1 | E-ML rerun + 2 ML Intern triage sessions | $7.00 | ~$4 | s6.4 step 5 |
| HF priority 2 | E4 3B GRPO (`a100-large`, 6 GPU-h) | $15.00 | $5-12 | GO Wed 18:00 |
| **HF subtotal** | | **$22.00** | | Lane L dropped; leftover listed at closing |
| Maritime | M-audit judge (300 answers) | $5.00 | ~$1 | s6.4 step 6 |
| Maritime | E4 hosting if box test passes; else LLM baselines and judges | $30.00 | $10-25 | G0 (c); E4 GO |
| Maritime | E4 anti-hack judge re-runs | $10.00 | $0-10 | L4 flags a hack |
| **Maritime subtotal** | | **$45.00** | | One `$50` account |
| Lor (one account, `$100`) | S0 smoke $1; L1 seed-0 audit $8; L2 blind LYNX re-implementation from saved data $12; L5 E5 draft $5; tokens reserve $30 | $56.00 | ~$30-56 | Parallel build |
| Lor (same account) | L3 falsification probes (from saved outputs) $15, only if FALSIFIED; contingency $25 (approval) | $40.00 | $0-40 | Triggers |
| **Lor total** | | **$96.00** | | `$100` account; `$4` unallocated |

- **Closing check (Fri Dec 11):** each workspace is spent, reserved for a named trigger, or listed unused in `REPORT.md`.

**Hard stops:** (1) G0 checklist (a)-(i) logged; spend limits and workspace budgets set; `$0` canaries; `modal billing report` before and after each job. (2) Each run stops at its ledger cap across all attempts; a restart without a passing T4 resume exits `INCONCLUSIVE`; eval rungs `<= $18.00` per arm (re-capped Dec 9, user-approved). (3) Residual rows only in their own workspace, after T1-W, and per the overrun menu. (4) E4 GPU only if an HF account has `>= $15` and MVP core is done. (5) LYNX cutoffs (s6.3). (6) Lor sessions only with a named cap and recorded price; GPU only as a `lor compute` job with an estimated runtime (never a GPU instance, which bills until expiry); no 8x node. (7) Lane M ledger kill switch at `$10.00`, persisted through judging.

---

## 8. Test Plan Summary (`T1-T10`, `T1-W`)

| Test | What it proves | Gate | Pass criterion |
|---|---|---|---|
| **T1** | C-GRPO `H100!` 20-step + 50 x 32 eval + base; seconds per batch; model load time | **G1-C** | H100 shown; exit 0; `<= $6.50`; base `52.2%`/`89.5%` `[UNVERIFIED]` or flagged; JSON pins = pre-reg |
| **T1b** | G=32 5-step timing probe | **G1-C** | exit 0; `<= $1.00`; G=32 projection fits `$60` |
| **T1-W** | Target workspace ready: profile, image, Volume, secret, 1-step smoke, canary | **before a workspace's first row per image** | all exit 0; `$0` out-of-pocket; `<= $1.51` |
| **T2** | LYNX `A100-80GB` 5-stage + base CoT + 20 DEER; throughput for the full-rest projection | **G1-L** | exit 0; `<= $3.50`; base CoT `>= 55%`; `>0` cues; 20 DEER per arm; JSON pins = pre-reg |
| **T3** | Verifier (`oracle`, `nop`, `\boxed{}`, `-1`, `harbor run`); `verdict.py` boundaries (16, -3.0, `50/60%`, `10 pp`, `3.0`, `0`); ledger arithmetic; LYNX exit-rule quantile on synthetic logits (order statistic, ties, `k > m0` never exits) | **G1-C, G1-L, G3 (builds done)** | all pass; 0 `ruff` |
| **T4** | C-GRPO A/B, 10 steps, `recalibrate_every=4`, checkpoint every 5; **T4-kill:** same, killed at step 6, same-input restart, compared at step 10 with T4-A; LYNX replay (20) | **G2** | A/B `<= 1e-4` (else drop claim); T4-kill = T4-A on LoRA (`<= 1e-4`), loss, thresholds, rollout count (step 6 once), ledger continuous; without determinism: restored LoRA, AdamW, thresholds, counters, RNG bit-exact vs checkpoint, loss in A/B spread; `>= 19/20` |
| **T5a / T5b** | **T5a:** fresh clone, clean venv, env `t5-clean`: `$0` dry-run and `--stage all --smoke --confirm-gpu-cost`. **T5b:** `$0` dry-run + E2 `pip freeze` | **G2, G3** | exit 0; no secrets; LFS ok; freeze matches |
| **T6** | Playwright `1440x900`/`375x812`: HTTP 200; logged-out `E2`; kill switch + restart; `E5` zero-scroll; 0 console errors, clipped text or horizontal scroll | **G4** | all pass; user PNG sign-off |
| **T7** | `test_verdict.py`; `rg` numeric check; CLI flags (s4.4); `config.py` defaults; reward returns only `{1, 0, -1}`; results-JSON protocol fields equal the pre-reg (s3.1, s3.2); judge `--smoke` path under 10 h in both READMEs (docs/13 R-JDG-01) | **G4** | 0 mismatches |
| **T8** | gitleaks, denylist, email over Spaces and traces; overlap vs upstream `e62c6c2` (shared line `>= 40` non-whitespace chars or `>= 12` tokens fails unless justified in `REDACTIONS.md`); trailer check before every push; em dash; `ruff` | **G0, G3, G4** | 0 unjustified hits; 0 `Co-Authored-By` |
| **T9** | `HfApi(token=False)`, 429 backoff (persistent 429 = "not checked") | **G4** | every URL HTTP 200, `private==False` |
| **T10** | Form dry-run, checklist, submit | **G5** | 0 flags; receipts before Dec 13 23:59 AoE |

---

## 9. Edge Cases

Covered by the s3.1 ledger and attempt marker, s6.4 billing checks, s7 hard stops and s8 tests.

---

## 10. Demo, Submission Runbook & Open Questions

- **Landing pages:** verdict badge ("against the card's falsification thresholds"; `P2` minimal-only: "at reduced probe scale"), magnitude line, GIF, figure, Paper-vs-Ours, `$0` dry-run, `$/verdict`, pre-reg commit links, human "Why"/"Takeaway", and `logs/INDEX.md` links.
- **Launch (docs/12 Decision 7):** Sat Dec 12 on X, HF Blog and Discord, written and posted by the user. Community choice `[INFERRED]` = Space likes (docs/10 s3).
- **Pre-submit:** s8 gates pass; MIT licences intact. `REPORT.md` discloses every s3 deviation (binary-reward patch, eval `T=1.0` patch, training `T=0.7/top_p=0.9`, 25 events, LYNX paper-side pins, DEER settings, primary cap-matched arm and answer reserve, prompt and forced-exit patch, exit rule (ours), LYNX reduced probe scale (35%, no MATH-500), k-bar window, seed-conditional CI), the workspace split, non-Modal runs, residual rule, preemptions and provenance.
- **Submit TWICE:**
  - **Sub 1 (`E1`):** verdict; human takeaway; Agents (`ML Intern`, `Claude Code`, `agy`, `Lor` if public); Modal `YES`; trace URL; `Open artifact: E3`, `Best workflow app: E2` (if built), `RL environment: E4` (if GO), `Best falsification: E6-C` (if FALSIFIED).
  - **Sub 2 (`P2`):** verdict (`c*`); takeaway; same Agents; Modal `YES`; trace URL; `Best explainer: E5`, `Open artifact: E7` (if built), `Best falsification: E6` (if FALSIFIED).
  - Save both receipts; re-submit after any edit.
- **Open questions:** (1) form: check daily; dry-run when live (docs/10 s1). If still unpublished Sat Dec 12 18:00, ask in the Discord where to submit (logistics only), keep T9 green, re-check every 6 h until Dec 14 17:00; record any MCP route. (2) Trace format: G0 (i). (3) Competing repros: re-check the Hub Dec 11 and 12. (4) **User decision:** launch `E5` alone on Dec 10 once its T6 passes (more days of likes), an exception to docs/12 Decision 7; default Dec 12.

---

## 11. Dec 9 Re-plan Addendum (supersedes s7 per-workspace arithmetic where they conflict)
- **Measured costs (logs/INDEX.md):** C-GRPO 300 steps + 6 calibrations ~$26-43; G=32 300 steps ~$23-37; eval rung (a) ~$14-22 per arm; LYNX T2 smoke $0.66.
- **Per seed caps:** C-GRPO $45 + G=32 $40 + 2 x eval $18 = $121 (expected ~$80).
- **Placement while W1 has no card:** Seed 0 C-GRPO arm + eval on W2 (with LYNX minimal, $40); Seed 0 G=32 arm + eval on W3. Seed 1 and packed seeds go to W1 (after a card) and W4 (Dec 9). An arm and its eval stay in one workspace.
- **Gates done:** T1, T1b (W3), T2 (W2), T4-kill resume (W3), calib16 timing. T4 A/B determinism dropped (diverges from step 2). T4-L re-designed (teacher-forced on saved ids).
