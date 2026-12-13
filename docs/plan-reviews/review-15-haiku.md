# External validator review 15: docs/PLAN.md (v14)

**Target:** `docs/PLAN.md` v14, 44,238 bytes. Line numbers below refer to that file.
**Method:** Read PLAN.md in full. Checked it against `docs/sources/org-card-plaintext.md` (ground truth), `docs/00`, `docs/08`, `docs/09`, `docs/10`, `docs/13`, and the claim cards in `docs/sources/claimlist-llm-candidates.jsonl`. Ran the local CLIs (modal 1.5.5, hf 2.2.0, agy, codex, gitleaks, git-lfs, playwright, trackio 0.46.0 wheel). Queried PyPI, the GitHub API, `raw.githubusercontent.com`, the Modal docs, and the Hub. Scratch files went to the scratch-plan directory.
**Classes:** PLAN DEFECT (wrong fact, wrong decision, rule violation, missing phase or gate, broken budget, infeasible schedule). IMPLEMENTATION DETAIL (listed under Implementation notes unless no named gate would catch it before GPU spend).
**Fixed decisions not scored:** all ~$350 Modal credits usable now; both papers on Modal; the 40 KB cap is a fixed rule and the plan is scored against it.

---

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 5 | Most org-card rules are met (2 papers, public, Modal tick, human prose), but "one script from start to finish" is not met (MF-10), the E2 workflow lacks the required "side by side with earlier work" lane (MF-14), and the verdict field is misused (SF-3). |
| b | Factual correctness | 5 | Most facts check out (Modal rates, pins, claim quotes, SHAs, licenses, CLI flags). Wrong or mis-cited: docs/09 LYNX compute range (MF-2), "$61 both arms" presented as seed cost (MF-3), the "34% power" label (MF-5), DEER pin compatibility (MF-8), the "<40 KB" claim (MF-1). |
| c | Completeness end to end | 6 | Setup to submission is covered. Missing: third-workspace setup (MF-13), eval-throughput measurement (MF-6), T5 secret isolation (MF-9), E2 lane spec (MF-14). |
| d | Feasibility (one person, time, budget) | 4 | Phase 0 (Dec 5-6) packs user approvals, public Spaces and pre-registration into one night. Phase 1 needs two runners and two smoke gates before Dec 7, with a time-box for LYNX only. The budget fits the pool, but the LYNX cap is below the source's own upper estimate (MF-2) and the eval cap is unmeasured (MF-6). |
| e | Edge cases and exception handling | 5 | The risk table is good, but the R-CMP-01 fallback (A100-80GB) breaks the 18 h timeout (SF-4), the T4 "repeatable" check has no tolerance (SF-7), and the eval-cap trigger cannot be measured (MF-6). |
| f | E2E tests exercise real paths and gate phases | 4 | T1, T6 and T9 are real. T2 omits the DEER run that docs/13 requires (MF-8). T5 runs with owner secrets, so its "no secrets" criterion cannot fail (MF-9). |
| g | Agent, tool, MCP, skill orchestration and traces | 5 | The assignment matrix and CLI names are clear and mostly valid. But the clean-room worktree cannot be isolated as described (MF-12), the trace scope conflicts with itself (MF-11), and the scrub is partial (MF-11). |
| h | Compliance with Agents.md | 6 | No em dashes or en dashes in PLAN.md (0 found). No co-author lines. Pre-registration and E2E-first are present. But the plan is far from the "simplest direct path" (SF-8) and has no bug-fix E2E rule (SF-10). |
| i | Win potential (per award, demo, community) | 6 | Strong fit for Best Reproduction on Modal and the build categories. The C-GRPO accuracy verdict is likely INCONCLUSIVE by design (MF-5), and the stretch entries are gated. |
| j | Clarity and actionability | 5 | Commands and gates are specific. But the size cap is breached (MF-1), `n_seeds` and the k_bar window are undefined (MF-4, MF-7), and several rows contradict each other (MF-2, MF-3, SF-5). |

**Overall score = minimum of the ten = 4/10** (criteria d and f). The plan has 14 must-fix items. I would not bet on it as written.

---

## 2. MUST-FIX (all PLAN DEFECT)

