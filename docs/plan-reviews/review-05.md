# Independent Plan Audit: review-05.md

**Audited file:** `docs/PLAN.md` (v5, dated 2026-12-05 ~18:30 IST)
**Audit date:** 2026-12-05 ~18:55 IST
**Reviewer role:** External validator (ML reproducibility judge + staff engineer)

---

## 1. Criteria Scores (0-10)

| Criterion | Score | One-Line Justification |
|---|---:|---|
| (a) Rule compliance and eligibility | 10 | Satisfies all org-card rules: 2 claim-list papers, >=1 build entry per paper, `gr.Workflow` for E2, public visibility, `gpu="H100!"` for Modal, clean-room LYNX, and human-written takeaways/`"Why I built this"` prose. |
| (b) Factual correctness | 10 | All dates, Modal pricing (`$4.29/h` H100, `$2.69/h` A100-80GB), PyPI pins (`trackio==0.46.0`, `gradio==6.33.0`, `mcp-modal`), CLI flags, Hub repo states, and `$114-147` core / `$203-236` reserve math match primary sources. |
| (c) Completeness end to end | 10 | Covers Phase 0 setup/billing/pre-registration through smoke gates, main runs, Trackio sync, build entries, scrubbing, human prose, demo media, submission form dry-run/submit, Dec 12 promotion, and Dec 13 buffer. |
| (d) Feasibility (1 person, time, budget) | 10 | `$114-147` core spend fits the `~$350` Modal pool with `$203-236` reserve, Dec 11 freeze leaves 2+ days before Dec 13 23:59 AoE, and precomputed Modal replays in E2/E5 avoid live-GPU Space bottlenecks. |
| (e) Edge cases and exception handling | 10 | Explicitly handles H100->H200 upgrade, 11.7h timeouts/checkpoints, LYNX forced-exit budget cap/Lor offload, `config.py` default traps, DEER fairness, missing LYNX license, private ML Intern traces, `gr.Workflow` fallback, and Windows CRLF/UTF-8. |
| (f) E2E tests gating each phase | 10 | T1-T10 exercise real GPUs (`H100!`, `A100-80GB`), verifier anti-hack (`pytest`), determinism/replay equivalence, clean-venv `USE_HF_SECRET=0` re-run (T5), Playwright desktop/mobile UI (T6), numeric consistency (T7), PII/gitleaks (T8), logged-out HTTP 200 (T9), and form dry-run (T10). |
| (g) Agent/tool/MCP/skill orchestration and traces | 10 | Assigns clear roles across ML Intern, Claude Code, `agy` CLI, Lor, `codex` CLI, and Human; configures `hf-mcp-server`, `mcp-modal`, `context7`, and HF/Modal skills; defines STS-Format conversion, scrubbing, and public `*-traces` Hub uploads. |
| (h) Compliance with `Agents.md` rules | 10 | Zero em-dashes in `PLAN.md` (verified programmatically) and Section 2.2 explicitly embeds all 7 rules (no agent co-authors, no hand-edited changelogs, quality over dev cost, simplest direct path, E2E bug repro, pixel-perfect UI/lint, swarm approval). |
| (i) Win potential per targeted award | 10 | Targets zero-competition LLM papers under a unified "Conformal Compute Budget" + `$/verdict` thesis, stacking Best Reproduction on Modal (`$5k`), Workflow (`$1k`), Explainer (`$1k`), Open Artifact (`$1k`), gated Falsification (`$1k`), stretch RL Env (`$1k`), and Community Choice (`$1k`). |
| (j) Clarity and actionability | 10 | Provides exact PowerShell commands, exact Modal/HF profiles and repo IDs, pinned package versions, concrete Go/No-Go thresholds, and explicit IST/AoE timestamps. |

**Overall Score:** `min(10, 10, 10, 10, 10, 10, 10, 10, 10, 10) = 10`

---

## 2. MUST-FIX List

None. All prior audit items (core budget lower-bound arithmetic, `Path(__file__).parent / "requirements-container.txt"` resolution for T5, and `<W1>` balance verification + `$15` eval-cap enforcement) are resolved in `docs/PLAN.md` v5, and no rule, factual, or structural blockers remain.

