# External Validation Review 08: docs/PLAN.md (v7)

**Reviewer:** external validator (Haiku 5.5), did not write the plan.
**Scope:** docs/PLAN.md v7 (565 lines) audited against docs/sources/org-card-plaintext.md (ground truth), docs/00 s0, docs/02, docs/08, docs/09 (s3.6 verdict rule), docs/10, docs/11, docs/12, docs/13 (Part 1 register and Part 2 tests), and the user's agent rules in the project context.
**Method:** Read the full plan. Checked primary sources and live tools: arXiv HTML of both papers, GitHub LICENSE files, Hub API (`huggingface_hub`), PyPI metadata, Modal billing rates from the user's profile (read-only), HF Jobs pricing page, local CLI `--help` output for modal 1.5.5, hf 2.2.0, claude, agy and trackio 0.46.0, `uv pip compile` on both container pin sets, and a gradio 6.33.0 import. Scratch files are in `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan`.
**Prior reviews:** I did not rely on review-06 or review-07 conclusions. Several of their points (LYNX pins, `hf auth whoami` flag, `agy mcp add` syntax) are now resolved in the plan or checked directly below.

---

## 1. Criterion scores

| # | Criterion | Score | One-line justification |
|---|---|---|---|
| a | Rule compliance and eligibility | 6 | Multi-account Modal use is correctly gated on a written Discord reply, and the public-trace and human-prose rules are stated. Gaps: the one-workspace-per-paper rule is contradicted (MF4), Maritime is listed as compute (MF3), and E2's "pinned requirements" rule is not met (MF6). |
| b | Factual correctness | 7 | Most cited facts check out (section 4): dates, Modal and HF Jobs rates, LYNX Table 2 gaps, CLI flags, container pins, TRACKIO_DIR, gr.Workflow. Errors: budget totals disagree (MF3), LYNX license stated without the Hub `apache-2.0` tag (SF1), C-GRPO cost arithmetic not shown (SF4). |
| c | Completeness, setup to submission to promotion | 4 | The default LYNX path (the one the plan expects to run, since no Discord reply exists yet) has no runnable script or command, and its HF credit is never checked (MF2). |
| d | Feasibility for one person in time and budget | 5 | C-GRPO Seed 0 needs 15.5 GPU-h (11.7 h if arms run in parallel), which fits Dec 7-9 only if launched Dec 7. The LYNX HF Jobs estimate (8-10 A100-h) exceeds the $20 credit (8 A100-h), and HF Jobs cannot draw on Modal credit (MF3). |
| e | Edge cases and exception handling | 5 | Section 9 is a useful table, but it maps 10 of the 43 risk IDs in docs/13, has no H100 capacity-failure fallback (only the H200 upgrade), and the LYNX VERIFIED rule accepts borderline intervals (MF1, MF5). |
| f | E2E tests that exercise real paths and gate each phase | 5 | T1, T2, T4 and T5 gate real GPU and Hub actions, but the default T2/T4 commands do not exist (MF2). T3 is a unit test labeled end-to-end (SF5). T5 ignores git-lfs (SF7). |
| g | Agent, tool, MCP, skill orchestration and trace publication | 5 | Section 5 covers every agent. The agy transcript path is unverified (SF8). Trace redaction is undisclosed (SF11). The em-dash check on raw transcripts will fail on generated text (SF3). |
| h | Compliance with the user's Agents.md | 6 | No em dash in PLAN.md (0 found), no co-author rule, swarm approval gate present, pixel QA present. The lint rule is restated but no lint command runs anywhere (SF12). |
| i | Win potential per award, including demo and Community choice | 6 | The claim-to-award mapping fits the org-card criteria. The LYNX VERIFIED rule can accept a result a judge would not call "the same result" (MF1). Community choice depends on a Dec 9-10 seed post whose preliminary table is not yet fixed (SF9). |
| j | Clarity and actionability | 5 | Most commands are real and verified. But budget totals appear as $95-115, $95-114 and $89-105, the same $11-25 headroom is spent twice, and the default LYNX command is a placeholder (MF2, MF3). |

**Overall score = minimum of the 10 criteria = 4.** Criterion (c) stands at 4 because MF2 is unresolved. The plan has zero must-fix items only if it passes every check, and it does not. Six must-fix items remain.

---

