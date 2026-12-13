# Independent Audit of `docs/PLAN.md` (Review 02)

**Reviewer role:** External ML reproducibility judge & staff engineer  
**Target:** [`docs/PLAN.md`](../PLAN.md) (v2, 2026-12-05)  
**Ground truth:** [`docs/sources/org-card-plaintext.md`](../sources/org-card-plaintext.md), [`docs/00`](../00-README-winning-strategy.md) s0, [`docs/08`](../08-repro-dossier-cgrpo.md), [`docs/09`](../09-repro-dossier-lynx.md), [`docs/10`](../10-final-logistics-and-submission.md), [`docs/11`](../11-toolchain-agentic-stack.md), [`docs/12`](../12-demo-build-entries-debate.md), [`docs/13`](../13-risk-register-edge-cases-testing.md), `%USERPROFILE%\Agents.md`, and live Hub/PyPI/CLI checks.

---

## 1. Criteria Scores

| Criterion | Score (0-10) | One-Line Justification |
|---|---:|---|
| **(a) Rule compliance and eligibility** | 10 | Satisfies every org-card rule: 1 public `sdk: static` Space per paper with all 6 required items, >=1 build entry per paper, `gr.Workflow` (not `gr.Blocks`), 1-screen Explainer, human-only prose, clean-room LYNX, and scrub-before-upload traces. |
| **(b) Factual correctness** | 10 | Paper numbers, model snapshot SHA (`a09a35458c702b33eeacc393d103063234e8bc28`), Modal prices (`H100!` $4.29/h, `A100-80GB` $2.69/h), deadline (`Dec 13 23:59 AoE` = `Dec 14 17:29 IST`), PyTorch `[256, 64]` probe, and `$119-135` core budget match primary sources. |
| **(c) Completeness end to end** | 9 | Covers Phase 0 through Phase 5 submission/promotion, media hosting (`demo.mp4` + `demo.gif`), `.gitattributes`, and `index.html`; only omits the exact `trackio sync` CLI command in Phase 2 step 3. |
| **(d) Feasibility (1 person, time, budget)** | 9 | Dec 11 freeze, Dec 9 decision gates, precomputed-trace demos (`E2`/`E5`), and `$119-135` core spend against `~$350` Modal credits fit a solo competitor; minor PowerShell `$LASTEXITCODE` and `winget` polish would make Phase 0 airtight. |
| **(e) Edge cases and exception handling** | 10 | Handles `gpu="H100!"`, `timeout=64800` + checkpoints, `USE_HF_SECRET=0`, `config.py` startup assertions, clean-room LYNX, DEER fairness/grader/token-count audits, `gr.Workflow` eligibility, ML Intern trace privacy, and Windows CRLF/`cp1252`. |
| **(f) E2E tests gating each phase** | 10 | T1-T10 cover real `H100!`/`A100-80GB` smoke runs, verifier/anti-hack tests, C-GRPO seed repeatability + LYNX 20-item replay equivalence, clean-venv fresh-clone checks, Playwright desktop/mobile QA, consistency, PII/CRLF scans, and logged-out HTTP 200 checks. |
| **(g) Agent/tool/MCP/skill orchestration & traces** | 10 | Clear division of labor (ML Intern, Claude Code, `agy`, Lor, `codex`, Human), verified MCP (`hf-mcp-server`, `mcp-modal`, `context7`) and skill installs, and complete STS-Format conversion + scrub + public `hf upload` trace pipelines. |
| **(h) Compliance with `Agents.md` rules** | 10 | Zero em-dashes in `PLAN.md`, all 7 rules embedded in Section 2.2, simplest direct scripts, E2E bug reproduction, pixel-perfect UI + zero-tolerance lint/test fixes, no agent co-author, and explicit swarm approval gate. |
| **(i) Win potential per targeted award** | 9 | Zero Hub competition on both papers, unified "Conformal Compute Budget" theme, `$/verdict` Modal ledger, `gr.Workflow` 3-lane dial, 1-screen Explainer, pre-registered DEER falsification, and 90s demo + 15s GIFs are highly competitive (submission form/Community Choice mechanics remain unverified until published). |
| **(j) Clarity and actionability** | 9 | Exact Hub repo IDs, dates, pinned packages, and verified CLI syntax (`hf auth whoami --json`, `modal billing report --for today --show-resources`, `modal run --profile ...`, `agy mcp add`) make it directly executable; 3 minor CLI polish items noted below. |

---

## 2. MUST-FIX List

None. All 9 MUST-FIX items from [`review-01.md`](review-01.md) have been properly resolved and verified against local tools and primary sources.

---

## 3. SHOULD-FIX List

1. **`winget install gitleaks` ambiguity (Section 6 Phase 0 step 3, line 246):**  
   `winget search gitleaks --exact` returns two packages (`Gitleaks.Gitleaks` and `Betterleaks.Betterleaks` via tag `gitleaks`). Change `winget install gitleaks` to `winget install --id Gitleaks.Gitleaks -e` so it installs non-interactively without an ambiguity error.
2. **PowerShell `$LASTEXITCODE` guard on `$HF_TOK` (Section 6 Phase 0 step 1, line 216):**  
   In PowerShell, if `python -c "from huggingface_hub import get_token; ..."` fails, `$HF_TOK` becomes empty and execution continues to `modal secret create` unless checked. Add `if ($LASTEXITCODE -ne 0) { throw "Missing cached HF token" }` immediately after line 216 (and pass `--force` to `modal secret create` if re-running).
3. **Exact `trackio sync` command in Phase 2 step 3 (line 300):**  
   Phase 2 step 3 says *"Sync Trackio metrics from Modal Volumes to `neurips26-conformal-trackio` (`private=False`)"* without showing the command. Add the exact `trackio sync --project ... --space-id T0X1N/neurips26-conformal-trackio` command (per [`docs/11`](../11-toolchain-agentic-stack.md) s2.5).

---

## 4. Verified Facts Checked (2026-12-05)

- **Model snapshot & Hub status (`huggingface_hub.HfApi`):**
  - `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28` verified present.
  - `Neurips-2026-MLIntern-Repro/README` last modified `2026-12-04 00:07:37+00:00`; no submission form Space (`submit`/`form`/`leader`) exists yet.
  - `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` pins `gradio[oauth,mcp]==6.33.0` and `huggingface_hub==2.5.0` and uses `app.py` + `workflow.json`.
- **PyPI packages & extras:** `trackio==0.46.0` (supports `[gpu,mcp]`), `gradio==6.33.0`, `mcp-modal==1.0.1`, `harbor==0.28.0`.
- **CLI & hygiene checks:**
  - `hf skills add --help`, `hf buckets create --help`, `modal secret create --help`, `modal billing rates --help`, `modal skills install --help`, `claude mcp add --help`, and `agy mcp add --help` all match the exact flag placement and syntax in `docs/PLAN.md` v2.
  - `winget search gitleaks --exact` returns both `Gitleaks.Gitleaks` (8.30.1) and `Betterleaks.Betterleaks` (1.10.1).
  - `docs/PLAN.md` contains `0` em-dashes (`\u2014`) and `0` en-dashes (`\u2013`).

SCORE: 9/10
