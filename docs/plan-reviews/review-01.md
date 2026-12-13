# Independent Audit of `docs/PLAN.md` (Review 01)

**Reviewer role:** External ML reproducibility judge & staff engineer  
**Target:** `docs/PLAN.md` (snapshot 2026-12-05 ~18:30 IST)  
**Ground truth:** `docs/sources/org-card-plaintext.md`, `docs/00` s0, `docs/08`, `docs/09`, `docs/10`, `docs/11`, `docs/12`, `docs/13`, `%USERPROFILE%\Agents.md`, live Hub/PyPI/CLI checks.

---

## 1. Criteria Scores

| Criterion | Score (0-10) | One-Line Justification |
|---|---:|---|
| **(a) Rule compliance and eligibility** | 7 | Core rules and human-prose gates are respected, but ML Intern trace visibility flipping leaks unscrubbed history and reproduction Spaces lack `index.html`/`app.py`. |
| **(b) Factual correctness** | 6 | Paper numbers and prices match primary sources, but `hf auth whoami --raw`, `modal billing summary --for today`, `MLPClassifier` GELU, and `$100-115` vs `$119-135` budget totals are broken/inconsistent. |
| **(c) Completeness end to end** | 8 | Covers Phase 0 through submission and promotion, but omits where the 90s MP4 video is hosted/linked and omits `.gitattributes` and Space app entrypoints from Section 4.1. |
| **(d) Feasibility (1 person, time, budget)** | 8 | Realistic Dec 11 freeze, Dec 9 gating, and precomputed demos fit solo execution and ~$350 Modal pool, though `$env:HF_TOKEN` assumption in Phase 0 can silently create empty secrets. |
| **(e) Edge cases and exception handling** | 8 | Strong coverage of `H100!`, `config.py` guards, clean-room LYNX, and Windows hazards, but `--profile` placement after `FUNC_REF` and `uv pip install` without a venv will fail at runtime. |
| **(f) E2E tests gating each phase** | 8 | T1-T10 exercise real GPUs, Hub endpoints, and browsers, though Section 8 test commands omit `lynx-repro`, `cgrpo-workflow`, and `lynx-explainer` in T5/T7/T8 and C-GRPO repeatability in T4. |
| **(g) Agent/tool/MCP/skill orchestration & traces** | 6 | Division of labor and STS-Format conversion are well structured, but Phase 0 forgets `agy mcp add` for `hf-mcp-server` and the ML Intern trace workflow risks publishing unscrubbed data. |
| **(h) Compliance with `Agents.md` rules** | 9 | Zero em-dashes in `PLAN.md`, embeds all 7 rules in Section 2.2, avoids wrappers/unapproved swarms, and enforces pixel-perfect UI and lint/test gates. |
| **(i) Win potential per targeted award** | 9 | Zero Hub competition, unified "Conformal Compute Budget" theme, `$/verdict` Modal ledger, `gr.Workflow`, 1-screen Explainer, and pre-registered DEER falsification are highly competitive. |
| **(j) Clarity and actionability** | 6 | Clear tables, dates (`Dec 13 23:59 AoE` = `Dec 14 17:29 IST`), and Hub IDs, undermined by multiple broken CLI commands that will fail copy-paste execution in Phase 0-2. |

---

## 2. MUST-FIX List

1. **Location:** `PLAN.md` Section 6 Phase 0 step 2 (line 213) and Gate G0 (line 239)  
   **Problem:** Runs `hf auth whoami --raw`. Verified against local `hf 2.2.0`: `--raw` does not exist (`Error: No such option '--raw'`, exit code 2).  
   **Exact fix:** Replace `hf auth whoami --raw` with `hf auth whoami --json` (or `hf auth whoami -q`).

2. **Location:** `PLAN.md` Section 6 Phase 2 Gate (line 291) and Section 7 Hard Stop Rule 2 (line 355)  
   **Problem:** Runs `modal billing summary --for today`. Verified against `modal 1.5.5`: `modal billing summary --for` only accepts `"this month"`, `"last month"`, or `"YYYY-MM"`. Daily `--for today` belongs to `modal billing report`.  
   **Exact fix:** Replace `modal billing summary --for today` with `modal billing report --for today --show-resources`.

