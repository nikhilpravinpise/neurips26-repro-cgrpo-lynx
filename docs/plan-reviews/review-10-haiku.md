# External review 10 of docs/PLAN.md (v9)

Reviewer: independent external validator (Haiku 5.5). Target: `docs/PLAN.md` revision v9 (commit 5423c64). Method: read PLAN.md in full (583 lines), read the org card (`docs/sources/org-card-plaintext.md`), checked claims against the claim list (`docs/sources/claimlist-llm-candidates.jsonl` lines 617 and 80), the local CLIs (modal 1.5.5, hf 2.2.0, agy, claude, codex 0.167.0), PyPI and GitHub APIs, the Hub pricing doc, and the Modal GPU and Image docs. Earlier reviews in this folder were not trusted and were re-verified where they made claims.

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---|---|
| a | Rule compliance and eligibility | 5 | Core structure matches the org card, but the Modal-vs-HF tick rule is contradicted (L383 vs L475), research transcripts containing upstream LYNX code are slated for public trace publication, and multi-account Modal spend is still gated on an unanswered Discord question. |
| b | Factual correctness | 6 | Most numbers check out against primary sources (prices, pins, SHAs, licences, CLI flags). Errors remain: a broken doc link, a Modal hard-cap sum that does not match the stated total, and a C-GRPO falsification threshold (5.4 pp) that contradicts the claim card's own 3 pp rule. |
| c | Completeness end to end | 5 | Setup to submission is covered, but detached Jobs and Modal runs are never pulled into `logs/` (org card requires full logs including failures), and the ML Intern trace download step has no command. |
| d | Feasibility for one person, time and budget | 4 | The default LYNX path over-runs its $20 HF credit once G0, T5 and in-job dependency installs are counted, and the C-GRPO primary eval (`Ave@32` on n=1,319) is probably not affordable under the $15 cap, so the fallback is the likely path. |
| e | Edge cases and exception handling | 5 | Many fallbacks are written (H100 capacity, timeouts, Discord silence, form delay), but there is no funded fallback if the HF credit shows a zero balance, and the E4 gate is stated without its real threshold. |
| f | E2E tests that exercise real code and gate phases | 5 | T1, T2, T4, T5, T6 and T9 hit real GPUs, Hub and browsers. T3 is unit-only, and T7's "0 undefined CLI flags" check cannot pass as written because several script flags are undefined. No test covers the submission form itself. |
| g | Agent, tool, MCP and skill orchestration; trace publication | 4 | The agent matrix is sensible, but trace publication for ML Intern has no download command, Claude Code transcripts from research sessions may carry upstream LYNX source into a public dataset, and the independence claim is not reconciled with that. |
| h | Compliance with the user's Agents.md | 6 | No em dashes in PLAN.md (checked: 0), no agent co-author, no CHANGELOG edits, swarm approval gated. The plan builds several custom scripts (STS converter, denylist scanner, 4-test falsifier, fresh-clone harness) where Agents.md rule 4 asks for the simplest path; these are only partly justified. |
| i | Win potential per targeted award, incl. demo and community choice | 5 | Four build entries plus two repro Spaces is a strong portfolio, but the C-GRPO "VERIFIED" rule can be met with a 5 pp accuracy loss, which judges will read as weak; E2 runs on stored rollouts, which may not satisfy "runs the paper's method". |
| j | Clarity and actionability (commands, names, dates) | 5 | Commands are largely real and the dates are correct, but G0 references a file not yet written, the falsifier has two conflicting launch paths, and the budget table contradicts its own totals. |

**Overall score = minimum of the ten = 4.**

## 2. MUST-FIX (numbered; location, problem, exact fix)

