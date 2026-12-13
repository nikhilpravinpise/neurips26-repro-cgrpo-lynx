# 11 - Toolchain and agentic stack

Snapshot date: 2026-12-05 (~18:30 IST). Target machine: Windows 11 (Git Bash + PowerShell), Python 3.12.10, Node v26.13.0, npm 11.20.0.
Ground-truth sources: local tool inventory (`%USERPROFILE%\.claude\jobs\4893aafc\tmp\inventory.txt`), `docs/sources/org-card-plaintext.md` (v20, Dec 4 2026), `docs/00-README-winning-strategy.md`, `docs/02-tooling-ml-intern-sponsors-compute.md`, `docs/08-repro-dossier-cgrpo.md`, `docs/09-repro-dossier-lynx.md`, `docs/10-final-logistics-and-submission.md`, `%USERPROFILE%\Agents.md`, and live documentation verified on 2026-12-05.

Conventions: `[INFERRED]` marks reasoning or estimates not directly stated in a source. Every command is formatted for Windows 11 PowerShell (`pwsh`) unless marked `bash` (for Modal Linux containers or Git Bash). Use plain dash `-` throughout; no em dashes.

---

## 1. Local baseline inventory (already installed vs missing)

Verified from `inventory.txt` and direct CLI checks on 2026-12-05:

| Tool | Current state on this machine | Action needed in Phase 0 |
|---|---|---|
| `hf` CLI | `2.2.0` installed; logged in as `T0X1N` | Run `hf skills add --global` + extra HF skills; verify token scopes (`hf auth whoami --raw`) |
| `modal` CLI | `1.5.5` installed; profiles `<W1>` (active), `<W2-profile>` (`<W2-workspace>`) | Add 3rd profile when ready; install `modal skills install --global --claude`; verify card on file + spend limits |
| `gh` CLI | `2.97.0` installed; logged in as `<gh-user>` | Ready |
| `uv` | `0.11.29` installed | Ready; use `uv.lock` per project |
| `docker` | `29.9.2` installed | Verify daemon running for Harbor/OpenEnv local tests |
| `python` | `3.12.10` installed | Ready (use `uv` for 3.10/3.11/3.12 per-project venvs) |
| `ffmpeg` | `8.1.2-full_build` installed | Ready for demo video processing |
| `claude` | `2.1.337` installed; Context7, Google Drive, Claude Docs MCPs connected (`elevate` broken) | Add HF MCP (`https://huggingface.co/mcp?login`) and `mcp-modal`; install HF + Modal skills |
| `agy` | `1.5.25` installed; NO MCP servers configured | Add HF MCP and Context7 MCP if using `agy` for Hub/docs tasks |
| `codex` | `0.167.0` installed | Add HF MCP (`codex mcp add`) if using `codex` |
| `trackio` | **MISSING** | `uv pip install` / add to project `pyproject.toml` (`trackio[gpu,mcp]`) |
| `gradio` | **MISSING** | Add `gradio>=6.0` (e.g. `6.33.0`) to Space / UI venv |
| `harbor` / `openenv` | **MISSING** | `uv tool install harbor` and `pip install "openenv[harbor]"` (stretch RL env) |
| `playwright` | **MISSING** (check) | `uvx playwright` or `pip install playwright && playwright install chromium` |
| `gitleaks` / `trufflehog` | **MISSING** (check) | `winget install gitleaks` and/or `scoop install trufflehog` |

---

## 2. Hugging Face ecosystem (CLI, Skills, MCP, Jobs, Buckets, Trackio, Gradio 6)

### 2.1 `hf` CLI + `hf skills add --global`

- **What it is:** Hugging Face's unified terminal CLI (`huggingface.co/docs/hub/agents-cli`) and Agent Skills installer (`github.com/huggingface/skills`). Replaces legacy `huggingface-cli`.
- **Why we need it:** Org card explicitly recommends `hf skills add --global` so coding agents know how to manage Hub repos, Spaces, Datasets, Jobs, and Buckets without guessing flags. Anonymous Hub API calls are rate-limited; `hf` uses the cached token.
- **Install / auth (Windows PowerShell):**
  - Already installed (`hf 2.2.0`, logged in as `T0X1N`). To update if needed: `hf update`.
  - Install global skills:
    ```powershell
    hf skills add --global
    hf skills add huggingface-gradio --global
    hf skills add huggingface-spaces --global
    hf skills add huggingface-trackio --global
    hf skills add huggingface-datasets --global
    hf skills add huggingface-papers --global
    hf skills add hf-mem --global
    hf skills add trl-training --global
    ```
  - Non-interactive auth (for containers/scripts): `hf auth login --token "$env:HF_TOKEN" --add-to-git-credential`
