# Review 20 - independent validator audit of docs/PLAN.md (v18)

Reviewer: independent validator (external, did not write the plan). Date: 2026-12-05, about 22:20 IST.
Scope: docs/PLAN.md (44,230 bytes) against docs/sources/org-card-plaintext.md (ground truth), docs/00 s0, docs/08, docs/09, docs/10, docs/11, docs/12, docs/13, the user's Agents.md, and the fixed user decisions (credits usable now, Modal primary, maximum parallelism, about 40 KB cap). Earlier reviews in this folder were not used for conclusions; every finding below was re-derived from primary sources or from the repo docs.
Scratch files: %USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan (no files were changed in the repo except this review).

Classification used: PLAN DEFECT (wrong fact, wrong decision, rule violation, missing phase or gate, broken budget, infeasible schedule) or IMPLEMENTATION DETAIL. Implementation details appear only in the Implementation notes section unless no named gate would catch them, in which case they are must-fix.

---

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 4 | PLAN.md is 44,230 bytes against the fixed "about 40 KB" cap; s2.2 forbids hand-editing workflow.json while s4.1/s6.5 require authoring it; E4 GRPO is put on Modal credits although the fixed decision says to use the best-fit pool. |
| b | Factual correctness | 6 | Most cited facts verify (pins, SHAs, licences, Modal limits, Trackio CLI, Harbor layout, Table 2 numbers); errors remain in the billing label, the k-bar definition, the speedup arithmetic and the LYNX GPU-hour arithmetic. |
| c | Completeness end to end | 6 | Setup, runs, Spaces, submission and promotion are all present, but there is no minimum viable submission per paper, no Lor trace command, no E4 run gate and no cards for E3/E7. |
| d | Feasibility for one person (time, budget) | 4 | About 12 deliverables in 8 days, a wall-clock critical path of about 42 h that the plan describes as 18-20 h, no human-hour budget, and a stretch E4 that is funded and scheduled as if it were core. |
| e | Edge cases and exception handling | 6 | s9 is useful, but it omits the Modal payment-method requirement, the budget-refusal rule for new workspaces, detached-run survival, and whether checkpoint resume works. |
| f | E2E tests that exercise real paths and gate phases | 5 | T1/T2/T5a/T6 run real code on Modal or in the browser, but resume, detached survival, the Harbor oracle run and the trace path are not gated, and T7 is a custom checker. |
| g | Agent, tool, MCP, skill orchestration and trace publication | 5 | ML Intern's role is small (setup only); Lor's trace has no capture command; the agy transcript path is unverified; the Claude Code slug list omits the main checkout. |
| h | Compliance with the user's Agents.md | 5 | No em dash (verified, 0 found), no co-author, bug fixes start from E2E tests; but the control plane is large (7-flag CLI, custom consistency verifier, MANIFEST/scan-hits pipeline) and workflow.json conflicts with the no-hand-edit rule. |
| i | Win potential per targeted award | 5 | The thesis is strong and the award mapping is correct, but the falsification award exists only if LYNX is falsified, E2 is a stored replay, and the Community choice mechanic is unverified. |
| j | Clarity and actionability | 6 | Commands and names are concrete, but the same budget numbers are repeated with different values ($68-83, $72-88, $72-90 per seed), and E2/E5 are scheduled in two incompatible places. |

Overall score = minimum of the ten = **4**. The plan is not one I would bet on as written.

---

## 2. MUST-FIX

**MF1. Size cap breached.** PLAN.md is 44,230 bytes; the fixed decision is about 40 KB (the decision is about 40,000 bytes; 40,960 at most). [PLAN DEFECT, rule violation]
- Location: whole file, most of all s2.1/s7 rate text, s4.2/s6.4/s10.2 Trackio export, s3.1/s6.3/s9 eval fallback, s6.2 step 4 and s6.6/s10.3 form fallback, and the header paragraph (line 3).
- Fix: cut at least 4.5 KB so the file is at or under 40,000 bytes. Keep each rule once: rate reconciliation once (s7), the Trackio recipe once (s4.2), the eval gate once (s3.1), the form fallback once (s10.3). Re-check with `wc -c docs/PLAN.md` before handing back.