3. **Location:** `PLAN.md` Section 5 (line 188) and Section 6 Phase 4 step 1 (line 312)  
   **Problem:** Instructs to click HuggingChat `"Push trace to a dataset"` (which creates a private dataset with the raw unscrubbed trace), download/scrub it locally, and then flip the *original* dataset visibility to Public. Flipping visibility without replacing the file and squashing git history exposes unscrubbed PII/tokens/paths publicly, violating the org card rule (`docs/sources/org-card-plaintext.md`).  
   **Exact fix:** Change the ML Intern trace path to: use `"Download trace"` in HuggingChat (keeps data local/private), run `scan_pii_and_hygiene.py` + `gitleaks`, and upload the scrubbed JSONL directly into `T0X1N/repro-2611.05591-cgrpo-traces` / `T0X1N/repro-2512.05325-lynx-traces` via `hf upload` (or if pushed via HuggingChat to a staging private dataset, never flip that staging dataset public - scrub locally, `hf upload` to the public trace repo, and delete the private staging dataset).

4. **Location:** `PLAN.md` Section 4.1 (lines 120-126, 138-146) and Section 4.2 (lines 161, 166)  
   **Problem:** Section 4.2 defines `repro-2611.05591-cgrpo` and `repro-2512.05325-lynx` as `Space (Gradio/Static)` / `Space (Static/Gradio)`, yet Section 4.1 lists no `index.html` or `app.py` in `cgrpo-repro/` or `lynx-repro/`. Live org Spaces (`repro-2601.12654-shap-multiplicity`, `neurips26-repro-2605.05755`) use `sdk: static` with an `index.html` landing page; without `index.html` (or `app.py`), HF Spaces will not serve a runnable Space app and Test T6 (`HTTP 200; 0 console errors`) will fail.  
   **Exact fix:** Pick `sdk: static` for both main repro Spaces, add `index.html` (rendering verdict badge, Paper-vs-Ours table, `--smoke` command, and links) to both `cgrpo-repro/` and `lynx-repro/` in Section 4.1, and specify `sdk: static` in `README.md` YAML frontmatter.

5. **Location:** `PLAN.md` Section 1.3 (line 28), Section 6 Phase 2 (line 290), and Section 7 (line 349)  
   **Problem:** Internal budget contradiction. Section 1.3 and Phase 2 claim core Modal spend is `$100-115`, but Phase 2's own arithmetic (`$67 + $15 + $32-48 = $114-130`, plus `$6-7` smoke in Phase 1 = `$120-137`) and Section 7's table (`$119-135 (Core Total)`) disagree.  
   **Exact fix:** Align Section 1.3 and Phase 2 line 290 to `$119-135` (or `$115-135`) to match Section 7's itemized ledger.

6. **Location:** `PLAN.md` Section 3.2 (line 88) and Section 4.3 (line 177)  
   **Problem:** Section 3.2 specifies `2-layer MLP [256, 64] probe (ablate ReLU vs GELU)` while Section 4.3 pins `scikit-learn` (`MLPClassifier`). Verified against `sklearn.neural_network.MLPClassifier`: valid `activation` options are only `{'relu', 'tanh', 'identity', 'logistic'}` - `'gelu'` is unsupported and will raise `InvalidParameterError`.  
   **Exact fix:** Specify a lightweight PyTorch 2-layer `[256, 64]` MLP (with `nn.ReLU()` vs `nn.GELU()`, standardized via `sklearn.preprocessing.StandardScaler` and exported to `.npz`/`.safetensors`) for the GELU ablation, or keep `MLPClassifier` strictly for ReLU and use PyTorch for GELU.

7. **Location:** `PLAN.md` Section 5 (line 190) and Section 6 Phase 0 step 3 (lines 225-228)  
   **Problem:** Section 5 assigns `hf-mcp-server + Context7 MCP (added in Phase 0)` to `agy CLI`, but Phase 0 step 3 only runs `agy mcp add context7 https://mcp.context7.com/mcp` and omits `hf-mcp-server`.  
   **Exact fix:** Add `agy mcp add --header "Authorization: Bearer $HF_TOK" hf-mcp-server https://huggingface.co/mcp` (fetching `$HF_TOK` from `python -c "from huggingface_hub import get_token; print(get_token())"`) to Phase 0 step 3, and add `agy mcp list` to Gate G0.

8. **Location:** `PLAN.md` Section 6 Phase 0 steps 1 & 3 (lines 206-207, 229)  
   **Problem:** (a) `HF_TOKEN="$env:HF_TOKEN"` assumes `$env:HF_TOKEN` is set in PowerShell, whereas `inventory.txt` only confirms a cached `hf` login token; if unset, `modal secret create` stores an empty `HF_TOKEN=""`. (b) `uv pip install "trackio[gpu,mcp]==0.46.0" ...` without a virtual environment or `--system` fails on Windows (`error: No virtual environment found`, exit code 2).  
   **Exact fix:** Populate `$HF_TOK = python -c "from huggingface_hub import get_token; t=get_token(); assert t; print(t)"` before `modal secret create huggingface HF_TOKEN="$HF_TOK" --profile ...`. For `uv pip install`, create/activate a dedicated local QA venv (`uv venv .venv-qa; .\.venv-qa\Scripts\Activate.ps1; uv pip install ...`).