- **Version to pin:** `huggingface_hub>=2.2.0` (PyPI Dec 5 shows `2.6.0` per `docs/09`).
- **Project phase:** Phase 0 (setup), and all phases through Phase 5 (Hub uploads, trace publishing).
- **Verification command:**
  ```powershell
  hf --version
  hf auth whoami --raw
  hf skills list
  ```
- **Edge cases / gotchas:**
  - Always set `HF_HUB_DISABLE_UPDATE_CHECK=1` in agent/CI environments so stale-version banners do not pollute JSON or stdout pipes (`docs/02` s2).
  - Fine-grained tokens missing `"Write access to content/settings of repos / Buckets / Jobs"` fail with `401/403` mid-run; verify scopes via `hf auth whoami --raw`.
  - Pass `--yes` on destructive CLI commands so agents do not hang on TTY prompts.

### 2.2 Hugging Face MCP Server (`https://huggingface.co/mcp`)

- **What it is:** Official remote HTTP MCP server giving agents live tools to search papers/models/datasets/Spaces, query Hub docs (`hf_doc_search`), manage repos, run Jobs/Sandboxes, and invoke Dynamic Spaces (`huggingface.co/docs/hub/agents-cli`, `huggingface.co/settings/mcp`).
- **Why we need it:** Enables Claude Code, `agy`, and `codex` to inspect Hub state, check competing reproductions, read paper pages, and interact with the hackathon submission form (which the org card states is a Gradio app + MCP server).
- **Install / auth (Windows PowerShell):**
  1. Visit `https://huggingface.co/settings/mcp` in a browser and enable needed tool groups (`Contribute Repos`, `Sandboxes`, `Run and Manage Jobs`, `Dynamic Spaces`).
  2. Register in each agent CLI:
     ```powershell
     # Claude Code
     claude mcp add hf-mcp-server -t http "https://huggingface.co/mcp?login"

     # agy (Antigravity CLI) - pass Bearer token if OAuth flow is not supported headless
     agy mcp add --header "Authorization: Bearer $env:HF_TOKEN" hf-mcp-server https://huggingface.co/mcp

     # codex
     codex mcp add hf-mcp-server --url https://huggingface.co/mcp
     ```
     (Check `codex mcp add --help` for exact `--url` vs positional arg syntax if needed.)
- **Version to pin:** Remote hosted service (no local package pin).
- **Project phase:** Phase 0 (setup), Phase 1 (claim/competitor check), Phase 5 (submission form MCP).
- **Verification command:**
  ```powershell
  claude mcp list
  agy mcp list
  codex mcp list
  ```
- **Edge cases / gotchas:**
  - Do not commit `.mcp.json` files containing literal `HF_TOKEN` values; use env var expansion or OAuth `?login`.
  - Submission form MCP endpoint URL is not yet published as of Dec 5 (`docs/10` s1); re-check `https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README` once opened.

### 2.3 HF Jobs (`huggingface.co/docs/hub/jobs-overview`)

- **What it is:** Serverless single-command GPU/CPU job runner on Hugging Face infrastructure (`hf jobs run`, `hf jobs uv run`), billed per minute to the user's HF namespace (`docs/02` s3, `docs/10` s6).
- **Why we need it:** Good for quick PEP 723 `uv` scripts (`$20` HF credit), e.g., post-training a small model for the stretch RL environment or running fast Hub-coupled evals without touching Modal's `$350` budget. Note: HF Jobs runs do **not** qualify for "Best Reproduction on Modal" (`docs/00` s1.1).
- **Install / auth:** Built into `hf` CLI (`hf jobs ...`), uses `hf auth login`.
- **Pricing (from `huggingface.co/docs/hub/en/jobs-pricing`, cited in `docs/10` s6):** `a10g-small` $1.00/h, `a10g-large` $1.50/h, `l40s` $1.80/h, `a100-large` $2.50/h, `h200` $5.00/h. Default timeout is 30 minutes.
- **Project phase:** Optional in Phase 3-4 (auxiliary jobs / RL env training). Keep main C-GRPO and LYNX runs on Modal.
- **Verification command:**
  ```powershell
  hf jobs hardware
  hf jobs ps
  ```
- **Edge cases / gotchas:**
  - Default timeout is 30 minutes; always pass `--timeout` (e.g. `--timeout 2h`) for longer jobs.
  - Explicitly pass `-s HF_TOKEN` if the job writes to Hub repos/Trackio.

### 2.4 HF Storage Buckets (`huggingface.co/docs/hub/en/storage-buckets`)

