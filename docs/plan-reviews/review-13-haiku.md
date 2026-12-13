# Review 13 (Haiku 5.5, external validator): audit of docs/PLAN.md (v12)

**Scope.** I audited [docs/PLAN.md](../PLAN.md) (v12, 612 lines) against the org card ([docs/sources/org-card-plaintext.md](../sources/org-card-plaintext.md), ground truth), the user's global rules, docs 00, 02, 08, 09, 10, 11, 13, and the upstream repos and Hub repos the plan cites. I made no paid GPU job, Modal or HF spend, Hub write, or post. I ran `hf jobs uv run --dry-run` (submits nothing) and read the installed `huggingface_hub` client source. Scratch files are under the jobs tmp directory.

**What v12 visibly closed from review 12:** publish-all-sessions with payload redaction (but see MF-2 for scope), the one-sided 10 pp token-parity clause in the LYNX partition (PLAN L109), `verdict.py` plus `tests/test_verdict.py` (L136, L197, L517), the ML Intern "Publish Trace" gate and fallbacks (L275, L332), named timeouts (L342, L339), and the risk-ID count of 28 (L545). These are not re-raised below.

**Overall score = minimum of the ten criterion scores = 4.**

## Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| (a) | Rule compliance and eligibility | 5 | The all-sessions rule is stated, but the trace scope is undefined and the privacy filter is incomplete (MF-2); a single-seed VERIFIED on accuracy is a misleading verdict under the org card's "you got the same result" (MF-3). |
| (b) | Factual correctness | 7 | Most checkable facts hold (PyPI pins, SHAs, licences, Modal rates and timeouts, CLI flags, dates). Errors: the "renamed from" comment (L157), the unnamed transcript slug (L276), and a DEER baseline that is never installed in the job (MF-1). |
| (c) | Completeness end to end | 5 | Setup through submission is covered, but the LYNX job has no bundling or DEER clone step (MF-1), and the plan does not say where `verdict.py` runs (SF-5). |
| (d) | Feasibility in time and budget | 4 | As written, the LYNX HF Jobs path (T2 onward) fails on import (MF-1), which blocks the second paper and its $12-19 budget line. The Modal ledger reconciles and C-GRPO timing is plausible. |
| (e) | Edge cases and exception handling | 6 | Good fallbacks: trace fallbacks 1-2, no Discord reply, HF balance under $5, T2 projection gate. Missing: job import failure, split verdict when only one seed exists, and no throughput gate for `train-calib-eval` (SF-12). |
| (f) | E2E tests that exercise real paths and gate phases | 5 | T1-T10 are real and gate the phases. No test runs the job bundle on CPU before the A100 spend, so T2 is the first test to hit MF-1, after G1 is already scheduled. |
| (g) | Agent, tool, MCP, skill orchestration and trace publication | 4 | Trace capture is the weakest link: an unnamed slug, a top-level-only glob that misses 8 of 17 transcripts (MF-2), no per-paper session rule, and two different names for the ML Intern button (SF-4). |
| (h) | Compliance with the user's Agents.md rules | 6 | No em dash or en dash in PLAN.md (0 hits), no agent co-author. Rule 4 (simplest path) is strained by two verdict files, a dry-run file and a second denylist mechanism. Publishing unscoped sessions conflicts with rule 3 in spirit (MF-2). |
| (i) | Win potential per targeted award (incl. demo, community choice) | 6 | Strong Modal and build-entry mapping. Risk is concentrated: the LYNX run may not execute, the C-GRPO verdict rests on one seed, and E2's "live" is replay arithmetic (acknowledged in the entry text). |
| (j) | Clarity and actionability (commands, names, dates) | 5 | Most commands are concrete and their flags check out. Still open: `<slug>`, `<t2_job_id>` and `<untracked-denylist>` placeholders, and the same rule repeated in four sections, which makes drift likely. |

**Minimum = 4** (criteria d and g). I would not bet on this plan as written. Three must-fix items remain.

---

## MUST-FIX (numbered)

