# Response to External Audit (`review-01.md`)

**Target:** [`docs/PLAN.md`](../PLAN.md) (revised to **v2**, 2026-12-05)  
**Review:** [`docs/plan-reviews/review-01.md`](review-01.md)

All 9 MUST-FIX items and all 5 SHOULD-FIX items were verified against local CLI tools (`hf 2.2.0`, `modal 1.5.5`, `agy`, `uv`) and primary docs, and all 14 items were addressed in `docs/PLAN.md` (v2).

---

## 1. MUST-FIX Items

1. **`hf auth whoami --raw` (Section 6 Phase 0 step 2 & Gate G0)**  
   - **Status:** Fixed.  
   - **Action:** Verified `hf auth whoami --help` (`--format [auto|human|agent|json|quiet]`, `--json`, `-q`). Replaced `hf auth whoami --raw` with `hf auth whoami --json` in Phase 0 step 2 and Gate G0.

2. **`modal billing summary --for today` (Section 6 Phase 2 Gate & Section 7 Hard Stop Rule 2)**  
   - **Status:** Fixed.  
   - **Action:** Verified `modal billing report --help` supports `--for today` and `--show-resources`. Replaced `modal billing summary --for today` with `modal billing report --for today --show-resources` in both locations.

3. **ML Intern trace dataset visibility flipping (Section 5, Section 6 Phase 4 step 1, Section 9 R-HUB-02)**  
   - **Status:** Fixed.  
   - **Action:** Replaced the `"Push trace to a dataset"` -> flip-to-Public flow with `"Download trace"` -> local `scan_pii_and_hygiene.py` + `gitleaks` scrub -> `hf upload` to `T0X1N/repro-2611.05591-cgrpo-traces` / `T0X1N/repro-2512.05325-lynx-traces` (if a private staging dataset is ever created via HuggingChat, scrub locally, `hf upload` to the public trace repo, and delete the staging dataset without flipping it public). Updated Section 9 `R-HUB-02` to match.

4. **Missing `index.html` and `sdk: static` for main repro Spaces (Section 4.1 & Section 4.2, Section 10)**  
   - **Status:** Fixed.  
   - **Action:** Selected `sdk: static` (via `README.md` YAML frontmatter) for both `repro-2611.05591-cgrpo` and `repro-2512.05325-lynx`, and added `index.html` (and `assets/`) to `cgrpo-repro/` and `lynx-repro/` in Section 4.1, Section 4.2, and Section 10.

5. **Internal budget contradiction `$100-115` vs `$119-135` (Section 1.3, Section 6 Phase 2, Section 7)**  
   - **Status:** Fixed.  
   - **Action:** Aligned Section 1.3 to `$119-135` core Modal spend (reserving ~$215-231) and updated Section 6 Phase 2 cost to `~$107-128` Phase 2 (`$119-135` cumulative core total including Phase 1 `~$6-7` smoke), matching Section 7's itemized ledger.

6. **`MLPClassifier` GELU unsupported (Section 3.2, Section 4.3, Section 6 Phase 1)**  
   - **Status:** Fixed.  
   - **Action:** Switched the LYNX `[256, 64]` ReLU-vs-GELU probe ablation to a 2-layer PyTorch MLP (`nn.ReLU()` vs `nn.GELU()`, standardized via `sklearn.preprocessing.StandardScaler`, exported to `.npz`/`.safetensors`), with optional ReLU cross-check against `sklearn.neural_network.MLPClassifier` (which only accepts `{'relu', 'tanh', 'identity', 'logistic'}`).

7. **Missing `agy mcp add` for `hf-mcp-server` (Section 6 Phase 0 step 3 & Gate G0)**  
   - **Status:** Fixed.  
   - **Action:** Verified `agy mcp add --help` (`agy.exe mcp add [flags] <name> <commandOrUrl>`). Added `agy mcp add --header "Authorization: Bearer $HF_TOK" hf-mcp-server https://huggingface.co/mcp` to Phase 0 step 3 and `agy mcp list` to Gate G0.

8. **`$env:HF_TOKEN` assumption & `uv pip install` without venv (Section 6 Phase 0 steps 1 & 3)**  
   - **Status:** Fixed.  
   - **Action:** Added `$HF_TOK = python -c "from huggingface_hub import get_token; t=get_token(); assert t, 'Missing cached HF token'; print(t)"` before `modal secret create` (and reused `$HF_TOK` in step 3). Added `uv venv .venv-qa; .\.venv-qa\Scripts\Activate.ps1` before `uv pip install` in step 3.

9. **`modal run --profile` placement after `FUNC_REF` (Section 6 Phase 1-2 & Section 8)**  
   - **Status:** Fixed.  
   - **Action:** Verified `modal run --help` (`modal run [OPTIONS] FUNC_REF`). Moved `--profile <name>` before `FUNC_REF` in every `modal run` and `modal run --detach` command in Phase 1, Phase 2, and Section 8 (T1, T2, T4).

---

## 2. SHOULD-FIX Items

1. **T5/T7/T8 scope in Section 8:** Added explicit `lynx-repro` commands to T5 and T7, and added `./cgrpo-workflow` and `./lynx-explainer` to T8.
2. **T4 C-GRPO repeatability:** Added `modal run --profile <W1> cgrpo-repro/repro_cgrpo.py --verify-seed --seed 0 --steps 5` to Phase 1, Gate G2, and Section 8 T4.
3. **90s demo video hosting:** Specified `cgrpo-repro/assets/demo.mp4` (linked from both Space `README.md`s and the Dec 12 launch posts) and `assets/demo.gif` in Section 4.1, Section 6 Phase 4 step 4, and Section 10.
4. **`.gitattributes` in Section 4.1:** Added `.gitattributes` to repo root and all four Space folders (`cgrpo-repro/`, `cgrpo-workflow/`, `lynx-repro/`, `lynx-explainer/`).
5. **Fallback if `gr.Workflow` fails (Section 6 Phase 3):** Explicitly noted that falling back to `gr.Blocks` disqualifies E2 from the **Best workflow app** category (org card requires `gr.Workflow`), so E2 must be fixed or re-categorized rather than silently converted to `gr.Blocks`.