1. **C-GRPO verdict band contradicts the claim card (PLAN.md L77-83, L104-108 analogue for C-GRPO; cited L79-83).**
   - Problem: the claim card (claimlist line 617) says the accuracy claim is that C-GRPO is "not lower than G=32", and that it is falsified if pass@1 is "more than about 3 pp (one binomial SE) below static GRPO with G=32". The plan sets `FALSIFIED` only at `U_D < -5.4 pp` and `VERIFIED` at `L_D > -5.4 pp`, so a 5 pp accuracy deficit can be labelled VERIFIED. Judges comparing against the card will read that as the plan redefining the claim.
   - Fix: use the card's own threshold. Set `FALSIFIED` at `U_D < -3.0 pp` and `VERIFIED` at `L_D > -3.0 pp`, and state the power honestly. At n=1,319 with unpaired SE 1.93 pp, power to pass `L_D > -3.0` at D=0 is about 34% [INFERRED from the plan's own SE]; with paired SE about 1.5 pp it is about 52% [INFERRED]. Either accept that INCONCLUSIVE is likely and say so in the pre-registration, or pre-register a larger n or second seed now. Remove the "M = 5.4 pp" justification as the test threshold; keep it only as a reference note if desired.

2. **C-GRPO primary metric is ambiguous under the cost fallback (L72).**
   - Problem: primary is `Ave@32 T=1` on n=1,319, but if the $15 cap is hit the plan caps `Ave@32` to n=400 and uses greedy T=0 on n=1,319. The pre-registered primary then has different n and metric depending on cost, and the n=400 branch has per-arm SE 2.5-3.5 pp, so the M=5.4 power calculation does not apply to it.
   - Fix: pre-register one primary (metric and n) and state its SE and power. Pre-register the fallback as a named alternative with its own SE and power, and say which verdict table applies to each. Decide this before Phase 1, not after T1 produces a cost number.

3. **HF Jobs budget over-runs $20 (L455-457, L326, L492, L346-376).**
   - Problem: hard caps for LYNX are $2.50 + $10.00 + $7.50 = $20.00 exactly. Unbudgeted items: the G0 five-minute A100 smoke (about $0.21, L326/L325), the T5 LYNX fresh-clone smoke (about $1.25-2.00, L492), and dependency install plus model download inside each job's billed wall-clock (each job reinstalls vllm 0.34.0 and torch 2.14.0; [INFERRED] 5-10 min per job, roughly $0.20-0.40 each at $2.50/h).
   - Fix: add explicit ledger lines for G0 smoke and T5 smoke, and an install-overhead allowance per job. Reduce caps so the total including overhead is at most $20, for example build-math 3.0h, train-calib-eval 2.5h, T2+T4 1.0h (sum 6.5h), and state the new MATH scope (or cut T5 LYNX to `--dry-run` only and say so on the judge README).

4. **Ledger arithmetic does not match its own totals (L455-468, L474).**
   - Problem: Modal hard caps are $0 (judge dry-run) + $6 (smoke/T4) + $84 (Seed 0) + $3 (falsify) = $93, but the scenario table says "$90 Modal". The Default Core Total hard cap is therefore $113 with falsify included, not $110. The expected range ($88.05-106.75) excludes falsify ($0-3) and T5 smoke ($1.25-2.00).
   - Fix: list falsify and T5 lines in the ledger, recompute the hard-cap total (currently $113 with falsify and the $2 T5 smoke), and state the expected range including them.

5. **E4 gate threshold is stated wrongly (L394, L461, L474).**
   - Problem: the gate requires at least $15 remaining after C-GRPO and falsify. With $100 and Modal spend of $76.3-91.3 (smoke + Seed 0 + falsify), remaining is $8.7-23.7. The gate passes only in the low-spend branch, which the plan does not say. "Default DROP" is therefore correct, but the trigger is not as described.
   - Fix: write the gate as "GO only if remaining Modal balance on <W1> is at least $15 at the Dec 9 gate (expected only if Seed 0 spend is below about $80)" and drop the sentence that implies it is a normal outcome.

6. **G0 runs a file that does not exist yet (L326 vs deliverables table L207).**
   - Problem: G0 runs `hf jobs uv run ... lynx-repro/lynx_hfjob.py -- --dry-run` and a 5-minute A100 smoke, but `lynx_hfjob.py` is written in Phase 1 step 3. The G0 gate cannot pass as written.
   - Fix: move the A100 smoke and the LYNX dry-run to Phase 1 after the script exists, or commit a minimal PEP 723 smoke script (`scripts/hf_a100_smoke.py`) in Phase 0 and use it for G0. Name it in the table.

