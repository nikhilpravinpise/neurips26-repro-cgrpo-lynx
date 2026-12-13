# Review 17 (Opus, final independent check) of docs/PLAN.md v15

Reviewer stance: external validator (judge of reproducibility challenges + staff engineer). I did not write the plan and did not inherit conclusions from reviews 01-16; every claim below was re-checked against the org card, docs/00 s0, docs/08, docs/09, docs/10, docs/13, the installed CLIs, PyPI and the Hub.

Plan under review: `docs/PLAN.md`, 38,832 bytes (under the ~40 KB cap), 0 em dash characters, header "v15".

Fixed user decisions (all Modal credits usable now, both papers on Modal, 40 KB cap) were treated as given and not scored down.

---

## 1. Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 8 | Covers every org-card item (one script, env, results, all logs incl. failed, verdict, trace, build entry, human takeaway, Modal tick), but does not say there are two form submissions (one per paper Space), and E6 is gated on audit tests, not on a FALSIFIED reproduction verdict as the card requires. |
| b | Factual correctness | 6 | Rates, CLI flags, pins, dates and arithmetic all check out, but the trace gate relies on a `viewer_mode: traces` field that HF docs do not define, and line 59 misattributes docs/08's "~4 pp" (binomial SE at n=200-400) as "training run-to-run SE". |
| c | Completeness end to end | 7 | Setup -> smoke -> runs -> entries -> scrub -> submit -> promote is all present; missing a LYNX slip/descope ladder, explicit two-submission mapping, and a base-model sanity check. |
| d | Feasibility (one person, time, budget) | 5 | Budget fits easily, but the LYNX paper-first re-implementation (vLLM rollouts, hidden states, forced exits, probe, conformal, online exit, DEER image) is scheduled for about one day with no latest-start date and no descope path if it slips. |
| e | Edge cases and exception handling | 7 | Good risk table (H100->H200, timeouts, config defaults, license, CRLF), but A100 fallback cost exceeds its cap, and the 512-tok eval is not clearly inside the `$15` eval gate. |
| f | E2E tests gate each phase on real code paths | 5 | T1/T2/T4 are real GPU smokes, but T5 (judge-like fresh clone, secret-free env) runs in Phase 3, after about $120 is spent, so the defects it exists to catch are found only after results are produced. T1 has no base-accuracy sanity bound. |
| g | Agent/tool orchestration and trace publication | 6 | Clear agent roles and a unified trace scope, but the G0 trace check is worded against a non-existent card field, agy transcripts are not a Hub-supported trace format, and no fallback (STS conversion or dropping agy) is stated. |
| h | Compliance with the user's Agents.md rules | 9 | All seven rules embedded; 0 em dashes; no agent co-author; human prose reserved; swarm approval rule present. |
| i | Win potential per award | 6 | Strong Best-Repro-on-Modal story ($/verdict ledger, `$0` dry-run, smoke flag), but the C-GRPO headline verdict is "inconclusive" by construction in the core plan, and the LYNX rule can mis-fire at an unmatched operating point. |
| j | Clarity and actionability | 7 | Commands and names are concrete and verified; some inconsistencies (G2 defined twice, "P1" listed as a gate, Phase 2 low end $104 vs 72+29=101, "never bare H100" vs R-CMP-01 bare-H100 waiver). |

**Overall = min = 5.**

---

## 2. MUST-FIX (plan defects; each blocks the stated gate)

1. **LYNX verdict rule ignores the card's operating-point condition** - PLAN.md s3.2, lines 79-82 (PLAN DEFECT: wrong decision). Blocks pre-registration (must be committed before GPU runs).
   - Problem: the card's falsification text says the comparison is "LYNX at a confidence level with token savings similar to DEER (about 50-60%)" (docs/09 s1.3, line 91). docs/09 s3.6 (line 270) operationalizes this: use c=0.90 if its savings fall in 50-60%, else the single c in {0.95, 0.90, 0.80} whose savings fall in that band, else INCONCLUSIVE.
   - The plan instead fixes c=0.90 and evaluates FALSIFIED ("step 2 first") before the savings check. If our c=0.90 lands at, say, 70% savings with lower accuracy, the plan declares FALSIFIED at an operating point the card does not cover. A judge or the authors would reject that falsification, and it would also wrongly trigger E6.
   - Fix: replace "c = 0.90 primary" with the docs/09 s3.6 selection rule (prefer 0.90; otherwise pick the c in {0.95, 0.90, 0.80} whose savings are in 50-60%). Apply both FALSIFIED and VERIFIED only at that matched c. If no c matches, the verdict is INCONCLUSIVE and you report the full curve. Add the selection logic to the T3 boundary cases (savings 49.9/50.0/60.0/60.1%).

