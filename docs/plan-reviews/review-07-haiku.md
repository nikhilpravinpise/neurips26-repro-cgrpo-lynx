# External Review 07: docs/PLAN.md (v6)

**Reviewer:** external, independent validator (did not write the plan)
**Date:** 2026-12-05 (~19:30 IST)
**Target:** [docs/PLAN.md](../PLAN.md) v6, commit at HEAD of `worktree-hackathon-research`
**Ground truth used:** [org card](../sources/org-card-plaintext.md) (v20), docs/00 to docs/13, the user's Agents.md rules, and live checks listed in "Verified facts" below.
**Earlier reviews:** not relied on. Gemini-era reviews in `docs/plan-reviews/` were not used as evidence.

---

## Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 4 | Core LYNX path runs on a second Modal profile before any written organiser reply; "guaranteed eligible" is overstated; "clean-room" claim is not true; Workflow app may not "run the paper's method". |
| b | Factual correctness | 3 | The LYNX container pins cannot resolve (`vllm==0.34.0` requires `transformers>=5.16.1` and `torch==2.14.0`); `hf auth whoami --json` is not a real flag; two conflicting SE figures; Python version of the containers is never set. |
| c | Completeness end to end | 5 | Setup to submission is covered, but `scripts/` and `tests/` do not exist and nothing schedules writing them; `falsify_lynx.py` has no command, profile, or cost. |
| d | Feasibility for one person in time and budget | 3 | The guaranteed-eligible account ($100) cannot fund C-GRPO ($75-89) plus LYNX ($30-47); the fallback is Lor, which is invite-only beta and does not offer A100-80GB. |
| e | Edge cases and exception handling | 5 | The risk table (Section 9) is good, but it omits: no Discord reply, Lor unavailable, Modal card-on-file refusal, LYNX source republished in traces, and vLLM dependency conflict. |
| f | E2E tests that exercise real code and gate each phase | 5 | T1, T2, T4 run on real GPUs; T5 uses a $0 dry-run that never runs the published experiment; T7 greps a CLI contract that is ambiguous and has no script. |
| g | Agent, tool, MCP, skill orchestration and trace publication | 5 | The matrix (Section 5) is sensible, but trace publication may republish fetched LYNX source; `agy` runs with `--dangerously-skip-permissions` on a machine holding tokens; some skill names are unverified. |
| h | Compliance with the user's Agents.md rules | 6 | Plain dash only (0 em dashes in PLAN.md), no co-author lines, swarm approval gate present; but the plan adds about 9 new scripts plus a QA venv, which is heavier than the "simplest direct path" rule suggests without a concrete blocker per item. |
| i | Win potential per award, including demo and Community choice | 4 | E2 may be disqualified as "not running the method"; VERIFIED band is weaker than the paper's claim, so a "verified" label is cheap; Community choice gets one day after a single Dec 12 launch. |
| j | Clarity and actionability (commands, names, dates) | 5 | Most commands are concrete and most dates are correct (Dec 5 2026 is a Saturday, deadline conversion checks out), but several commands are invalid or conditional on unresolved decisions, and some sections contradict each other. |

**Overall score = minimum of the ten criteria = 3/10.**
The plan is not ready to bet on. Each must-fix below is concrete and fixable, and most are cheap to fix. The plan's structure (phases, gates, pre-registered verdicts, public-by-default artifacts) is sound.

---

## MUST-FIX

Numbers in parentheses are line numbers in `docs/PLAN.md` (v6).

**1. LYNX container pins are unresolvable (PLAN L198; also L160, and the cited docs/09 s3.2 and docs/11 s5.2).**
- Problem: the plan pins `vllm==0.34.0` together with `transformers>=4.43.0,<5.0`. PyPI metadata for `vllm` 0.34.0 requires `transformers<5.23.0,>=5.16.1` and `torch==2.14.0` (checked with the PyPI JSON API). The pins therefore cannot co-install, and T2 (Phase 1 step 3) fails before any GPU work starts. The plan's statement "transformers 4.x compatible with vLLM" is false.
- Fix: run `uv pip compile` on the full LYNX container pin set with `--python-version 3.11`, using the exact `vllm` version chosen. Replace L198 with the resolved set (vLLM, torch, transformers 5.x). If the LYNX code breaks on transformers 5.x, choose an older vLLM whose PyPI metadata accepts transformers 4.x, and confirm that with the same compile check. Save the lock file as a T2 artifact. Correct docs/09 s3.2 and docs/11 s5.2 at the same time.