7. **Detached job logs are never captured (no step in Section 6 or 8; org card "Logs" requirement).**
   - Problem: `--detach` / `-d` is used for `modal run --detach` (L369) and `hf jobs uv run ... -d` (L371, L376), but no step runs `hf jobs logs <job_id>` or `modal app logs <app_id>` into `logs/`. The org card requires "the full output of each run, including runs that failed". `hf jobs logs` and `modal app logs` both exist in the local CLIs (verified this session).
   - Fix: after each detached command, add an explicit capture step, for example `hf jobs inspect <job_id>` and `hf jobs logs <job_id> > lynx-repro/logs/<stage>.log` and `modal app logs <app_id> > cgrpo-repro/logs/<stage>.log`. Add "every detached job has a log file and a final status" to the G2 pass criteria (L397).

8. **LYNX falsifier has two conflicting launch paths and breaks the one-platform rule (L383 vs L475 and L260).**
   - Problem: L383 runs `modal run --profile <W1> lynx-repro/falsify_lynx.py --stage F1-F4 --confirm-gpu-cost`, which puts LYNX GPU work on Modal. The plan's rule (L475) says LYNX stays on HF Jobs and not to tick "ran on Modal" for HF runs. Section 4.4 has no Modal app definition for `falsify_lynx.py`, so the Modal command cannot run as written.
   - Fix: make the GPU DEER re-run an HF Jobs command (`hf jobs uv run ... lynx-repro/falsify_lynx.py -- --stage F2 --confirm-gpu-cost`), or delete the Modal line and state that F1-F4 run with `--from-saved` on CPU. If Modal is used, state the platform rule change and the form tick consequence explicitly.

9. **`c` is used for two different quantities in the LYNX pre-registered rule (L101-108).**
   - Problem: `c` is the conformal confidence level (`c = 0.90`), and also the CoT-gap point estimate (`c`, `|c - 2.73| <= 3.0`, `c > 0`, `U_c < 0`). A pre-registered rule must be unambiguous.
   - Fix: rename the gap quantities to `g_cot` (point and CI) and `g_deer` (for `d`). Keep `c` only for the confidence level. Update V1, V2, the partition, and the README pre-registration text in Phase 0 step 6 (L322).

10. **CLI contract claims completeness it does not have (L243-260; T7 at L494; Section 11 checklist).**
    - Problem: L244 says every command in Sections 6 and 8 uses only the flags defined in the table, and T7 checks "0 undefined CLI flags". But `scripts/scan_pii_and_hygiene.py --denylist ... --paths ...` (L326, L353, L420), `scripts/test_fresh_clone.py --space-url ... --run-smoke` (L492), and `tests/test_space_ui_playwright.py --url` (L493) are not in the table. T7 cannot pass as written.
    - Fix: add rows for those three scripts to the Section 4.4 table with their flags and defaults, then rerun the T7 check against the table.

11. **Research-phase transcripts would be published, reconciled with the clean-room claim only in prose (L92-95; trace path L271, L418; Section 1.4 L35).**
    - Problem: the plan says research-phase agents read upstream `farukakgul/LYNX` code before this plan (L92), and `docs/09` was written from it. Those sessions are recorded as Claude Code JSONL under `%USERPROFILE%\.claude\projects\...`, which the plan publishes as `repro-2512.05325-lynx-traces` (L271, L418). Redaction by `REDACTIONS.md` is described, but the plan does not state that research-phase sessions are excluded or fully redacted, and the "independent re-implementation" claim in the E7 card is not downgraded to match.
    - Fix: decide now, before the first scrub. Either exclude pre-Phase-0 research sessions from the public trace dataset (state the exclusion in the trace card and `REPORT.md`), or redact every tool output containing upstream LYNX text and say so. Downgrade the E7 card wording to "paper-first protocol after prior code exposure, not clean-room". Also confirm `docs/` is not in any `--paths` list that reaches a public repo.