2. **C-GRPO accuracy rule is internally inconsistent and rests on a misattributed number** - PLAN.md s3.1, lines 59-71 (PLAN DEFECT: wrong fact + wrong decision). Blocks the pre-registration commit (Phase 0 step 5).
   - Wrong fact: line 59 says the item-level CI "excludes ~4 pp training run-to-run SE per docs/08 s3.7". docs/08 line 286 says the 4 pp is the SE of D from two single runs at the paper's n_test=200-400, i.e. binomial eval noise. It is not a measured training variance. No source in the repo quantifies training-seed variance.
   - Inconsistent design: the plan refuses an accuracy verdict at n_seeds=1 "because of training variance". At n_seeds=2 it then pools items across seeds into one item-level CI, which still excludes training variance and treats clustered items as independent, so it is anti-conservative. Two seeds give one degree of freedom for the seed variance, so they cannot estimate it either.
   - Effect: the core plan guarantees an "inconclusive" C-GRPO submission. The card itself uses a single-run, one-binomial-SE standard ("single run per method", "about 3 pp (one binomial SE)", docs/08 line 33).
   - Fix (pick one in Phase 0 and delete the other):
     - (A) Recommended. Adopt the card's own single-run standard. At n_seeds=1, decide accuracy with the paired item-level CI on n=1,319: VERIFIED if L_D > M, FALSIFIED if U_D < -3.0 pp. Label the result "single training seed, as in the paper; training-seed variance unquantified".
     - (B) Keep n_seeds >= 2 for accuracy, and move seed 1 (both arms, about $61 GPU / $68-83 all-in) into the core budget. Launch it no later than Tue Dec 8, after seed 0 passes its step-50 checkpoint sanity check. Analyse seeds as clusters: report per-seed D and require both seeds to clear the rule. Do not pool items.
     - Under either option, a second seed is a robustness check: it can downgrade the verdict to INCONCLUSIVE if it flips the decision, but cannot upgrade it.
     - Correct the line 59 citation. Drop option (b), the C-GRPO-only second seed: by the plan's own text it cannot change the accuracy verdict, and k_bar is already decided by U_k at seed 0.

3. **T5 (judge re-run) is scheduled after the money is spent** - PLAN.md Phase 3 step 5 (line 188), T5 row (line 239), Section 7 (PLAN DEFECT: missing gate before spend). Blocks G1.
   - Problem: the `-e t5-clean` secret-free run is the only gate that catches these failures:
     - (i) a runner that hard-requires `modal.Secret.from_name("huggingface")`, since Modal secrets are environment-scoped;
     - (ii) reliance on Volumes prefetched in the default environment (Volumes are also environment-scoped);
     - (iii) a lockfile missing packages that happen to be present in the dev image;
     - (iv) `--profile <personal workspace>` baked into published commands.
   - Finding these in Phase 3 forces code edits after the results exist, so the published code would differ from the code that produced the numbers. Judges re-run code ("Numbers: we re-run your code", org card).
   - Fix: add T5a to Phase 1, before G1, for both runners: fresh clone, clean venv, `HF_TOKEN` unset, `--stage none`, then `modal run -e t5-clean ... --stage all --smoke --confirm-gpu-cost`. That is about $5-6, inside the existing T5 caps; move the money rather than add it. Keep the Phase 3 T5 as a final regression on the frozen commit.

