# External Audit of docs/PLAN.md (v8) - Review 09 (Haiku)

**Auditor role:** external, strict validator. Not the author of the plan.
**Audited file:** `docs/PLAN.md` (v8, 576 lines, read in full).
**Ground truth used:** `docs/sources/org-card-plaintext.md`, `docs/sources/claimlist-llm-candidates.jsonl` (claim cards for 2611.05591 and 2512.05325), `docs/00`, `docs/01`, `docs/02`, `docs/08`-`docs/13`, `Agents.md` rules as restated in the project context, and live checks listed in Section 4.
**Earlier reviews** (`review-01` to `review-08`) were read only for context. Every conclusion below was checked independently.

---

## 1. Criterion scores

Overall score = minimum of the ten criteria.

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| (a) | Rule compliance and eligibility | 5 | E1 is counted as a build entry, which the org card does not allow (Must-fix 1). The VERIFIED bands are looser than the claim cards (Must-fix 3, 4). The 2nd/3rd account path is conditional, which is acceptable, but it relies on a question to organisers that is not yet worded. |
| (b) | Factual correctness | 5 | The RL-env reference tree in Section 4.1 is wrong (Must-fix 5). The DEER "6.5-7.3 h" figure is unsourced and contradicts docs/09 (Must-fix 2). The farukakgul/LYNX license claim is worded wrongly (SF-3). Most CLI flags, PyPI pins, MIT/404 license facts and the deadline conversion are correct. |
| (c) | Completeness, setup to submission to promotion | 6 | The C-GRPO upstream code path into the image and the judge re-run is not specified (Must-fix 7). The ML Intern trace path does not match the trace format the org expects (Must-fix 6). Submission, promotion and freeze steps are present. |
| (d) | Feasibility for one person in time and budget | 4 | The LYNX default path claims to fit an 8.0 A100-h cap, but the plan's own DEER figure alone is 6.5-7.3 h, and the job timeouts sum to 14 h (Must-fix 2). Eight days carry about 6 QA scripts, two LYNX runners, a from-paper re-implementation, two Spaces, two Trackio Spaces and Playwright QA. |
| (e) | Edge cases and exception handling | 5 | The risk table (Section 9) is extensive and the H100-to-A100 fallback is disclosed. The C-GRPO accuracy verdict is a coin flip even when the true effect is zero (Must-fix 3). The LYNX `c` choice is data-dependent (Must-fix 4). There is no in-job spend guard for HF Jobs. |
| (f) | E2E tests that exercise real code paths and gate each phase | 6 | T1-T10 are real GPU, Hub and browser checks with pass criteria, and the gates are mapped to phases. Phase 2 (main runs) has no pass criterion, and nothing checks that the judge's `--smoke` path matches the paper's pinned pipeline. |
| (g) | Agent, tool, MCP, skill orchestration and trace publication | 5 | Trace publication is wrong for ML Intern: "Download trace" gives raw chat-ui JSON, not the Session Traces JSONL that "Publish Trace" writes (Must-fix 6). MCP and skill commands are valid (verified in Section 4). The agy transcript path is unverified. |
| (h) | Compliance with the user's Agents.md rules | 6 | No em dash or en dash in PLAN.md (verified, 0 occurrences). The no-co-author rule and the swarm-approval rule are embedded. The "simplest direct path" rule is breached by two parallel LYNX runners and six QA scripts (Must-fix 8). |
| (i) | Win potential per targeted award, incl. demo and community choice | 6 | Strong narrative and the right build categories. E2 is described as running "the paper's method", but it replays stored rollouts, which judges may read as a lookup (SF-5). Community Choice depends on a dated seed post and a launch that are feasible. |
| (j) | Clarity and actionability (commands, names, dates) | 5 | Commands are mostly valid (Section 4). Budget totals appear in at least four different forms ($94-108, $94-138, $108-135, $124-260), and the Phase 2 cost ($16.25-18.25) does not match the ledger ($18-20) (SF-2). |

**Overall score: 4 (minimum of the ten criteria: (d) feasibility).**

---

## 2. MUST-FIX list (numbered; each item has location, problem, exact fix)

