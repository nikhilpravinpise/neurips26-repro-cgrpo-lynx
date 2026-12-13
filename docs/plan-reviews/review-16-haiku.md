# External validator review 16: docs/PLAN.md (v15)

**Target:** `docs/PLAN.md` v15, 38,832 bytes (under the 40 KB cap, which is 40,000 or 40,960 bytes depending on the reading; 0 em dashes, 0 en dashes).
**Ground truth:** `docs/sources/org-card-plaintext.md` (v20, 4 Dec 2026).
**Read this pass:** PLAN.md in full; org card in full; review-15; docs/08 (L49, L63, L69, L176, L249, L276, L286 and s3.7); docs/09 s3.4; docs/13 (T2, T3, T5, T6 opening lines); docs/11 (L24-30, L55-124, L367-400); docs/10 L107 and L138; docs/02 L69; LYNX claim card in `docs/sources/claimlist-llm-candidates.jsonl`.
**Not re-read this pass:** docs/13 T1, T4 and T7-T10 in full; the rest of docs/11. Review-15 items carried over without re-checking are marked "(review-15)".
**Primary sources checked this pass:** `modal billing rates` (local CLI, 2026-12-05); `modal run --help`, `modal environment --help`, `hf repos create --help`; `trackio sync` docs (Context7 `/gradio-app/trackio`); gradio 6.33.0 wheel (`gradio/workflow.py` defines `class Workflow`); Modal timeout docs (Context7 `/websites/modal`, 1 s to 24 h); DEER requirements at `c9dd19fb` (raw.githubusercontent.com).
**Scratch:** `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan\` (`power16.py`, `lynx_rules.py`, `lynx_rules_t3.py`, gradio wheel in `gradio-wheel\`).
**Classes:** PLAN DEFECT (wrong fact, wrong decision, rule violation, missing phase or gate, broken budget, infeasible schedule). IMPLEMENTATION DETAIL (listed under Implementation notes unless no named gate would catch it before GPU spend).
**Fixed decisions not scored:** all ~$350 Modal credits usable now; both papers on Modal; the 40 KB cap.

---

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 7 | Org-card rules are met: 2 papers, public Hub, Modal tick, a build entry, human prose, one `--stage all` script. Gaps: the E4 RL-environment model-card content is not gated (MF-5), and the C-GRPO "VERIFIED" label is attached to an eval-only CI (MF-1). |
| b | Factual correctness | 5 | Verified correct: Modal rates, timeouts, `gr.Workflow` in gradio 6.33.0, DEER pins, CLI flags. Wrong or unsupported: the "~4 pp training run-to-run SE per docs/08 s3.7" citation (MF-1), the LYNX 3.0 pp floor presented as if from the card (MF-2), the Phase 2 cost sum (MF-3), and the "no Trackio Spaces" line (SF-10). |
| c | Completeness end to end | 6 | Setup, runs, build entries, traces, submission and promotion are present. Missing: T5 prefetch cost in its fresh environment (MF-3), the A100 fallback cost (MF-4), and E4 held-out evidence (MF-5). |
| d | Feasibility (one person, time, budget) | 5 | Core spend fits the pool. The Dec 6-7 window is tight: two runners, two smoke gates, a clean-room LYNX reimplementation, and six user actions in Phase 0. The T1 cap is probably too low (MF-3). |
| e | Edge cases and exception handling | 6 | The risk table and the T4 tolerance are good. The R-CMP-01 A100 fallback breaks the stated stage cap (MF-4), and the eval-cost trigger is not costed (MF-3). |
| f | E2E tests that exercise real paths and gate phases | 5 | T1, T2 (with 20 DEER items, matching docs/13 T2) and T5 (secret-free environment) are real. T3 tests verdict arithmetic, not whether the verdict is valid under run-to-run variance (MF-1), and the LYNX boundary tests check point estimates (MF-2). |
| g | Agent, tool, MCP, skill orchestration and traces | 6 | The matrix is clear and the trace scrub is full-text. ML Intern is limited to triage, while docs/11 L376 assigns it Hub, Space and Trackio scaffolding (SF-1). Three trace pipelines are heavy for one person. |
| h | Compliance with Agents.md | 6 | Plain dashes only, no co-author lines, E2E-first bug-fix rule present (s2.2). Not the simplest direct path: 10 gates, three trace sources, several Hub repos, and optional stretch items (SF-4). |
| i | Win potential (per award, demo, community) | 6 | Strong fit for Best Reproduction on Modal and the build categories. The C-GRPO accuracy rule makes VERIFIED unlikely and INCONCLUSIVE the default, and the workflow lane runs on stored rollouts (SF-6). |
| j | Clarity and actionability | 6 | Commands, flags and gates are concrete. Cost rows do not reconcile (MF-3), the LYNX verdict logic mixes point and CI tests (MF-2), and the Trackio line contradicts itself (SF-10). |

**Overall score = minimum of the ten = 5/10.** The plan has 5 must-fix items. Most are fixable by editing numbers and rules. MF-1 and MF-2 need a user decision on the margins and on the reading of "9.6".

---

## 2. MUST-FIX (all PLAN DEFECT)

**MF-1. Accuracy CI and P(pass | D=0) ignore run-to-run variance; the cited source does not measure it.**
Location: s3.1 L59-60 (`D` definition and `n_seeds` rule), L61-66 (power table, bolded "~81%" and "~99%"), L68-70 (rules).
Problem:
- L59 says the CI "excludes ~4 pp training run-to-run SE per docs/08 s3.7". docs/08 does not measure training variance. Its "SE ~3 pp per run" (docs/08 L69, L286) is the binomial eval SE at n_test = 200-400 (L69: "binomial SE sqrt(p(1-p)/n_test)... 2.5-3.5 pp"). The "~4 pp" at docs/08 L286 is that binomial figure reused for one run of D. Nothing in docs/08 measures between-run variance.
- The table uses eval-only SEs (1.93 / 1.36 pp unpaired; 1.50 / 1.06 pp paired). That is a valid CI for eval sampling only, and the plan calls the VERIFIED accuracy clause a reproduction verdict.
- Recomputed with `power16.py` (normal approximation, `P(pass | D=0) = Phi(-M/SE - 1.96)`, `SE^2 = (1.93^2 + 2*sigma_run^2)/n`, sigma_run is unmeasured):

  | n seeds per arm | sigma_run (pp) | SE(D) | P(pass \| D=0), M=-3 | P(pass \| D=0), M=-5 |
  |---|---|---:|---:|---:|
  | 1 | 0 | 1.93 | 0.34 | 0.74 |
  | 1 | 2 | 3.42 | 0.14 | 0.31 |
  | 2 | 0 | 1.36 | 0.60 | 0.96 |
  | 2 | 2 | 2.42 | 0.24 | 0.54 |
  | 2 | 3 | 3.30 | 0.15 | 0.33 |

  The bolded "~81%" (M=-3, n=2, paired) and "~99%" (M=-5, n=2, paired) hold only at sigma_run = 0 with paired SEs.
- L59 pools eval items across seeds. That shrinks eval noise but not between-run noise. With two runs per arm, a valid run-level 95% CI has 1 degree of freedom (t = 12.71), which makes VERIFIED almost impossible at n=2.
Fix:
1. Replace the L59 citation with: "Between-run (training) variance is unmeasured in this plan. docs/08 s3.7 derives its figure from the binomial eval SE and does not measure it."
2. Replace the table with the one above, adding a sigma_run row (0, 1.5, 2, 3 pp per arm). Label sigma_run = 0 as the assumption behind any bolded number.
3. When n_seeds >= 2, compute the accuracy CI from seed-level D values (t-interval, df = n_seeds - 1), not from pooled eval items. State the consequence: with 2 seeds per arm, VERIFIED is unlikely unless the true gap is clearly above M.
4. Put this to the user in Phase 0 step 5 with two options. (A) Accuracy is reported as a number with an eval-only CI and carries no VERIFIED or FALSIFIED label. Then the overall verdict is INCONCLUSIVE even if the rollout clause is VERIFIED, and the reason text reports the split. Without this guard, a claim whose accuracy half was never tested could be VERIFIED on rollouts alone. (B) Fund at least 3 seeds per arm, with the cost recomputed in s7. Do not choose M until the user has picked A or B.

**MF-2. LYNX verdict rule mixes point and CI tests, and its 3.0 pp floor is not from the card.**
Location: s3.2 L76-79 (tolerance and `c = 0.90` wording), L82 (partition); s8 T3 boundary list (L237).
Problem:
- The LYNX claim card (`docs/sources/claimlist-llm-candidates.jsonl`, id 2512.05325) gives claim text only: LYNX 78.70% vs DEER 69.14% vs CoT 75.97%, "about 9.6 points more accurate than DEER". It has no falsification or tolerance clause. The 3.0 pp tolerance and the band [6.56, 12.56] are plan choices and must be labelled as such.
- VERIFIED tests the point estimate (|g_deer - 9.56| <= 3.0, with `L_deer > 0`). FALSIFIED tests the CI bound (U_deer < 3.0). C-GRPO's accuracy rule tests the lower bound for VERIFIED. The two papers use different logic.
- Consequence: a precise result at g = 5.0 pp (CI about +-0.4) gets no verdict except INCONCLUSIVE. The band rejects it and the falsification floor does not fire. The plan also does not say whether "9.6" is a floor (LYNX beats DEER by at least t) or a band (LYNX beats DEER by about 9.6).
- Simulation [INFERRED; the plan states no SE for the paired LYNX-minus-DEER gap, so I assumed 1.2 or 1.5 pp; scratch `lynx_rules.py`, `lynx_rules_t3.py`]:
  - P(VERIFIED | paper truth) is 0.97 / 0.90 under the current rule.
  - P(VERIFIED | paper truth) is 0.00 / 0.13 under the containment rule in my first draft of this review. Do not use that rule.
  - P(VERIFIED | paper truth) is 0.98 / 0.94 under a CI lower-bound rule with t = 3.0 pp.
  - P(FALSIFIED | LYNX = DEER) is 0.71 / 0.52 under the lower-bound rule.
Fix: Use CI bounds for both verdicts, mirroring C-GRPO:
- VERIFIED iff L_deer > t AND 0 < g_cot <= 5.73. CoT is a point band here. A CoT CI-lower-bound variant lowers power and was not simulated.
- FALSIFIED iff U_deer < t OR U_cot < 0.
- INCONCLUSIVE otherwise, including when any baseline run fails.
- Set t = 3.0 pp, the plan's existing falsification cut. Label it "plan choice, not from the card". Ask the user to confirm the floor-or-band reading. Under the floor reading, a precise 5.0 pp result is VERIFIED (LYNX beats DEER by at least 3 pp). Under the band reading it is not.
- Rewrite the T3 boundary cases (s8 L237) as tests at L_deer = t and U_deer = t, not at the point values 6.56, 12.56, 5.73.

**MF-3. Budget rows do not reconcile: T1 cap, T5 costs, and the Phase 2 sum.**
Location: s7 table L207-208 (G0 + prefetch + T1 + T4 row, `$6.00` cap, `~$4.31`), L209 (300-step extrapolation), L210 (T5 C-GRPO `$5`, `~$3.50-4.00`), L214 (T5 LYNX `$2`, `~$1.25-1.75`); s6 Phase 2 cost line L180 (`~$104-$129`).
Problem:
- (a) The `~$4.31` in the G0/T1/T4 row is roughly the 20-step training cost alone. If T1 runs both arms, as the 300-step run does, 15.5 H100-h x 20/300 x $3.95 = $4.08. The 50-item x 32-sample eval probe at 256 and 512 tokens is not costed. docs/08 L249 gives "about $10-25" for eval at n_eval 200-400, K_max 32, both arms, marked [INFERRED] and unmeasured. Scaled to 50 items, that is about $1.3-6.3 before the 512-token run. So T1 plausibly costs $5-10, above its own $6 cap. This is [INFERRED] from docs/08 L249 and the plan's rates.
- (b) T5 repeats T1 or T2 in a fresh Modal environment. Lookups are environment-scoped (`modal environment --help`: "any lookups performed from an app in an environment will by default look for entities in the same environment"), so T5 needs its own model prefetch. Its stated costs ($3.50-4.00 and $1.25-1.75) are below the T1 and T2 estimates, which cannot be right for a repeat that also prefetches.
- (c) Phase 2 `~$104-$129` is `$72-84` (C-GRPO) plus `$29-45` (LYNX), which sums to `$101-129`.
Fix:
- Split the G0/T1/T4 row into separate rows. State T1's arm count. Give T1 a cap of at least $10 with the 50-item eval probe costed on its own line, or cut the probe to a size the cap can absorb.
- Cost T5 as full T1 (or T2) cost plus prefetch in the fresh environment, and set its cap accordingly.
- Correct the Phase 2 lower bound to $101, or show the missing $3.
- Recompute the core total and the stretch rows. The $145 core cap moves if T1 grows.

**MF-4. The R-CMP-01 fallback (A100-80GB, split arms) breaks the stated C-GRPO stage cap.**
Location: s9 R-CMP-01 row L254; stage cap L209 (`$84`); timeouts L168 (`21600` smoke, `64800` main).
Problem: The "A100-80GB roughly 2x slower than H100" figure is an assumption carried from review-15 SF-4 [INFERRED]. The plan itself does not state it. Under it, the fallback arms are about 7.6 A100-h for C-GRPO and about 23.4 A100-h for G=32. At $2.50/h that is about $77.5 for GPU alone, before eval (up to $15) and CPU (about $7). The total is about $100, above the $84 cap. The G=32 arm also sits about 0.6 h under the 24 h timeout (86400 s, the Modal maximum, verified).
Fix: Either (a) remove the A100 fallback and use bare `H100` with disclosure, which the plan already lists as an alternative, or (b) keep A100 but add its cost and timeout margin to s7, raise the stage cap, and make the fallback conditional on user approval of the new cap. Do not leave the fallback costed under the H100 cap.

**MF-5. The E4 RL-environment entry, if submitted, lacks the model-card evidence the org card requires.**
Location: s1.1 L24 (E4 description: "4 anti-hack audits"); s4.2 L122 (E4 row); s6 Phase 3 step 4 L187; s8 (no E4 gate).
Problem: The org card (What each entry needs, RL environment) requires a public Hub model post-trained on the environment, and its model card must show "base vs. trained reward on held-out tasks and how you checked for reward hacking". The plan has a 3B GRPO run (100 steps), an environment layout that mirrors the Hub example (layout verified in review-15, not re-checked here), and anti-hack audits. It has no held-out base-vs-trained reward table and no gate that checks the model card contains one.
Fix: Add to s4.2 (E4 row) and s8 a gate: "held-out base vs trained reward table (n held-out tasks, pass rate, CI) and anti-hack audit results in the model card; T3 covers the verifier." If E4 is not submitted, say so in s1.1 and drop the row. This is a PLAN DEFECT only while E4 is in scope.

---

## 3. SHOULD-FIX

**SF-1. ML Intern is nominal in the matrix, though the org card calls it the main focus.** s5 L148 gives ML Intern only "paper triage & config.py check". The org card says "ML Intern is the main focus of the hackathon". docs/11 L376 assigns it "paper triage & initial Hub/Space/Trackio scaffolding". Reconcile the two and say which role the plan uses. Either give ML Intern a real reproduction stage for one paper, or state in `REPORT.md` why it is triage-only. Judges may read the trace.

**SF-2. The C-GRPO rollout definitions are not tied to the card.** The card's 10.4 is the paper's "consumed" count (docs/08 L176, L276). The plan makes "generated" primary and applies the 16 threshold to it. The 12.4 cut for "VERIFIED-strong" (L68) is not derived anywhere (10.4 x 1.19 is not stated). The "-strong" and "-weak" labels are not in the card. Fix: state which count the claim is matched to, justify 12.4 or drop it, and state that the verdict uses the same count in the form.

**SF-3. Two verdict labels in one form field.** The form takes one verdict per paper (org card: "Verdict | Verified, falsified or inconclusive, with a short reason"). The plan submits "inconclusive" with reason "rollouts VERIFIED, accuracy INCONCLUSIVE" (s10.2 L282). That is allowed, but judges may read it as weak. Put the rollout result first in the reason text and in `REPORT.md`.

**SF-4. Schedule and simplicity.** Phase 0 (Dec 5 to Dec 6 AM) has six user actions, and Phase 1 (to Dec 7 AM) has two runners, four gates, the LYNX clean-room reimplementation and an agy review. There is no spare day before Seed 0 launches on Dec 7. Agents.md rule 4 asks for the simplest direct path. Decide now which Phase 1 gates are mandatory (T1, T2, T4) and which are optional. Trim the trace pipelines to one command that scrubs and uploads. docs/11 L389-397 describes a similar per-agent pipeline, so the trim is a plan decision, not a rule.

**SF-5. Public Space timing is still a user decision.** Making Spaces public Dec 5-6 announces both papers before the Dec 9-10 posts (review-15 SF-12). The org card requires public Spaces at submission, not earlier. Keep it as a user decision in Phase 0 step 5, and state the default if the user does not answer.

**SF-6. The workflow lane runs on stored rollouts.** E2 (s1.1 L20) computes `q`, `k` and coverage from 200 stored reward vectors. The org card asks for "runs the paper's method side by side with earlier work on the same input". The stored-vector design is defensible, but say so in the Space README and in the human "why" section (the user writes it), and state the live limit.

**SF-7. Falsification is gated out of the core build.** E6 (Lor, $1,000) runs only if F1-F3 hit FALSIFIED (s6 Phase 2 step 3). The org card's falsification category requires "a reproduction with a falsified verdict", so the gate is correct. The only ask is to state in s6 which F-tests run regardless of outcome, so that a non-falsified audit is still reported in `REPORT.md`.

**SF-8. LYNX cost citation includes items the plan drops.** s7 L213 cites docs/09 s3.4 "12-18 A100-h". That total includes MATH-500 (docs/09 L250) and ablations (L251), which the plan treats as optional or out of scope. The in-scope sum from docs/09 is about 8.5-14 h, or $21-35 at $2.50 [INFERRED]. The $45 cap is still conservative, so this is a citation fix, not a budget fix.

**SF-9. The T2 cost cap disagrees with docs/13.** docs/13 T2 (pass criterion) says "cost <= `$2` `[INFERRED]`". The plan uses `<= $3` (s6 Phase 1 step 3, s7 L212, s8 T2). Pick one and cite it. The plan's $3 gives more headroom, but then docs/13 should be updated.

**SF-10. The Trackio line contradicts itself.** s4.2 L110 says "Use local `trackio` + `trackio sync` (no Trackio Spaces)". Per Context7 on `/gradio-app/trackio` (`cli_commands.md`, `deploy_embed.md`), `trackio sync` uploads a local project to a Hugging Face Space: Gradio by default, or static (reads an HF Bucket, public snapshot only, no private). The T7 gate can still diff against a local dashboard without any Space, so this is not a broken gate. The defect is the self-contradiction. Fix: delete "`trackio sync`" from s4.2 and say "local Trackio logs, exported to `results/*.json`". If a published dashboard is wanted, name one static Trackio Space in the s4.2 table and count it in the Space list and the T9 check. The org card does not require Trackio.

---

## 4. Implementation notes (not must-fix; a named gate catches each, or it is a $0 check)

- `modal run --detach --profile` and `-e/--env` exist (`modal run --help`, verified). `modal environment --help` confirms per-environment Secrets and lookups.
- `hf repos create --type space --sdk ... --private/--no-private` exists, and `--sdk` is required for Spaces (`hf repos create --help`, verified).
- `gr.Workflow` is a real class in gradio 6.33.0 (`gradio/workflow.py` in the downloaded wheel). The plan's pin `gradio[oauth,mcp]==6.33.0` matches the wheel's extras. ML Intern's own `create_workflow` pins 6.30.0 (docs/02 L69); the plan's pin is fine.
- Modal function timeout ranges from 1 s to 24 h (verified). The plan's 64800 s main run is inside the limit.
- DEER pins at `c9dd19fb` are `vllm<=0.6.1`, `sympy==1.12`, `antlr4-python3-runtime==4.11.1`, `latex2sympy2==1.9.1`, plus `flash_attn` (fetched). The plan isolates DEER in its own `deer_image` (s4.1), which resolves the conflict.
- `trackio[gpu,mcp]==0.46.0` extras and `ruff==0.9.3`: from review-15 (review-15). trackio is not installed locally, so not re-checked.
- Modal `--tail 1000000` line limit: unverified; T1 counts lines, which covers it.

---

## 5. Verified facts (what I checked and what I found)

- **Org card (v20):** deadline Dec 13 23:59 AoE; form "Opens Dec 5"; 5 papers per person; solo allowed; "No build entry, no award"; Best Reproduction on Modal $5,000 Modal, with the "experiments run on Modal" tick; workflow, explainer, open artifact and community each $1,000 Modal; falsification $1,000 Lor; RL environment $1,000 Maritime; Harbor or OpenEnv format with tags `rl-environment` plus `harbor` or `openenv`; the RL-env model card must show base vs trained reward on held-out tasks (quoted).
- **Deadline arithmetic:** Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST. Correct at s0 L8 and s2.1 L38.
- **Modal rates (`modal billing rates`, local, 2026-12-05):** H100 $3.95/h; A100 80GB $2.50/h; CPU $0.0473/core-h; memory $0.008/GiB-h. The plan's s7 rates match.
- **Modal timeouts:** 1 s to 24 h (Modal docs via Context7).
- **Modal CLI:** `--detach`, `--profile`, `-e/--env` exist. Environment lookups are per environment (`modal environment --help`).
- **hf CLI:** `hf repos create --type --sdk --private/--no-private` exists; `--sdk` required for Spaces.
- **trackio sync:** uploads to a HF Space (Gradio by default, or static reading an HF Bucket, public snapshot only, no private). Contradicts "no Trackio Spaces" (SF-10).
- **gradio 6.33.0:** `gradio/workflow.py` defines `class Workflow`; extras `mcp` and `oauth` exist (wheel inspected). Workflow must be top-level, not inside `gr.Blocks` (gradio guides via Context7). The plan's "never convert to `gr.Blocks`" is correct.
- **DEER requirements at `c9dd19fb`:** as listed in s4 above (fetched from raw.githubusercontent.com).
- **LYNX claim card:** claim text only, no falsification or tolerance clause (MF-2).
- **docs/08:** L69 binomial SE at n_test = 200-400 is 2.5-3.5 pp; L286 derives "SE about 4 pp" for one seed of D from that; L176 and L276 cover generated vs consumed rollouts; the claim card's k̄ = 10.4 is at L49 and L63; L249 gives eval cost "about $10-25 [INFERRED], unmeasured" (MF-3).
- **docs/09 s3.4:** total 12-18 A100-h, $32-48 at $2.69/h, including MATH-500 (L250) and ablations (L251). The plan's $2.50/h rate is correct.
- **docs/13 T2:** 20 GSM8K + 20 official DEER problems in the smoke test (the plan matches); cost `<= $2 [INFERRED]` (SF-9). **docs/13 T5:** unsets owner secrets (the plan matches).
- **docs/11:** L376 says ML Intern does triage plus Hub, Space and Trackio scaffolding (SF-1). L389-397 describe the per-agent trace pipeline, including that HF trace datasets are created private by default (the plan handles this with its staging step).
- **docs/10 L107:** team members must register and join the org. The card does not require solo users to join the org, so the personal `T0X1N/...` namespace is not forbidden.
- **Power table and LYNX simulation:** recomputed (MF-1, MF-2).
- **Budget sums:** core `111.81 = 79.81 + 32.00` and `141.31 = 92.31 + 49.00` (s7) are arithmetically right, but the component rows are not (MF-3). Stretch rows: `111.81 + 45 + 10 = 166.81` and `141.31 + 168 + 15 = 324.31`; caps `95 + 50 + 168 + 15 = 328` are right. Phase 2 `72 + 29 = 101`, not 104 (MF-3).
- **Size:** 38,832 bytes, under both readings of the 40 KB cap.
- **Dashes:** 0 em dashes and 0 en dashes in PLAN.md (counted with Python).

---

## 6. Overall

The plan is well built. Its Modal rates, CLI flags, DEER isolation, `gr.Workflow` use, `--stage all` runner, and secret-free T5 are right. Its main defect is statistical: the accuracy verdict and its power table assume no run-to-run variance, and the citation used to justify excluding it does not measure that variance (MF-1). The LYNX verdict logic mixes point and CI tests, and its floor is the plan's own choice (MF-2). The budget rows do not reconcile (MF-3), and the A100 fallback breaks the stage cap (MF-4). E4 needs a gate if it is kept (MF-5).

I would not bet on the plan as written. Most fixes are edits to rules, rows and citations. MF-1 and MF-2 need user decisions: the accuracy option (A or B) and the floor-or-band reading of "9.6".

The overall score is the minimum of the ten criteria: **5/10**.

SCORE: 5/10