**MF-1. The LYNX HF Jobs path cannot run as written: the job does not ship its modules, and DEER is never installed.**
- *Location:* PLAN §4.1 tree L173-187 (`lynx_hfjob.py` as "single core runner", separate `lynx_reimpl/` and `verdict.py`); §4.4 L246-265; Phase 1 step 3 L349-357 (`hf jobs uv run ... lynx-repro/lynx_hfjob.py`); Phase 2 step 1-2 L389-397; T2 L516, T4 L518, T5 L519; §7 ledger L480-483.
- *Evidence.* `hf jobs uv run` uploads only the script and any argument that is an existing local file. The installed client's `hf_api.py` builds `local_files_to_include = {candidate for candidate in [script] + script_args if Path(candidate).is_file()}` (in `_create_uv_command_env_and_secrets`, about lines 13520-13560 of the installed `huggingface_hub`). `hf jobs uv run --dry-run` prints the job config but not the upload set, so the plan's assumption cannot be seen from the dry run. The plan contains no `git clone` of `iie-ycx/DEER` in any job command, although T2, T4 and P2 all need the pinned DEER code (the pin is named at L350 and L394, but no step clones it). [INFERRED: `lynx_hfjob.py` imports `lynx_reimpl/` and `verdict.py`, as the file layout implies. The plan never says the runner is self-contained. Confirm by reading the file once written.]
- *Problem.* The first T2 submission (G1, Dec 6) would bill a job that dies at `ModuleNotFoundError`. T4 and P2 would fail the same way. The LYNX reproduction, and E5, E7 and the P2 Space, all depend on this path.
- *Fix (pick one, then test it on CPU before any A100 spend):*
  1. Preferred: make `lynx_hfjob.py` self-contained. Inline `lynx_reimpl/` and `verdict.py` into the one file (PEP 723 deps in the header). Inside the script, add an explicit step `git clone https://github.com/iie-ycx/DEER <dir>` followed by `git -C <dir> checkout c9dd19fbffa27f841cfe47502d015b63811b4d1b` and an assertion that `git rev-parse HEAD` equals that SHA.
  2. Alternative: mount the directory with `-v ./lynx-repro:/work` and run `/work/lynx_hfjob.py`. The mount path is not a local file, so it is not re-uploaded. Check the mount behaviour with `--dry-run` first. (The help text says a local directory is synced to a bucket and mounted read-only.)
  - Add a G0 gate: `hf jobs uv run --flavor cpu-basic --timeout 10m -s HF_TOKEN <script> -- --import-check`, which imports every module, runs the DEER SHA assertion, and prints the resolved config. Expected cost is about $0.01. Only after it passes may the `--smoke` A100 job run.

**MF-2. The trace collection path does not match the disk, misses subagent transcripts, and leaves the per-paper scope undefined.**
- *Location:* §5 row 2 L276 (`%USERPROFILE%\.claude\projects\<slug>\*.jsonl`); §4.2 L220 ("one public trace dataset holding all scrubbed agent sessions") and the trace rows L226-233; Phase 4 step 1 L441 ("Export all Claude Code and agy traces for each paper"); §11.2 item 3 L581 ("all scrubbed agent sessions for that paper"); R-RUL-02/03 L542.
- *Evidence (counted locally, no content read out).*
  - The hackathon-research worktree's transcripts sit under a slug ending `--claude-worktrees-hackathon-research`. The plan never names that slug. The main checkout slug holds no top-level transcripts.
  - That worktree has 17 transcripts in total. 8 are in per-session subagent folders (depth 2). A glob of `projects\<slug>\*.jsonl` (top level only) returns 9 of 17, so it misses 47% of the sessions. The `lynx_reimpl/` clone will get a third slug, which the plan does not name either. That clone is the main provenance evidence for the "paper-first" claim.
  - Privacy: 9 of 17 files contain a personal email address; all 17 contain injected rules text (the "global agent instructions" block or an `Agents.md` reference); 1 file refers to an unrelated local project. The denylist covers only the email local-part (L294, L366, L444, L522).
  - The plan never says which sessions belong to which paper. Research sessions cover both papers, but each paper has one trace dataset, so a shared session is published twice or dropped from one.
- *Problem.* The org card requires the agent trace to be public (L15, L227). As written, the command would publish either the wrong set (the glob misses half the sessions) or unscoped private context (injected rules and unrelated project references). The per-paper dataset rule is not defined.
- *Fix:*
  1. Name every slug explicitly in §5 and Phase 4: the main checkout, the hackathon-research worktree, and the `lynx_reimpl/` clone. Glob recursively (`**/*.jsonl`).
  2. Keep a manifest `traces/MANIFEST.csv` with one row per session: session ID, slug, date, paper(s) it worked on, redaction count. Each session goes to the paper(s) it did work on. Shared research sessions go to both datasets, and the manifest says so.
  3. Ask the user to decide whether sessions unrelated to the two papers are included at all. [Recommended default: include only sessions that touched C-GRPO or LYNX, and state the rule in `REDACTIONS.md`.] This is a judgment call that the user should make.
  4. Extend the denylist: the full personal email address, the unrelated project name, and the injected-rules markers ("global agent instructions", memory-index headers, the handoff header). Redact them, and count the redactions in `REDACTIONS.md`.
  5. Add a manual read-through gate in T8: for each paper, a human reads the first and last 200 lines of each transcript before upload.