12. **HF Jobs has no funded fallback (L328, L475; Phase 0 G0 L326-327).**
    - Problem: the LYNX default depends on HF Jobs. Verified this session on the Hub pricing doc: "Jobs are available to any user or organization with a positive credit balance" (no PRO requirement). The real risk is whether the $20 HF coupon shows as a positive, spendable balance. The plan's fallback is `<W2-profile>` (conditional on Discord) or Lor (invite-only, no A100-80GB listed), so if the balance is zero and Discord is silent, LYNX has no funded run.
    - Fix: state the G0 check precisely ("billing page shows a positive balance of at least $20 usable for Jobs"), and write the zero-balance branch now: for example, LYNX runs at reduced scale on the largest affordable flavor within the $0 budget, or LYNX is reported INCONCLUSIVE with the reason recorded. Do not leave it implicit.

13. **Broken doc link (L270).**
    - Problem: `[docs/01](01-rules-judging-submission-requirements.md)` points to a file that does not exist. The real file is `docs/01-overview-rules-timeline-prizes.md`. The checker found this as the only missing target.
    - Fix: replace the link target with `01-overview-rules-timeline-prizes.md`.

## 3. SHOULD-FIX

- **S1. `docs/09` cost table uses a stale A100 price (docs/09 L244).** It uses $2.69/h; the plan uses $2.50/h (verified this session on `modal billing rates` and HF `hf jobs hardware`). Note the discrepancy in the plan so the $32-48 figure from docs/09 is not reused.
- **S2. Upstream C-GRPO repo has changed (commit dd4af76 README: "install from PyPI (pip install trl-cgrpo)").** The pinned commit exists and the cited files are present (`grpo_loss.py`, `conformal.py`, `config.py`, `eval_pareto.py`, `train.py`, `run_train.py`, `REPRODUCTION.md`). The plan should reference the upstream `REPRODUCTION.md` as the reference runbook, and say explicitly that the PyPI `trl-cgrpo` 0.2.0 install path is not used.
- **S3. C-GRPO container pins are not resolved together in this review.** Each pin exists on PyPI (checked), and `transformers==5.1.0` and `trackio==0.46.0` both need Python >=3.10. Whether `torch==2.5.1` with `transformers==5.1.0` resolves cleanly for py3.10 is [UNVERIFIED]. Require `uv pip compile --python-version 3.10` as a G0 item.
- **S4. LYNX container pins are consistent (verified this session).** `vllm==0.34.0` requires `torch==2.14.0` and `transformers>=5.16.1,<5.23.0`, and the plan's `transformers==5.22.2` falls in that range. No change needed; note it as verified.
- **S5. `trackio[gpu,mcp]==0.46.0` installs (verified).** `gpu` and `mcp` are both declared extras (checked on PyPI). `TRACKIO_DIR` appears in the wheel and `trackio sync` accepts `--project` and `--space-id` (checked in `trackio/cli.py`). Keep, but keep the "check TRACKIO_DIR" note.
- **S6. `hf skills add` flag text is inconsistent.** L289 says `hf skills add <name> --dest ...`; the commands (L298-304) use `--global`. Pick one (`--global` is verified in `hf skills add --help`).
- **S7. ML Intern trace download step has no command (L270, L418).** Add the exact download command, for example `hf download <user>/hf-chat-traces --repo-type dataset --local-dir ./traces/raw/ml-intern` (verify the flags with `hf download --help` in Phase 0), and a check that the staging repo is private before download. Note that docs/02 says the "Download trace" button yields a different raw JSON (`chat-ui-conversation-trace`), not the Session Traces Format `.jsonl` that "Push trace to a dataset" writes.
- **S8. T2 smoke timeout is tight.** `--timeout 30m` (L343) must cover a fresh uv install of vllm 0.34.0 and torch 2.14.0 plus model download. Raise to 45m or pre-build the environment, and state which.
- **S9. E2 may not satisfy "runs the paper's method side by side".** The org card requires the workflow to run the paper's method "side by side with earlier work on the same input". The plan's lanes use stored rollouts and compute `q` and `k` from them. Judges may read this as not running the method. Keep the design, but add one live lane or a precomputed-run lane that is clearly labelled, and state in the E2 README which parts are live.
- **S10. Verdict mapping to the form.** The form takes verified, falsified or inconclusive. VERIFIED-strong and VERIFIED-weak (L79-81) must map to "verified" in the form, and the mapping should be written into `REPORT.md`.
- **S11. T3 is unit-only.** The plan admits this, but add a T3-style fixture run of the actual verdict function on the real `paper_vs_ours.json` schema as part of G2, not only in G4.
- **S12. Phase 0 secret handling.** The `$env:HF_TOKEN = python -c "...print(t)"` line prints the token to the process output that PowerShell captures. It does not reach the terminal, but say so, or write the token to the session via `Get-Content`-free assignment from `get_token()` in a single `python -c` that never prints.
- **S13. Competitor check should be repeated on Dec 11 and Dec 12 (L321, L581).** The Dec 5 snapshot is already in the win thesis (L16); state that the thesis is re-checked before submission.