**MF-1. Size cap and a false claim.** Location: L5, and the whole file.
Problem: PLAN.md is 44,238 bytes. That is over the 40 KB hard cap by 3.3 KB (at 40,960 B) or 4.2 KB (at 40,000 B). L5 says "Consolidated ... to <40 KB", which is false.
Fix: Remove at least 4.3 KB. Candidates: the §12 decision log, which restates docs/12; the §1.2 win-thesis prose, which repeats §3; and the §9 tail list. Then correct L5 to the measured size.

**MF-2. LYNX compute range is misquoted and the cap is below the source's upper bound.** Location: L246 (§7 LYNX row), L211.
Problem: L246 cites docs/09 for "11.5-16.5 A100-h". docs/09 §3.4 (table total, line 252) says "about 12-18 A100-h, about $32-48" (costed at $2.69/h). At the live $2.50/h, 18 h is $45, which is above the $42 cap for build-math plus train-calib-eval.
Fix: Correct the citation to docs/09 §3.4. State which of its rows are in scope (the grader and cue ablations and MATH-500 are not, say so). Then either raise the LYNX stage cap to at least $45 (<W2-profile> total to $50), or state explicitly that the L202 cut at >$35 is the controlling gate and what happens between $35 and $45.

**MF-3. Second-seed cost is understated and the stretch bounds are wrong.** Location: L83 (second-seed trade-off), L208 (Dec 9 gate), L249 (stretch seeds row), L256 (max stretch row).
Problem: "~$61 both arms" is 15.5 H100-h x $3.95 = $61.2, which is GPU only. The seed-0 row (L242) adds eval (up to $15) and CPU (about $7). An extra both-arms seed is therefore up to about $83 all-in. A C-GRPO-only extra seed (about $15 GPU) also excludes its eval and CPU. The user makes the Dec 9 choice on the understated figure. The max-stretch lower bound of $141.81 (L256 = $111.81 + $30) also omits E4's $10 (L217, L249).
Fix: Show GPU-only and all-in figures side by side for each option. Recompute both bounds of the stretch row with E4 included, and show the arithmetic.

**MF-4. `n_seeds` is undefined per arm.** Location: L81-82 (accuracy and overall rules), L208 (option b).
Problem: The rules use `n_seeds` for a pair of arms that may have different seed counts. Option (b), a C-GRPO-only second seed, gives 2 seeds for C-GRPO and 1 for the baseline. The text does not say whether accuracy can be VERIFIED in that case.
Fix: Define `n_seeds` as the minimum over the two arms. State in the pre-registration that option (b) can never yield an accuracy VERIFIED. Commit this before Seed 0.

**MF-5. The "34% power" is mislabeled, and a faithful reproduction is more likely INCONCLUSIVE.** Location: L79 (power sentence), L81 (accuracy rule).
Problem: The sentence says "~34% unpaired (~52% paired) power at -3.0 pp when D=0". Recomputed: with unpaired SE 1.93 pp, the VERIFIED accuracy clause (L_D > -3.0) needs the point estimate above +0.78 pp when the true difference is 0. That has probability about 0.34. With paired SE 1.5 pp it is about 0.52. So a faithful reproduction passes the accuracy clause only about a third of the time, and the overall C-GRPO VERIFIED probability cannot be higher than that. The rule as written makes a correct reproduction INCONCLUSIVE most of the time.
Fix: Relabel the figure as P(pass | D=0). Choose the VERIFIED margin, the one-sided level and the seed count so that P(pass | D=0) is at least 0.8, for example a margin of -5 pp or more seeds. Publish the power table in §3.1 and T3. The -3 pp in the card is derived for falsification, so it need not be the VERIFIED margin. Changing the margin is a user decision; the plan should present the table and ask for it.

**MF-6. The eval-cost gate cannot measure eval cost.** Location: L77 (fallback), L198 (cost gate), L206 (eval cap), L268 (T1 row).
Problem: The $15 eval cap and the switch to greedy primary depend on the cost of 1,319 x 32 samples at 256 tokens, plus a 512-token run. T1 is a 20-step training smoke, so it cannot measure that. docs/08 §3.4 gives "$10-25 [INFERRED], unmeasured" for n_eval 200-400 at K_max 32, both arms. Linear scaling to n=1,319 gives roughly $33-83 [INFERRED], before the 512-token run. The cap will probably trip, but the gate cannot see it.
Fix: Add to T1 a timed eval of a fixed subset (for example 50 items x 32 samples, both arms, at 256 and 512 tokens). Extrapolate linearly to n=1,319. Write the primary-metric choice into the pre-registration before Seed 0.