## 2. MUST-FIX (numbered, most severe first)

**MF1. The LYNX VERIFIED rule accepts intervals that only touch the claim band (PLAN.md L98-106, section 3.2 "Pre-registered verdict rule").**
- Problem: VERIFIED is decided by overlap (L105: "overlaps `[6.56, 12.56] pp`" and "overlaps `[-0.27, 5.73] pp`"), not by where the point estimate sits. Failure example 1: point estimate of `LYNX - DEER` = 3.5 pp, 95% CI [0.5, 6.6]. The point is 6.1 pp below the claimed 9.56 pp, but the interval overlaps [6.56, 12.56], the lower bound is above 0 and the point is at least 3.0, so the rule returns VERIFIED. Failure example 2: `LYNX - CoT` = -1.5 pp, 95% CI [-2.5, 0.3]. Its upper bound is at least 0 and it overlaps [-0.27, 5.73], so the CoT clause passes while LYNX trails CoT.
- Fix: Replace the VERIFIED clause with point-estimate tolerance. Let d and c be the point estimates of `LYNX - DEER` and `LYNX - CoT`, and [L_d, U_d] and [L_c, U_c] their 95% paired-bootstrap CIs (n=1,319).
  - VERIFIED iff `|d - 9.56| <= 3.0` AND `L_d > 0` AND `|c - 2.73| <= 3.0` AND `U_c >= 0`. The `U_c >= 0` guard is required. Without it, VERIFIED and FALSIFIED can both hold when c is within 0.27 pp below zero and its CI is entirely below zero.
  - FALSIFIED: keep the plan's text (`U_d < 3.0` OR `U_c < 0`). This already matches docs/09 s3.6 V1 ("falsified if the gap is under 3 points") and V2 ("falsified if the point estimate is below CoT and the paired 95% CI excludes zero"). Do not change it. See SF13 for the separate VERIFIED tightening.
  - INCONCLUSIVE otherwise. The bands are disjoint by construction: VERIFIED forces `U_d >= 6.56` and `U_c >= 0`, so neither FALSIFIED clause can hold.
  - Write these inequalities into `lynx-repro/README.md` before any GPU run (Phase 0 step 6).

**MF2. The default LYNX runner is not executable (PLAN.md L321, L335-336, L359-363, L368-369, L451-452, L473, L475).**
- Problem: The default commands are comments with a placeholder (`hf jobs uv run --flavor a100-large ...`). No script is named. `repro_lynx.py` is a Modal app (L170 "Single-script Modal app"; L232 `modal.Image.debian_slim`; L326 Modal image code), and `hf jobs uv run` runs a UV script (`hf jobs uv run --help`: "Run a UV script (local file or URL)"). The Modal file cannot run on HF Jobs as written. T2 and T4 therefore have no default command, and the `--confirm-gpu-cost` gate is not applied on the HF path.
- Problem B: The $20 HF credit that funds the default is never checked in Phase 0. docs/02 L256 gives the amount but not whether it is claimed and spendable.
- Fix: (a) Create `lynx-repro/lynx_hfjob.py` as a PEP 723 uv script with pinned deps and the same `--stage`, `--smoke`, `--confirm-gpu-cost` flags, or choose Modal for LYNX and cut C-GRPO. (b) Write the exact default commands for T2, T4, `build-math` and `train-calib-eval`. Example shape (verified flags: `--flavor`, `--timeout`, `-s`, `-d`, `--dry-run`): `hf jobs uv run --flavor a100-large --timeout 8h -s HF_TOKEN -d lynx-repro/lynx_hfjob.py -- --stage build-math --events-per-rollout 25 --confirm-gpu-cost`. (c) Add a Phase 0 gate: the HF credit balance is visible, and a `--dry-run` plus a 5-minute A100 smoke job completes before Dec 7.