4. **No slip/descope gate for the LYNX implementation** - PLAN.md Phase 1 step 3, Phase 2 steps 1-2, Time-Box Cuts line 173 (PLAN DEFECT: infeasible schedule without a gate).
   - Problem: the LYNX runner must be written from the paper in a fresh orphan-branch session. That covers vLLM rollouts at a 13000 cap, HF hidden states at 3 layers, forced-exit labelling up to 40 events per rollout, probe, split-conformal calibration, online early exit, offline replay, and a separate DEER image on vllm<=0.6.1.
   - It must then pass T2/T4, and `build-math` must launch Mon Dec 7, all starting Sat evening. The only time-box (Mon Dec 7 12:00 IST) shrinks the data. It does nothing if the code itself is late.
   - E5 (explainer traces) and E7 depend on these outputs, so a slip cascades into two build entries.
   - Fix: add explicit latest-start dates and a descope ladder. Suggested latest starts: `build-math` by Tue Dec 8 12:00 IST, `train-calib-eval` by Wed Dec 9 12:00 IST.
     - Ladder step (1): MATH 1,000+500, 25 events, no MATH-500.
     - Ladder step (2): calibrate on a 300+300 subset, still with full GSM8K n=1,319 for V1/V2.
     - Ladder step (3): submit P2 as INCONCLUSIVE with the smoke/partial logs. Keep E5 as a concept explainer built from paper numbers, clearly labelled. Drop E7.
   - State that the C-GRPO work never waits on LYNX.

5. **Trace-publication gate is worded against a non-existent mechanism, with no agy fallback** - PLAN.md s5 lines 148-150, Phase 0 steps 3 and 6 (lines 161, 164) (PLAN DEFECT: wrong fact in a required-deliverable gate).
   - Problem: HF docs (`docs/hub/agent-traces`, `docs/hub/session-traces-format`, fetched 2026-12-05) define no `viewer_mode: traces` card field. Trace datasets are auto-detected and tagged `format:agent-traces`. None of the 5 public `format:agent-traces` datasets I sampled has `viewer_mode` in its README.
   - Natively supported harnesses are Claude Code, Codex, Pi, Hermes and Factory Droid. agy (Antigravity) is not on the list, so its `transcript.jsonl` will likely not render. The plan has no recovery if the G0 check fails, yet the trace is a mandatory per-paper deliverable and agy is listed as an "Agent used".
   - Fix:
     - (i) Change every G0/T8 check to: "dataset shows the `format:agent-traces` tag and a sample row opens in the Data Studio trace viewer, logged out".
     - (ii) agy fallback: convert to STS-Format (session header line + message envelopes, per `session-traces-format`). If conversion is not worth it, exclude agy sessions from the trace datasets, publish `lynx-repro/logs/agy-review.md` as a log, and list agy accordingly on the form.
     - (iii) Re-run the viewer check after redaction, because hand-redacted JSONL can break rendering. Make this part of T8's pass criterion.

---

## 3. SHOULD-FIX