**MF-7. k_bar is defined on four prompts.** Location: L76 (batch_size=4), L80 (k_bar at step 300).
Problem: k_bar is the mean "at step 300". With batch_size=4 that is four prompts, so U_k and the 12.4 VERIFIED-strong cut are undefined. docs/08 L176 notes that generated and consumed counts can differ, and the card's 10.4 is a training-run quantity. The plan does not say how it maps to 10.4.
Fix: Define k_bar as the mean over a stated window (for example steps 251-300, about 200 prompts). Give the CI method (prompt-level bootstrap over that window). Say that the primary count is "generated" and how it relates to the card's 10.4.

**MF-8. DEER pins conflict with the LYNX container, and T2 skips DEER.** Location: L107 (LYNX container clones DEER), L153 (LYNX pins), L199 (Phase 1 step 3), L269 (T2 row).
Problem: (a) DEER's requirements at the pinned commit c9dd19fb (fetched from raw.githubusercontent.com) pin `vllm<=0.6.1`, `sympy==1.12`, `antlr4-python3-runtime==4.11.1` and `latex2sympy2==1.9.1`, and list `flash_attn`. The plan's container pins `vllm==0.34.0` and `sympy==1.14.0`. (b) docs/13 T2 requires running 20 official DEER problems inside the smoke test. The plan's T2 row (L269) does not. The first DEER failure would then land in the paid Dec 8 run (L206).
Fix: Give DEER its own Modal image with its own pins (recommended), or show that DEER runs on the vllm 0.34 image. Either way, add "DEER on 20 items" to the T2 pass criterion and to §4.3.

**MF-9. T5 cannot fail on secrets.** Location: L189 (HF secret on two workspaces), L272 (T5 row).
Problem: docs/13 T5 specifies "unsetting all owner secrets". The plan's T5 runs --smoke in the owner's workspace, where the `huggingface` secret exists. So the "0 missing secrets" criterion cannot fail. Modal secrets are per environment (`modal environment --help`: "Each environment has their own set of Secrets").
Fix: Run T5 in a fresh Modal environment (`modal run -e <fresh-env> ...`) with no secret attached. Require the scripts to start without `HF_TOKEN` (both models are ungated). Make that the pass criterion.

**MF-10. "One script from start to finish" is not met.** Location: L161 (CLI `--stage` values), L117-125 (repo layout), L131.
Problem: The org card requires "Code: One script that runs the experiment from start to finish" (What to submit). The runners expose partial stages (none, prefetch, train-eval, build-math, train-calib-eval). LYNX needs three manual invocations.
Fix: Add `--stage all` to `repro_cgrpo.py` and `repro_lynx.py`. It chains the stages and writes the verdict. Keep the individual stages for resumption. Use `--stage all` in T5.

**MF-11. Trace scope conflicts with itself, and the scrub is partial.** Location: L88 vs L178 (scope), L178, L222 and L275 (scrub method).
Problem: (a) L88 says "All agent sessions are published". L178 says "paper-relevant only", and does not define that term. (b) The scrub is a "human read-through (first/last 200 lines)" per transcript. The middle of a long session is never read. The org card requires removal of personal data, tokens and keys before publication.
Fix: Define one scope, for example "every hackathon-slug .jsonl that touches either paper, listed in MANIFEST.csv". Make the gate a full-text scan of every published file (gitleaks, the denylist, the `C:\Users` and email patterns; zero hits required). Add a human check of the scan report and a random sample of lines.

**MF-12. The clean-room worktree is not isolated.** Location: L88 (provenance and isolation), L107, L178 (lynx-reimpl row), L293 (R-LIC-01).
Problem: L88 says the isolated session sees "only paper PDF, paper-only spec, runner skeleton". But `lynx-reimpl` is a git worktree of this repo, and `origin/main` contains `docs/08` and `docs/09` (verified with `git ls-tree origin/main docs/`). docs/09 contains the farukakgul/LYNX code walkthrough. Every new session on this machine also loads the global instructions and the memory index, which mention LYNX. As written, REPORT.md would state an isolation that did not happen.
Fix: Create `lynx-reimpl` as an orphan branch holding only the paper PDF and the paper-only spec, with no docs/ tree. State in REPORT.md what the session loaded (global instructions and memory). Or drop the isolation claim and keep only the "not clean-room" disclosure.