**MF3. The budget ledger is inconsistent, double-counts headroom, and leaves items uncosted (PLAN.md L29, L47, L321, L390, L392, L452-458).**
- Problem A: Totals differ: "$95-115" (L29), "$95-114" (L452), "$89-105 HF default" (L392), "$95-114 cumulative" (L392).
- Problem B: The same $11-25 `<W1>` headroom is assigned to LYNX overflow (L321, L452), falsification (L453), and gated E4 (L455, and L390 requires "`>=$15` headroom"). Hard Stop 1 (L458) says the $15 eval cap is enforced "unless `<W1>` has `>=$120`", which conflicts with spending the headroom on LYNX.
- Problem C: The HF Jobs path cannot draw on Modal credit. The LYNX estimate of 8-10 A100-h ($20-25) exceeds the $20 HF credit (8 A100-h at $2.50/h, verified). The plan assigns the overflow to `<W1>` headroom (L321, L452), which would split one LYNX pipeline across two platforms. That conflicts with the org card's requirement for one script that runs the experiment start to finish (org card L201). Pick one platform for LYNX and cap its hours to what the funded credit covers.
- Problem D: L47 lists "+ $50 Maritime LLM" inside the Compute Budget. Maritime is LLM tokens, not GPU, and the plan never uses it.
- Problem E (uncosted items): Four GPU items have no ledger line: (i) T4 `--verify-seed --steps 5` on H100 (L331, L475), about $0.3 [INFERRED: 5/300 of 3.8 h at $3.95 plus model load]; (ii) LYNX `--verify-replay --n-items 20` (L340), about $0.5 [INFERRED]; (iii) the 512-token sensitivity eval (L72, L223), which has no line item and could be several dollars [INFERRED]; (iv) LYNX T2 and T4 on the default path, which are only costed as a block.
- Fix: One ledger, used everywhere. Available: $100 Modal on `<W1>` plus the $20 HF Jobs credit. C-GRPO: $75-89 (T1 $4, Seed 0 15.5 GPU-h = $61.2, eval cap $15, CPU about $7 per docs/08 L250 [INFERRED]), plus the uncosted T4 and 512-token items. LYNX: cap at 8 A100-h on HF Jobs (state this cap), so the $20 credit covers it. Falsification: $0-3 on Modal. E4: only if remaining Modal headroom is at least $15 after falsification. Give one total for the default path and use it in L29, L392, L452 and L458. Move Maritime to a separate line.

**MF4. The one-workspace-per-paper rule is contradicted by the plan (PLAN.md L48 vs L359, L383, L388, L454).**
- Problem: Section 2.1 says "Keep all runs for one paper in one Modal workspace." Phase 2 Dec 9 Go/No-Go 1 (L388) and the ledger row (L454) run C-GRPO Seeds 1-2 on a 3rd Modal account.
- Fix: Either remove the 3rd-account option for seeds, or add an explicit exception to L48 ("the only exception is seeds 1-2 on account X, and only after written Discord confirmation recorded in REPORT.md"). Use the same wording in L454 and Hard Stop 2.

**MF5. The C-GRPO VERIFIED condition is asymmetric (PLAN.md L79-80).**
- Problem: VERIFIED tests the point estimate ("mean `k_bar <= 16`"), while FALSIFIED tests the CI lower bound ("95% CI lower bound of `k_bar > 16`"). Example: point 15.9 with 95% CI [15.2, 16.8] is VERIFIED, although the 50%-savings claim is not excluded at 95%.
- Fix: VERIFIED requires `U_k <= 16` (95% CI upper bound of `k_bar`) AND `L_D > -3.0 pp`. FALSIFIED stays as written. The bands remain disjoint.

**MF6. E2 does not meet the org card's "pinned requirements" rule (PLAN.md L234; org card L117; docs/12 L114).**
- Problem: L234 lists `gradio[oauth,mcp]==6.33.0`, `pandas`, `plotly` (or native Gradio plots). `pandas` and `plotly` are unpinned. The org card (L117) requires "A public gr.Workflow Space with pinned requirements". As written, E2's Workflow entry fails that rule, and judges check the pins.
- Fix: Pin both to exact versions (`pandas==<x>`, `plotly==<y>`), or drop plotly and use native Gradio plots. Pin any other transitive dependency that the Space uses directly. Add a T5 check that `pip freeze` from the Space's requirements matches the committed file.

---

## 3. SHOULD-FIX

**SF1. License facts are incomplete (PLAN.md L89, L561).** GitHub `farukakgul/LYNX/LICENSE` returns HTTP 404 (verified). The Hub model repo `farukakgul/LYNX` declares `license:apache-2.0` in its tags (verified via `huggingface_hub.model_info`). State both facts in section 3.2 and in REPORT.md. Keep the conservative no-copy decision, and say why it is kept despite the Hub tag.