**2. The LYNX path is gated on an unanswered eligibility question, yet every LYNX command is written unconditionally on a second Modal profile (PLAN L29, L47, L284, L285, L299-300, L320-321, L325, L332-334, L400-401, L407).**
- Problem: the org card FAQ says duplicate and throwaway accounts do not get credits, and footnote text says "The organisers decide eligibility" (org card L357). The plan calls the primary account "guaranteed eligible" (L29, L47). It is not guaranteed; it is credited, and eligibility is decided by the organisers. Phase 0 Go/No-Go (L284) does not require the written reply, so the plan can start LYNX on the second profile with no reply.
- Fix: (a) Replace "guaranteed eligible" with "credited to the primary account; organisers decide eligibility (org card L357)". (b) Add to L284 Go/No-Go: "written organiser reply recorded in `REPORT.md`, or no spend on any non-primary profile". (c) Put every LYNX command that uses the second profile under a heading "ONLY IF written reply = yes". (d) Make the Lor or HF-credit path the default in Section 7 if no reply arrives by Dec 6.

**3. The budget does not fund both papers on the guaranteed account, and the fallback is not executable as written (PLAN L399-407, L285, L407).**
- Problem: primary account $100, C-GRPO $75-89 (L399), leaves $11-25. LYNX needs $30-47 (L401). The plan's own Hard Stop 1 (L406) caps eval at $15. Hard Stop 2 (L407) sends LYNX to Lor. Lor is described as "private beta" (docs/02 s9, L599) and as "in private beta by invite only" with "no credit terms on the page" (docs/10 L99). Lor compute offers `1x L4`, CPU VMs, and `8x H100 80GB` (docs/02 s9); no A100-80GB is listed, so the $2.50/h A100 price in L88 and L401 does not transfer. The `$0.85/run` figure is one competitor's DD-CAM audit on L4, not a LYNX price.
- Fix: pick one default and write it into Section 7 with numbers. Two verifiable options: (i) HF Jobs with the $20 HF credit on `a100-large` (docs/02 L256 lists $2.50/hr, the same as Modal A100-80GB), which funds about 8 A100-hours, so LYNX is scoped to GSM8K plus DEER at reduced MATH build size; (ii) LYNX on Modal in a single account after C-GRPO Seed 0, with the MATH build cut per Hard Stop 5. Remove "run LYNX on Lor" as a default unless a Lor test job's billed cost is recorded.

**4. The C-GRPO power statement uses two different SE values and applies the wrong one to the primary eval (PLAN L72 and L78).**
- Problem: L78 gives the INCONCLUSIVE rationale as "~2.5-3.5 pp binomial SE". docs/08 s1 (L69) gives 2.5-3.5 pp for `n=200-400`, not for the primary `n=1,319` eval. Per-arm binomial SE at p=0.57: `sqrt(0.57 * 0.43 / 1319)` = 1.36 pp (`n=1,319`); `sqrt(0.57 * 0.43 / 400)` = 2.5 pp; `sqrt(0.57 * 0.43 / 200)` = 3.5 pp. Unpaired SE(D) for two arms at `n=1,319` is about sqrt(2) x 1.36 = 1.9 pp; paired SE(D) on identical items is lower, which is why L72's "~1.5 pp [INFERRED]" is plausible but unverified. The defect is L78: it applies the `n=200-400` SE to the `n=1,319` primary eval, so its "INCONCLUSIVE expected" rationale is wrong for the primary verdict.
- Fix: state SE per eval set in one table: per-arm 1.36 pp at `n=1,319`, unpaired SE(D) about 1.9 pp at `n=1,319`, and 2.5-3.5 pp per arm at `n=200-400`. Keep the paired `~1.5 pp` only as an [INFERRED] estimate to be measured from the seed-0 data. Rewrite L78 so that INCONCLUSIVE is expected only for the `n=200-400` view, and say explicitly that the `n=1,319` verdict is expected to be decisive or near-decisive. [INFERRED] for the paired value; the unpaired figures are computed.