- **What it is:** Mutable S3-like object storage on the Hub (`hf buckets create/sync/cp/rm`), backed by Xet (`docs/02` s4).
- **Why we need it:** Staging area for noisy intermediate checkpoints, raw Modal volume tarballs, and failed-run logs before curating clean final datasets/models.
- **Install / auth:** Built into `hf` CLI (`hf buckets ...`).
- **Project phase:** Phase 2-4 (staging checkpoints/logs), Phase 5 (archiving).
- **Verification command:**
  ```powershell
  hf buckets list
  ```
- **Edge cases / gotchas:**
  - Create staging buckets as `--private` initially (`hf buckets create wip-repro --private`) so unscrubbed logs are not exposed prematurely; remember everything linked in the final submission must be public.
  - Use `hf sync --dry-run` before mirroring large directories.

### 2.5 Trackio (`github.com/gradio-app/trackio`, `huggingface.co/docs/trackio/index`)

- **What it is:** Hugging Face's lightweight, local-first (SQLite) experiment tracker with a drop-in `wandb.init` / `wandb.log` / `wandb.finish` API, a Gradio dashboard, and Space sync (`docs/02` s5, `docs/08` s2.5, `docs/10` s5).
- **Why we need it:** C-GRPO's `config.py` enables W&B by default; swapping to Trackio avoids W&B dependencies and embeds live training/eval curves directly into a public Hub Space for judges.
- **Install / auth (Windows PowerShell):**
  ```powershell
  uv pip install "trackio[gpu,mcp]"
  ```
  In Modal images, add `"trackio"` to `pip_install(...)`. Auth uses `HF_TOKEN`.
- **Version to pin:** `trackio==0.46.0` (PyPI latest on Dec 5 per `docs/09` s3.2; or `>=0.46.0`).
- **Project phase:** Phase 2 (smoke test), Phase 3 (training/eval logging), Phase 4 (dashboard Space).
- **Verification command:**
  ```powershell
  python -c "import trackio; print(trackio.__version__)"
  ```
- **Edge cases / gotchas (verified in `docs/10` s5 & `trackio` docs):**
  - **Space visibility:** Static Trackio Spaces (`sdk="static"`) are **always public** and do not support `private=True`. Default Gradio Trackio Spaces support `private=True` in `trackio.init(..., space_id="user/space", private=True)` or public (`private=False`, default). Since all hackathon Spaces must be public at submission, use `private=False` (or static snapshot) for final dashboards.
  - **Parallel Modal containers:** Do not stream from many Modal containers to a Space simultaneously (rate limits). Write to `TRACKIO_DIR=/vol/trackio` on a `modal.Volume`, call `volume.commit()`, then run `trackio sync --project ... --space-id ...` once after the run.

### 2.6 Gradio 6 + `gr.Workflow` (`gradio.app/docs`)

- **What it is:** Gradio 6 web UI framework including `gr.Workflow`, a top-level visual node-based pipeline builder that persists topology in `workflow.json`, exposes every output as a REST endpoint, and supports `mcp_server=True` (`gradio.app` docs, `docs/02` s6, `docs/10` s1).
- **Why we need it:** Required for the **Best workflow app** ($1,000 Modal) category ("A public `gr.Workflow` Space with pinned requirements that runs the paper's method side by side with earlier work on the same input, or connects it to another model", org card) and useful for the **Best explainer** ($1,000 Modal) Space.
- **Install / auth (Windows PowerShell):**
  ```powershell
  uv pip install "gradio>=6.0,<7.0" gradio_client
  ```
- **Version to pin:** `gradio==6.33.0` (PyPI latest on Dec 5 per `docs/09` s3.2). Pin exact version in Space `requirements.txt`.
- **Project phase:** Phase 4 (build category Spaces), Phase 5 (pixel-perfect UI verification).
- **Verification command:**
  ```powershell
  python -c "import gradio as gr; print(gr.__version__); assert hasattr(gr, 'Workflow')"
  ```
- **Edge cases / gotchas:**
  - `gr.Workflow` **must be created at the top level**; it cannot be nested inside `gr.Blocks()` (`gradio.app` docs).
  - Bind custom Python functions via `gr.Workflow(bind={"Node Name": fn}).launch()`, edit/wire nodes in the local UI, and commit the generated `workflow.json` to the Space repo.
  - Every `gr.Workflow` Space README must include a **human-written** section explaining why you built the workflow and how it helps the ML community (org card).

---

## 3. Compute & Modal stack (`$350` across 3 accounts)

### 3.1 Modal CLI, multi-account profiles, `H100!`, Volumes, Secrets, Billing