**MF2. Modal budget mechanics are misdescribed, so the money cap does not do what the plan says.** [PLAN DEFECT, broken budget]
- Location: s6.2 step 1; s7 Hard Stop (1) and the per-workspace rows.
- Problem: the plan treats the Modal "Workspace budget" as a credit-balance cap. Modal's budgets page (modal.com/docs/guide/budgets, read 2026-12-05) says a workspace budget caps monthly usage "before credits are applied", and that the maximum budget you can set "depends on prior successful charges for the Workspace". Net out-of-pocket charges are governed by a separate workspace spend limit, whose default is "usage limit minus credits". With only a usage budget, a workload can still incur card charges once usage passes the credit balance.
- Fix: in G0, set for each workspace (1) the workspace budget to the planned cap, (2) the spend limit to $0 (or a stated maximum out-of-pocket amount), and (3) record both in logs/ with a screenshot. Add a rule: if the budget is refused for a fresh workspace, apply the SF10 fallback and do not launch. Confirm on the dashboard whether the spend limit is exposed on the Starter plan; that is a G0 check, not something to assume.

**MF3. Critical path, speedup and GPU-hours in s6.1 are wrong.** [PLAN DEFECT, infeasible or misstated schedule]
- Location: s6.1 table and the "Speedup" bullet.
- Problem: T1/T4/T5a finish Sun 10:00 but Seed 0 starts Mon 12:00. The 26 h gap is not explained by any dependency in the plan. The real wall-clock path is Sun 08:00 to Tue 02:12, about 42 h, not "~18-20 h". The "~2.3x" speedup compares GPU-hours with wall-clock hours. The `LYNX build-math (4 shards)` row says 4x A100 from Mon 12:00 to 15:00 (up to 12 GPU-h) but lists 8.0 GPU-h, without saying per-shard durations.
- Fix: either start Seed 0 as soon as G1/G2 are green (Sun), or state the reason for the Monday 12:00 start. Restate the critical path in wall-clock hours and give per-shard durations for build-math. Remove the "2.3x" claim unless it is computed from wall-clock.

**MF4. Pre-registered C-GRPO rule drifts from the claim card and docs/08 without saying so.** [PLAN DEFECT, pre-registration]
- Location: s3.1, "Pre-registered verdict rule" bullets (k_bar, Rollouts, Overall).
- Problem: docs/08 s3.7 defines k-bar as the "mean rollouts per prompt at step 300" and the card's clause (a) is about step 300. The plan uses the mean over steps 251-300, and it adds a CI-upper-bound test (`U_k <= 16`) where docs/08 uses the mean `k-bar <= 16`. The plan also adds `k_bar <= 12.4` for "VERIFIED-strong" without a source. None of these is labelled as a plan addition. The rule is the centre of the "pre-registered rigor" thesis, so an unlabelled change weakens it.
- Fix: state the primary as docs/08 defines it (step-300 generated count, mean). Mark each departure (window, CI gate, 12.4 threshold) explicitly as "plan addition, not in claim card", and say which one is the primary verdict.

**MF5. Internal contradiction on the LYNX FALSIFIED rule.** [PLAN DEFECT, wrong decision in one place]
- Location: s9 row R-MIS-07 ("If `g_deer < 3.0 pp`, declare FALSIFIED (E6)") versus s3.2 rule (2) ("FALSIFIED if `U_deer < 3.0`").
- Problem: with g_deer = 2.5 and CI [1.0, 4.0], s3.2 gives INCONCLUSIVE and s9 gives FALSIFIED. The s3.2 rule is the one the plan labels as a tightening; the s9 row contradicts it.
- Fix: rewrite R-MIS-07 recovery as "apply s3.2 rule (2); the point estimate alone is not sufficient". Add one sentence to s3.2 stating that the CI-based rule can move a docs/09 s3.6 falsification into INCONCLUSIVE, and that REPORT.md must say so.