**MF-13. The third Modal workspace has no set-up step.** Location: L188-189 (Phase 0 steps 1-2), L208, L217, L249.
Problem: Only `<W1>` and `<W2-profile>` are configured in Phase 0. Seeds 1-2 and E4 depend on the third workspace, which has no profile check, no billing check, no HF secret and no prefetch step. Modal Secrets and Volumes are per environment, so the prefetch and secret cannot be assumed to carry over.
Fix: Add the third workspace to Phase 0 steps 1-2 (profile, `modal billing rates`, 1-second A10G check, `huggingface` secret). Cost its re-prefetch in §7 (not yet costed).

**MF-14. The E2 workflow app lacks the required "side by side" lane.** Location: L25 (E2 description).
Problem: The org card requires a workflow app that "runs the paper's method side by side with earlier work on the same input, or connects it to another model" (What each entry needs). L25 describes a "3-lane Budget Dial" that computes q, k and coverage from stored reward vectors, but does not name the lanes. docs/12 §D3 (Option 3A) names the earlier-work lane (static GRPO G=32).
Fix: Name the lanes in L25 and §3.1: the C-GRPO lane and the static G=32 lane, run on the same stored input, with the static lane's cost shown.

---

## 3. SHOULD-FIX

**SF-1. CI scope and labels.** L79 and docs/08 L286. The plan's CIs are item-level bootstrap intervals. They cover eval sampling only, not training-run variance. The text mixes sources: docs/08 L69 uses about 3 pp as the binomial SE at n=200-400, and L286 applies that per run. State that the CI is item-level. State how the CI is built at n_seeds=2 (pooled or per seed). Decide whether a single-seed FALSIFIED on accuracy is allowed, since an item-level CI from one run can falsify a faithful run if run-to-run noise is larger than assumed.

**SF-2. LYNX rests on one probe seed.** L89-94. Retrain the probe with 3 seeds on the saved features (CPU, $0) before the verdict. Report the spread.

**SF-3. Verdict value.** L325. The form takes verified, falsified or inconclusive with a short reason (What to submit). "Split statement" is not a value. Submit "inconclusive" and put the split in the reason text.

**SF-4. R-CMP-01 fallback breaks the timeout.** L287, against the 18 h timeout at L199 and L288. A100-80GB is roughly 2x slower [INFERRED], so the 11.7 H100-h static arm would take about 23 h. Prefer bare `H100` and disclose the device; Modal's docs say the auto-upgrade does not change the cost (docs/guide/gpu). Or split the arms into two functions. Or set the fallback timeout to 24 h, which is Modal's documented maximum (docs/guide/timeouts).

**SF-5. Two CPU rates in the plan.** L236 uses about $0.22/h for CPU and RAM [INFERRED]. L242 uses about $7 per seed, which matches docs/08's $0.45 per container-hour (4 cores, 32 GiB). Live rates from `modal billing rates` are CPU $0.0473/core-h and memory $0.008/GiB-h. So 2 cores with 16 GiB is $0.22/h, and 4 cores with 32 GiB is $0.45/h. Pick one container size and use it in both rows.

**SF-6. Caps are checked only after each job.** L258. A detached 12-18 h run can overrun its cap before anyone looks. Record each workspace's balance in G0. Check whether Modal offers a spend limit before launching a detached job. State what happens when a job reaches its cap. (Spend-limit availability is not verified here.)

**SF-7. T4 has no tolerance and no action.** L271 and L164-165. Name the tolerance (for example identical k_bar and per-step loss to 1e-4 over 5 steps) and the action on failure (drop the determinism claim from REPORT.md and disclose).

**SF-8. The plan is not the simplest direct path (Agents.md rule 4).** Ten gates, three trace pipelines (ML Intern staging, the Claude slugs, agy), two repro Spaces, Trackio Spaces, a staging bucket, model and dataset repos, and stretch E4 and E6. Cut the Trackio Spaces and use local trackio plus `trackio sync`, which the plan already names. Consider dropping the staging bucket in favour of the Modal Volume the plan already uses. Mark which gates are optional. This also helps MF-1.

**SF-9. "Have agy review in same view" is undefined.** L199. Give the command (`agy -p ... --model gemini-4-hydrogen-medium --mode plan`), its input files, and its output path. The flags are valid (`agy --help`, `agy models`).