- **What it is:** Serverless GPU cloud (`modal.com/docs`) and primary compute target for the **$5,000 Best Reproduction on Modal** award.
- **Why we need it:** Both C-GRPO (~$67 for seed 0 both arms on H100) and LYNX (~$32-48 on 1x A100-80GB) run on Modal within the ~$100-115 core budget, leaving ~$235 across the 3 Modal accounts for extra C-GRPO seeds if warranted (`docs/00` s0).
- **Install / auth (Windows PowerShell):**
  - Already installed (`modal 1.5.5`).
  - Current profiles in `~/.modal.toml`: `<W1>` (active) and `<W2-profile>` (`<W2-workspace>`).
  - Add/switch profiles for the 3rd account:
    ```powershell
    modal token new --profile account3
    modal profile list
    modal profile activate <W1>   # or pass --profile <name> per command
    ```
  - Create HF secret in each workspace used:
    ```powershell
    modal secret create huggingface HF_TOKEN="$env:HF_TOKEN" --profile <W1>
    ```
- **Version to pin:** `modal==1.5.5` (installed locally; PyPI Dec 5 shows `1.7.0`, keep `>=1.5.5,<2.0`).
- **Project phase:** Phase 0 (billing/card check + spend limits), Phase 2 (smoke tests), Phase 3 (main runs).
- **Verification command:**
  ```powershell
  modal profile list
  modal token info
  modal billing rates
  ```
- **Critical rules & gotchas (from `docs/00` s0, `docs/02` s7, `docs/08` s3):**
  1. **Payment card required:** Without a credit card on file, GPU launches fail immediately with `InvalidError('Please add a payment method...')` (`docs/02` s7). Verify on all 3 accounts before Phase 2.
  2. **Use `gpu="H100!"` for C-GRPO:** Modal's GPU guide (`modal.com/docs/guide/gpu`) states plain `gpu="H100"` may auto-upgrade to H200 at no extra cost; `gpu="H100!"` pins strict H100 SXM5 ($4.29/h) so GPU-hours match the paper's 1x H100 baseline (`docs/00` s0, `docs/08` s3.1).
  3. **Run each paper from a single Modal workspace:** Credits sit per-account; keep all C-GRPO runs in one workspace and all LYNX runs in one workspace, and document this in the Space README (`docs/00` s0).
  4. **Explicit `timeout`:** Always set `timeout` on `@app.function` (e.g. `timeout=21600` for C-GRPO 3.8h -> 6h, `timeout=64800` for G=32 11.7h -> 18h).
  5. **Judge-safe optional `Secret`:** Gate `modal.Secret.from_name("huggingface")` behind `os.environ.get("USE_HF_SECRET") == "1"` so judges re-running `modal run` in their own workspace do not crash on a missing secret (`docs/02` s7).
  6. **Volumes & detached orchestration:** Use `modal.Volume.from_name(..., create_if_missing=True, version=2)`, call `volume.commit()` after writes, and run multi-run `.map()` inside an `@app.function` orchestrator (not a local laptop loop that dies on sleep/DNS).
  7. **Spend monitoring & hard limits:** Check `modal billing summary --for today` and `modal billing report --show-resources` after smoke tests. Set workspace hard spend caps in the Modal web dashboard (`modal.com` -> Workspace Settings -> Billing) so a runaway loop cannot burn credits from another paper's budget.
  8. **Deserialization trap:** Lazy-import `torch`/`numpy` inside Modal functions and return `json.loads(json.dumps(result))` so local Windows Python (which may lack `torch`) does not fail deserializing `TorchVersion` or `np.float64` (`docs/02` s7).

### 3.2 Modal Skills & Modal MCP Server (`mcp-modal`)

- **What it is:** Official `modal skills` CLI command (built into `modal 1.5.5`) that installs version-aligned Modal docs/skills for Claude Code, plus the community `mcp-modal` MCP server (`mcpservers.org`) for inspecting logs, volumes, and costs.
- **Why we need it:** Prevents agents from hallucinating deprecated Modal APIs (e.g., `modal.Stub` instead of `modal.App`, or `gpu=modal.gpu.H100()` instead of `gpu="H100!"`).
- **Install / auth (Windows PowerShell):**
  ```powershell
  modal skills install --global --claude --yes
  claude mcp add mcp-modal -- uvx mcp-modal@latest
  ```
- **Project phase:** Phase 0 (setup), Phase 2-3 (Modal development & log inspection).
- **Verification command:**
  ```powershell
  modal skills show | Select-Object -First 10
  claude mcp list
  ```
- **Edge cases / gotchas:**
  - `modal skills install` defaults to `.agents/` locally; pass `--global --claude` so Claude Code picks it up globally.
  - `mcp-modal` uses your active `~/.modal.toml` profile; switch profiles or pass `--profile` explicitly when managing multiple accounts.

---

## 4. Environment, Packaging, and RL Environment Stack

### 4.1 `uv` and GitHub CLI (`gh`)

