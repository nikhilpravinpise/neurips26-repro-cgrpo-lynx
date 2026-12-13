# Plan Review 25 (Opus, independent external validator)

**Target:** `docs/PLAN.md` v24 (40,926 B, under the ~40 KB cap). **Date:** 2026-12-06 ~00:40 IST.
**Ground truth:** `docs/sources/org-card-plaintext.md` (v20); docs/00 s0, docs/08, docs/09, docs/10, docs/13; primary sources fetched where in doubt (list at the end).
**Fixed user decisions respected:** all credits usable now, Modal as primary compute, maximum parallelism, ~40 KB cap. None of these is scored down.

Overall: v24 is a mature plan. Budget arithmetic adds up, the preemption ledger closes review-24's biggest hole, and the dates and rules are right. Three problems keep it from a bet:
- the C-GRPO launch gate is coupled to the LYNX smoke test, which contradicts the plan's own critical-path rule;
- both pre-registrations leave verdict-changing protocol choices unpinned;
- the resume gate cannot detect a wrong resume of conformal state.

---

## 1. Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 8 | Every org-card Space item (code, env, results, logs incl. failed, verdict, trace) has an owner; human prose is reserved; both submissions carry a build entry; non-Modal runs are labelled. There is no fallback if the form never opens. |
| b | Factual correctness | 7 | Dates, weekdays, deadline conversion, pins and CLI flags all check out (s4 below). False citation: "trackio==0.46.0 (matches upstream requirements.txt)". The power figures are labelled "single-sample binomial SE" but actually use a paired SE of ~1.53 pp. The Lor `$32/h` node rate comes only from a competitor's report. |
| c | Completeness end to end | 7 | Setup -> gates -> runs -> builds -> traces -> submit -> launch is all present. The LYNX and C-GRPO pre-registrations miss protocol choices that decide the verdict (M2, M3). |
| d | Feasibility (one person, time, budget) | 6 | Budget fits with margin. But G1 requires T2 (LYNX) green, so a slip in the fresh LYNX re-implementation blocks the 11.7 h critical-path arm (M1). Both runners are written serially by one agent in ~14.5 h. |
| e | Edge cases and exception handling | 6 | Preemption, workspace preflight, spend limits and freeze backstops are handled well. Two branches are missing: a T1/T1b projection above the arm cap leaves C-GRPO residual caps (fixed at G0) stale and has no pre-decided re-scope (M4); T2 failure blocks C-GRPO (M1). |
| f | E2E tests gating each phase | 6 | T1/T2/T1-W/T5a/T8/T9 are good, real-path gates. T4-kill kills at step 5, before the first recalibration (every 50 steps), so it cannot detect a resume that loses thresholds, k-bar counters or optimizer/RNG state (M5). No gate checks eval temperature or `delta` (M2). |
| g | Agent/tool orchestration and trace publication | 8 | Clear matrix, a trace path per agent, a G0 (i) trace-viewer check, ML Intern sessions on both papers, scrub-and-overlap T8. ML Intern stays a minor role in the hackathon's "main focus" agent. |
| h | Compliance with Agents.md | 9 | Zero em dashes (grep count 0); trailer hook plus `attribution.commit` with a scratch test; no CHANGELOG edits; one G0 swarm approval; ledger justified as a concrete blocker. |
| i | Win potential per award | 7 | Zero competition confirmed (s4); pre-registered public verdict rules and a `$/verdict` ledger are strong for Best Reproduction on Modal. `E2` is weak: Lane R is a replay and Lane L runs a served base model, not the trained LoRA, which undercuts "runs the paper's method side by side". |
| j | Clarity and actionability | 7 | Names, caps, IDs and dates are concrete. The definition of S, the G1 criteria and the Go/No-Go rule contradict each other (M1). The LYNX settings point at docs/09 s2.5, which lists unresolved gaps, not choices. |

**Overall = min = 6.**

---