1. **Two submissions, explicit mapping** (s10.2 line 282): say that the form is submitted twice, once per paper Space. C-GRPO lists E2 + E3 (+E4). LYNX lists E5 + E7 (+E6). Each entry must "build on a paper you reproduced" (org card).
2. **E6 gate** (lines 23, 180, R-MIS-07): the card requires "a reproduction with a falsified verdict". Gate E6 on P2's pre-registered verdict being FALSIFIED (after MF-1's matched operating point), not on `F1-F3` audit outcomes alone.
3. **Base-model sanity in T1/T2** (T1/T2 rows): docs/13 R-REP-03 detects template drift via base accuracy, but no gate checks it. Add to T1: untrained Qwen2.5-7B-Instruct greedy on the 50 items lands near REPRODUCTION.md's 52.2% at 256 tok / 89.5% at 512 tok (docs/08 line 175), within +/-15 pp for n=50. Add to T2: R1-Distill-1.5B CoT on 20 items is not catastrophically below 75.97%.
4. **512-tok eval inside the `$15` gate?** (lines 56, 169, 177, 209): T1 times both 256 and 512, but the `$15` gate and the `$84` Seed-0 cap only clearly cover the primary. At 2x tokens the secondary eval can push Seed 0 past `$84`. State that the gate is `<= $15` for primary + secondary combined, or give the secondary its own line.
5. **LYNX cap has zero margin** (line 213): `$45` = 18 A100-h x `$2.50` exactly, before CPU (about `$0.45/h`) and the DEER image build. docs/09's 12-18 h figure is itself `[INFERRED]`. Either set the cap to about `$50` (<W2-profile> core cap `$55`) or make the `$35` build-math cut the binding control and say so.
6. **A100 fallback cost** (R-CMP-01): G=32 on A100-80GB at roughly 2-3x H100 time is about 25-35 h, i.e. `$60-90` for that arm alone. It also exceeds the 24 h Modal max, so it needs checkpoint/resume across two calls. Add a cost line and state that the fallback needs the user's OK if it exceeds `$84`.
7. **Per-workspace caps vs balances** [INFERRED]: the `$168` Seeds 1-2 cap sits on a single 3rd workspace whose balance is unknown, and E4 may land on `<W1>` on top of its `$95` core cap. Make G0 record each workspace's balance and require sum(caps on workspace) <= balance - `$5` before any launch there. Also set Modal workspace spend limits to these caps.
8. **Paper-only spec contains code-derived values** (s3.2 lines 76-77): layers (9, 16, 28), the `[256, 64]` ReLU MLP and the 40-event cap come from `farukakgul/LYNX` (docs/09 lines 52-53, 170, 224-225), not the paper. The paper gives no layer indices and says GELU. Label each such value "code-derived (read during research)" in the spec and REPORT.md. This keeps the "paper-first after prior exposure" disclosure accurate.
9. **Denylist content** (Phase 0 step 2): add the user's real-name tokens and the Modal workspace slugs (they appear in `modal run` / app-log URLs). Published judge commands must not include `--profile <personal slug>`. Use the default profile or a placeholder in README.
10. **Clarity fixes**:
    - (a) G2 is defined in Phase 1 (T4) and again in Phase 2 (results JSON); rename one.
    - (b) T8 lists "P1" as a gate; P1 is an artifact.
    - (c) Phase 2 cost low end: 72+29 = `$101`, not `$104`.
    - (d) "Always `H100!` (never bare `H100`)" (line 41) vs R-CMP-01 "bare `H100` (with user waiver)". Keep one.
    - (e) The header bullets (lines 4-6) are revision history; move them to the response file and free ~1 KB.
11. **Stats table caveat** (lines 63-66): note that the table covers eval sampling only, so it is optimistic whenever training-seed variance is non-zero. Also note that Ave@32 item-level variance is below binomial, so the binomial SE is conservative on that axis. With MF-2 applied, keep only the rows for the chosen option.
12. **E4 held-out tasks** (line 24, Phase 3 step 4): the card requires "base vs trained reward on held-out tasks". Add an explicit train/held-out split and a T3 check that the held-out IDs never appear in training.
13. **Billing report granularity** (Hard Stop 1): `modal billing report` "reports full intervals only". Use `modal billing report --for today -r h --show-resources` so a same-day check shows hourly data. Otherwise a mid-day check may under-report.

## 4. Implementation notes (caught by named gates; not must-fix)

- Exact Claude Code transcript collection (subagent transcripts live under per-session subfolders): use a recursive collection and check the count in MANIFEST.csv against the directory listing (T8).
- Trackio in the Py 3.10 C-GRPO image alongside torch 2.5.1 / transformers 5.1.0: resolved by the lockfile and T1.
- MATH source dataset id for LYNX (docs/09 cites `EleutherAI/hendrycks_math`): settled in the spec and caught by T2 prefetch.
- DEER image Python version for `vllm<=0.6.1`: caught by T2's 20 DEER items.
- T4 GPU determinism at 1e-4 with sampling will likely fail. The plan already drops the claim in that case, which is fine.
- Redaction of `farukakgul/LYNX` payloads must keep each JSONL line valid JSON. Covered once MF-5 (iii) is added to T8.

---

## 5. Verified facts (checked 2026-12-05 by this reviewer)