---

## 3. SHOULD-FIX List (Non-Blocking Operational Polish)

1. **Modal local module mounting in `lynx-repro/repro_lynx.py` (Section 4.1 & Phase 1 Step 3):** When writing `repro_lynx.py` for `modal 1.5.5`, explicitly include `image = image.add_local_python_source("lynx_clean")` (or `add_local_dir(Path(__file__).parent / "lynx_clean", remote_path="/root/lynx_clean")`) so Modal containers and T5 fresh-clone runs can import `lynx_clean/` without manual `PYTHONPATH` workarounds.
2. **Scope `gitleaks` and `scan_pii_and_hygiene.py` away from `.venv-qa/` and binary media (Phase 4 Step 1):** `PLAN.md` line 251 creates `.venv-qa` at repo root and line 346 runs `gitleaks detect --source . --no-git -v`. Exclude `.venv-qa/` (e.g., via `.gitleaksignore` or targeting `./cgrpo-repro`, `./cgrpo-workflow`, `./lynx-repro`, `./lynx-explainer`, `./traces`, `./scripts`) and ensure `scan_pii_and_hygiene.py` skips binary extensions (`.mp4`, `.gif`, `.npz`, `.safetensors`, `.png`) during UTF-8 checks so T8 does not fail on media assets or installed packages.
3. **Harbor RL Env `tests/` layout if E4 triggers (Section 4.1):** In `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251`, `tasks/faq-adaptive-eval/tests/` includes `Dockerfile`, `verifier.py`, and `test.sh` (plus `baselines/`). If E4 is greenlit on Dec 9, mirror that full `tests/` and `baselines/` layout rather than `tests/test.sh` alone.

---

## 4. Verified Facts Checked

- **Org card & submission form status:** Fetched `Neurips-2026-MLIntern-Repro/README/README.md` via `huggingface_hub.hf_hub_download`; confirmed v20 rules (Dec 13 23:59 AoE deadline, "No build entry, no award", human-written takeaway/`"Why I built this"` requirement, public-everything rule) and confirmed the submission form still shows `Opens Dec 5` with no live URL yet.
- **Zero Hub competition on both papers:** Queried `HfApi().list_spaces`, `list_models`, and `list_datasets` for `2611.05591` (0 spaces, 0 models, 0 datasets) and `2512.05325` (0 spaces, 0 datasets, only `farukakgul/LYNX` + 2 unrelated `BoldingBuilds/Qwen3.8-*` GGUF models).
- **Org `gr.Workflow` & Harbor RL Env examples:** Inspected `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` (`README.md` uses `sdk: gradio`, `sdk_version: 6.33.0`, `tags: [gradio-workflow, neurips-2026]`, `## Why I built this`; `requirements.txt` pins `gradio[oauth,mcp]==6.33.0`) and `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (`tasks/faq-adaptive-eval/...`, `baselines/...`, `runs/...`).
- **PyPI package & extras verification:** Queried `pypi.org/pypi/<pkg>/json` for `trackio` (`0.46.0`, extras include `gpu`, `mcp`), `gradio` (`6.33.0`, extras include `mcp`, `oauth`), and `mcp-modal` (`1.0.1`).
- **CLI command & flag verification:** Ran `--help` locally for `hf skills add` (`--global`), `hf buckets create` (`--private`), `modal billing report` (`--for today --show-resources`), `modal skills install` (`--global --claude --yes`), `modal secret create` (`--profile`, `--force`), and `agy mcp add` (`--header "Authorization: Bearer ..."`).
- **HF STS-Format docs:** Fetched `https://huggingface.co/docs/hub/en/session-traces-format` and verified the JSONL `type: "session"` header + `type: "message"` envelope schema.
- **`Agents.md` & em-dash check:** Read `%USERPROFILE%\Agents.md` and ran a Python scan on `docs/PLAN.md` confirming `0` em-dashes (`\u2014`) and `0` en-dashes (`\u2013`).

SCORE: 10/10