- **What it is:** `uv` (`0.11.29` installed) for fast deterministic Python environments (`uv.lock`, `uvx`); `gh` (`2.97.0` installed, logged in as `<gh-user>`) for repo/issue management (including opening a license inquiry issue on `farukakgul/LYNX`).
- **Why we need it:** Org card requires a pinned environment (`requirements.txt`, `uv.lock`, or `Dockerfile`) in every Space. `uv` also runs one-off tools (`uvx playwright`, `uvx mcp-modal`) without polluting global Python.
- **Project phase:** All phases.
- **Verification command:**
  ```powershell
  uv --version
  gh auth status
  ```
- **Edge cases / gotchas:**
  - Never commit `.venv/` or `__pycache__/` to Spaces or GitHub.
  - Remember `Agents.md`: never add an agent name as git co-author in commit messages.

### 4.2 Docker, Harbor, and OpenEnv (stretch RL environment)

- **What it is:**
  - **Docker** (`29.9.2` installed): Container runtime for local Harbor/OpenEnv task verification.
  - **Harbor** (`github.com/laude-institute/harbor`, `harborframework.com`): Agent evaluation & RL task runner (`harbor run -p <task> -a <agent> -e docker|modal`).
  - **OpenEnv** (`huggingface.co/docs/hub` / `openenv[harbor]`): Hugging Face's standardized RL environment CLI (`openenv harbor info|rollout|serve`) that captures `prompt_token_ids`, `completion_token_ids`, `per_token_logps`, and `reward` for GRPO/TRL training.
- **Why we need it:** Required if we enter **Best RL environment** ($1,000 Maritime LLM credits) as a stretch goal on Paper 1 (C-GRPO). Org card requires: a public Hub dataset in Harbor or OpenEnv format tagged `rl-environment` + `harbor` (or `openenv`), with task prompt, `Dockerfile`, and automatic verifier, **plus** a public Hub model post-trained on it with base vs trained reward on held-out tasks and a reward-hacking check (`docs/00` s1.1, `docs/10` s1).
- **Install / auth (Windows PowerShell):**
  ```powershell
  uv tool install harbor
  uv pip install "openenv[harbor]"
  ```
- **Version to pin:** Pin exact `harbor` and `openenv` versions via `uv.lock` / `pip freeze` when initializing the RL env repo.
- **Project phase:** Phase 4 (only if core C-GRPO + LYNX reproductions and primary build entries are on schedule).
- **Verification command:**
  ```powershell
  docker info --format "{{.ServerVersion}}"
  harbor --help
  openenv harbor --help
  ```
- **Edge cases / gotchas:**
  - Copy the exact directory/schema structure from the org's reference example `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (`docs/00` s0).
  - Always verify `oracle = 1.0` and `nop = 0.0` before publishing.
  - `openenv[harbor]` requires Python `>=3.12`.

---

## 5. ML / LLM Library Pins (Per Paper)

Never mix environments between the two papers. Build two separate Modal images and two separate `uv` / `requirements.txt` lockfiles.

### 5.1 Paper 1: C-GRPO (`2611.05591`, `AryaFayyazi/CGRPO`, MIT, commit `dd4af76`)

Source: `docs/08-repro-dossier-cgrpo.md` s2.3 & s3.1 (`requirements.txt` from `AryaFayyazi/CGRPO`).

- **Python:** `3.10` (`3.10.19` in upstream `requirements.txt`)
- **Pinned stack:**
  - `torch==2.5.1` (install from `--index-url https://download.pytorch.org/whl/cu121`)
  - `transformers==5.1.0`
  - `peft==0.18.1`
  - `datasets==4.5.0`
  - `accelerate==1.12.0`
  - `safetensors==0.7.0`
  - `numpy==1.26.4`
  - `tqdm==4.67.3`
  - `tensorboard==2.20.0`
  - `trackio==0.46.0` (added by us; replaces W&B)
- **vLLM / TRL note:** Upstream C-GRPO at `dd4af76` uses `transformers` + `peft` + its own `grpo_loss.py` (no `vllm` or `trl` dependency in `requirements.txt`, though `trl-cgrpo` was later pushed to PyPI). Keep upstream's exact `requirements.txt` pins for faithful reproduction.
- **Verification command (inside Modal image build or container):**
  ```bash
  python -c "import torch, transformers, peft, datasets; assert torch.cuda.is_available(); print(torch.__version__, transformers.__version__, peft.__version__)"
  ```

### 5.2 Paper 2: LYNX (`2512.05325`, `farukakgul/LYNX`, NO LICENSE -> re-implement) + DEER (`iie-ycx/DEER`, MIT)

Source: `docs/09-repro-dossier-lynx.md` s2.1, s2.4, s3.1, s3.2.