**MF6. Lor trace capture is undefined; the trace requirement is not met for a listed agent.** [PLAN DEFECT, missing gate]
- Location: s5 row "Independent re-runs, E6, E4 judges/data" ("Native exports -> scan-hits.txt"); s10.2 submissions list Lor as an agent.
- Problem: the org card requires an agent trace for each submission. The plan names no command, no format, no scrub step and no gate for Lor. docs/02 s9 gives `lor session inspect --session-id <id> > raw_lor_trace.jsonl`, and docs/02 warns that this output dumps paths, IDs and emails and needs scrubbing. ML Intern's "Publish Trace" label is also unverified: docs/10 line 13 says the in-app button "is not documented in the code I could find".
- Fix: put the exact Lor export command in s5, add a G0 check that the Lor trace is exported, scrubbed and visible logged-out, and state that Lor is listed in the form only if its trace is published. Otherwise drop Lor from the agent field.

**MF7. Recovery paths for the 11.7-hour run are assumed but not gated.** [PLAN DEFECT, missing gate]
- Location: s6.3 item 1, s9 rows R-CMP-03/04, s8 T1/T4/T5a.
- Problem: the plan relies on "resume from Volume ckpt" after a timeout, and on runs that survive the local client (`.spawn()`, "detached"). No named test checks either. T4 checks determinism, not resume. docs/08 R12 marks the timeout and resume behaviour as [UNVERIFIED]. `modal run --detach` exists (checked: "Don't stop the app if the local process dies"), but the plan never names it.
- Fix: add to T1 or T4 (before any Seed 0 money is authorised): (a) launch with `modal run --detach`, disconnect the client, and confirm both containers keep writing to the Volume; (b) kill one arm after a checkpoint (for example step 5) and resume it from the Volume, then confirm the log continues. Name both tests in G2.

**MF8. Modal payment method is not checked before GPU launches.** [PLAN DEFECT, missing gate; source docs/11 s3.1, unverified by me against Modal docs]
- Location: s6.2 step 1 (Modal checks).
- Problem: docs/11 s3.1 says GPU launches fail without a payment method on file, and the plan's G0 does not check this for the third workspace or for <W2-profile>.
- Fix: add to G0, for each workspace used, a check that a payment method is on file (dashboard screenshot to logs/) before any GPU call.

**MF9. No minimum viable submission and no cut line that keeps one build entry per paper.** [PLAN DEFECT, missing phase or decision]
- Location: s1.2 success criteria, s6.3 slip ladder, s10.2.
- Problem: the org card says "No build entry, no award" and each entry must build on a reproduced paper. s1.2 counts E2, E3, E5 and E7 as required for success, but the plan has no fallback if E2 (the most complex build) fails. The slip ladder cuts E5 polish, E7 and the full P2 upgrade, but never names the rule that keeps at least one build entry for each paper. The plan also gives no human-hour estimate for the human-written sections, the posts, the MP4 and the GIFs.
- Fix: define the minimum for each paper. For C-GRPO, E3 (LoRA plus rollouts with a card, "Open artifact") is the cheapest build entry and does not need E2, so make E3 the floor and E2 optional. For LYNX, the floor is P2 plus E5 (or E7 if E5 fails). Add one line stating the estimated human hours for the user-written items and the posts, and state which items are cut first if the hours run out.