9. **Location:** `PLAN.md` Section 6 Phase 1 (lines 249-250, 254-255) and Phase 2 (lines 275-276, 280)  
   **Problem:** Places `--profile <name>` *after* `FUNC_REF` and entrypoint args (e.g., `modal run cgrpo-repro/repro_cgrpo.py --smoke --profile <W1>`). In Modal's Click CLI (`modal run [OPTIONS] FUNC_REF [ARGS]...`), `--profile` is a `modal run` option and must precede `FUNC_REF`.  
   **Exact fix:** Move `--profile <name>` before `FUNC_REF` in every command (e.g., `modal run --profile <W1> cgrpo-repro/repro_cgrpo.py --smoke` and `modal run --detach --profile <W1> cgrpo-repro/repro_cgrpo.py --seeds 0`).

---

## 3. SHOULD-FIX List

1. **T5/T7/T8 scope in Section 8 (lines 371-374):** Section 8 only shows `./cgrpo-repro` for T5 and T7, and omits `./cgrpo-workflow` and `./lynx-explainer` from T8 (though Phase 4 line 314 includes them). Add explicit commands for `lynx-repro`, `cgrpo-workflow`, and `lynx-explainer` to Section 8.
2. **T4 C-GRPO repeatability (line 370):** Gate G2 in `docs/13` includes C-GRPO 5-step `--seed 0` repeatability alongside LYNX replay equivalence; add C-GRPO seed-repeatability check to T4 in Section 8.
3. **90s demo video hosting (Section 6 Phase 4 line 323 & Section 10):** Specify where the 90s 1080p MP4 is uploaded/linked (e.g., `assets/demo.mp4` in `cgrpo-repro` Space or X/Discord attachment) so it is not orphaned locally.
4. **`.gitattributes` in Section 4.1:** Section 9 (R-WIN-01) relies on `.gitattributes` LF rules, which is missing from the Section 4.1 repo tree. Add `.gitattributes` to root and Space folders.
5. **Fallback if `gr.Workflow` fails (line 307):** Note explicitly that falling back from `gr.Workflow` to `gr.Blocks` disqualifies E2 from the **Best workflow app** category (org card requires `gr.Workflow`), so E2 would need to be re-categorized or fixed rather than silently converted to `gr.Blocks`.

---

## 4. Verified Facts Checked

- **Hub competition (`huggingface_hub.HfApi` as `T0X1N`, 2026-12-05):**
  - `2611.05591`: 0 Spaces, 0 models, 0 datasets.
  - `2512.05325`: 0 Spaces, 0 datasets, 3 models (`farukakgul/LYNX` authors' repo + 2 unrelated GGUFs).
- **Org card & submission form (`Neurips-2026-MLIntern-Repro/README`):** Last modified `2026-12-04 00:07:37+00:00`; no submission form Space exists yet (`submit` search returned `[]`).
- **Local claim list (`docs/sources/claimlist-llm-candidates.jsonl`):** Confirmed both `2611.05591` and `2512.05325` are present.
- **Org reference Spaces/Datasets:**
  - `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` has tags `rl-environment`, `harbor`, and `tasks/faq-adaptive-eval/...` structure.
  - `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` pins `gradio[oauth,mcp]==6.33.0` and `huggingface_hub==2.5.0` and uses `app.py` + `workflow.json`.
  - `Neurips-2026-MLIntern-Repro/repro-2601.12654-shap-multiplicity` and `neurips26-repro-2605.05755` are `sdk: static` Spaces and both include `index.html`.
- **PyPI latest versions (2026-12-05):** `gradio==6.33.0`, `trackio==0.46.0`, `transformers==5.26.0`, `vllm==0.34.0`, `torch==2.15.0`, `mcp-modal==1.0.1`, `harbor==0.28.0`, `openenv==0.16.0`.
- **CLI & Python checks:**
  - `hf auth whoami --raw` fails (exit 2); `hf skills add <name> --global` and `hf buckets create <name> --private` are valid.
  - `modal billing summary --for today` is invalid (`--for` only takes month strings); `modal billing report --for today --show-resources` is valid.
  - `agy mcp add` is valid (`agy mcp add --header ... <name> <url>`).
  - `uv pip install` without a venv or `--system` exits with code 2.
  - `sklearn.neural_network.MLPClassifier` supports only `{'relu', 'tanh', 'identity', 'logistic'}` (no `'gelu'`).
  - `docs/PLAN.md` has 0 em-dashes (`\u2014`) and 0 en-dashes (`\u2013`).

SCORE: 6/10