- **Python:** `3.11` (compatible with Modal SDK `>=3.11,<3.16` and vLLM)
- **Pinned stack (resolve exact compatible pair on Day 1 smoke test, then freeze with `pip freeze > requirements.lock`):**
  - `vllm` + `torch`: Pin together from a single tested wheel matrix (e.g., install `vllm` first so it pulls its matching `torch` + CUDA wheels; PyPI Dec 5 latest is `vllm==0.34.0` / `torch==2.15.0` per `docs/09` s3.2).
  - `transformers`: **Pin newest `4.x` (`>=4.43.0,<5.0`)** compatible with the chosen `vllm` release. Upstream LYNX uses `torch_dtype=` and `trust_remote_code=True` and targets `transformers>=4.43.0`; `transformers 5.x` is untested with `DeepSeek-R1-Distill-Qwen-1.5B` + DEER (`docs/09` s3.2).
  - `scikit-learn`: Pin exact version (e.g. `1.6.x` or `1.9.1`) **after** testing that `MLPClassifier.fit` accepts `sample_weight` in a `Pipeline` (or pass `clf__sample_weight` / custom PyTorch 2-layer MLP with GELU/ReLU to match the paper cleanly).
  - `datasets>=2.19.0`, `accelerate`, `sympy`, `numpy`, `tqdm`, `trackio==0.46.0`.
- **Verification command (inside Modal image build or container):**
  ```bash
  python -c "import torch, vllm, transformers, sklearn, sympy; print(torch.__version__, vllm.__version__, transformers.__version__, sklearn.__version__)"
  ```
- **Gotcha:** Because `farukakgul/LYNX` has no `LICENSE` file, **do not copy** upstream `lynx/*.py` into any public Space or dataset (`docs/09` s2.4). Re-implement the cue detector, hidden-state extractor, 2-layer MLP probe, and conformal calibration cleanly from the paper, and run the MIT-licensed `iie-ycx/DEER` repo directly for the DEER baseline.

---

## 6. UI QA, Demo Video, PII Scrubbing, and Context7

### 6.1 Playwright + Screen Recorder + `ffmpeg` (UI QA & Demo Video)

- **What it is:**
  - **Playwright** (`playwright` + Chromium): Headless/headed browser automation to render Gradio Spaces, check console errors, verify layout/overflow/responsiveness, and capture screenshots for pixel-perfect UI QA (per `Agents.md`).
  - **Screen recorder:** Windows 11 built-in Snipping Tool (`Win+Shift+R` screen recording) or **OBS Studio** (`winget install OBSProject.OBSStudio`) for recording Space/workflow demos.
  - **`ffmpeg`** (`8.1.2` installed): Trims, crops, compresses (H.264 MP4), or converts recordings to GIF/MP4 for README embeds.
- **Install (Windows PowerShell):**
  ```powershell
  uv pip install playwright
  playwright install chromium
  ```
- **Project phase:** Phase 4-5 (Gradio `gr.Workflow` & Explainer UI QA, README media).
- **Verification command:**
  ```powershell
  ffmpeg -version | Select-Object -First 1
  playwright --version
  ```
- **Edge cases / gotchas:**
  - Always test deployed Hugging Face Spaces from a **logged-out** Playwright context (`browser.new_context()` with no cookies) to confirm public visibility and zero auth errors (`docs/00` s0, `docs/10`).

### 6.2 PII / Secret Scanners (`gitleaks`, `trufflehog`) + Submission Form Checks

- **What it is:** Automated secret/PII scanners (`gitleaks`, `trufflehog`) plus a lightweight local regex scrubber (`scrub.py`) run before any `hf upload` or `git push`.
- **Why we need it:** Org card states: *"Remove personal data from your logs and trace before you publish them. You are responsible for what you publish. The submission form flags keys, tokens, email addresses and home folders it finds in your Space."*
- **Install (Windows PowerShell):**
  ```powershell
  winget install gitleaks
  # Optional second scanner via Scoop:
  scoop install trufflehog
  ```
- **Project phase:** Phase 5 (mandatory gate before flipping any repo/dataset to public or submitting).
- **Verification command:**
  ```powershell
  gitleaks version
  ```
- **Custom regex patterns to scrub in logs and agent traces (`scrub.py`):**
  - Tokens/keys: `hf_[A-Za-z0-9]{20,}`, `sk-[A-Za-z0-9_-]{20,}`, `mk_[A-Za-z0-9_-]+`, `mllm_[A-Za-z0-9_-]+`, `MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`, `Authorization: Bearer ...`
  - Local Windows/Linux paths: `%USERPROFILE%`, `~`, `~`, `/home/[a-zA-Z0-9_-]+`, `/root/`
  - Emails & Modal/Lor IDs: personal email addresses, Modal workspace/account IDs, Lor pod/job IDs (`docs/02` s9).