**SF-10. No bug-fix E2E rule (Agents.md rule 5).** Add one line to §6: every fix starts from a failing E2E test (T1, T2, T6 or T9) that reproduces the user-visible failure.

**SF-11. Schedule has one time-box.** L187-202. Phase 0 (Dec 5 to Dec 6 AM) needs user-only actions (the ML Intern G0 session, the LYNX issue text, public Spaces) and pre-registration. Phase 1 needs two runners, two smoke gates and the LYNX clean-room spec before Dec 7. Only LYNX has a time-box (L202). Add a C-GRPO time-box (for example Dec 7 12:00 IST) with a stated fallback, such as dropping T4 or running the disclosed 100-step protocol.

**SF-12. Public pre-registration Spaces (L192) are a trade-off, not a defect.** Making both papers public on Dec 5-6 announces them before the Dec 9-10 posts, which cuts against the zero-competition thesis (L21). The org card requires public Spaces at submission, not earlier. Flag this to the user and let them decide the timing.

**SF-13. Unlabelled inference on the LYNX Hub license.** L87 says the Hub apache-2.0 tag "covers Hub README.md + PDF only". That scope is an inference. Mark it [INFERRED] or cite the Hub file. Verified: the Hub model `farukakgul/LYNX` carries `license:apache-2.0`; the GitHub repo has `license: null`; its LICENSE path returns 404.

---

## 4. Implementation notes (not must-fix; each fails at $0 or is caught by a named gate)

- ruff is not installed locally, and it is absent from the `.venv-qa` list (L190). T3 runs `ruff check` (L200, L270). Pin it. The trackio dev extra pins `ruff==0.9.3`.
- L134: `hf repos create` for Spaces needs `--sdk` ("Required when --type is set to 'space'", `hf repos create --help`).
- L166: `--n-items` and `--c` appear in the text but have no row in the §4.4 CLI table.
- `modal app logs -n/--tail` is a valid integer option. A server-side line limit is unverified; T1 should count lines.
- C-GRPO torch 2.5.1 needs the cu121 wheel index (docs/08 §2.3). The image spec must set it.
- T2 cost cap is $3 (L245) but docs/13 T2 says `<= $2`. Pick one.
- `lor session inspect` (L180) is unverified. Lor is overflow only, and no Lor CLI is installed here.
- The Phase 2 CLI (L205) does not say whether both C-GRPO arms run in one container (15.5 h sequential) or two (11.7 h parallel). docs/08 §3.4 recommends parallel. The timeout and the Dec 8 collection time depend on this.
- The `.gitattributes`, LFS and T5 fresh-clone steps are sound; `git-lfs` 3.7.1 is installed.

---

## 5. Verified facts (what I checked and what I found)