**MF10. E4 GRPO is funded from Modal, which contradicts the fixed credit-pool decision.** [PLAN DEFECT, budget or decision]
- Location: s6.5 item 4 ("3B GRPO (~$10-15 Modal)"), s7 "Modal Stretch" row, s7 HF row.
- Problem: the fixed decision says to assign each workload to the pool where it fits best and to keep Modal for the reproduction. E4 is not a reproduction. docs/02 (Maritime's official hackathon guide) runs TRL GRPO on HF Jobs. The HF row in s7 already lists HF Jobs as a use, but E4 is not assigned to it.
- Fix: run the E4 3B GRPO training on HF Jobs (HF credits), with Maritime for judges and rubric checks, and keep Modal for E1/E3/P2. If the plan keeps Modal, it must say why Modal is the better pool and must show that it does not reduce the Seed 0 headroom.

**MF11. workflow.json conflicts with the plan's own no-hand-edit rule.** [PLAN DEFECT, rule conflict; Agents.md]
- Location: s2.2 item 2 ("never hand-edit ... `workflow.json`"); s4.1 (`cgrpo-workflow/` lists `workflow.json`); s6.5 item 1; s4.2 (E2 row).
- Problem: the E2 graph is a deliverable that must be created, yet the plan forbids hand-editing it. Whether gr.Workflow's `workflow.json` is generated by a tool or written by hand is not settled (docs/12 D3 and docs/11 s2.6 do not say).
- Fix: state how workflow.json is produced (for example from the Gradio workflow canvas, which is auto-generated and so not hand-edited) and add a gate that confirms the file is regenerated, not edited. If it cannot be generated, make the graph a Python-defined Workflow and drop the JSON file from the deliverable list.

**MF12. The Claude Code trace scope omits the main checkout's slug.** [PLAN DEFECT, missing trace scope; verified by directory listing]
- Location: s5 row "Runners, gr.Workflow, Explainer, QA, Hub" (exact slugs).
- Problem: the plan lists `C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research`, `C--Dev` and `...--lynx-reimpl`. The directory `%USERPROFILE%\.claude\projects\C--Dev-NeuripsXMLIntern` exists and holds the main-checkout sessions, which were not listed. T8 checks MANIFEST against scan-hits only within the listed slugs, so no gate would catch the omission.
- Fix: add `C--Dev-NeuripsXMLIntern` to the slug list and to T8's grep scope.

---

## 3. SHOULD-FIX

**SF1. E6 is gated on LYNX being FALSIFIED, and nothing else uses Lor's credit.** Location s1.1, s4.2, s6.4 item 3, s7 Lor row. The card's falsification clause (a) for C-GRPO (rollouts) is an alternative route that docs/08 s3.7 names, and Lor independent re-runs are listed but not scheduled. Fix: add a C-GRPO falsification branch on clause (a) that Lor runs as an independent check, and say what Lor does if neither paper is falsified.

**SF2. E2 is a stored-vector replay by default.** Location s1.1 and s6.5 item 1. The card judges "creativity and design of the pipeline". A replay of 200 stored vectors is the weakest form. Fix: decide before Phase 2 whether the live single-prompt lane is in scope, and budget it (HF credits or Maritime) rather than leaving it as a Phase 0 question.

**SF3. Build-entry timeline is contradictory.** s6.4 item 1 builds E2, E5 and T6 on Mon Dec 7; s6.5 item 1-2 builds E2 and E5 on Thu-Fri. E2 needs the Seed 0 vectors, which arrive Tue Dec 8. Fix: E5 starts Mon from paper numbers; E2 starts Tue after the vectors; make s6.4 and s6.5 agree.

**SF4. Space visibility default.** s6.2 step 4(b) leaves `--private` as an option. The card requires public Spaces, and the plan's own T9 gate would catch a miss only at Dec 13. Fix: default `--no-private` from creation, and remove the private option.

**SF5. Eval fallback has no terminal branch.** s3.1 and s6.3 item 2. If "greedy n=1,319 + Ave@32 n=400" also exceeds $15, nothing says what happens. Fix: add the terminal branch (run greedy n=1,319 only, or stop and report C-GRPO as INCONCLUSIVE with the cost reason).

**SF6. The M = -5.0 pp option.** s3.1 and s6.2 step 4. docs/08 s3.7 fixes the margin at -3.0 pp (card clause b). Offering -5.0 invites a VERIFIED call that the card does not support. Fix: remove the -5.0 option, or label it "sensitivity only, cannot be the primary verdict".

**SF7. Base numbers stated as fact.** s8 T1 ("base 52.2%/89.5% reproduced"). docs/08 line 175 says these come from doc 07 and were not re-verified. Fix: mark "[UNVERIFIED source: docs/07 via docs/08]" in T1.

**SF8. Modal billing rate label is wrong.** s7 says `modal billing rates` lists "H100! $3.95/h" and "A100-80GB $2.50/h". The CLI prints "Nvidia H100: $3.95 / hour" and "Nvidia A100 (80 GB): $2.50 / hour"; there is no "H100!" row. The conservative pricing-page rates ($4.29 and $2.69) are correct and the decision to size caps on them is sound. Fix: correct the label and keep the reconciliation sentence.

**SF9. Harbor task has no run-level gate.** s4.1, s6.5 item 4, s8 T3. T3 only unit-tests the verifier. docs/11 s4.2 gives `harbor run -p <task> -a <agent> -e docker` (Docker is installed). Fix: add a T3 sub-gate that runs the oracle and nop agents through `harbor run` on the task and records reward 1.0 and 0.0.

**SF10. gitleaks is not in the local inventory.** s6.2 step 3 says "verify gitleaks" but gives no install route, and T8 depends on it. Fix: name the install command and its version, and check it in G0.

**SF11. Control-plane weight against Agents.md rule 4.** s4.4 (seven-flag CLI with stage modes), s8 T7 (a custom cross-checker that compares Playwright inner_text with JSON, README, REPORT and figures), s5 MANIFEST/scan-hits pipeline. The org card requires the scrub and the consistency; the custom T7 checker is not required by any rule. Fix: justify T7 in one line (a concrete blocker) or replace it with a grep-based check; cut flags that do not gate spend or results.

**SF12. Community choice mechanics are unverified.** s1.1 lists the award with "Dec 9-10 seed post + Dec 12 launch" but does not say that the mechanic is likes. The card says "the entry the community likes most". docs/00 s0 flags likes as an assumption. Fix: label it "[UNVERIFIED] likes as the mechanic" and make sure both Spaces are public before the Dec 9-10 post.

**SF13. LYNX T2 start time is not realistic as written.** s6.2/s6.3: an A100 LYNX re-implementation from the paper, starting Sun 08:00. Fix: label the Sun 08:00 start as a target with the slip ladder as the default.

**SF14. Cards for E3 and E7 are not named.** The org card's Open artifact row requires "a card that explains it". s4.2 lists the repos without cards. Fix: add "card: purpose, data, licence, how to use" to the E3 and E7 rows.

**SF15. R-CMP-01 reads as a ready fallback.** s9 row R-CMP-01 gives an A100 path (with cost) as a recovery. The fixed rule is H100! and the plan requires user approval. Fix: state "requires explicit user approval; not a default".

---

## 4. Implementation notes (not must-fix; a named gate catches them or they are settled during build)

- `trackio_metrics.json` is composed from `trackio list metrics --json` and `trackio get metric --json` (both verified to exist in 0.46.0). The composition step is an implementation detail; T7 catches a wrong file.
- `HfApi(token=False)` in T9 is the intended anonymous check; confirm its behaviour when the first run is done (T9 would catch a failure).
- The MATH dataset ID and revision are not pinned. T2 exercises the loader, so a wrong ID stops before GPU spend beyond the T2 cap.
- Use of `hf_oauth: true` and `sdk_version` in the E2 README frontmatter is settled when E2 is built; the org example Space (`neurips26-workflow-video-dubber`, files app.py, workflow.json, requirements.txt) shows the layout.
- The `--detach` naming and the Volume tee are covered by MF7 once the test exists.
- E4 Harbor task layout matches the org example exactly (tasks/<name>/environment, instruction.md, solution, task.toml, tests); the example also carries `tools/` and `baselines/`, which the plan does not need.
- Pinned versions resolve on PyPI (see section 5); no change needed.

---

## 5. Verified facts (checked against primary sources; "OK" = matches the plan)

| Claim in plan | Check | Result |
|---|---|---|
| Deadline 2026-12-13 23:59 AoE = Dec 14 17:29 IST | AoE arithmetic | OK |
| Weekdays: Dec 5 Sat, Dec 13 Sun, Dec 6-11 as used | Python calendar | OK |
| 2,075 papers; "Opens Dec 5" form not yet live | org card; docs/10 | OK |
| Award prize amounts and credit sources | org card "Prizes" and "Credits" | OK |
| Entries need a build category; "No build entry, no award" | org card | OK |
| C-GRPO: MIT, commit dd4af76 exists, REPRODUCTION.md present | `gh api` | OK |
| C-GRPO card numbers 57.2 / 54.8 / 10.4 / 32 / 3.8 / 11.7 / 55.3 / 44.5 | docs/08 Table 2 and Table 7 | OK |
| C-GRPO hyperparameters (lr 2e-6, LoRA r16 alpha32 dropout 0.05, batch 4, KL 0.05, recal 50) | docs/08 s2 | OK |
| LYNX: no LICENSE on GitHub (404); commit e62c6c2 exists | `gh api` | OK |
| LYNX Hub licence apache-2.0 | HfApi model_info | OK |
| DEER: MIT, commit c9dd19f exists | `gh api` | OK |
| LYNX Table 2 c=0.90: 78.70 / 69.14 / 75.97; g_deer 9.56; g_cot 2.73 | docs/09 s1.2 | OK |
| Power table for M = -3.0 and -5.0 (P(pass given D=0)) | recomputed: unpaired SE 1.93 gives 34% and 74%; paired SE 1.50 gives 52% and 92% | OK |
| Modal H100! prevents upgrade to H200 | modal.com/docs/guide/gpu | OK |
| Modal H100 $4.29/h and A100-80GB $2.69/h | pricing page $0.001192/s and $0.000747/s | OK |
| Modal billing CLI rates H100 $3.95, A100-80 $2.50 | `modal billing rates` | OK as data; plan label wrong (SF8) |
| Starter: 10 GPU concurrency; 1-day log retention; $30 free credit | modal.com/pricing | OK |
| Environment-level budgets not on Starter (Team and Enterprise) | modal.com/pricing and budgets page | Fact confirmed; plan does not use them |
| Max function timeout 24 h | modal.com/docs/guide/timeouts | OK |
| `modal billing report` and `summary` run on Starter, both profiles | executed on default and <W2-profile> (empty output, no error) | OK; billing canary is feasible |
| `modal run --profile` exists; `modal app logs -f` and `--timestamps` exist; `modal run --detach` exists; `modal environment create` exists | `--help` output | OK |
| Profiles <W1> -> <W1>; <W2-profile> -> <W2-workspace> | `modal profile list` | OK |
| `hf repos create --type space --sdk ... --private/--no-private` | `hf repos create --help` | OK |
| `hf auth whoami --format json` | `hf auth whoami --help` | OK |
| Trackio 0.46.0: `list metrics --project --run --json`, `get metric --json`, `export --format lean` only, `sync` exists (plan avoids it) | wheel CLI source (trackio-0.46.0) | OK |
| Pins exist on PyPI: modal 1.5.5, vllm 0.34.0, torch 2.14.0, transformers 5.22.2, scikit-learn 1.9.1, datasets 5.2.0, accelerate 1.16.0, sympy 1.14.0, numpy 2.3.5, tqdm 4.70.1, gradio 6.33.0, pandas 3.1.2, plotly 7.2.0, ruff 0.9.3, trackio 0.46.0, C-GRPO set (torch 2.5.1, transformers 5.1.0, peft 0.18.1, datasets 4.5.0, accelerate 1.12.0, safetensors 0.7.0, numpy 1.26.4, tqdm 4.67.3, tensorboard 2.20.0), DEER set (vllm 0.6.1, sympy 1.12, antlr4 4.11.1, latex2sympy2 1.9.1) | PyPI JSON | OK |
| vllm 0.34.0 requires torch==2.14.0 and transformers >=5.16.1,<5.23 | PyPI requires_dist | OK (plan's pins are consistent) |
| gradio 6.33.0 contains gr.Workflow (subclass of Blocks) | gradio wheel `gradio/workflow.py` | OK |
| Harbor example layout (tasks/<name>/environment/Dockerfile, environment/data, instruction.md, solution/, task.toml, tests/{Dockerfile,test.sh,verifier.py}) and tags rl-environment, harbor | Hub dataset listing and README | OK |
| Example Space files (app.py, workflow.json, requirements.txt) | Hub space listing | OK |
| Risk IDs R-CMP-01/03/04/07, R-MIS-01/02/07, R-REP-06/07, R-LIC-01, R-HUB-02, R-RUL-02/03, R-WIN-01/02 exist | docs/13 | OK |
| docs/12 Decisions D3, D6, D8 exist | docs/12 headings | OK |
| Plan has 0 em dashes | grep on PLAN.md | OK |

---

## 6. Ruled out (checked, not a defect)

- Modal workspace budget on Starter: the budget page does not restrict workspace budgets to Team; the restriction is on environment budgets. The "maximum settable budget depends on prior charges" rule is a real risk and is covered by MF2.
- Modal logs: 1-day retention on Starter is real and the plan's live-stream plus Volume tee handles it.
- `modal run --profile <W2-profile>` exists, so the profile flag in s4 is not an implementation error.
- Pins: every pinned version exists on PyPI and the vllm/torch/transformers triangle is consistent.
- Licences and SHAs for C-GRPO, DEER and LYNX: correct.

---

SCORE: 4/10