### 6.3 Context7 MCP & Existing Claude Code Skills

- **Context7 MCP (`https://mcp.context7.com/mcp`):** Already connected in Claude Code (`inventory.txt`). Use `resolve-library-id` + `query-docs` before writing Modal, Gradio 6, Trackio, TRL, or vLLM code so APIs are never guessed.
  - Add to `agy` if needed: `agy mcp add context7 https://mcp.context7.com/mcp`
- **Already installed skills (`inventory.txt`):**
  - `~/.claude/skills`: `context7-mcp`, `docx`, `find-skills`, `lavish`, `moshi-visuals`, `no-mistakes`, `pptx`, `skill-creator`
  - `~/.agents/skills`: `docx`, `find-skills`, `lavish`, `no-mistakes`, `packet-tracer`, `packet-tracer-labs`, `pptx`, `skill-creator`
- **New skills to add in Phase 0:**
  - `hf skills add --global` (adds `hf-cli`) + `huggingface-gradio`, `huggingface-spaces`, `huggingface-trackio`, `huggingface-datasets`, `huggingface-papers`, `hf-mem`, `trl-training`
  - `modal skills install --global --claude --yes`

---

## 7. Multi-Agent Division of Labour & Session Trace Pipeline

The org card allows **any AI agent** (Claude Code, Codex, `agy`, ML Intern, Lor) as long as code, environment, results, logs, and **agent traces** are published to public Hub datasets, and the **final takeaway / "why I built this" prose is written by the human**.

### 7.1 Recommended division of labour

| Agent | Role in this project | Why this agent |
|---|---|---|
| **Claude Code** (orchestrator + subagents) | Primary engineering lead: write `repro_cgrpo.py` and `repro_lynx.py` Modal apps, build `gr.Workflow` and Explainer Gradio Spaces, run `gitleaks`/scrubbing, run Playwright UI QA, coordinate Hub uploads. | Has Context7 MCP, `hf-cli` + `modal` skills, and full Windows local/Modal execution. |
| **HF ML Intern** (`huggingface.co/chat/?mode=ml-intern`) | Paper triage & initial Hub/Space/Trackio scaffolding (1 session per paper, launched from the Claim List "Open in ML Intern" button). | Hackathon's "main focus" agent (`docs/00` s0); native Hub + one-click "Publish Trace" workflow. |
| **agy** (Gemini 4 Hydrogen, headless: `agy -p ... --model gemini-4-hydrogen-medium --dangerously-skip-permissions`) | Parallel research, documentation/README drafting (technical sections only, **never** human takeaway), code review, and independent verification scripts. | Separate context & 100% 5-hour quota available (`inventory.txt`). |
| **codex** (`0.167.0`) | Backup coding/debugging worker or Harbor/OpenEnv agent benchmark target if needed. | Available locally; natively supported by HF Agent Traces and Harbor. |
| **Lor** (Mirendil, `$200` credits) | Independent adversarial audit on `1x L4` (`~$0.85/run`) for LYNX DEER-baseline fairness / falsification cross-check (`docs/02` s9). | Separate cluster/agent perspective; Mirendil judges **Best falsification** (`$1,000` Lor credits). |

*(Note per `Agents.md`: ask the user before launching any large multi-agent swarm.)*

### 7.2 Capturing, scrubbing, and publishing traces per agent

Hugging Face Hub natively renders `.jsonl` traces (tagging datasets `agent-traces`) for **Claude Code**, **Codex**, and **Session Trace Simple Format (STS-Format)** (`huggingface.co/docs/hub/en/session-traces-format`).

1. **Claude Code:**
   - **Capture:** Native `.jsonl` session logs live under `%USERPROFILE%\.claude\projects\<project-slug>\*.jsonl`.
   - **Scrub & publish:** Copy relevant session `.jsonl` files to a staging folder, run `scrub.py` + `gitleaks detect --no-git`, then upload via `hf upload <user>/repro-cgrpo-traces ./traces --repo-type dataset`.
2. **Codex:**
   - **Capture:** Native `.jsonl` session logs live under `%USERPROFILE%\.codex\sessions\**\*.jsonl`.
   - **Scrub & publish:** Same `scrub.py` + `gitleaks` pass, then `hf upload` to the same public trace dataset.
3. **HF ML Intern (`huggingface.co/chat/?mode=ml-intern`):**
   - **Capture:** Use `"Download trace"` (local JSONL) or `"Push trace to a dataset"` in HuggingChat's share modal (`docs/10` s4).
   - **Critical gotcha:** HuggingChat creates new trace datasets as **`private: true`** by default (`docs/10` s4). Download/scrub if needed, then flip dataset visibility to **Public** on the Hub and verify in a logged-out browser.