## 2. MUST-FIX (plan defects)

1. **s6.1 (definition of S; G1 row "T1, T1b, T2 green"), s8 T2 row (Gate: "G1"), s6.3 Go/No-Go ("C-GRPO never waits on LYNX") - the C-GRPO launch gate depends on LYNX. [PLAN DEFECT]**
   - Problem: S requires both runners to be committed, and G1 requires T2 green. LYNX is a from-paper re-implementation (vLLM rollouts, cue detection, forced exits, hidden-state features, probe, conformal calibration, DEER on a second image). Its first GPU smoke failing is the most likely slip in the plan.
   - Effect: a T2 failure or a late LYNX runner delays the 11.7 h G=32 arm hour for hour, which pushes Seed 0 completion (now ~Mon 05:00) toward the build window. This contradicts s6.3. It also clashes with the fixed max-parallelism decision, since both runners are written serially by one agent (~14.5 h, s1.3 and s4.1).
   - Fix:
     - Split the gates. **S_C / G1-C** = C-GRPO runner committed, G0 passed, T1 and T1b green; it launches Seed 0 and the C-GRPO residual rows. **S_L / G1-L** = LYNX runner committed, T2 green; it launches LYNX minimal, and full-rest if funded (G1-L + 3 h rule).
     - Re-base the s6.1 table rows and the s6.3 LYNX checks (G1 + 9 h, G1 + 33 h) on G1-L.
     - Order the runner work C-GRPO first, so that S_C comes as early as possible. Optionally write the LYNX runner in a parallel subagent once the C-GRPO runner is in review.
     - In s8, set T2's gate to "G1-L".

2. **s3.1 "Scope" and "Eval", s6.2 step 7 (pre-reg list), s8 T7 - C-GRPO protocol pins that change the verdict are missing, and no gate checks them. [PLAN DEFECT]**
   - Problem: `eval_pareto.py` samples Ave@K at `cfg.temperature`, which defaults to 0.7 (docs/08 lines 164-165), but the pre-registered primary metric is `Ave@32 T=1`. The plan never says the eval temperature is forced to 1.0, and T7 checks only CLI flags, config defaults and the reward set, so an Ave@32 at T=0.7 would go unnoticed into the verdict.
   - Same gap for:
     - `--n-rollouts 32` on `run_train_baseline.py` (REPRODUCTION.md uses 16; docs/08 line 163);
     - `delta` (paper "auto"; `auto_delta` defaults to True but `deltas` defaults to `(0.1,)`, docs/08 lines 158-159). Pin it explicitly; it may not currently be wrong.
   - Also: training `temperature=0.7, top_p=0.9` (paper silent) is not in the disclosure list.
   - Fix:
     - Add to the s3.1 Scope: eval sampling `T=1.0` for Ave@32 (patched or flagged; diff published), baseline `--n-rollouts 32`, explicit `delta auto` (`epsilon 0.05`), and training `T=0.7/top_p=0.9` (code value, disclosed).
     - Add all of them to the s6.2 step 7 public pre-reg and to the startup `assert`s.
     - Extend T7 (and the T1 log) to assert the eval temperature, n-rollouts and delta actually used, read from the run's results JSON.

3. **s3.2 "Scope" and "Probe, calibration and DEER settings follow docs/09 s1.2, s2.5-2.6", s6.2 step 7 - the LYNX pre-registration omits choices that decide the verdict. [PLAN DEFECT]**
   - Problem: docs/09 s2.5 is a list of unresolved code-vs-paper gaps, not decisions. Each of these moves the 9.56 pp gap or the savings band (docs/09 s3.7 items 3, 4, 9, 10):
     - conformal population: correct cues only (paper) vs class-conditional (code);
     - exit rule: `1-p <= q` (paper) vs exit only on set `{1}` (code);
     - GSM8K eval temperature `T=0.0` (card) vs 0.6 (README);
     - eval max tokens;
     - prompt style: `zst` vs `ours`;
     - primary grader: `zst` / `strict` / `deer`;
     - activation: GELU vs ReLU.
   - The plan pre-registers only the `c*` rule and the event cap. The public pre-reg is the core of the win thesis, so leaving these open lets a choice be made after the data is in.
   - Fix: in s3.2, add one line that fixes the primary choice for each item: paper side for population, exit rule, `T=0.0` and `13,000` tokens; one named prompt style; `zst` grader as primary. Code-side variants and the other graders become labelled `$0` replay ablations (`falsify_lynx.py --from-saved`). Add the same list to the s6.2 step 7 pre-reg push, and have T3/T7 assert the values in the results JSON.