## 4. Verified facts (checked this session unless marked)

Checked this session (primary sources):
- Org card (`docs/sources/org-card-plaintext.md`): build-category rule (L79-81), "Publish Trace" (L211), "Logs including failed runs" (L227), "Full judging criteria: TBD" (L253), resubmission allowed (L343), eligibility wording (L349, L357), deadline Dec 13 23:59 AoE (L237).
- Claim list line 617 (2611.05591): 10.4 vs 32 rollouts, 68% reduction, pass@1 57.2 vs 54.8, "not lower than G=32", falsified if pass@1 about 3 pp below G=32, binomial SE 2.5-3.5 pp, Table 7 compute 3.8 vs 11.7 H100-h.
- Claim list line 80 (2512.05325): LYNX 78.70% at 792 tokens; DEER 69.14% at 716 tokens; CoT 75.97% at 1,751 tokens; falsified if the gap is under about 3 points or LYNX falls clearly below CoT.
- Modal `billing rates` (run on modal 1.5.5): H100 $3.95/h, H200 $4.54/h, A100 80GB $2.50/h, CPU $0.0473/core/h, memory $0.008/GiB/h.
- Modal CLI: `--profile` exists on `modal run`, `modal volume get` and `modal secret create`; `modal billing rates`, `modal billing report --for ... --show-resources` exist; `modal app logs` exists; `modal secret create --from-dotenv --force` exists.
- Modal docs: `gpu=H100!` (Modal GPU guide) prevents the H200 upgrade; `pip_install_from_requirements` takes `extra_index_url` (Modal Image reference).
- HF CLI (hf 2.2.0): `hf jobs uv run` takes `--flavor a100-large`, `--timeout 30m|4h`, `-s/--secrets HF_TOKEN`, `-d/--detach`, `--dry-run`; `hf jobs logs`, `hf jobs inspect` exist; `hf repos create --type space --sdk ... --no-private` exists; `hf buckets create --private` exists; `hf upload --repo-type` exists; `hf skills add --global` and `--dest` exist; `hf auth whoami --format json` and `--json` both valid (earlier memory said `--json` was invalid; that was wrong).
- HF hardware table (`hf jobs hardware`): `a100-large` $2.50/h, 1x A100 80GB.
- HF Jobs pricing doc (Hub): "available to any user or organization with a positive credit balance"; PRO not required.
- agy CLI: `--mode plan`, `--model`, `-p` exist; `agy mcp add [flags] <name> <url>` with `-t http`, flags before name (matches plan L311-312); `agy mcp list` exists.
- claude CLI: `claude mcp add -t http <name> <url>` exists (the plan's ordering with the name first is accepted by commander-style parsing [INFERRED]).
- codex-cli 0.167.0 (matches plan L274).
- gitleaks is installed (scoop shim), so the Phase 0 "verify gitleaks" step is satisfied.
- GitHub: `AryaFayyazi/CGRPO` MIT, commit dd4af76 exists, pushed 2026-09-30; `farukakgul/LYNX` GitHub licence null (404 on `/license`), commit e62c6c2 exists; `iie-ycx/DEER` MIT.
- Upstream file presence at pinned commits: CGRPO dd4af76 contains `grpo_loss.py`, `conformal.py`, `config.py`, `eval_pareto.py`, `train.py`, `run_train.py`, `model_registry.py`, `REPRODUCTION.md`, `requirements.txt`. LYNX e62c6c2 contains `lynx/` with `calibrate_conformal.py`, `early_exit_eval.py`, `train_probe.py`, `build_global_math_dataset.py`, etc. (names only; code not read for this review).
- PyPI pins all resolve (HTTP 200): `trackio==0.46.0`, `gradio==6.33.0`, `vllm==0.34.0`, `torch==2.14.0`, `transformers==5.22.2`, `transformers==5.1.0`, `torch==2.5.1`, `peft==0.18.1`, `datasets==4.5.0`, `datasets==5.2.0`, `accelerate==1.12.0`, `safetensors==0.7.0`, `pandas==3.1.2`, `plotly==7.2.0`, `numpy==1.26.4`, `numpy==2.3.5`, `tensorboard==2.20.0`, `tqdm==4.67.3`, `tqdm==4.70.1`, `scikit-learn==1.9.1`, `sympy==1.14.0`.
- PyPI requirements: `vllm==0.34.0` requires Python >=3.11, `torch==2.14.0`, `transformers>=5.16.1,<5.23.0`. `transformers==5.1.0` requires Python >=3.10. `trackio==0.46.0` requires Python >=3.10 and has `gpu` and `mcp` extras. `gradio==6.33.0` has `mcp` and `oauth` extras.
- Day-of-week: Sat Dec 5, Sun Dec 6, Mon Dec 7, Tue Dec 8, Wed Dec 9, Thu Dec 10, Fri Dec 11, Sat Dec 12, Sun Dec 13, Mon Dec 14 (2026). Deadline conversion Dec 13 23:59 AoE = Dec 14 17:29 IST (checked).
- Arithmetic checked: 15.5 x 3.95 = 61.23; HF caps 2.50 + 10.00 + 7.50 = 20.00; Modal caps 6 + 84 + 3 = 93; 1 - 10.4/32 = 67.5% (about 68%); 2.80 x 1.93 = 5.40; 2.80 x 1.50 = 4.20; 78.70 - 69.14 = 9.56; 78.70 - 75.97 = 2.73; 1,000 + 500 and 2,800 + 1,400 scopes match docs/09.
- Em dashes in PLAN.md: 0 (checked with grep).
- Doc links in PLAN.md: 11 of 12 resolve; `01-rules-judging-submission-requirements.md` does not exist.
- Trackio wheel (0.46.0): `TRACKIO_DIR` present; `trackio sync` accepts `--project` and `--space-id`.

Carried forward from earlier notes, not re-checked this session:
- `gr.Workflow` exists in gradio 6.33.0 (from an earlier session; not re-run here).
- Hub `farukakgul/LYNX` tagged `apache-2.0` via `huggingface_hub.model_info` (earlier session).
- Layout of `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (earlier session).
- `hf skills add` marketplace names (earlier session).
- Lor invite-only beta (docs/10 cites mirendil.com; not re-fetched here).
- LYNX `lynx/` symbol names used in the T8 grep (`conformal_quantile`, `get_exit_cue`, `build_event_features`) were not verified, because verifying them needs reading upstream code, which this review deliberately avoided.

## 5. Notes

- The advisor's checklist items were followed. Two of its claims were corrected by checks: `--from-saved` is in the Section 4.4 table (it is not undefined); and the HF Jobs PRO question is resolved (no PRO needed, a positive credit balance is required). The advisor's "E4 can never trigger" is too strong; it triggers only in the low-spend branch.
- The review does not commit anything, as instructed. The only file written is this one.

SCORE: 4/10