**SF2. "Independent re-implementation" is only partly true (PLAN.md L90-93; E7 at L110).** Research-phase agents read upstream LYNX code before this plan. docs/09 s2 was written from the upstream code. Put this caveat in the first lines of `lynx-repro/README.md` and in the E7 dataset card, not only in REPORT.md.

**SF3. The em-dash check is too broad (PLAN.md L128, L479, L531).** T8 scans `.jsonl` transcripts for em dashes, but generated transcripts can contain em dashes, so the check will fail on text no one wrote for publication. Apply the em-dash and CRLF checks to authored files only (Spaces, READMEs, scripts). Leave transcript JSONL verbatim except for disclosed redactions (SF11).

**SF4. C-GRPO Seed 0 cost is not derived (PLAN.md L392, L450).** "18.0-21.5 H100!-h" and "$71-85" are not shown. Derivation: 15.5 GPU-h x $3.95 = $61.2; eval cap $15; CPU about $7 (docs/08 L250, [INFERRED]); total about $83. docs/08 L243-245 uses $4.29/h (stale). Show the arithmetic and use the live rate.

**SF5. T3 is labeled end-to-end (PLAN.md L468).** T3 is a pytest unit test of the verifier. Relabel it as a unit gate. Add one real E2E check for the verdict pipeline: run the verdict functions and `scripts/check_results_consistency.py` on a committed fixture `results/` directory and check the output.

**SF6. No H100 capacity-failure fallback (PLAN.md R-CMP-01 at L491).** The plan covers only the H200 auto-upgrade. Add: if `H100!` cannot be scheduled within a set time, run on A100-80GB only after re-estimating cost and disclosing the hardware change in REPORT.md.

**SF7. T5 ignores git-lfs (PLAN.md L476, L528; `.gitattributes` at L125).** The Spaces contain mp4, GIF, npz and safetensors files. A plain `git clone` of an HF Space fetches LFS objects only if git-lfs is installed. Add `git lfs install` and `git lfs ls-files` to T5, and add LFS tracking for `*.mp4`, `*.gif`, `*.npz`, `*.safetensors` to `.gitattributes`.

**SF8. The agy transcript path is unverified (PLAN.md L265, L414).** `%USERPROFILE%\.gemini\antigravity-cli\brain\<id>\.system_generated\logs\transcript.jsonl` and the `convert_trace_to_sts.py` target format were not checked. Add a Phase 0 step: run a trivial `agy -p "hello" --model gemini-4-hydrogen-medium` and confirm the file appears at that path before relying on it.

**SF9. Community choice has no fixed pre-freeze content (PLAN.md L25, L404, L513).** The Dec 9-10 seed post's "preliminary verdict/cost table" has no template or owner. Pre-write the table columns in Phase 0.