4. **s7 "Modal residual, decided at G0" and s6.3 step 2 ("stop, re-scope, get user approval") - C-GRPO residual caps are fixed before the cost data exists, and the overrun branch is undefined. [PLAN DEFECT]**
   - Problem: Seed 1 (`$95`) and Rule D (`$27.50` per seed) are fixed at G0, before T1/T1b measure step times. A Seed 0 G=32 projection above `$60` implies the same overrun for Seed 1. Then a Seed 1 row launched at G1 hits its ledger cap mid-run, and the result is a half-trained INCONCLUSIVE paid for in full.
   - The "re-scope" branch on the critical path has no pre-decided options. (LYNX full is already re-capped at G1 from T2; C-GRPO is not.)
   - Fix:
     - Fire the residual rule at G1-C, not G0, using `R = balance - projected Seed 0 cost x 1.1 - LYNX core - reserve`.
     - Re-derive the Seed 1 and Rule D caps as `min(cap, 1.1 x T1/T1b projection)`, and strike any row whose re-derived cost no longer fits.
     - Pre-register the overrun menu in priority order: (i) raise the Seed 0 arm cap from R up to `1.25x` (logged); (ii) if R cannot cover it, keep 300 steps and drop residual rows first; (iii) only then the user chooses fewer steps (labelled scale deviation) or INCONCLUSIVE.

5. **s6.3 G2 / s8 T4 ("kill at step 5 ... resume from checkpoint with the ledger carried over"; pass = "ledger total continuous across attempts") - the resume gate cannot detect a wrong resume. [PLAN DEFECT]**
   - Problem: `recalibrate_every=50`, so a kill at step 5 never crosses a recalibration. The pass criterion checks only ledger continuity, so a resume that resets the conformal thresholds, the k-bar accumulators, the AdamW state or the RNG streams passes T4. Yet the plan calls T4 resume "reliability-critical for the MVP" (s3.1), and after a real preemption of the 11.7 h arm that silent corruption would flow into the Seed 0 verdict.
   - Fix: in T4-kill smoke mode, set `recalibrate_every=4`, run 10 steps, and kill at step 6, after the first recalibration and the step-5 checkpoint. Pass only if, at step 10, the resumed run matches an uninterrupted T4-A run with the same settings on:
     - LoRA weight hash or max-abs-diff `<= 1e-4` (same tolerance as T4 determinism);
     - loss;
     - calibrated thresholds;
     - cumulative generated-rollout count (each step counted once);
     - and the ledger stays continuous.
   - If determinism is dropped (T4 `> 1e-4`), compare thresholds and counters exactly and loss within a stated tolerance.

---

## 3. SHOULD-FIX