1. **E1 is not a build entry; the "5 core build entries" count is wrong.**
   - Location: `docs/PLAN.md` L13 ("paired with 5 core build entries"), L28 ("all 5 core build entries (E1, E2, E3, E5, E7)"), L82 ("Build entries (Paper 1)" block heading, which lists E1 as a build entry). The same error is in `docs/12` L35, L38, L340 and L367.
   - Problem: The org card (`org-card-plaintext.md` L79, L81, L115-125) defines five build categories: RL environment, workflow app, explainer, falsification, open artifact. A reproduction Space (E1, and `repro-2512.05325-lynx` in the P2 row) is the required reproduction, not a build category. The plan therefore has 4 core build entries (E2 workflow, E3 open artifact, E5 explainer, E7 open artifact), not 5.
   - Fix: Change L13 and L28 to "4 core build entries (E2, E3, E5, E7) plus the E1 reproduction Space". Rename the L82 heading to "Reproduction Space (E1) and build entries (Paper 1)". Apply the same correction in `docs/12`, or add an errata note there.

2. **The LYNX default budget is not supported by sources and its job timeouts exceed the cap.**
   - Location: `docs/PLAN.md` L460 (HF Jobs row: "DEER (`~6.5-7.3h`, `~$16.25-18.25`)", "<=8.0 A100-80GB", "$18-20"), L399, L462-464, L322, L336-342, L364-375 and the timeouts `--timeout 1h`, `1h`, `8h`, `4h`.
   - Problem: The figure "DEER ~6.5-7.3 h" appears only in `docs/PLAN.md` (verified by grep across `docs/`). `docs/09` L241-252 estimates DEER on GSM8K at 0.5-1 h ($1-3) and the full LYNX pipeline at 12-18 A100-h ($32-48 at $2.69/h). The plan's default therefore rests on an input that the research dossier does not contain. Separately, the timeouts sum to 1 + 1 + 8 + 4 = 14 h against an 8.0 A100-h cap, and the single `build-math` timeout of 8 h equals the whole cap. Nothing in the plan enforces the cap. Expected stage costs at reduced scope are not computed anywhere.
   - Fix: (i) Replace the 6.5-7.3 h figure with a per-stage estimate derived from `docs/09` L243-252, scaled to 1,000+500 problems and 25 events (label it `[INFERRED]`). (ii) Set job timeouts so their sum is at most 8.0 h, and set each later job's `--timeout` to the remaining cap. (iii) Add a gate: after T2, if the projected total exceeds 8.0 A100-h, run the documented cut (GSM8K full, MATH-500 dropped) before starting the next job. (iv) Show the arithmetic in the Section 7 ledger row.

3. **The C-GRPO VERIFIED accuracy rule is a coin flip even if C-GRPO matches G=32, and the k threshold is looser than the claim.**
   - Location: `docs/PLAN.md` L75-81 (SE table, VERIFIED, FALSIFIED), and the accuracy leg `L_D > -3.0 pp`.
   - Problem: With the plan's own SE (unpaired `SE(D) = 1.93 pp`, from `sqrt(2) x 1.36`), `L_D = D_hat - 1.96 x SE > -3.0` requires `D_hat > +0.78`. If the true `D = 0`, that happens with probability about **34%**. With the paired SE of 1.5 pp it is about **51%**. For 80% power at `D = 0`, the margin must satisfy `M >= 2.80 x SE`, which means `M >= 5.4 pp` (unpaired) or `M >= 4.2 pp` (paired). Separately, the claim card (`claimlist-llm-candidates.jsonl`, line 617) says C-GRPO uses **10.4** rollouts per prompt (68% reduction) and reaches pass@1 **57.2%** versus 54.8%. The plan's VERIFIED threshold is `U_k <= 16`, which is 50% savings and is weaker than the claim. A judge reading "verified = you got the same result" will compare against 10.4 and 57.2.
   - Fix: (i) Either pre-register a non-inferiority margin `M` with at least 80% power at the actual `n` (state `M >= 5.4 pp` for unpaired SE, or measure the paired SE from a pilot and state `M >= 2.80 x SE_paired`), or state the bootstrap precision that the 1,319-item set can deliver. (ii) Add an explicit "claim-match" column: VERIFIED-strong if `k_bar` is within the claim's 10.4 +/- a stated tolerance and `D >= -M`, and VERIFIED-weak (the current 16 threshold) reported as weaker. (iii) Quote the claim-card text (10.4 rollouts, 57.2 vs 54.8) in `cgrpo-repro/README.md`.