| Claim in PLAN.md | Check | Result |
|---|---|---|
| Deadline Dec 13 23:59 AoE = Dec 14 11:59 UTC = 17:29 IST | Arithmetic; org card "Dec 13, 23:59 Anywhere on Earth" | Correct |
| Dec 5 Sat, Dec 7 Mon, Dec 9 Wed, Dec 11 Fri, Dec 13 Sun | Day-of-year arithmetic (Jan 1 2026 = Thu) | Correct |
| `H100` `$3.95/h`, `A100-80GB` `$2.50/h`, CPU `$0.0473/core-h`, mem `$0.008/GiB-h` | `modal billing rates` on both `<W1>` and `<W2-profile>` | Correct (docs/00 s0 and docs/08/09 use stale list prices `$4.29`/`$2.69`; the plan is right) |
| Seed 0 GPU `15.5 x 3.95 = $61.23`; core `$111.81-141.31`; caps `$95+$50=$145`; stretch `$328` | Re-added ledger rows | Correct |
| `P(pass \| D=0)` cells, e.g. n=1 unpaired SE 1.93 pp: M=-3 -> 34%, M=-5 -> 74%; pooled 1.36 pp: M=-3 -> 60% | P(Z > M/SE + 1.96), SE = sqrt(2 x 0.57 x 0.43 / 1319) | Correct (eval-only; see MF-2) |
| Card claim and falsification text for 2611.05591 | docs/08 line 33 | Matches |
| LYNX card numbers 78.70 / 69.14 / 75.97, falsification text | docs/09 lines 19, 91 | Numbers match; the operating-point condition is dropped by the plan (MF-1) |
| C-GRPO upstream pins (torch 2.5.1 cu121, transformers 5.1.0, peft 0.18.1, datasets 4.5.0, accelerate 1.12.0, safetensors 0.7.0, numpy 1.26.4, tqdm 4.67.3, tensorboard 2.20.0, Py 3.10) | docs/08 s2.3 (upstream requirements.txt) | Match |
| `vllm==0.34.0` with `torch==2.14.0`, `transformers==5.22.2`, Py 3.11 | PyPI JSON for vllm 0.34.0: `torch==2.14.0`, `transformers<5.23.0,>=5.16.1`, `requires_python >=3.11,<3.15` | Consistent |
| gradio 6.33.0, trackio 0.46.0, pandas 3.1.2, plotly 7.2.0, scikit-learn 1.9.1, datasets 5.2.0, accelerate 1.16.0, numpy 2.3.5, tqdm 4.70.1, sympy 1.14.0, ruff 0.9.3 | `pip index versions` | All exist (ruff 0.9.3 is old; latest 0.17.6, fine if pinned) |
| `gr.Workflow` exists, uses `app.py` + `workflow.json` | gradio 6.33.0 wheel: `gradio/workflow.py`, `class Workflow(Blocks)`, `Workflow(graph="workflow.json", bind={...})` | Correct |
| `modal run --detach --profile ... -e ...` | `modal run --help` (1.5.5) | Flags exist |
| `modal app logs --tail N --timestamps` | `modal app logs --help` | Flags exist |
| `modal billing report --for today --show-resources` | `modal billing report --help` | Flags exist; "full intervals only" (SF-13) |
| `hf repos create <id> --type ... --sdk ... --no-private`; `hf auth whoami --format json` | `hf` 2.2.0 help | Correct |
| `agy ... --model ... --mode plan` | `agy --help`: `--mode (accept-edits, auto, plan)` | Correct |
| `viewer_mode: traces` card field | HF `agent-traces.md`, `session-traces-format.md`; 5 sampled `format:agent-traces` datasets | Not a documented field; agy not a natively supported harness (MF-5) |
| ML Intern "Push trace to a dataset" creates private datasets | docs/10 s4 (chat-ui ShareConversationModal) | Consistent with the plan's staging step |
| Org-card per-Space items, two-category human sections, RL-env held-out/reward-hack requirement, falsification needs FALSIFIED verdict | org-card-plaintext.md | Plan covers most; gaps in SF-1, SF-2, SF-12 |
| No em dash in PLAN.md; size under 40 KB | grep U+2014 = 0; `wc -c` = 38,832 | Compliant |

---

## 6. Bottom line

The plan is well-sourced, financially sound, and most of its commands and versions are verified correct. It is not yet a plan I would bet on as written, for four reasons:

- The LYNX verdict can fire at an operating point the card excludes.
- The C-GRPO accuracy rule is built on a misread number and guarantees "inconclusive".
- The judge-style re-run test happens only after the money is spent.
- The LYNX implementation has no slip path.

On top of that, the trace-viewer gate checks for something that does not exist. Fixing MF-1 to MF-5 is mostly text plus one re-ordered smoke test (about $5-6 moved, not added), and would lift (d), (f) and (g) to 8 or more.

SCORE: 5/10