1. **s4.3 "trackio==0.46.0 (matches upstream requirements.txt, docs/08 s2.4)" - false citation.** The upstream `requirements.txt` (docs/08 lines 122-134) has no trackio, only `# optional: wandb>=0.16`. Reword to "added by us (not upstream); resolves with the upstream pins". I checked that `uv pip compile` of the upstream pins plus `trackio==0.46.0` for Py 3.10 / linux resolves to `huggingface-hub==1.33.0`.
2. **s3.1 "Power ... single-sample binomial SE".** The figures (52%/95% at n=1,319; 20%/51% at n=400) reproduce exactly from a paired SE of ~1.53 pp at n=1,319 (1.96 x SE = 3.0 pp), i.e. an assumed within-item correlation of ~0.37. They do not come from `sqrt(p(1-p)/n)`, which gives ~60%/98% and ~23%/59%. State the assumption ("paired SE 1.53 pp, rho ~0.37 assumed").
3. **s7 Lor account A (`$18 + $172 + $10 = $200` exactly) and s6.3 step 6.**
   - The `$32/h` node rate comes from a competitor's report (docs/02 line 609), and G0 (d) records only the `1x L4` price.
   - The node-h gate hard-codes `$172/$32`.
   - Any token use on account A (the G0 `lor` throwaways, s6.2 step 8) breaks the zero-margin plan.
   - Fix: G0 (d) records the `8x H100` rate; run the `lor` throwaways on account B or C; node-h cap = `(A balance after LT1 - $10) / measured rate`.
4. **s10 Open question (1), submission form.** There is no fallback if the form is still unpublished on Sat Dec 12. Add: on Dec 12 18:00 IST, if no form, post in the Discord asking for the channel (this is a logistics question, not eligibility), keep T9 green, and re-check every 6 h until Dec 14 17:00 IST. The form is also an MCP server (org card), so record that route if it appears.
5. **s3.3 `E2` win potential.** The org card asks for a workflow that "runs the paper's method side by side with earlier work on the same input". Lane L runs a served base model with a Seed 0 threshold, not the trained C-GRPO LoRA. Consider a Lane M instead: a Modal web endpoint (vLLM multi-LoRA, scale-to-zero, ledger-capped from R) that serves the C-GRPO LoRA and the static G=32 LoRA side by side on a typed GSM8K question, called from a `gr.Workflow` bound function. It is a truer side-by-side, and it adds visible Modal use for the Modal award. Gate it like G3.
6. **s6.2 G0 (f) "trackio export --help" has no fail branch.** Make the runner-written per-step metrics JSON the source of truth, and treat Trackio as the dashboard. If `trackio export` is missing, `trackio_metrics.json` is produced from the runner JSON, and T7 still compares.
7. **s3.3 / s2.2 rule 2 "`workflow.json` comes from the canvas".** The Gradio Workflows guide says `workflow.json` is auto-created by the canvas and "you can also use a coding agent to write or edit this file". It is not a pure generated artifact, so the ban on agent edits is stricter than needed and may slow `E2`. Say "canvas-created, edits allowed and re-validated in the canvas".
8. **s1.1 / s5 ML Intern role.** ML Intern is the stated "main focus" of the hackathon but here does only triage and E-ML. Give it one visible, cheap artifact per paper in the traces, for example the LYNX `$0` grader-ablation replay or the C-GRPO `falsify_*.py --from-saved` probe run on `cpu-basic`, so each trace dataset shows substantive ML Intern work.

---

## 4. Implementation notes (caught by a named gate or harmless; not must-fix)

- `modal billing report` reports "full intervals only" (CLI help). The `$0.01` canary in G0 (a) must be read after the hourly interval closes (`--resolution h`), or it shows nothing.
- Ledger flush: Modal Volumes background-commit "every few seconds" and do a "final snapshot and commit ... on container shutdown" (guide/volumes). Preemption is "graceful", but call `vol.commit()` after each ledger write anyway. T4-kill exercises this path.
- Modal function timeout range is 1 s to 24 h (guide/timeouts), so the 11.7 h arm with a 1.2-1.5x per-attempt backstop fits.
- `hf repos create` has both `--no-private` and `--public`. `--no-private` works; `--public` is the explicit form. T9 verifies `private==False` anyway.
- The C-GRPO and G=32 evals do identical work but have different GPU-h budgets (1.25 vs 1.67); the difference is shard load overhead. T1 fixes the rung, so this is harmless.
- `E-ML` agreement "within 1 pp" across A100 (HF Jobs) and H100 (Modal) greedy decoding is plausible but can be disturbed by batch padding. Fix the batch size and padding side in the E-ML instructions.