**MF-3. A single-seed VERIFIED on the C-GRPO accuracy claim is not a valid verdict under the org card's definition.**
- *Location:* PLAN L77 (bootstrap "covers evaluation sampling only"); L81-83 (VERIFIED-strong and VERIFIED-weak both map to "verified"); L581 (form mapping and visible single-seed flag).
- *Problem.* The org card defines verified as "you got the same result" (org card L73). The plan's own [docs/08 s3.7](../08-repro-dossier-cgrpo.md) figure for run-to-run variation (about 4 pp SE) is roughly twice the 1.93 pp unpaired SE used in the power calculation (L79). A VERIFIED on Seed 0 can therefore pass for a run that a second seed would fail. A visible flag does not change the verdict label the judges read. The k-rollout claim (`k_bar`) is less exposed to training-seed variance than the accuracy claim. The plan treats both components as one verdict.
- *Fix (state the rule in `cgrpo-repro/README.md` before Seed 0):*
  1. The overall C-GRPO verdict is the weakest of its two components. The accuracy component can be VERIFIED only with at least two training seeds. With Seed 0 only, it is INCONCLUSIVE, so the overall verdict is INCONCLUSIVE, unless the user accepts a documented split statement such as "rollouts VERIFIED, accuracy INCONCLUSIVE" in the README and the form takeaway.
  2. Budget trade-off for the user to decide: a second seed on both arms costs about $61 (L415), which does not fit the $92-111 core budget. A cheaper option is a second C-GRPO-only seed on the same workspace, which still needs the budget decision. Present the trade-off; do not decide it silently.
  3. Put the component-to-verdict mapping in the pre-registration (Phase 0 step 6) and in the T3 boundary tests.

---

## SHOULD-FIX (numbered)

**SF-1. Wrong "renamed" comment.** PLAN L157 says `tasks/adaptive-budget-math/` is "Renamed from tasks/faq-adaptive-eval/ in faq-2601.20251". The example dataset does use `tasks/faq-adaptive-eval/` (verified with `list_repo_files`). The rename is ours, not upstream's. Fix: "Our name; the example uses `tasks/faq-adaptive-eval/`." The rest of the layout matches the example (`tools/`, `baselines/`, `runs/`, `make_variants.sh`, `environment/`, `solution/`, `tests/`, `task.toml`).

**SF-2. Default job image is Python 3.12, while the script pins 3.11.** The dry run resolved `ghcr.io/astral-sh/uv:python3.12-bookworm`, and `lynx_hfjob.py` declares `requires-python == 3.11.*`. uv will fetch Python 3.11 at run time, which adds time to the install overhead. Fix: pass a 3.11 image with `--image`, or budget the extra minutes explicitly. G0 should record which one was used.