- **Org card:** 5 papers per person; solo; "No build entry, no award"; Best Reproduction on Modal $5,000 Modal; workflow, explainer, open artifact and community each $1,000 Modal; falsification $1,000 Lor; RL environment $1,000 Maritime; deadline Dec 13 23:59 AoE; form opens Dec 5. The plan's prize table (L19-L30, L53-L56) matches.
- **Deadline arithmetic:** Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST (L10, correct). Dec 5 2026 is a Saturday, Dec 7 a Monday, Dec 12 a Saturday, Dec 13 a Sunday. The plan's dates are correct.
- **C-GRPO claim card** (`claimlist-llm-candidates.jsonl`): the quote at L75 is exact.
- **LYNX claim card:** Table 2 values in L89-94 are exact (LYNX c=0.90 78.70%, 792 tokens, -54.8%; DEER 69.14%, 716 tokens, -59.1%; full CoT 75.97%, 1,751 tokens). The +9.56 and +2.73 differences are correct.
- **Statistics:** binomial SE at p=0.57, n=1,319 is 1.36 pp (correct). Unpaired SE of D is 1.93 pp (correct). The 34% and 52% figures were recomputed (MF-5).
- **Budget sums:** <W1> = 4.31 + 72-84 + 3.5-4 = 79.81-92.31, cap 95 = 6 + 84 + 5. <W2-profile> = 1.75-2.25 + 29-42 + 1.25-1.75 = 32-46, cap 47 = 3 + 42 + 2. Core 111.81-138.31 is correct arithmetic (but see MF-2, MF-3).
- **Modal rates** (`modal billing rates`, run locally): H100 $3.95/h; A100-80GB $2.50/h; CPU $0.0473/core-h; memory $0.008/GiB-h. The plan's L236 matches. docs/08 §3.4 uses stale $4.29 and $2.69 from the pricing page.
- **Modal docs:** `gpu="H100!"` avoids the H100-to-H200 auto-upgrade, and the auto-upgrade does not change cost (docs/guide/gpu). Function timeout maximum is 24 h (docs/guide/timeouts). The plan's 64800 s (18 h) is within it.
- **Modal CLI** (modal 1.5.5, local): `modal run --detach --profile`, `modal app logs -n/--tail --timestamps`, `modal billing report --for ... --show-resources`, `modal billing rates`, `modal profile list`, `modal secret create --from-dotenv`, `modal token new` all exist. Secrets are per environment.
- **hf CLI** (2.2.0): `hf auth whoami --format json` (and `--json`) valid. `hf repos create --type --sdk --no-private` valid; `--sdk` required for Spaces. `hf upload`, `hf download`, `hf jobs logs` and `hf skills` exist.
- **agy:** `-p`, `--model gemini-4-hydrogen-medium` (listed by `agy models`), `--mode plan`, and `agy mcp add -t http <name> <url>` are valid (flags before the name).
- **Other tools present:** codex-cli 0.167.0; gitleaks 8.30.1; git-lfs 3.7.1; playwright 1.63.0; rg 15.2.0; uv 0.11.29. ruff and the `lor` CLI are not installed.
- **trackio 0.46.0** (wheel inspected): extras `gpu` and `mcp` exist; `trackio sync` exists; `TRACKIO_DIR` and `TRACKIO_BUCKET_ID` exist.
- **gradio 6.33.0** (PyPI): extras `mcp` and `oauth` exist.
- **PyPI pins (§4.3):** every pin resolves: vllm 0.34.0, torch 2.14.0 and 2.5.1, transformers 5.1.0 and 5.22.2, peft 0.18.1, datasets 4.5.0 and 5.2.0, accelerate 1.12.0 and 1.16.0, scikit-learn 1.9.1, sympy 1.14.0, numpy 2.3.5, tqdm 4.70.1, safetensors 0.7.0, pandas 3.1.2, plotly 7.2.0, modal 1.5.5, tensorboard 2.20.0, trackio 0.46.0. vllm 0.34.0 requires torch==2.14.0 and transformers >=5.16.1,<5.23.0, which the plan's pins satisfy.
- **C-GRPO pins (L152):** identical to upstream `requirements.txt` (docs/08 §2.3). Repo is MIT; commit `dd4af76` exists (GitHub API).
- **DEER:** MIT; commit `c9dd19fb` exists; requirements conflict with the LYNX container (MF-8).
- **LYNX:** GitHub `farukakgul/LYNX` has `license: null`, LICENSE returns 404, commit `e62c6c2` exists. Hub model `farukakgul/LYNX` is tagged `license:apache-2.0` (SF-13). No Hub dataset or Space exists at that id.
- **Hub RL environment** `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (dataset) layout: `tasks/faq-adaptive-eval/{environment/Dockerfile, instruction.md, solution/, task.toml, tests/}`. The plan's `tasks/adaptive-budget-math/` mirrors it (correct).
- **Risk IDs:** docs/13 has 43 unique IDs. The plan maps 15 in a table and lists 28 by range (for example `R-REP-01..05/08`). The total of 43 is consistent. No phantom ID.
- **Dashes:** PLAN.md contains 0 em dashes and 0 en dashes.
- **Transcript slugs:** the hackathon worktree slug (`C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research`) has 18 .jsonl files, counted recursively. The `C--Dev-NeuripsXMLIntern` slug has 0. The plan's first glob entry is empty, which is harmless.

---

## 6. Overall

The plan is well organised, most of its facts check out, and it is close to actionable. But it has 14 must-fix items. Three of them (MF-5, MF-6, MF-7) mean the pre-registered rules and gates cannot do what they claim, so a faithful run is more likely to be labelled INCONCLUSIVE than VERIFIED and the budget gate cannot see the eval cost. Two more (MF-8, MF-9) mean a gate that should catch a failure does not run. Several others are missing phases or wrong numbers that the user would act on.

The overall score is the minimum of the ten criteria: **4/10**.

SCORE: 4/10