4. **agy (`Antigravity CLI`):**
   - **Capture:** Compact session transcripts live at `%USERPROFILE%\.gemini\antigravity-cli\brain\<conversation-id>\.system_generated\logs\transcript.jsonl`.
   - **Convert, scrub & publish:** Because `agy` uses its own transcript schema, wrap exported turns into **STS-Format** (line 1: `{"type":"session","harness":"agy","id":"...","name":"..."}`; subsequent lines: `{"type":"message","message":{"role":"...","content":"..."}}`), run `scrub.py` + `gitleaks`, and upload to the public trace dataset.
5. **Lor (Mirendil):**
   - **Capture:** Export via `lor session inspect` (`docs/02` s9), scrub account/pod/job IDs, login links, tokens, emails, and paths, convert to STS-Format if needed, and upload to the public trace dataset.

---

## 8. Phase 0 setup checklist (run in order)

1. **Verify Modal billing & spend caps (all 3 accounts):**
   Log into `modal.com` for `<W1>`, `<W2-workspace>` (`<W2-profile>`), and account 3; confirm a credit card is on file and set a workspace spend cap.
   - Verify: `modal profile list` and `modal billing rates`
2. **Verify HF token scopes & update CLI:**
   Confirm `T0X1N` token has repo/Space/Dataset/Bucket/Jobs write scopes; set `HF_HUB_DISABLE_UPDATE_CHECK=1`.
   - Verify: `hf auth whoami --raw`
3. **Install HF & Modal agent skills globally:**
   ```powershell
   hf skills add --global
   hf skills add huggingface-gradio --global
   hf skills add huggingface-spaces --global
   hf skills add huggingface-trackio --global
   hf skills add huggingface-datasets --global
   hf skills add huggingface-papers --global
   hf skills add hf-mem --global
   hf skills add trl-training --global
   modal skills install --global --claude --yes
   ```
   - Verify: `hf skills list` and `modal skills show | Select-Object -First 5`
4. **Configure MCP servers across agent CLIs:**
   Enable tools at `https://huggingface.co/settings/mcp`, then run:
   ```powershell
   claude mcp add hf-mcp-server -t http "https://huggingface.co/mcp?login"
   claude mcp add mcp-modal -- uvx mcp-modal@latest
   ```
   - Verify: `claude mcp list`
5. **Install missing local Python & QA tools (`trackio`, `gradio`, `playwright`, `gitleaks`):**
   ```powershell
   uv pip install "trackio[gpu,mcp]==0.46.0" "gradio==6.33.0" gradio_client playwright
   playwright install chromium
   winget install gitleaks
   ```
   - Verify: `python -c "import trackio, gradio; print(trackio.__version__, gradio.__version__)"`, `playwright --version`, `gitleaks version`
6. **Create Modal `huggingface` secret in the C-GRPO and LYNX workspaces:**
   ```powershell
   modal secret create huggingface HF_TOKEN="$env:HF_TOKEN" --profile <W1>
   modal secret create huggingface HF_TOKEN="$env:HF_TOKEN" --profile <W2-profile>
   ```
   - Verify: `modal secret list --profile <W1>` and `modal secret list --profile <W2-profile>`
7. **Create private staging HF Bucket:**
   ```powershell
   hf buckets create wip-neurips26-repro --private
   ```
   - Verify: `hf buckets list`
8. **Confirm Docker daemon (only needed if pursuing stretch Harbor/OpenEnv RL env):**
   - Verify: `docker info --format "{{.ServerVersion}}"`

---

## 9. Key takeaways

- **Two separate pinned environments:** Keep C-GRPO (Python 3.10, `torch==2.5.1`, `transformers==5.1.0`, `peft==0.18.1`) and LYNX (Python 3.11, `vllm` + `torch` paired, `transformers 4.x`, `scikit-learn`) strictly isolated in separate Modal images and lockfiles.
- **Modal hardware & judge-safety:** Always pass `gpu="H100!"` for C-GRPO to block silent H200 auto-upgrades, keep `modal.Secret` optional (`USE_HF_SECRET=1`), run `.map()` inside an `@app.function` orchestrator, and verify a credit card + spend limit on all 3 Modal workspaces before running GPU jobs.
- **Trackio & ML Intern privacy traps:** ML Intern exports traces as **private** datasets by default, and static Trackio Spaces cannot be private. Explicitly set every submission Space, model, dataset, and trace dataset to **public** and verify in a logged-out Playwright browser.
- **Scrub before publishing, human-write the prose:** Run `gitleaks` + `scrub.py` on all logs and `.jsonl` traces (Claude Code, Codex, `agy` STS-Format, ML Intern, Lor) before uploading, and leave the final takeaway and `"Why I built this"` README sections strictly to the human.