---

## 5. Facts verified (source)

| Claim in PLAN.md | Result | Source |
|---|---|---|
| Deadline Dec 13 23:59 AoE = Dec 14 17:29 IST; Dec 6 Sun, Dec 11 Fri, Dec 12 Sat, Dec 14 Mon | Correct | org card; computed weekday |
| Space items, form fields, human takeaway, "including runs that failed", RL env tags `rl-environment` + `harbor`, workflow "pinned requirements" | Correct | org card |
| H100 `$0.001192/s`, A100-80GB `$0.000747/s` on the pricing page | Correct (verbatim) | modal.com/pricing |
| Live `modal billing rates`: H100 `$3.95/h`, A100-80GB `$2.50/h` | Correct; caps use the higher page rate | `modal billing rates` (run locally) |
| Starter "250 containers + 10 GPU concurrency" | Plausible; summary only, not seen verbatim (page truncated) | modal.com/pricing (summarized) |
| "All Modal Functions are subject to preemption"; restart "on the same input"; `nonpreemptible` "not supported for GPU Functions" | Correct | modal.com/docs/guide/preemption |
| Timeout "per execution attempt" | Correct; range 1 s-24 h | modal.com/docs/guide/timeouts |
| Spend limit stops workloads that would incur out-of-pocket charges | Correct; it does not cap credit burn (ledger needed) | modal.com/docs/guide/budgets |
| `H100!` avoids H200 auto-upgrade | Correct | modal.com/docs/guide/gpu |
| `modal billing report/rates`, `modal app logs --timestamps -f` | Exist | modal 1.5.5 CLI help |
| `hf repos create --type --sdk --no-private`, `hf upload <repo> <path> . --type space` | Exist | hf 2.2.0 CLI help |
| `gradio 6.33.0`, `trackio 0.46.0`, `harbor 0.28.0` (Py `>=3.12`), `vllm 0.34.0` (`torch==2.14.0`, `transformers>=5.16.1,<5.23`), `vllm 0.6.1` (`torch==2.4.0`), `transformers 5.1.0` | All exist; pins match PyPI metadata | pypi.org JSON |
| C-GRPO upstream pins + trackio resolve on Py 3.10 | Resolves (`huggingface-hub==1.33.0`) | `uv pip compile` (scratch) |
| `trackio` in upstream `requirements.txt` | **False** (should-fix 1) | docs/08 lines 122-134 |
| `gr.Workflow` top-level only, `workflow.json` auto-created, `bind=` functions | Correct | Gradio guide 18_workflows (Context7) |
| Claim card numbers (C-GRPO 10.4/32, 57.2/54.8, 3.8/11.7 H100-h; LYNX 78.70/69.14/75.97 at c=0.90) | Match the dossiers | docs/08 lines 33-63; docs/09 lines 19-72 |
| Budget arithmetic: W1 `$13.20 + $95 = $108.20`; W2 `$5.51 + $40 = $45.51`; core `$153.71`; GPU-h x rate within each cap; Rule D `2 x $27.50 = $55`; speedup `36.3 h` vs `13.4 h` | All add up | PLAN s6.1, s7 (recomputed) |
| Power figures | Reproduce only with a paired SE of ~1.53 pp, not the stated SE (should-fix 2) | recomputed |
| Em dash in PLAN.md | 0 occurrences (also 0 en dashes) | grep |
| No competing reproduction on the Hub | Confirmed: `arxiv:2512.05325` finds only `farukakgul/LYNX` and two unrelated GGUFs; "cgrpo" hits are unrelated (CGRPO-VL, GanitLLM); no Spaces for either ID | `huggingface_hub` search, Dec 6 |

SCORE: 6/10