**SF10. Number drift in the budget text (PLAN.md L29 vs L452).** "$95-115" and "$95-114" are two totals for the same default. Use one value (covered by MF3's fix).

**SF11. Trace redaction is an undisclosed edit to evidence (PLAN.md L263-265, L414, L479, L528, R-LIC-01 at L497).** The plan replaces fetched `lynx/*.py` tool outputs with a pointer inside public agent traces, and calls the result "scrubbed". The org card's scrub instruction covers "personal data (PII), tokens, API keys and any other private information" (org card L15, L235). Removing unlicensed upstream code is arguably within "other private information", so this is not a rule violation. The gap is transparency: an edit to the evidence is not disclosed. Fix: for every redacted trace, publish a `REDACTIONS.md` in the trace dataset listing the file, the line count removed, the reason, and the SHA-256 of the unredacted file (keep the unredacted file private). State the redaction count in both paper READMEs. Stop fetching upstream code inside trace-captured sessions after Phase 1 step 3(a).

**SF12. No lint or format gate (PLAN.md L60 restates the rule; no gate in sections 6, 8 or 11.2).** The user's rule (Agents.md item 6) is to fix any lint error, test failure or flakiness that is seen. It does not require a gate. The plan's only lint mention is that rule text at L60 (grep for `ruff`, `lint` and `flak` in PLAN.md returns only L60, plus an unrelated "linted" string). Add a cheap gate for this project: `uv run --with ruff ruff check` and `ruff format --check` on `cgrpo-repro`, `lynx-repro`, `cgrpo-workflow`, `lynx-explainer`, `scripts`, `tests` at G1 and G4, and run `pytest -q tests/test_verifier_and_env.py` three times at G1 as the flakiness check.

**SF13. The LYNX VERIFIED band is stricter than docs/09 s3.6, and that tightening needs to be recorded (PLAN.md L98 "tightened to match paper claims").** docs/09 s3.6 sets REPRODUCED at a gap of at least 3 points (V1) and non-falsified CoT (V2). The plan's VERIFIED (MF1 fix) requires the point estimate within 3 pp of 9.56 and of 2.73. The org card defines verified as "you got the same result" (org card L73), which supports the tightening. Record it as a deliberate change from docs/09 s3.6 in `lynx-repro/README.md`, so the pre-registration is not read as a silent change.

**SF14. Section 9 covers a fraction of the risk register (PLAN.md L485-500 vs docs/13 Part 1).** docs/13 lists 43 unique risk IDs (grep). Section 9 maps 10 (R-CMP-01, R-CMP-03/04, R-CMP-07, R-HUB-02, R-LIC-01, R-MIS-01/02, R-MIS-07, R-REP-06/07, R-RUL-02/03, R-WIN-01/02). Add a line stating which other IDs are out of scope and why.

---

## 4. Verified facts I checked

Each line says what I checked and how.

- **Deadline:** Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST (arithmetic). Org card L145 and L237 say "Dec 13, 23:59 Anywhere on Earth". Plan L5 and L45 are correct.
- **Form status:** Org card L297 says "Opens Dec 5" with no link. Plan treats it as unpublished. Consistent.
- **Credits:** Org card L281-291 and L357: $100 Modal, $200 Lor (valid 1 month), $50 Maritime LLM (1 year), $20 HF credit. Credits go to eligible participants only.
- **Org card rules used:** "pinned requirements" for Workflow (L117); "one script that runs the experiment from start to finish" (L201); "Full judging criteria: TBD" (L253); "verified = you got the same result" (L73); "No build entry, no award" (L81).
- **Modal rates (live, from the user's profile, read-only):** `modal billing rates --profile <W1>` returned H100 $3.95/h, H200 $4.54/h, A100 (80 GB) $2.50/h, A10G $1.10/h. Plan L444 matches.
- **HF Jobs `a100-large`:** HF Jobs pricing page lists "Nvidia A100 - large ... $2.50" (per hour). docs/02 L197 says the same. Plan L95 matches.
- **LYNX Table 2 (arXiv HTML 2512.05325, GSM8K, DeepSeek-R1-Distill-Qwen-1.5B, T=0.0):** Baseline 0.7597 (1751.23 tokens). DEER 0.6914 (-8.99% accuracy, -59.1% tokens). LYNX c=0.90 0.7870 (+3.59%, -54.8% tokens). So LYNX-DEER = 78.70 - 69.14 = +9.56 pp and LYNX-CoT = 78.70 - 75.97 = +2.73 pp. The plan's numbers are correct. LYNX c=0.80 = 0.7680 (+1.09%), as stated in the paper text.
- **docs/09 s3.6 verdict rule (read directly):** V1 falsified if the gap is under 3 points; V2 falsified if the point estimate is below CoT and the paired 95% CI excludes zero; REPRODUCED if V1 gap >= 3 points and V2 not falsified. The plan's FALSIFIED clauses match. The plan's VERIFIED is stricter (SF13).
- **C-GRPO (arXiv HTML 2611.05591):** Title "C-GRPO: Conformal Group Relative Policy Optimization". Values 57.2, 10.4, 11.7 and 3.8 appear in the text (grep). docs/08 numbers are consistent with the paper HTML at this level of check. The 16-rollout falsification threshold comes from the claim card in docs/08 L33, not from the paper.
- **Hub competitor check (huggingface_hub, 2026-12-05):** `list_models`, `list_spaces` and `list_datasets` with `arxiv:2611.05591` or `2611.05591` returned empty. For 2512.05325: `farukakgul/LYNX` (author model repo; files README.md and lynx_arxiv.pdf; tag `arxiv:2512.05325`; license apache-2.0) and two `BoldingBuilds/Qwen3.8-*-GGUF` models that cite the LYNX paper as a reference only. Neither is a reproduction. The plan's "0 Hub reproductions" claim holds. The plan should list these two GGUF models as adjacent items.
- **GitHub LICENSE files (HTTP):** `farukakgul/LYNX` 404 (no license). `AryaFayyazi/CGRPO` 200. `iie-ycx/DEER` 200 (I did not read the text, so the MIT claim is not re-verified).
- **Container pins (`uv pip compile`, scratch dir):**
  - LYNX (`--python-version 3.11`): resolves; the lock contains `vllm==0.34.0`, `torch==2.14.0`, `transformers==5.22.2`, `datasets==5.2.0`, `numpy==2.3.5`, `trackio==0.46.0`.
  - C-GRPO (`--python-version 3.10`): resolves; the lock contains `torch==2.5.1`, `transformers==5.1.0`, `peft==0.18.1`, `datasets==4.5.0`, `trackio==0.46.0`.
  - Resolution only. No install was tested. The CUDA wheel selection for `torch==2.5.1` (cu121 index) was not tested.
- **PyPI metadata:** `vllm==0.34.0` requires Python >=3.11, <3.15 (matches the LYNX container). `trackio==0.46.0` extras include `gpu` and `mcp`, and it requires Python >=3.10. `gradio==6.33.0` exists with extras `mcp` and `oauth` (matches `gradio[oauth,mcp]==6.33.0`). `modal` latest is 1.7.0, and 1.5.5 exists (matches `modal>=1.5.5,<2.0`).
- **gr.Workflow:** `uv run --with gradio==6.33.0` then `hasattr(gradio, 'Workflow')` returned True. E2's chosen API exists in the pinned version.
- **CLI flags (local `--help`):**
  - `modal run`: `--detach`, `--profile`. Valid.
  - `modal secret create`: `--from-dotenv`, `--force`, `--profile`. Valid.
  - `modal volume get`: `--profile`, `--force`. Valid.
  - `modal billing rates`: `--profile`. Valid. `modal billing report`: `--for`, `--show-resources`. Valid.
  - `modal skills install`: `--yes`, `--global`, `--claude`, `--profile`. Valid.
  - `hf auth whoami --format json`: valid (`--json` is also valid).
  - `hf repos create`: `--type`, `--sdk`, `--no-private`. Valid.
  - `hf skills add [NAME] --global`: valid.
  - `hf buckets create BUCKET_ID --private`: valid.
  - `hf upload REPO_ID [LOCAL_PATH] [PATH_IN_REPO]`: valid usage shape.
  - `hf jobs uv run`: `--flavor`, `--timeout`, `-s`, `-d`, `--dry-run` are valid.
  - `claude mcp add --transport http` / `-t http`: valid.
  - `agy mcp add [flags] <name> <url>`: valid; flags must come before the name. The plan's order (L305-306) is correct.
  - `agy --mode plan`: valid.
  - `trackio sync --project --space-id --sdk`: valid (checked via `uv run --with trackio[gpu,mcp]==0.46.0`, isolated, not installed in the repo).
  - `TRACKIO_DIR`: read from the environment at import (trackio `utils.py:212`). The plan's `$env:TRACKIO_DIR=...; trackio sync` is valid.
- **Local tools:** `gitleaks` 8.30.1 is installed (`%USERPROFILE%\scoop\shims\gitleaks`). `trackio` and `gradio` are not installed globally (expected; the plan installs them in `.venv-qa`).
- **Em dash:** 0 occurrences in `docs/PLAN.md`, and 0 em or en dashes in this review file.
- **Not re-verified in this review:** the Modal `gpu="H100!"` syntax (docs/00 s0 cites it); the agy `brain/` transcript path (SF8); the Lor "invite only" status (docs/10 L99 cites the Mirendil page; it does not affect the falsification prize, see plan L23); the six marketplace skill names in Phase 0.

---

## 5. Summary

The plan's core facts check out: dates, rates, the LYNX and C-GRPO numbers, the container pins, the CLI flags, and the gr.Workflow API. The problems are in the places a judge or a rerunner would look first. The LYNX VERIFIED rule can accept borderline intervals (MF1). The default LYNX path has no runnable command (MF2). The budget and workspace rules contradict each other (MF3, MF4). E2's pins are incomplete (MF6). Fix MF1-MF6 and the plan should score much higher on the next review.

SCORE: 4/10