**SF-3. The lockfile is an audit artifact, not the install source.** The PEP 723 header pins top-level packages only. `requirements-container.lock` (L183, T2 artifact) does not drive the install in the job, so the versions the job actually uses may differ from the lock. Fix: generate the header pins from the lock, or install the lock file explicitly (which requires MF-1's bundling so the lock is inside the job).

**SF-4. Two names for the same ML Intern button.** PLAN uses `"Push trace to a dataset"` (L275, L441) and `"Publish Trace"` (L275, L332, R-HUB-02). The org card names "Publish Trace" (L211). [docs/02 L93](../02-tooling-ml-intern-sponsors-compute.md) lists both labels. Fix: after the G0 check, record the exact live label once in the pre-registration and use only that label.

**SF-5. Where `verdict.py` runs is not stated.** G2 criterion (iii) (L420) says the verdict is "computed by the exact `verdict.py`". If the verdict is computed inside a Modal function, a local module is not available there. Per the Modal docs, local Python modules must be added explicitly (`Image.add_local_python_source(...)` or `add_local_dir`). The plan's C-GRPO image does neither. Fix: state that `verdict.py` runs locally on the downloaded `paper_vs_ours.json`, or add `.add_local_python_source("verdict")` to the image.

**SF-6. The registered HF account is assumed, not checked.** The plan uses namespace `T0X1N` throughout (L48, L224-233). The org card makes eligibility depend on the real account registered for the hackathon (L357). Fix: add to G0 a check that the account `hf auth whoami` reports is the one used at registration. The user confirms this.

**SF-7. The LYNX re-implementation after code exposure may be a derivative-work issue.** The upstream repo has no licence, so default copyright applies. The plan labels the protocol honestly as "not clean-room" (L94), but Discord Q2 (L289) asks only about trace redaction, not about re-implementing from code that was already read. Fix: add a second question to Q2 (or a separate message) asking whether the organisers accept a re-implementation after prior code exposure, and record the reply in `REPORT.md`.

**SF-8. `trackio sync` and `TRACKIO_DIR` are unverified.** `trackio` is not installed in this environment, and the plan says so (L408). Fix: add to G0 the captured output of `trackio sync --help` in the pinned `trackio==0.46.0`, and the observed behaviour of `TRACKIO_DIR`. Until then, mark the commands UNVERIFIED in §9 and §8.

**SF-9. `agy mcp add -t http` is unverified.** `agy mcp add` exists, but the `-t` flag was not checked (L320-321). Fix: capture `agy mcp add --help` in G0.

**SF-10. `modal app logs --tail 1000000` is not tested on a real multi-hour log.** The flag exists (`-n, --tail INTEGER`, `--timestamps`), but the line-count check at L387 is the only test of the full capture. Fix: keep the line-count check, and add an end-to-end check on the 20-step smoke log, which is short enough to compare against the Modal dashboard.

**SF-11. The Hub trace-viewer tags are sourced from a docs note, not a live check.** `viewer_mode: traces` and `format:agent-traces` (L441, L577) come from [docs/02 L104](../02-tooling-ml-intern-sponsors-compute.md), which cites another team's dataset. Fix: G0 must check the viewer on a real private staging trace, as the plan already requires (L332). Mark the tags UNVERIFIED until then.

**SF-12. No throughput gate for the LYNX `train-calib-eval` job.** That job must train the probe, run five calibrations, the LYNX sweep, DEER and the CoT replay on 1,319 items at a 13k-token cap, within a 180-minute timeout (L394-400). The 1-2 h + 0.5-1 h estimate is [INFERRED] from docs/09 and has no measured tokens/s. Fix: T2 logs tokens/s and extrapolates `train-calib-eval` before launch. Add a go/no-go line: if the projected run exceeds 150 minutes, apply the cut in L421 before launching.

---

## Verified facts (what I checked, and how)

- **Dates.** 2026-12-05 is a Saturday and 2026-12-13 is a Sunday (`date`). 23:59 AoE = 11:59 UTC on Dec 14 = 17:29 IST on Dec 14 (arithmetic; matches L5).
- **Dashes.** PLAN.md contains 0 em dashes and 0 en dashes (grep count).
- **Modal GPU and timeouts (Context7, Modal docs).** `gpu="H100!"` (with `!`) prevents the automatic H200 upgrade (guide/gpu). Function timeout range is 1 s to 24 h (86400 s), so `21600` and `64800` (L342) are valid.
- **Modal live rates** (`modal billing rates --profile <primary>`): H100 $3.95/h, H200 $4.54/h, A100 80 GB $2.50/h, CPU $0.0473/core/h, memory $0.008/GiB/h. Matches L469 and the ledger.
- **Modal CLI flags (`--help`).** `modal run --profile` and `--detach` exist. `modal app logs -n/--tail` and `--timestamps` exist. `modal secret create --from-dotenv`, `--force` and `--profile` exist. `modal volume get` exists. `modal billing report --for ... --show-resources` exists. `modal skills install` exists.
- **HF Jobs CLI (`hf jobs --help`).** `hf jobs run --attempts`, `--timeout`, `-s/--secrets`, `--flavor a100-large`, `--detach`, `--dry-run` exist. `hf jobs uv run --detach` and `--dry-run` exist. `hf jobs inspect --json` exists. `hf jobs logs` exists.
- **Upload behaviour of `hf jobs uv run`.** Read from the installed client source (see MF-1). Only the script and local-file arguments are uploaded.
- **Other CLIs.** `claude mcp add -t http` exists (alias of `--transport`). `agy --mode` accepts `accept-edits`, `auto`, `plan` (so `--mode plan` at L277 is valid). `agy mcp add` exists. `gitleaks detect` accepts `--no-git`.
- **PyPI pins (HTTP 200 on the exact version).** All 25 pinned packages resolve: `modal==1.5.5`, `transformers==5.1.0`, `torch==2.5.1`, `trackio==0.46.0`, `peft==0.18.1`, `datasets==4.5.0`, `accelerate==1.12.0`, `safetensors==0.7.0`, `numpy==1.26.4`, `tqdm==4.67.3`, `tensorboard==2.20.0`, `vllm==0.34.0`, `torch==2.14.0`, `transformers==5.22.2`, `scikit-learn==1.9.1`, `datasets==5.2.0`, `accelerate==1.16.0`, `sympy==1.14.0`, `numpy==2.3.5`, `tqdm==4.70.1`, `gradio==6.33.0`, `pandas==3.1.2`, `plotly==7.2.0`. (Existence only, not joint resolvability. The plan's own `uv pip compile` step is still needed.)
- **C-GRPO upstream (`AryaFayyazi/CGRPO`).** Commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` exists. Licence MIT. Files `grpo_loss.py`, `conformal.py`, `eval_pareto.py`, `config.py`, `REPRODUCTION.md`, `requirements.txt` exist. The plan's pins match upstream `requirements.txt` exactly (torch 2.5.1, transformers 5.1.0, peft 0.18.1, datasets 4.5.0, accelerate 1.12.0, safetensors 0.7.0, numpy 1.26.4, tqdm 4.67.3, tensorboard 2.20.0). The plan's `--model-key QWEN2.5-7b` matches upstream `REPRODUCTION.md`.
- **Model snapshot.** `Qwen/Qwen2.5-7B-Instruct` at `a09a35458c702b33eeacc393d103063234e8bc28` matches L72.
- **LYNX (`farukakgul/LYNX`).** Commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f` exists. GitHub licence endpoint returns 404 (no licence). Hub repo tags `license:apache-2.0` and `arxiv:2512.05325`. Hub repo files are only `.gitattributes`, `README.md` and `lynx_arxiv.pdf`, so the Hub licence tag covers no code or weights (as L93 says).
- **DEER (`iie-ycx/DEER`).** Commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b` exists. Licence MIT.
- **Base model.** `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B` tagged `license:mit`.
- **RL-env example layout.** `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (dataset) has `tasks/faq-adaptive-eval/` with `environment/`, `solution/`, `tests/`, `task.toml`, `instruction.md`; `tools/`, `baselines/`, `runs/`, `make_variants.sh`. Tags include `rl-environment`, `harbor`, `neurips-2026`, `license:apache-2.0`. Matches E4 except for SF-1.
- **Default HF Jobs image for uv scripts.** `ghcr.io/astral-sh/uv:python3.12-bookworm` (dry run).
- **Local traces.** The agy brain directory `%USERPROFILE%\.gemini\antigravity-cli\brain` exists. The hackathon-research worktree's Claude transcripts: 17 files, 8 in subagent folders, 9 contain a personal email address, all 17 contain injected rules text, 1 refers to an unrelated project (counts only, no content recorded here).
- **ML Intern trace labels and privacy.** [docs/02 L93](../02-tooling-ml-intern-sponsors-compute.md) lists both labels. [docs/02 L700](../02-tooling-ml-intern-sponsors-compute.md) says ML Intern publishes private by default. The plan's staging-then-public step (L275) handles this correctly.
- **Org card line citations used by the plan.** L15 and L227 ("Everything is public", agent trace), L211 (agent trace row), L225 (any agent allowed), L253 ("Full judging criteria: TBD"), L343 (resubmission allowed), L357 (eligibility footnote), L73 (verified definition). All spot-checked against the plaintext card.

**Not verified in this pass (open or UNVERIFIED; the plan should mark them so).** `trackio sync` flags and `TRACKIO_DIR` (trackio not installed; SF-8). `agy mcp add -t` (SF-9). The `viewer_mode: traces` viewer and `format:agent-traces` tag on a real trace (SF-11). The live ML Intern button label (SF-4). The submission form, the Discord reply, Lor invite access, the HF billing rule for the $20 credit, and whether the joint py3.10 and py3.11 pins resolve together (the plan's own `uv pip compile` gate covers that). Whether `hf jobs uv run` bundles sibling files in any mode other than the installed client's logic (MF-1; a CPU import-check job would settle it).

SCORE: 4/10