4. **LYNX VERIFIED allows a result below the full-CoT baseline, and the operating point `c` is chosen from data.**
   - Location: `docs/PLAN.md` L99 ("`c in {0.95, 0.90, 0.80}` matches DEER's measured 50-60% token savings from our own DEER run"), L105 (`|c - 2.73| <= 3.0`, so `-0.27 <= c <= 5.73`), L372 (Phase 2 step 2, "lock c matching DEER's measured 50-60% savings before verdict").
   - Problem: (a) The claim card (`claimlist-llm-candidates.jsonl`, line 80) states LYNX "is about 9.6 points more accurate than DEER ... and also beats the full-length baseline". The plan's VERIFIED window admits `c` in `[-0.27, 0)`, that is, LYNX slightly below CoT. (b) `c` is selected from DEER's savings measured on the same GSM8K set that the verdict uses. That is a data-dependent choice inside a pre-registration. The claim card's falsification condition (line 80) refers to the operating point with savings similar to DEER, so the choice is defensible, but it must be fixed before any run.
   - Fix: (i) Pre-register `c = 0.90` as the single primary operating point (the paper's point), and report 0.95 and 0.80 as sensitivity only. (ii) Require `c > 0` for VERIFIED (for example `c > 0` and `U_c >= 0`), so that "beats CoT" holds. (iii) Record the pre-registration hash before the DEER run, not only before the verdict comparison.

5. **The RL-env reference tree in Section 4.1 is wrong.**
   - Location: `docs/PLAN.md` L151-165 (`cgrpo-rl-env/tasks/adaptive-budget-math/...`), L409 (`tasks/adaptive-budget-math/tests/{...}`), and Open Question 5 at L575 ("Copy structure ... on Dec 9").
   - Problem: Verified with `huggingface_hub.list_repo_files('Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251')`. The real layout is: top level `README.md`, `.gitattributes`, `make_variants.sh`, `baselines/` (four `solve.sh` and `estimator.py` pairs), `tools/` (`build_env_data.py`, `calib_models.npz`, a calibration log), `runs/`, and `tasks/faq-adaptive-eval/` with `environment/{Dockerfile, data/history.npz}`, `instruction.md`, `solution/{estimator.py, fit_faq.py, solve.sh}`, `task.toml`, `tests/{Dockerfile, agent_runner.py, hidden_test.npz, test.sh, verifier.py}`. There is no `adaptive-budget-math` directory and no `tests/` path that matches the plan. The plan also treats the layout as settled in Section 4.1 while Open Question 5 says it is unverified.
   - Fix: Replace the L151-165 tree with the verified layout above, rename the task to `tasks/adaptive-budget-math/` only if the plan keeps that name (then note the rename), and change Open Question 5 to "verified 2026-12-05 via `list_repo_files`; re-check on Dec 9".

6. **The ML Intern trace flow produces the wrong format and skips the named button.**
   - Location: `docs/PLAN.md` L264 (Section 5 "Download trace"), L421 (Phase 4 step 1, "Download trace"), R-HUB-02 at L507.
   - Problem: `docs/02` L92 says "Download trace" downloads raw `chat-ui-conversation-trace` JSON (`v1`). `docs/02` L93 says "Push trace to a dataset" (the "Publish Trace" button named in the rules) calls `POST /api/v2/conversations/{id}/export/dataset`, defaults to `<username>/hf-chat-traces`, and writes `<id8>-<slug>.jsonl` in Session Traces Format. The plan's flow (download raw JSON, scrub, upload with `hf upload`) gives a different file type from the one the hackathon describes, and does not use the button the rules name. The org card (L211) describes the required trace as "the log of your AI agent session, saved to a Hub dataset", and `docs/01` L327 requires a "Session Traces Format" dataset with `viewer_mode: traces`.
   - Fix: Use "Push trace to a dataset" into a private staging dataset. Download the `.jsonl`, scrub it locally, then upload it to the public `*-traces` repo with the `viewer_mode: traces` card. Delete the staging dataset afterwards. Update L264, L421 and R-HUB-02 to match. Mark any step not yet seen in the UI as `[UNVERIFIED]`.

7. **The C-GRPO upstream code has no install path into the Modal image or the Space.**
   - Location: `docs/PLAN.md` L133-143 (Space layout, no upstream code), L327 ("Inspect `grpo_loss.py` and `conformal.py` in `AryaFayyazi/CGRPO`"), L544 ("C-GRPO & DEER MIT notices intact").
   - Problem: Nothing in the plan says how `AryaFayyazi/CGRPO` at `dd4af76` gets into `repro_cgrpo.py`'s image. It is not vendored, and no `git clone` appears. A judge's fresh-clone run (T5) therefore cannot reproduce the code path. The L544 license check is vacuous if nothing is vendored.
   - Fix: Choose one and state it. Option A (recommended): pin the clone in the image, for example `modal.Image.debian_slim(...).run_commands("git clone https://github.com/AryaFayyazi/CGRPO /opt/cgrpo && git -C /opt/cgrpo checkout dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05")`, document it in `cgrpo-repro/README.md`, and make the T5 network dependency explicit. Option B: vendor the files into `cgrpo-repro/upstream/` with the MIT `LICENSE` and copyright notice, and make L544 check that file. Either way, record the choice in `REPORT.md`.

8. **Two LYNX runners and six QA scripts break the "simplest direct path" rule.**
   - Location: `docs/PLAN.md` L170 (`repro_lynx.py`, "ONLY IF <W2-profile> = yes"), L171 (`lynx_hfjob.py`), L132 and L197-209 (`scripts/` with six QA scripts), L234 (both runners pinned), and the T2/T4/P2 commands at L336-342 and L375-377.
   - Problem: The user's Agents.md rule says: for one-off operational work, use the simplest direct path, and do not build wrappers, policy layers, custom verifiers or automation unless a concrete blocker justifies it. The plan keeps two LYNX runners that share one CLI contract, and the Modal one is only used if an organiser reply arrives. Each runner adds code to test and maintain. The six QA scripts are defensible for T8 (PII scrub), but `check_results_consistency.py`, `check_links_logged_out.py` and `test_fresh_clone.py` add more machinery than a checklist.
   - Fix: Ship one LYNX runner (the HF Jobs `lynx_hfjob.py`, which is the default). Remove `lynx-repro/repro_lynx.py` from the core deliverables and move it to an "if <W2-profile> is confirmed" appendix that is written only after the reply. For the QA scripts, keep the PII/secret scan and the fresh-clone check, and replace the other three with a documented manual checklist (or justify each one in one line against the Agents.md rule).

9. **Phase 2 has no pass criterion and no gate.**
   - Location: `docs/PLAN.md` L400 ("Gate / E2E Test: Pre-registered verdict scripts run; `modal billing report` checked"), L397-401.
   - Problem: Phase 2 produces the central results but its gate only says that scripts "run". A run that exits 0 with wrong numbers would pass. There is no check that the reported numbers were produced by the pinned commits.
   - Fix: Gate Phase 2 on: (i) the output JSON validates a schema (`results/paper_vs_ours.json`), (ii) the git SHA of the code and the container lock hash are recorded in the JSON, (iii) the verdict is computed by a function that is covered by the T3 unit tests on fixtures, and (iv) the cost row in the ledger matches `modal billing report` or the HF Jobs usage, within a stated tolerance.

10. **The budget ledger has conflicting totals; one that gates spend must be unambiguous.**
   - Location: `docs/PLAN.md` L29, L47, L399, L453-465, L467.
   - Problem: The plan states "$94-108" (default), "$108-135" (<W2-profile>), "$94-138" (with falsification), "$124-260" (with seeds 1-2) and "$134-275" (with E4). Phase 2 says `~$16.25-18.25` for HF remaining, while the ledger says `$18-20`. These are not reconciled in one table.
   - Fix: Replace the ledger with one row per spend line (job, cap, expected, source of estimate) and one total per scenario. State which total is the hard cap.

---

## 3. SHOULD-FIX list

- **SF-1. HF Jobs secret syntax needs `HF_TOKEN` in the environment.** `docs/PLAN.md` L288-292 and L320 use `-s HF_TOKEN`. The `hf` help says `-s NAME` reads the value from the environment. The plan obtains the token via `get_token()` (a cached credential), not an env var. Fix: set `$env:HF_TOKEN` from `get_token()` in the same session without printing it, or use `--secrets-file`, and state which.
- **SF-2. Reconcile the Phase 2 cost line.** `docs/PLAN.md` L399 ("`~$16.25-18.25`") and L460 ("`~$18-20`") differ. Use one number.
- **SF-3. The farukakgul/LYNX license wording is inaccurate.** `docs/PLAN.md` L89 says the Hub tag "covers only the Hub model repo metadata". Verified: the Hub repo `farukakgul/LYNX` is tagged `license:apache-2.0` and contains `README.md`, `lynx_arxiv.pdf` and `.gitattributes` only (no code, no weights). Fix: say "the Hub repo tag `apache-2.0` applies to the files in that Hub repo (a README and a PDF); the GitHub repo has no LICENSE file (HTTP 404). The code is not in the Hub repo, so the no-copy decision stands." Remove the word "metadata".
- **SF-4. The Hub trace upload example uses a `--repo-type` flag that needs a dataset card.** `docs/PLAN.md` L264 and L421 require the `viewer_mode: traces` card (from `docs/01` L327). State that the card must be created before upload.
- **SF-5. E2 "runs the paper's method" needs a wording change or a real live path.** The org card (L117) asks for a workflow that "runs the paper's method side by side with earlier work on the same input". `docs/PLAN.md` L20 and L84 describe stored per-prompt rollouts with a live conformal rule. A judge may read this as a lookup. Fix: say "live conformal rule over stored rollouts" in the Space title and README, and consider adding a live small-n option (for example 4-8 items with the 7B model on a GPU-backed path) if budget allows.
- **SF-6. The C-GRPO primary metric differs from the claim.** The claim card (line 617) reports pass@1 on the held-out split (single run). The plan's primary is `Ave@32 T=1`, with greedy as secondary (`L72`, `L75`). That is a different estimator. The plan does report both, but the verdict should name which one matches the claim card's pass@1. Fix: state the mapping explicitly in the pre-registration.
- **SF-7. Discord question wording for 2nd/3rd accounts.** `docs/PLAN.md` L288 and L316 do not say which accounts are registered participants. The FAQ (org card L349, L357) excludes duplicate and throwaway accounts. Fix: ask whether credits on accounts `<W2-profile>` and the third account are eligible given that they are the same person's accounts, and whether each account was a registered participant before Nov 29.
- **SF-8. The agy transcript path is unverified.** `docs/PLAN.md` L303 and L266 give `%USERPROFILE%\.gemini\antigravity-cli\brain\<id>\.system_generated\logs\transcript.jsonl`. The plan says it will be checked in Phase 0, which is fine, but the run-once check should be listed as a gate item (`G0`), not left in a multi-step bullet.
- **SF-9. Upstream license notices.** `docs/PLAN.md` L544 should say what file is checked (see Must-fix 7).
- **SF-10. The `gpu="H100!"` capacity fallback changes the hardware of a Modal reproduction.** `docs/PLAN.md` L500 allows a fallback to A100-80GB if H100! cannot schedule within 30 min. That changes the reproduction hardware and should also change the claim-match column (Must-fix 3). Add one sentence saying the Modal-eligibility tick still holds (it does, since the run is still on Modal) but the hardware note must appear in the README.
- **SF-11. Phase 0 is overloaded.** Phase 0 (`docs/PLAN.md` L275-322) has seven numbered steps including Discord, billing, skill installs, MCP registration, tool installs, claim verification, pre-registration commit, public repo creation, and an ML Intern session. Split the Discord question and billing check into their own first step so the 6 Dec deadline is visible.
- **SF-12. Data-driven verdict scripts need a fixture test.** T7 (L487) mentions `--fixture tests/fixtures/results`, but `tests/` in Section 4.1 does not list `fixtures/`. Add it.

---

## 4. Verified facts I checked

**Hackathon facts (org card, `docs/sources/org-card-plaintext.md`)**
- Deadline "Dec 13, 23:59 Anywhere on Earth" (L145, L237). Conversion to IST: Dec 13 23:59 AoE (UTC-12) = Dec 14 11:59 UTC = Dec 14 17:29 IST (UTC+5:30). **Correct.**
- Build categories: five (RL environment, workflow app, explainer, falsification, open artifact), L79-125. Reproduction is required but is not a category. **Confirms Must-fix 1.**
- "No build entry, no award" (L81). **Correct.**
- Modal $100 per first 1000 eligible; Best Reproduction on Modal $5,000 (L53, L104-105). **Correct.**
- Lor $200 + $100; Maritime $50; HF $20 (L57, L284-291). **Correct.**
- Trace requirement "log of your AI agent session, saved to a Hub dataset. ML Intern has a 'Publish Trace' button" (L211). **Correct.**
- Human-written takeaway and "why" sections (L113-119, L231). **Correct.**
- FAQ: duplicate and throwaway accounts do not get credits (L349, L357). **Correct.**

**Claim cards (`docs/sources/claimlist-llm-candidates.jsonl`)**
- 2611.05591 (line 617): C-GRPO uses 10.4 rollouts per prompt vs 32 (68% reduction), pass@1 57.2% vs 54.8%; falsified if k_bar above 16 or pass@1 more than ~3 pp below G=32. Table 7, page 19. **Confirms Must-fix 3** (the plan's VERIFIED k threshold of 16 is looser than the claim's 10.4).
- 2512.05325 (line 80): LYNX c=0.90 reaches 78.70% at 792 tokens; DEER 69.14% at 716 tokens; full CoT 75.97% at 1,751 tokens. Falsified if the gap to DEER is under ~3 points or LYNX falls clearly below full CoT. Table 2, page 13. **Confirms Must-fix 4** (the plan's VERIFIED window allows c below 0).
- Arithmetic 78.70 - 69.14 = 9.56 and 78.70 - 75.97 = 2.73: **correct**.
- Binomial SE at n=1,319, p=0.57: sqrt(0.57 x 0.43 / 1319) = 1.36 pp; unpaired SE(D) = 1.93 pp. **Correct.** (At n=200: 3.5 pp; at n=400: 2.5 pp.)
- Power computation: P(L_D > -3 | D = 0) = Phi((3 - 1.96 SE)/SE) style calc gives about 34% (unpaired) and 51% (paired at 1.5 pp). Required margin for 80% power: M >= 2.80 x SE. **Computed by me; labelled as such.**

**Repositories and licenses (GitHub API and Hub, checked 2026-12-05)**
- `AryaFayyazi/CGRPO` LICENSE: **MIT** (HTTP 200). **Correct.**
- `iie-ycx/DEER` LICENSE: **MIT** (HTTP 200). **Correct.**
- `farukakgul/LYNX` LICENSE: **HTTP 404**, no SPDX. **Correct.**
- Hub `farukakgul/LYNX`: tags `arxiv:2512.05325`, `license:apache-2.0`; files `README.md`, `lynx_arxiv.pdf`, `.gitattributes`. No code, no weights. **Plan's conclusion correct; wording at L89 is not (SF-3).**
- Hub `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251`: top level `README.md`, `.gitattributes`, `make_variants.sh`, `baselines/`, `tools/`, `runs/`, `tasks/faq-adaptive-eval/`. **Plan's L151-165 wrong (Must-fix 5).**

**PyPI pins (HTTP 200 on the JSON API)**
- `vllm==0.34.0`, `torch==2.14.0`, `transformers==5.22.2`, `transformers==5.1.0`, `torch==2.5.1`, `trackio==0.46.0`, `gradio==6.33.0`, `modal==1.5.5`: all **exist**.

**CLI flags (checked with `--help` on the local tools)**
- `hf repos create`: `--type`, `--sdk` (alias `--space-sdk`), `--private/--no-private`. **Correct.**
- `hf jobs uv run`: `--flavor` (includes `a100-large`), `-s/--secrets`, `--timeout`, `-d/--detach`, `--dry-run`. **Correct.** (`-s NAME` reads from the environment; see SF-1.)
- `hf buckets create BUCKET_ID --private`. **Correct.**
- `hf skills add [NAME] --global`, `--dest`, `--force`. **Correct.**
- `hf skills add` for the six names in L288-299 (`huggingface-gradio`, `huggingface-spaces`, `huggingface-trackio`, `huggingface-datasets`, `huggingface-papers`, `trl-training`): test-installed into a scratch directory, **all six install**.
- `modal run`: `-d/--detach`, `--profile`. **Correct.**
- `modal secret create SECRET_NAME --from-dotenv PATH --force --profile`. **Correct.**
- `modal volume get --profile VOLUME REMOTE LOCAL`. **Correct.**
- `modal billing report --for today --show-resources`. **Correct.**
- `modal skills install --global --claude --yes`. **Correct.**
- `claude mcp add -t http NAME URL`: `-t/--transport` is valid. **Correct.**
- `agy mcp add -t http context7 URL`: `-t` is a short alias of `--type`; flags must come before the name, as the plan does. **Correct.** (The project context says no agy MCP servers are configured, which is consistent with adding them now.)
- `trackio sync --project ... --space-id ...` (wheel 0.46.0, `trackio/cli.py`): both flags exist. `TRACKIO_DIR` exists in `trackio/utils.py`. **Correct.**
- `gitleaks`, `playwright`, `ffmpeg`, `uv`: present on this machine (`command -v`). `ruff` is not installed globally; the plan uses `uv run --with ruff`, which works.

**Docs cross-checks**
- `docs/09` L241-252 LYNX cost table: DEER on GSM8K 0.5-1 h ($1-3); total 12-18 A100-h, $32-48 at $2.69/h. **Plan's DEER 6.5-7.3 h contradicts this (Must-fix 2).** Note `docs/09` uses $2.69/h (per-second rate); the plan uses $2.50/h from `modal billing rates` and the HF `a100-large` price in `docs/02` L197. Both are cited correctly in the plan.
- `docs/02` L92-93: "Download trace" (raw JSON v1) vs "Push trace to a dataset" (Publish Trace, Session Traces JSONL). **Confirms Must-fix 6.**
- `docs/12` L35, L38, L340, L367: E1 labelled as a core build entry. **Confirms Must-fix 1 (same error propagated).**
- `docs/00` L298: freeze and publish on Dec 11 (consistent with plan).

**Agents.md rules**
- PLAN.md contains **0 em dashes (U+2014)** and **0 en dashes (U+2013)**. **Compliant.**
- No `Co-Authored-By` instruction for agents in commits (L56, L316). **Compliant.**
- Swarm approval (L317 asks the user to approve the session list). **Compliant.**
- Simplest-path rule: breached by dual runners and QA scripts (Must-fix 8).

**Dates and timeline**
- Freeze Dec 11, submit Dec 12, buffer Dec 13 (L5-6). Consistent with the deadline.
- C-GRPO Seed 0 wall clock: 15.5 H100-h, run sequentially if concurrency-limited, so about 15.5 h (L401). Feasible if launched on Dec 7.

**Arithmetic**
- $94-108 default total = $76-88 (C-GRPO) + $18-20 (LYNX). **Correct.**
- 15.5 H100-h x $3.95/h = $61.2. **Correct.**
- Job timeouts in the LYNX default: 1 + 1 + 8 + 4 = 14 h. **Correct (and exceeds the 8.0 A100-h cap as a bound, see Must-fix 2).**

**Inferences (marked [INFERRED] by me where I computed rather than read)**
- The reduced-scope LYNX stage costs are not computed by the plan or by the sources. I did not invent a new number. I recommend computing them from `docs/09` L243-252 scaled to 1,000+500 problems and 25 events.

---

## 5. Bottom line

The plan is thorough and most of its facts check out: the CLI flags, PyPI pins, MIT and 404 license facts, the deadline conversion, the H100! syntax, the trackio sync flags, and the skill names. Its weak points sit in the places that decide the outcome: the build-entry count, the verdict thresholds (the C-GRPO accuracy leg is roughly a coin flip, and the LYNX window admits results below CoT), the unsourced DEER budget that the LYNX default depends on, the wrong RL-env layout, the trace format, and the missing C-GRPO upstream install path. These are fixable without changing the two-paper scope. Until Must-fix items 1-10 are addressed, I would not bet on the plan as written.

SCORE: 4/10