**5. The LYNX VERIFIED band does not require reproducing the paper's claim (PLAN L93-99).**
- Problem: VERIFIED needs `CI lower(LYNX-DEER) > 0` and point `>= 3.0 pp`, plus `CI upper(LYNX-CoT) >= 0`. The claim (docs/09 Table 2, c=0.90, GSM8K, T=0) is LYNX 78.70% vs DEER 69.14% (gap 9.56 pp) and vs full CoT 75.97% (gap 2.73 pp). A run with LYNX-DEER = +3.1 pp and LYNX-CoT = 0 would be "VERIFIED" while reproducing about a third of the claimed DEER gap and none of the CoT gain. The org card defines verified as "you got the same result" (org card L73). The card's falsification clause (gap under ~3 points) is a separate, correct test and should stay.
- Fix: keep the disjoint FALSIFIED band unchanged. Add to VERIFIED: the 95% CI of (LYNX-DEER) contains 9.56 pp within a pre-registered tolerance `T`, and the 95% CI of (LYNX-CoT) contains 2.73 pp within `T`. Set `T` now (for example 3.0 pp, which is also the card's threshold), and record it in the README before any GPU run. Anything else is INCONCLUSIVE.

**6. The "clean-room" claim for LYNX is not true as the plan describes the work (PLAN L35, L88-89, R-LIC-01 at L445, Section 1.4).**
- Problem: the plan requires disclosing code-vs-paper mismatches and running an ablation of the code's class-conditional `{1}` exit rule (L89). Both require reading the code. docs/09 s2 is a code walkthrough of `lynx/*.py`, and research sessions already fetched those files (docs/09 s2.1). The plan cannot call its implementation "clean-room" while the spec is written from code.
- Fix: rename it "independent re-implementation from the paper, with no code text copied". Add an ordered protocol: (1) write the spec from the paper only, commit it with a timestamp; (2) implement from that spec; (3) only then read `lynx/` to audit mismatches, and record in `REPORT.md` that the code was read after implementation. Remove the word "clean-room" from L35, L88, L445, and Section 1.4.

**7. Trace publication may republish fetched LYNX source (PLAN L189, L228-231, Section 4.2 P2 Traces row, Non-Goal L35).**
- Problem: the public `repro-2512.05325-lynx-traces` dataset will hold Claude Code, `agy`, and ML Intern transcripts. Research sessions fetched `lynx/*.py` (docs/09 s2.1). Raw tool outputs in those transcripts would publish unlicensed code, which violates the plan's own Non-Goal L35. T8 (L427) does not check for this.
- Fix: before any trace upload, grep every `.jsonl` for strings from `farukakgul/LYNX` (for example `lynx/`, `conformal_quantile`, `get_exit_cue`, `build_event_features`) and remove or replace those tool results with a pointer to the commit SHA. Add this check to T8 and to the Phase 4 scrub gate.

**8. Required files are not in the repo and are not scheduled (PLAN Section 4.1 L117-173; Phase 0 L281; Section 8 T1-T10).**
- Problem: `scripts/` and `tests/` do not exist in the worktree (checked). The plan names these files without scheduling them in any phase: `scan_pii_and_hygiene.py`, `check_results_consistency.py`, `check_links_logged_out.py`, `test_fresh_clone.py`, `convert_trace_to_sts.py`, `tests/test_verifier_and_env.py`, `tests/test_space_ui_playwright.py`, `falsify_lynx.py`, and `index.html` for both repro Spaces. G0 needs `scan_pii_and_hygiene.py` (Phase 0 output, L281) before it can run, and nothing creates it. (`repro_cgrpo.py` is written in Phase 1 step 1, L290, and `repro_lynx.py` and `lynx_clean/` in Phase 1 step 3, L297, so those are scheduled.) `falsify_lynx.py` has no command, profile, or cost anywhere (L104, L337-339).
- Fix: add a deliverables table: file, owner (Claude Code or agy), phase it is written in, gate it serves. For `falsify_lynx.py` add a command (for example `modal run --profile <primary> lynx-repro/falsify_lynx.py --stage F1-F4`) and a cost line in Section 7.

**9. The CLI contract for `repro_*.py` is ambiguous and lets a ~$76 run start without confirmation (PLAN L204-210, L320, L325, L332).**
- Problem: `--stage` defaults to `"full"` (L209), which is a GPU stage. `--dry-run` defaults to True "when no GPU stage/flag set" (L206), so a bare invocation is ambiguous. `--confirm-gpu-cost` is required only for `--smoke` (L207-208). The Phase 2 command `modal run --detach ... --stage train-eval --seed 0 --steps 300` (L320) runs about $76 of H100 time with no confirmation.
- Fix: make `--stage` default `none` (no GPU); a bare run is a dry run. Every GPU stage, including `train-eval`, `build-math`, `train-calib-eval`, and `full`, must print an estimate and require `--confirm-gpu-cost`. Add the flag to the Phase 2 commands (L320, L321, L325, L332-334). Update the T7 grep check to match.

**10. Invalid CLI flag in the G0 gate (PLAN L283).**
- Problem: `hf auth whoami --json` is not valid. `hf auth whoami --help` lists only `--format` (checked locally). Phase 0 step 2 (L254) uses `--format json` correctly.
- Fix: change L283 to `hf auth whoami --format json`.

**11. The container Python version is never set (PLAN L115, L131-132, L142, L197-198, L290).**
- Problem: the plan says "C-GRPO (container Python 3.10)" and "LYNX (container Python 3.11)" but the stated container Python version is never set. Modal's `Image.debian_slim(python_version=None, ...)` (Modal SDK `Image` reference, checked) takes the version as an argument; the plan does not pass one. [INFERRED] that the default follows the local interpreter, which is 3.12 per the inventory, so it would not be 3.10 by default; not tested.
- Fix: use `modal.Image.debian_slim(python_version="3.10").pip_install_from_requirements(...)` in `repro_cgrpo.py` and `python_version="3.11"` in `repro_lynx.py`. Add a startup assertion on `sys.version_info[:2]`. The C-GRPO pin set resolves under Python 3.10 (checked: see Verified facts), so this fix should make it install.

**12. E2 is a replay of stored outputs, which may not meet "runs the paper's method side by side" (PLAN L20, L81, L348; org card L79 and L117).**
- Problem: the org card requires a workflow app that "runs the paper's method side by side with earlier work on the same input" (L117). The plan's E2 plays back 200 precomputed rollouts (L81, L348). The judges' reference example, `neurips26-workflow-video-dubber`, executes its nodes in the Workflow runtime (its `app.py` defines `gr.Workflow` and no `gr.Blocks`, verified). A playback may be scored as a demo of stored results, not of the method.
- Fix: E2 must execute the method's decision rule live, on user-chosen inputs. For C-GRPO that means: user picks an item, the app computes the conformal threshold `q` and the allocation `k` from stored per-prompt reward vectors with the chosen `delta`, and shows the resulting `k` and the three lanes. Label clearly: "stored rollouts, live rule". Keep the `gr.Workflow` class (verified present in gradio 6.33.0 as `gradio/workflow.py`).

**13. T5 does not exercise the published experiment, but judges will re-run it (PLAN L17, L206, L353, L424, L476; org card L245).**
- Problem: the org card says "we re-run your code and compare the result with the number in the paper" (L245). The plan's "judge-safe" path is a `$0` dry-run that re-renders committed results and never runs the training or eval code. A judge who runs the real path needs GPU credit the plan does not describe.
- Fix: T5 must run the published Space from a fresh clone with the real `--smoke --confirm-gpu-cost` path (about $4-6 for C-GRPO, about $1.50-2 for LYNX, from the plan's own numbers). Keep the `$0` dry-run as a separate check. Write in the Space README who pays for a judge re-run and which smoke path a judge can afford.

**14. Private identifiers are not in the T8 denylist (PLAN L427, L479).**
- Problem: the regex list in T8 covers `hf_`, `mk_`, `mllm_`, `sk-`, `C:\Users\`, and em dashes. It does not cover the user's own identifiers that will appear in public traces and transcripts: local username, Modal profile and workspace names, Lor IDs (docs/11 L352 lists "Modal/Lor IDs" as scrub targets), and the local part of the user's email address. Claude Code transcripts include these.
- Fix: build a literal denylist file, kept out of git, from the user's own identifiers. Add it to `scan_pii_and_hygiene.py` (and the T8 command) as a required input, and fail the gate on any hit. Do not write the identifiers into any committed file.

---

## SHOULD-FIX

1. **Card-on-file check (PLAN Phase 0, G0 at L283).** docs/02 (line 512) reports a competitor losing Modal GPU access and prize eligibility without a payment method. Add a per-profile check (one `modal run` with `gpu="A10G"` on a 1-second function, or the billing UI screenshot) to G0.
2. **Harbor example layout (PLAN L144-151, E4).** The live example `neurips26-rl-env-faq-2601.20251` (checked) uses `tasks/faq-adaptive-eval/` with `task.toml`, `instruction.md`, `environment/Dockerfile`, `solution/` (`solve.sh`, `estimator.py`, `fit_faq.py`), and `tests/` (`test.sh`, `verifier.py`, `agent_runner.py`, `hidden_test.npz`, `Dockerfile`). The plan's `tasks/adaptive-budget-math/` layout matches on the files it lists. It omits the example's top-level `tools/` and `baselines/` and the verifier and hidden-test files under `tests/`, so mirror those. E4 is also probably unaffordable (L339, L403); decide DROP as default.
3. **`hf skills add` names (PLAN L256-262).** `huggingface-trackio`, `trl-training`, and the others are unverified. Run `hf skills add <name> --dest <scratch>` for each before Phase 0 step 2, or drop them.
4. **Competitor check method (PLAN L277, L511).** docs/00 says the check used `arxiv:<id>` tags. Re-run with `HfApi().list_models(filter="arxiv:2611.05591")` and the same for LYNX. My free-text `search=` check returned nothing for both IDs, which is not conclusive.
5. **LYNX `--stage prefetch` is never run (PLAN L209, Phase 1).** Add it to Phase 1 step 3.
6. **`agy --dangerously-skip-permissions` (PLAN L229).** This runs the agent with no permission prompts on a machine that holds Modal and HF credentials. Run `agy` from a directory with no secrets, or drop the flag and use `--mode plan` for review-only tasks.
7. **Phase 0 objective contradicts the gate (PLAN L239).** "Verify all 3 Modal accounts/cards/spend caps" conflicts with the eligibility gate. Limit Phase 0 to the primary account until the reply arrives.
8. **Form timing (PLAN L474-485).** The form is not live (org card L145, "Opens Dec 5"). Run the dry-run the moment it opens, not on Dec 11. The org card (L343) says resubmission is allowed, so an early placeholder submission costs nothing.
9. **Modal volume names (PLAN L291, L329-334).** `cgrpo-vol` and `lynx-vol` are used in Phase 2 but never created in Phase 0 or 1. Name them in the Phase 1 commands.
10. **`$env:TRACKIO_DIR` (PLAN L333-334).** `trackio sync --project` and `--space-id` are verified (trackio 0.46.0 `--help`). The `TRACKIO_DIR` variable is not verified; check it in the installed source before use.
11. **Dataset tag `agent-traces` (PLAN L184, L189).** Not verified. Use plain `Dataset` or confirm the tag exists on the Hub.
12. **Modal "most science per fixed GPU budget" as a judging criterion (PLAN L17-18).** The org card says "Full judging criteria: TBD" (L253). Present it as a second-hand hypothesis, not a criterion.
13. **Community choice timing (PLAN L461).** One launch on Dec 12 gives voters about a day. Add a pre-freeze seed post on Dec 9 or 10 with the verdict table, and keep the Dec 12 launch.
14. **Single seed and training variance (PLAN L75, verdict text).** State that the CI covers evaluation sampling only, not training-seed variance, next to the verdict rule.
15. **Operating point for LYNX (PLAN L92).** "Whichever c matches DEER's 50-60% savings" must use DEER's measured savings from our own run, not the paper's, and the choice must be fixed before the GSM8K run.
16. **`hf repos create` flags (PLAN L176, L349, L363).** `--no-private` is valid (checked), and so is `--public`; pick one and verify with T9 immediately after creation.
17. **Phase 4 Dec 12 is too late for the scrub gate (PLAN L360-383).** T8 runs for the first time on Dec 11 at the earliest. Run T8 on the traces at the end of Phase 1 and again in Phase 4.

---

## Verified facts (what I checked, and the result)

| Claim | Check | Result |
|---|---|---|
| Deadline: Dec 13 23:59 AoE = Dec 14 17:29 IST | Arithmetic (AoE = UTC-12, IST = UTC+5:30) | Correct |
| Dec 5 2026 is a Saturday; Phase day labels | `date` | Correct |
| H100 $3.95/h, A100-80GB $2.50/h | `modal billing rates --profile <primary>` (read-only, 2026-12-05) | Correct; also A100-40GB $2.10, L4 $0.80, H200 $4.54 |
| docs/08 uses $4.29/h H100 | docs/08 L243-245 vs live rate | Stale; the plan's $3.95 is correct. docs/08 cost table is out of date |
| `H100!` avoids automatic H200 upgrade | Modal docs `guide/gpu` (Context7) | Correct |
| `modal.Image.pip_install_from_requirements(..., extra_index_url=...)` | Modal SDK `Image` reference (Context7) | Correct signature |
| `modal.Image.debian_slim(python_version=...)` | Modal SDK `Image` reference (Context7) | Parameter exists; plan does not use it (MUST-FIX 11) |
| `modal secret create --from-dotenv --force --profile` | `modal secret create --help` | Correct |
| `modal run --detach`, `modal profile list`, `modal volume get`, `modal billing report --for today --show-resources`, `modal skills install -g --claude -y` | `--help` on each | Correct |
| `hf repos create --type --sdk --private/--no-private --public` | `hf repos create --help` | Correct |
| `hf buckets create --private` | `hf buckets create --help` | Correct |
| `hf upload --repo-type` | `hf upload --help` | Correct |
| `hf auth whoami --json` | `hf auth whoami --help` | Invalid; only `--format` (MUST-FIX 10) |
| `hf skills add <name>` marketplace names | `hf skills add --help` | Syntax correct; the names themselves not verified |
| `claude mcp add -t http <name> <url>` | `claude mcp add --help` | Correct (`-t, --transport`) |
| `agy mcp add -t http <name> <url>` | `agy mcp add --help` | Correct (`-t` alias for `--type`) |
| `gitleaks version` and `gitleaks detect --source . --no-git` | `gitleaks --help` (8.30.1) | Correct |
| `trackio sync --project --space-id` | Installed trackio 0.46.0 in scratch venv, `trackio sync --help` | Correct |
| Container pins exist on PyPI: torch 2.5.1, transformers 5.1.0, peft 0.18.1, datasets 4.5.0, accelerate 1.12.0, safetensors 0.7.0, numpy 1.26.4, tqdm 4.67.3, tensorboard 2.20.0, trackio 0.46.0, gradio 6.33.0, modal 1.5.5 | PyPI JSON | All exist |
| C-GRPO pin set resolves on Python 3.10 | `uv pip compile --python-version 3.10` (scratch) | Resolves: transformers 5.1.0, huggingface-hub 1.33.0, trackio 0.46.0, torch 2.5.1; the cu121 index was not tested |
| `vllm==0.34.0` dependency pins | PyPI JSON `requires_dist` | Requires `transformers<5.23.0,>=5.16.1` and `torch==2.14.0`; plan's `transformers<5.0` is incompatible (MUST-FIX 1) |
| `modal` latest on PyPI | PyPI JSON | 1.7.0; the plan's `>=1.5.5,<2.0` is fine |
| `gr.Workflow` exists in gradio 6.33.0 | Wheel inspection (`gradio/workflow.py`, `gradio/workflow_api.py`) | Present |
| Judge example `neurips26-workflow-video-dubber` | HF Hub (`app.py`) | sdk gradio, tags include `gradio-workflow`, `app.py` uses `gr.Workflow` (2 references), 0 `gr.Blocks` |
| Harbor example `neurips26-rl-env-faq-2601.20251` | HF Hub (file list, tags) | Tags `rl-environment` and `harbor` present; layout `tasks/faq-adaptive-eval/` with `instruction.md`, `solution/solve.sh`, `environment/Dockerfile`, `tests/` (see SHOULD-FIX 2) |
| Explainer example `neurips26-explainer-razer` | HF Hub | sdk static, `index.html` |
| CGRPO commit `dd4af76` and MIT license | GitHub API | Commit exists (2026-09-30); license MIT |
| LYNX commit `e62c6c2` and no license | GitHub API | Commit exists (2025-12-24); `/license` returns 404, consistent with docs/09 |
| DEER license | GitHub API | MIT |
| Lor offers 1x L4, 8x H100, no A100-80GB; private beta | docs/02 s9 (L599: "private beta"); docs/10 L99 ("in private beta by invite only", "no credit terms on the page") | As stated in the docs; Lor not independently verified (no public pricing page) |
| LYNX claim numbers: 78.70% / 792 tok; DEER 69.14% / 716; CoT 75.97% / 1,751 | docs/09 Table 2 and L19, L371 | Consistent; gaps 9.56 pp (vs DEER) and 2.73 pp (vs CoT) |
| C-GRPO claim: 3.8 H100-h (C-GRPO), 11.7 H100-h (G=32), SE 2.5-3.5 pp at n=200-400 | docs/08 Table 2/7, L69, L101 | Consistent with plan's L71 |
| Competitor check: no Hub reproduction for either arXiv ID | HF `HfApi` free-text search (empty) and docs/00 s0 | Free-text check inconclusive; docs/00 method (tags) not re-run |
| Org card "Numbers: we re-run your code" | org card L245 | Confirmed (MUST-FIX 13) |
| Org card "organisers decide eligibility" | org card L357 | Confirmed (MUST-FIX 2) |
| Org card judging criteria "TBD" | org card L253 | Confirmed (SHOULD-FIX 12) |
| Em dashes in PLAN.md | grep | 0 (compliant with Agents.md) |

**Not verified (marked, not asserted):** `hf skills` marketplace names; Lor pricing and A100 availability; `$env:TRACKIO_DIR`; LYNX code compatibility with transformers 5.x (needs a compile plus import test); cu121 torch index resolution; whether the research transcripts actually contain LYNX source (the grep in MUST-FIX 7 decides this).

---

## Credit for v6 fixes (not re-raised)

- Disjoint LYNX verdict bands 2 and 3 are disjoint by construction (band 2 needs `CI upper(LYNX-DEER) < 3.0`, band 3 needs `point >= 3.0`). The problem in MUST-FIX 5 is the threshold value, not the disjointness.
- `--from-dotenv` for the Modal secret, with no token on stdout, is correct.
- `agy mcp add -t http` syntax is correct.
- `gitleaks version` replaces the broken winget step.
- `hf repos create --no-private` is a valid flag.
- The Discord eligibility question is correctly placed before any second-profile spend in Phase 0 step 1.

---

SCORE: 3/10
