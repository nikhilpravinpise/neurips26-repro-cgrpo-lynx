# Tooling, Sponsors, Agents, and Compute Guide: NeurIPS 2026 ML Intern Repro Hackathon

**Research date:** 2026-12-05
**Target organization:** [Neurips-2026-MLIntern-Repro](https://huggingface.co/Neurips-2026-MLIntern-Repro) ([org card source](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
**Scope:** Deep dive on all nine core tools, agent harnesses, compute clouds, and sponsor platforms for the hackathon, grounded in official documentation, `huggingface/chat-ui` source code, office hours transcripts, and live competitor submissions scanned across the org catalog (110 Spaces, 72 Datasets, 14 Models as of 2026-12-05).

---

## Hackathon Baseline: Rules, Dates, Credits, and Sponsor Prizes

All tool choices and compute budgets are shaped by the official rules in the org card (`v20`, 4 Dec 2026, [README.md](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md)):

### Key Dates and Submission Rules
- **Hackathon window:** `Nov 30 - Dec 13, 2026` (registration closed `Nov 29`).
- **Submission form opens:** `Dec 5` (described in v20 as a Gradio app + MCP server, still marked `<span class="tbd">Opens Dec 5</span>` in the v20 README at time of research `[UNVERIFIED]` live URL).
- **Deadline:** `Dec 13, 23:59 Anywhere on Earth` (unlimited edits/resubmissions until deadline; `"We judge your Space as it was at your last submission"`). Winners announced `Late December`.
- **Mandatory public Hub rule (verbatim):** `"Everything must be public on the Hugging Face Hub for your submission to be eligible: code, environment, results, logs and agent trace. Before you publish, scrub personal data (PII), tokens, API keys and any other private information."`
- **No build entry, no award (verbatim):** `"No build entry, no award. A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category."`
- **Human-written takeaway (verbatim):** `"The submission form asks for the main takeaway of your reproduction in your own words. Answers that are clearly written by an agent are disqualified."` (Same rule applies to the "Why I built this" README section on `Best workflow app` and `Best explainer`.)
- **Teams and paper cap:** Solo or teams up to `5` (`5-paper limit applies to each team member`). In teams, list all HF usernames in the Space README (`Modal Office Hours`, `2026-12-02`, [YouTube stream](https://www.youtube.com/live/xIISDN1iFe8)).
- **Required Space contents (org card table):**
  - `Code`: `"One script that runs the experiment from start to finish"`
  - `Environment`: `"requirements.txt, uv.lock, or Dockerfile"`
  - `Results`: `"The number the paper reports and the number you got"`
  - `Logs`: `"The full output of each run, including runs that failed"`
  - `Verdict`: `"Verified, falsified or inconclusive, with a short reason"`
  - `Agent trace`: `"The log of your AI agent session, saved to a Hub dataset. ML Intern has a 'Publish Trace' button for this."`

### Participant Compute Credits (Emailed to Eligible* Participants)

| Sponsor / Platform | Credit Amount | Eligibility / Expiry / Card Requirement | Source |
|---|---|---|---|
| **Mirendil / Lor** | **$200** (first 500 eligible*) then **$100** (next 1,000) | Valid for `1 month`; **`no credit card needed`** | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Modal** | **$100** (first 1,000 eligible*) | **`You need a Modal account with a credit card on file (used for account verification).`** | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Maritime** | **$50** in LLM credits (first 1,000 eligible*) | Valid for `1 year` | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Hugging Face** | **$20** (first 1,000 eligible*) then **$10** (after) | Claimed via coupon link | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |

*\*Eligibility footnote excludes newly created/bot/throwaway accounts; up to `$370` combined credits per early eligible participant (`v15` banner).*

### Prizes and Award Categories (`$11,000+` Across 7 Awards)

| Award Category | Prize | Sponsor / Judges | Required Artifacts & Criteria | Source |
|---|---|---|---|---|
| **Best Reproduction on Modal** | **$5,000 in Modal credits** | Modal (`judged by the Modal team`) | Tick `"The experiments ran on Modal"` + enter >=1 of the 5 build categories; clean, complete, easy to re-run, high compute efficiency | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md), [Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8) |
| **Best RL environment** | **$1,000 in LLM credits on Maritime** (1 year) | Maritime (`judged with the Maritime team`) | Public Hub dataset in **Harbor** or **OpenEnv** format tagged `rl-environment` + `harbor` or `openenv` (task prompt, Dockerfile/env, verifier) AND **public Hub post-trained model** (GRPO/RL/FT) with base vs trained reward on held-out tasks + reward-hacking checks | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Best falsification** | **$1,000 in Lor credits** | Mirendil (`judged with the Mirendil team`) | `Falsified` verdict, reproduction script in Space showing the problem, + explanation of problem type (e.g., paper error vs official code bug) | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Best workflow app** | **$1,000 in Modal credits** | Modal | Public `gr.Workflow` Space with pinned dependencies + human-written README explaining why built & community benefit | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Best explainer** | **$1,000 in Modal credits** | Modal | Public interactive single-page Space (~1 screen) explaining a confusing paper concept + human-written README | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Open artifact** | **$1,000 in Modal credits** | Modal | Public model, dataset, or tool created from the reproduction, with an explanatory card | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |
| **Community choice** | **$1,000 in Modal credits** | Modal / Community | Most community likes on Space/entry (still requires >=1 build category!) | [Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) |

---

## 1. Hugging Face "ML Intern" (`?mode=ml-intern`)

### What It Is
Hugging Face **ML Intern** is the web-native autonomous ML engineering agent inside **HuggingChat** (`https://huggingface.co/chat/?mode=ml-intern`). Originally developed in [`github.com/huggingface/ml-intern`](https://github.com/huggingface/ml-intern) (now archived), it was merged directly into [`github.com/huggingface/chat-ui`](https://github.com/huggingface/chat-ui) (`src/lib/server/mlAssistant*` and `src/lib/server/textGeneration/mlAssistant/*`). Under the hood, it runs long agentic tool loops over the **Hugging Face MCP Server** (`https://huggingface.co/mcp?login&bouquet=intern`), dispatching GPU/CPU **HF Jobs** and interactive **HF Sandboxes**, reading arXiv/HF papers, creating Trackio dashboards and `gr.Workflow` apps, and pushing datasets/models/Spaces directly to the Hub (`docs/ml-intern`, [`huggingface/chat-ui`](https://github.com/huggingface/chat-ui)).

Key internal architecture from `huggingface/chat-ui` source inspection:
- **Mode locking:** Conversations started with `?mode=ml-intern` lock into ML Intern mode after the first message (`src/lib/server/mlAssistant*`).
- **Pinned model + provider routing (`ML_ASSISTANT_MODELS`):** Configured as JSON5 pinning exact `{id, provider}` pairs (never router aliases or `:auto`), because `"the mode drives 1M-token tool loops, and the same model behaves very differently across inference providers at that size (see scripts/probe-model.ts)"`. Local dev configuration shows `zai-org/GLM-5.3-Flash` (`together`) and `moonshotai/Kimi-K3` (`baseten`) with `ML_ASSISTANT_EFFORT = "high"` and `ML_ASSISTANT_MIN_COMPLETION_TOKENS = 32_768`.
- **Built-in specialized tools and sub-agents:**
  - `open_paper` / `read_paper` (`paperTools.ts`): Reads paper pages (`MAX_PAGES_PER_READ = 8`, `MAX_READ_CHARS = 48_000`).
  - `research` (`researchTool.ts`): Read-only nested research loop capped at `MAX_RESEARCH_ITERATIONS = 60` (`8,000` char output limit: 4,800 head + 3,200 tail) across `hf_fs`, `hub_repo_details`, `hub_repo_search`, GitHub tools, and Exa web search.
  - `sandbox_task` (`sandboxTool.ts`, `sandboxPrompt.ts`): Nested interactive debugger operating inside an existing `hf_sandbox` (`hfsb2:<namespace>:<id>`), capped at `MAX_SANDBOX_ITERATIONS = 30` with a `--timeout 55`s per-command execution ceiling and `6,000` char output truncation (1,800 head + 4,200 tail), injecting repetition warnings after 3 identical calls.
  - `sandboxFirstGuard` (`sandboxFirstGuard.ts`): Blocks the session's first GPU HF Job and blocks any Job after `SANDBOX_FIRST_FAILED_JOBS = 2` consecutive failed Jobs until an `hf_sandbox` on that flavor exists (`createFailed` lifts the guard if sandboxes return 403/unavailable).
  - `check_job` (`jobCheckTool.ts`): Read-only polling of `hf_jobs` (`MAX_JOB_CHECK_ITERATIONS = 8`, `6,000` chars = 1,200 head + 4,800 tail).
  - `wait` (`waitTool.ts`): Parks turns from `15s` to `1,800s` (`30` minutes), max `MAX_WAITS_PER_CONVERSATION = 100`, with automatic early wake-up on Job/Sandbox completion events (`serviceEvents`).
  - `create_trackio` (`createTrackioTool.ts`) and `create_workflow` (`createWorkflowTool.ts`, which pins `GRADIO_VERSION = "6.30.0"` and appends `?ui=canvas`).
- **Virtual file workspace (`v-file://`):** ML Intern stores script drafts in virtual files (`v-file://name`) via `write_file`, `edit_file`, `read_file`, and `import_file` inside chat storage rather than local disk (`mlAssistantPrompt.ts`).
- **Spend budget guard (`mlBudget/guard.ts`):** Conversations start with a **`$0.00` compute budget** (UI max `MAX_BUDGET_USD = 10_000`). Every `hf_jobs` run/uv dispatch or `hf_sandbox create` reserves `flavor_price_per_min * ceil(timeout_s / 60)` (defaults to `cpu-basic` and `1800s` = 30 min if omitted) and settles actual cost upon completion or cancellation. Only the user approving an `ask_user_question` (`setBudgetUsd`) or editing the UI budget strip raises the limit.
- **System prompt conventions (`mlAssistantPrompt.ts`):** Instructs the agent to `"NEVER COMPILE FLASH-ATTENTION"` inside Jobs (use prebuilt wheels or standard SDPA/eager), warns against `"LOST MODELS"` (must `create_repo` first and pass `push_to_hub=True` with literal `hub_model_id`), and tells it to add a `"built-with-ml-intern-lg.svg"` badge plus two next-step prompt links in created repo READMEs.

### How This Hackathon Uses It (and How Competitors Actually Use It)
- **Official position:** `"ML Intern is the main focus of the hackathon"` ([Org FAQ](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md)), though any agent (Claude Code, Codex, Cursor, Lor, etc.) is permitted.
- **Deep-link launch from the Papers Space:** The [Neurips-2026-MLIntern-Repro/papers](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers) explorer builds "Open in ML Intern" links via `new URLSearchParams({ mode: "ml-intern", prompt })` pre-filling a structured prompt instructing ML Intern to read the paper, plan the smallest faithful experiment with a compute estimate, run it (noting scale deviations), and report `verified`, `falsified`, or `inconclusive` with numbers and code/log links.
- **Trace publishing integration:** Competitor `Karthur` used ML Intern (`zai-org/GLM-5.3-Flash`) on `Comparing Explanations is not Enough` ([`Neurips-2026-MLIntern-Repro/Karthur` trace](https://huggingface.co/datasets/Karthur/hf-chat-traces) / org catalog), producing an STS-Format trace documenting every `hf_sandbox` (`hfsb2:Karthur:...`) smoke attempt (`xai-delta-smoke`, `xai-delta-smoke2`, `xai-delta-preflight`), failed Job (`ml-intern-xai-delta-0-5b-pass1-smoke` on `a10g-small`), completed full runs, and all pushed dataset/Space commits (`artefacts` + `services` arrays in the JSONL header).
- **Org catalog adoption:** Most high-volume sweep/Harbor/Modal competitors (`mevlanayalcin`, `lr-matters`, `tarl-repro-gym`, `ArnavM10`, `JohnnyGeorge`) used terminal/cloud agents (Lor, Claude Code, Codex, Gemini) for multi-hour GPU pipelines while ML Intern excels at rapid end-to-end Hub-native single-paper triage, sandbox smoke testing, HF Jobs dispatch, Trackio/Workflow Space generation, and 1-click trace export `[INFERRED]`.

### How to Drive It & Quick-Start Commands
1. **Enable MCP tools first:** Visit [`https://huggingface.co/settings/mcp`](https://huggingface.co/settings/mcp) and enable all required tools (`Contribute Repos`, `Sandboxes`, `Run and Manage Jobs`, `Dynamic Spaces`).
2. **Launch directly or with a pre-filled prompt:**
   ```text
   https://huggingface.co/chat/?mode=ml-intern
   https://huggingface.co/chat/?mode=ml-intern&prompt=Reproduce+the+central+claim+of+arXiv%3A2601.20251...
   ```
   *(Note: `?prompt=` pre-fills the composer without auto-sending so you can review or tweak budget/instructions first.)*
3. **Set billing organization (optional):** In HuggingChat `Settings -> Application -> Billing`, set `BillTo` to an org/resource group (covers inference, HF Jobs, and HF Sandboxes; created repos/Spaces still publish under your personal `PublishTo` namespace).
4. **Local self-hosting (`huggingface/chat-ui`):** OAuth scopes required are `openid profile inference-api read-mcp read-billing contribute-repos gated-repos jobs` (`local.md` in `huggingface/chat-ui`).
5. **Producing and publishing the required agent trace:**
   - Open the **Share** modal (`ShareConversationModal.svelte`) in HuggingChat:
     - `Download trace`: downloads raw `chat-ui-conversation-trace` JSON (`v1`).
     - `Push trace to a dataset` (`"Publish Trace"` button referenced in hackathon rules): calls `POST /api/v2/conversations/{id}/export/dataset`, defaulting to `<username>/hf-chat-traces` and writing `<id8>-<slug>.jsonl` in [Session Traces Format](https://huggingface.co/docs/hub/session-traces-format) with `harness: "chat-ui"` and full `chatUi.services` / `chatUi.artefacts` metadata (`traceToHub.ts`, `sessionTrace.ts`, `comp_karthur_mlintern_trace_head.txt`).

### Gotchas
- **New trace datasets start PRIVATE (critical eligibility trap!):** `pushTraceToDataset` (`traceToHub.ts`) creates non-existent datasets with **`private: true`**. Pushing to an existing public dataset triggers HTTP `409 code: "public-dataset"` requiring explicit confirmation (`"Push anyway"` / `allowPublic: true`). Meanwhile, the hackathon strictly mandates **all traces be public** by submission time - make sure you explicitly switch `<user>/hf-chat-traces` to public OR confirm `"Push anyway"` into an existing public trace dataset, AND scrub PII first!
- **"Only write to datasets it created" 403 error:** `traceToHub.ts` blocks pushing if the dataset was created manually outside the exporter (`"The app can only write to datasets it created, so try a new dataset name"`).
- **No automatic PII scrubbing in trace export:** While `activeBranch` omits abandoned/regenerated chat branches, tool stdout/stderr, file paths, tokens echoed in stderr, and emails remain intact in exported JSONL. Download, scrub (or push to a *private* staging dataset, scrub locally, then re-upload publicly) before linking it in the submission form.
- **Two separate spend ledgers:** Approving the `$N` compute budget inside ML Intern only caps **HF Jobs + HF Sandboxes** (`mlBudget/guard.ts`). Chatting itself still consumes your **HF Inference Providers** credits (`$20/$10` hackathon coupon or personal/org balance).
- **`$0.00` initial compute budget + Sandbox-first guard:** Do not panic when ML Intern pauses immediately to ask for a budget or insists on launching an `cpu-basic` / `a10g-small` `hf_sandbox` before submitting a GPU HF Job - both are hardcoded safety guards.
- **55-second sandbox command ceiling & output truncation:** Commands over 55s inside `sandbox_task` time out (`--timeout 55`), and long tracebacks get truncated to 6,000 chars. Direct long runs through `hf jobs run/uv` instead of interactive sandboxes.

### How to Impress Judges / Sponsor Prize Angles
- Explicitly link your ML Intern trace dataset (`viewer_mode: traces` + `format:agent-traces` tag as in `Karthur`'s dataset) AND include your **failed smoke jobs** and sandbox iterations as proof of disciplined, reproducible debugging rather than hiding failures.
- Combine **ML Intern for orchestration** (reading the paper, designing experiments, launching `create_workflow` / `create_trackio`) with targeted **HF Jobs / Modal / Harbor** runs so you hit the hackathon's preference (`"ML Intern is the main focus"`) while still delivering a strong build entry (`Best workflow app`, `Open artifact`, or `Best RL environment`).

---

## 2. HF Agents CLI (`agents-cli`), `hf skills`, and HF MCP Server

### What It Is
The modern **`hf` CLI** (formerly `huggingface-cli`, documented at [`huggingface.co/docs/hub/agents-cli`](https://huggingface.co/docs/hub/agents-cli)) is Hugging Face's unified terminal interface designed explicitly for **AI coding agents and humans** to manage repos, Buckets, Jobs, Inference, Auth, and Extensions. Alongside it sits the [`huggingface/skills`](https://github.com/huggingface/skills) repository (`SKILL.md` instruction packages following the Agent Skills standard for Claude Code, Codex, Gemini CLI, Cursor, etc.) and the **HF MCP Server** (`https://huggingface.co/mcp`).

### How This Hackathon Uses It (and Competitor Usage)
- Any terminal coding agent (Claude Code, Codex, Gemini CLI, Cursor, Lor) lacks native ML Intern tools unless equipped with `hf` CLI + `hf-cli` skill or the HF MCP server.
- **Verified competitor usage:** `JohnnyGeorge-2606.23993-repro` recorded installing the Hub agent skill directly inside its audit log (`logs/run_020_setup_hf_skills_success.log`: `.venv/bin/hf skills add --global`, symlinking `~/.agents/skills/hf-cli` into `~/.claude/skills/hf-cli`) before executing Modal runs and Hub uploads.
- **Org card ecosystem:** Powers automated trace uploads, Bucket syncs, HF Jobs orchestration, repo creation (`--repo-type space|dataset|model`), and programmatic checks.

### Quick-Start Commands
- **Standalone install (automatically installs global `hf-cli` skill unless suppressed):**
  ```bash
  # macOS / Linux
  curl -LsSf https://hf.co/cli/install.sh | bash
  # Skip auto-installing skill:
  curl -LsSf https://hf.co/cli/install.sh | bash -s -- --exclude-skill

  # Windows PowerShell
  powershell -ExecutionPolicy ByPass -c "irm https://hf.co/cli/install.ps1 | iex"
  # Skip auto-installing skill: add -ExcludeSkill

  # Alternatives:
  uvx hf --help
  pip install -U huggingface_hub
  brew install hf
  ```
- **Agent-aware authentication & token hygiene (`hf_cli_extracted.txt`):**
  ```bash
  hf auth login --format agent         # prints device URL https://huggingface.co/oauth/device + 900s code (no interactive TTY prompts)
  hf auth login --token "$HF_TOKEN" --add-to-git-credential   # non-interactive CI/agent container setup
  hf auth whoami --raw                 # JSON token scopes & org memberships
  hf auth revoke hf_xxx_leaked_token   # emergency token revocation even without being logged in
  ```
- **Skills installation and discovery:**
  ```bash
  hf skills add --global               # installs hf-cli skill to ~/.agents/skills/ + ~/.claude/skills/hf-cli symlink
  hf skills add                        # project-local .agents/skills/hf-cli
  hf skills add <skill-name>           # install specific skill from huggingface/skills
  hf skills update -g                  # update global skills
  hf --skills                          # print hf-cli SKILL.md to stdout (alias: hf skills preview)
  hf update                            # self-update standalone CLI
  export HF_HUB_DISABLE_UPDATE_CHECK=1 # silence daily stale-version check noise in agent logs
  ```
- **Agent-specific plugins & MCP:**
  ```bash
  # Claude Code plugin marketplace (huggingface/skills)
  /plugin marketplace add huggingface/skills
  /plugin install hf-cli@huggingface-skills

  # Claude Code backed by HF Inference Providers
  hf extensions install hf-claude
  hf claude --bill-to your-org-name

  # Gemini CLI extension
  gemini extensions install https://github.com/huggingface/skills.git --consent
  ```
  Catalog in [`huggingface/skills`](https://github.com/huggingface/skills) includes `hf-cli`, `huggingface-llm-trainer`, `huggingface-vision-trainer`, `huggingface-trackio`, `huggingface-datasets`, `huggingface-papers`, `huggingface-spaces`, `huggingface-gradio`, `huggingface-zerogpu`, `hf-mem`, and `trl-training`.
  **HF MCP Server** (`https://huggingface.co/mcp`): Configure permissions at [`https://huggingface.co/settings/mcp`](https://huggingface.co/settings/mcp) (`Contribute Repos`, `Sandboxes`, `Run and Manage Jobs`, `Dynamic Spaces`, `Remove Embedded Images`). Note: the hackathon submission form itself is also exposed as a Gradio MCP server so agents can interact with it `[UNVERIFIED live form schema prior to opening]`.

### Gotchas
- **Interactive TTY stalls agents:** Always pass `--token "$HF_TOKEN"` or `--format agent` to `hf auth login`, and `--yes` on destructive actions (`hf buckets delete ... --yes`).
- **Fine-grained token scope traps:** Missing `"Make calls to Inference Providers"` or `"Write access to content/settings of repos / Buckets / Jobs"` silently causes `401/403` mid-pipeline. Check scopes with `hf auth whoami --raw`.
- **Update notice pollution in JSON/agent pipes:** Unset `HF_HUB_DISABLE_UPDATE_CHECK=1` can inject update banners into agent tool output; export it in job/container env.
- **Global skill path mismatch:** `hf skills add --global` links `~/.agents/skills/` and `~/.claude/skills/`; other harnesses look for `.agents/skills` or `AGENTS.md` (use `--global` vs project-local depending on your harness).

### How to Impress Judges / Sponsor Prize Angles
- Use **structured, repeatable CLI steps** inside a single reproduction script or Makefile (`hf download`, `hf upload`, `hf buckets sync`) and document the exact skill versions and MCP tools enabled in your Space README and agent trace - judges inspect whether an external researcher can re-run your submission deterministically.

---

## 3. HF Jobs (`huggingface.co/docs/hub/jobs-overview`)

### What It Is
**HF Jobs** runs arbitrary Docker containers or standalone PEP 723 Python scripts (`uv`) directly on Hugging Face managed CPU and GPU infrastructure via `hf jobs` CLI, `huggingface_hub` Python API (`run_job`, `run_uv_job`), or MCP tools in ML Intern. Billing is per-minute while the job is `Starting` or `Running` (`no build fee`), and jobs auto-suspend on failure (`https://huggingface.co/docs/hub/jobs-pricing`).

### Hardware & Pricing (`hf jobs hardware` / `GET /api/jobs/hardware`)

| Class | Flavor | vCPU / RAM / Disk | GPU / VRAM | Price/hr |
|---|---|---|---|---:|
| CPU | `cpu-basic` | 2 vCPU, 16 GB, 50 GB | - | **$0.01/hr** |
| CPU | `cpu-upgrade` | 8 vCPU, 32 GB, 50 GB | - | **$0.03/hr** |
| CPU | `cpu-xl` | 16 vCPU, 124 GB, 1 TB | - | **$1.00/hr** |
| CPU | `cpu-performance` | 32 vCPU, 256 GB, 1 TB | - | **$1.90/hr** |
| GPU (T4) | `t4-small` / `t4-medium` | - | T4 | **$0.40/hr** / **$0.60/hr** |
| GPU (L4) | `l4x1` / `l4x4` | - | 1x / 4x L4 | **$0.80/hr** / **$3.80/hr** |
| GPU (L40S) | `l40sx1` / `l40sx4` / `l40sx8` | - | 1x / 4x / 8x L40S | **$1.80** / **$8.30** / **$23.50/hr** |
| GPU (A10G) | `a10g-small` / `a10g-large` / `x2` / `x4` | - | A10G (1 / 1 / 2 / 4) | **$1.00** / **$1.50** / **$3.00** / **$5.00/hr** |
| GPU (A100) | `a100-large` / `x4` / `x8` | - | 1x / 4x / 8x A100 80GB | **$2.50** / **$10.00** / **$20.00/hr** |
| GPU (H200) | `h200` / `x2` / `x4` / `x8` | 3 TB disk on `h200` | 1x..8x H200 141GB | **$5.00** / **$10.00** / **$20.00** / **$40.00/hr** |
| GPU (RTX PRO) | `rtx-pro-6000` / `x2` / `x4` / `x8` | - | 1x..8x 96GB | **$2.75** / **$5.50** / **$11.00** / **$22.00/hr** |

*Exposed HTTP/TCP port surcharge: `+$0.01/hr`. Always confirm current rates via `hf jobs hardware`.*

### How This Hackathon Uses It (and Competitor Usage)
- **Official RL examples rely heavily on HF Jobs:**
  - `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-rl-qwen3-8b` trained Qwen3-8B LoRA via TRL 1.18 GRPO on **HF Job `6b0f7e066c5d61fff194bd20`** using **`h200`** (`checkpoint-20/40/60/80`).
  - `Neurips-2026-MLIntern-Repro/neurips26-rl-env-flashkmeans-2603.09229` ran its live H200 OpenEnv server (`paper` 48GB VRAM shape benchmark achieving `22.4x` speedup) inside **HF Job `6b0f576a54072e8b7175ed25` (`h200`)**.
- **Competitor submissions:**
  - `Neurips-2026-MLIntern-Repro/tarl-repro-gym-grpo-qwen3-4b` carries tag `hf_jobs` and explicitly reports `"Trained with Hugging Face Jobs on a100-large hardware"` (`TRL 1.19.0`, `Qwen/Qwen3-4B-Instruct-2507`).
  - `repro-2601.22449-lorenz96`, `neurips26-workflow-app-sjd`, `neurips26-explainer-reasoning-traces-2601.23163`, `sharpness-matrix-factorization-repro`, `repro-2609-39329-patchkv`, and `ArnavM10/repro-2604.13081-forward-forward` (initial verbatim baseline before scaling on Modal) all used HF Jobs.
  - Maritime's official hackathon guide (`maritime.sh/docs/hugging-face`) connects TRL `GRPOTrainer` running on an HF Job (`a100-large` / `h200`) to a Maritime-hosted OpenEnv server over WebSocket.

### Quick-Start Commands
```bash
# Run a PEP 723 script (inline dependencies) on an A100 with HF_TOKEN secret and timeout
hf jobs uv run --flavor a100-large --timeout 2h -s HF_TOKEN -- train_grpo.py --seed 42

# Detached Docker job with mounted local folder (syncs via jobs-artifacts bucket) & persistent Storage Bucket
hf jobs run --detach \
  --flavor a100-large \
  --timeout 4h \
  -s HF_TOKEN \
  -v ./src:/code \
  -v hf://buckets/<user>/<bucket>:/ckpt \
  nvcr.io/nvidia/pytorch:25.03-py3 \
  bash -c "python /code/repro.py --out /ckpt"

# Exposed port / SSH debugging / multi-container network group
hf jobs run --detach --flavor cpu-upgrade --expose 8000 --ssh --network-group mygrp --network-alias env ...
hf jobs expose <job_id> 8000          # attach public URL (+$0.01/hr)
hf jobs ssh <job_id>                  # interactive shell into running job

# Job lifecycle management
hf jobs ps
hf jobs inspect <job_id>
hf jobs logs -f <job_id>
hf jobs stats -f <job_id>
hf jobs wait <job_id>
hf jobs rerun <job_id>
hf jobs cancel <job_id>
```
PEP 723 header supported by CLI `hf jobs uv run`:
```python
# /// script
# dependencies = ["torch", "transformers", "trl", "trackio"]
# [tool.hf-jobs]
# flavor = "a100-large"
# timeout = "2h"
# ///
```

### Gotchas
- **Python `run_uv_job()` ignores `[tool.hf-jobs]`:** Only the CLI honors `[tool.hf-jobs]` inside PEP 723 metadata; in Python (`HfApi().run_uv_job(...)`), pass `flavor`, `timeout`, and `secrets` explicitly as arguments (`hub_jobs_configuration.md`).
- **30-minute default timeout & ephemeral disk:** Default timeout in ML Intern / quick runs (`1800s`) silently kills longer training unless `--timeout` is raised, and everything not pushed to a Hub repo or written to a mounted Bucket disappears when the container finishes.
- **`-v ./dir:/code` uses a `jobs-artifacts` bucket:** Be aware of temporary bucket storage and sync latency on huge directories; mount datasets/checkpoints explicitly via `hf://buckets/...` or download via `hf_hub_download`.
- **Do not compile FlashAttention (`ML Intern` prompt):** Compiling `flash-attn` inside ephemeral job containers burns 15-30+ minutes of GPU billing and often OOMs. Use PyTorch SDPA, Triton, or images with precompiled wheels.
- **No GPU cost discount in hackathon beyond HF `$20`/`$10` credits:** Unlike Modal (`$100`), Mirendil (`$200/$100`), and Maritime (`$50`), HF credits are `$20` (first 1,000) / `$10` (later) - reserve H200 (`$5/hr`) for genuinely needed >40GB workloads (`flashkmeans-2603.09229`, `Qwen3-8B` GRPO), and use `t4-small` (`$0.40/hr`) / `l4x1` (`$0.80/hr`) / `a100-large` (`$2.50/hr`) or Modal `$100` credits for sweeps.

### How to Impress Judges / Sponsor Prize Angles
- Record **immutable HF Job IDs and hardware specs** in your Space README and model card (`ex_rlmodel_README.md` / `comp_flashkmeans_env_README.md` pattern: `"HF Job 6b0f576a54072e8b7175ed25 on H200"`), plus export `hf jobs logs` (including failed runs, as required by the rules!) straight into `logs/` in your Space.
- Best synergy: run TRL GRPO/RL post-training on **HF Jobs (`a100-large` or `h200`)** against a sealed **Maritime OpenEnv** server for the **`Best RL environment`** prize (`$1,000 Maritime LLM credits`).

---

## 4. Storage Buckets (`huggingface.co/docs/hub/en/storage-buckets`)

### What It Is
**Storage Buckets** are non-versioned, mutable object storage containers (`hf://buckets/<owner>/<name>/path`) powered by the **Xet chunk-level deduplication backend**. Unlike Hub Git repositories (which track immutable commits for every small change), Buckets are built for fast intermediate checkpoints, raw run logs, large temporary artifacts, and streaming dashboards without inflating Git history (`docs/hub/en/storage-buckets`, `hf_cli_extracted.txt`).

### Pricing and Quota Limits
- **Free to create.**
- **Private storage quota:** `100 GB` (Free tier), `1 TB` (PRO), `1 TB / seat` (Team & Enterprise); extra pay-as-you-go `$18/TB/mo` scaling down to `$12/TB/mo` at `500 TB+`.
- **Public storage:** Free on a best-effort basis (`$12/TB/mo` guaranteed add-on, scaling down to `$10/TB/mo` at `50 TB+`).

### How This Hackathon Uses It (and Competitor Usage)
- **Official org card recommendation:** `"Work in progress: Buckets - Keep checkpoints, logs and other intermediate files while you work"` ([Org README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md)).
- **Backing Trackio Cloud sync:** Trackio uses a Storage Bucket alongside its Space (`bucket_id`) to store SQLite/Parquet metrics cleanly without spamming Space Git commits (`trackio_doc_storage_schema.md`).
- **Competitor usage:** `Neurips-2026-MLIntern-Repro/repro-2601.22449-lorenz96`, `repro-2604.22355-soc-icnn`, `2410.05902-mkmeans`, and `neurips26-repro-2605.27946` all reference Buckets (`hf://buckets/...`) for checkpoint/artifact staging. *(Note: `GET /api/buckets?author=Neurips-2026-MLIntern-Repro` returned HTTP 429 rate limit during our unauthenticated check, so exact total org bucket count is `[UNVERIFIED]`.)*

### Quick-Start Commands
```bash
# Create, inspect, change visibility, delete
hf buckets create my-repro-ckpt --private
hf buckets list -h                             # or: hf buckets ls my-org --search ckpt
hf buckets info <user>/my-repro-ckpt
hf buckets list <user>/my-repro-ckpt --tree -h -R
hf buckets settings <user>/my-repro-ckpt --public
hf buckets delete <user>/old-bucket --yes

# Copy single files or Hub-to-Bucket (server-side Xet copy)
hf cp ./metrics.parquet hf://buckets/<user>/my-repro-ckpt/runs/
hf cp hf://datasets/<user>/<ds>/raw/ hf://buckets/<user>/my-repro-ckpt/raw/   # trailing / copies contents
echo "done" | hf cp - hf://buckets/<user>/my-repro-ckpt/status.txt

# Directory sync (alias: hf sync) with plan/dry-run safety
hf sync ./checkpoints hf://buckets/<user>/my-repro-ckpt --exclude "*.tmp"
hf buckets sync ./checkpoints hf://buckets/<user>/my-repro-ckpt --dry-run | jq .
hf buckets sync ./checkpoints hf://buckets/<user>/my-repro-ckpt --plan plan.jsonl
hf buckets sync --apply plan.jsonl

# Clean up stale files
hf buckets rm <user>/my-repro-ckpt/tmp/ --recursive --include "*.tmp" --dry-run
```
Python / S3 / FUSE / Events integrations:
- **Python (`huggingface_hub`):** `create_bucket`, `batch_bucket_files`, `download_bucket_files`, `sync_bucket`, `HfApi.copy_files` (server-side repo->bucket in same region), `HfFileSystem(live_follow=True)`.
- **Mount / Watch:** `hf-mount start bucket <user>/<bucket> /mnt/bkt` and SSE stream `/api/buckets/<ns>/<name>/events` (~15 min replay buffer, 20 min reconnect).
- **S3 Gateway (`boto3` / AWS CLI / DuckDB):** Endpoint `https://<namespace>.s3.hf.co`, region `us-east-1`, path-style addressing, credentials prefixed `HFAK...`, and checksum settings `request_checksum_calculation="when_required"` / `response_checksum_validation="when_required"`.

### Gotchas
- **Bucket-to-Repo server-side copy is NOT supported yet (`hf_cli_extracted.txt:322`):** `"Bucket-to-repo copy is not yet supported."` Do NOT assume `hf cp hf://buckets/... hf://datasets/...` works for final submission publishing; you must `hf buckets sync` to local/job disk and `hf upload` / `upload_folder` to your public dataset/model repo!
- **Hackathon submissions MUST live in public Hub repos/Spaces:** Buckets are mutable (files can be silently overwritten without commit history). Use Buckets for *work-in-progress* checkpoints, logs, and intermediate sweeps, then promote final scripts, frozen Parquet results, weights, and scrubbed logs into versioned public Hub Datasets, Models, and Spaces before Dec 13.
- **Same-region constraint on server-side `hf cp`:** Cross-region repo-to-bucket / bucket-to-bucket server-side copies fail (`hf_cli_extracted.txt:324`).
- **S3 checksum mismatch traps:** `boto3` >= 1.36+ defaults break against HF's S3 gateway unless `when_required` checksum configuration is set.
- **Accidental wipe with `--delete`:** Always run `hf buckets sync ... --dry-run` or `--plan` before `--delete` when syncing from an ephemeral worker container!

### How to Impress Judges / Sponsor Prize Angles
- Keep intermediate checkpoint weights (`optimizer.pt`, shard backups) in a Bucket cleanly during fast multi-worker experiments so your **public Dataset/Model repos and Space stay fast to clone and spotless** for judges re-running your final script, and expose intermediate training curves cleanly via **Trackio** or **DuckDB over S3/Hub**.

---

## 5. Trackio (`github.com/gradio-app/trackio`)

### What It Is
**Trackio** (`gradio-app/trackio`) is an open-source, lightweight, local-first experiment tracking library built by Hugging Face / Gradio (`github.com/gradio-app/trackio`). It stores run metrics locally in **SQLite** (`~/.cache/huggingface/trackio/{project}.db` or `TRACKIO_DIR`), syncs to **Hugging Face Spaces** (backed by Parquet/Storage Buckets), offers a drop-in **`import trackio as wandb`** API (`init`, `log`, `log_system`, `finish`, `AlertCallback`, `report_to="trackio"`), and renders interactive multi-run comparison charts or shareable static snapshots (`sdk: gradio` or `export_for_static_space`), plus a unified viewer at [`https://trackio-laboratory.hf.space/`](https://trackio-laboratory.hf.space/).

### How This Hackathon Uses It (and Competitor Usage)
- **Official org card:** `"Experiment tracking: Trackio - Log the metrics of every run and compare runs in a dashboard."`
- **Dedicated competitor dashboards:** At least **16 Trackio Spaces** appear in the org catalog (`privacysim-trackio`, `fisher-r1-trackio`, `RCAz-Trackio`, `nonlinear-ifs-repro-2605-07119-trackio`, etc.), most deployed with a minimal 2-line Space `app.py` (`import trackio; trackio.show()`, verified in `comp_privacysim_app.py` and `comp_fisherr1_app.py`).
- **Integrated inside reproduction drivers:**
  - `ArnavM10/repro-2605.07119-classification-fields` (`comp_clsfields_run_repro.py:144-167`) initializes `trackio.init(project=TRACKIO_PROJECT, space_id=TRACKIO_SPACE)`, logs every benchmark (`mse`, `mse_std`, `pi_cd`, `dpt`) inside a defensive `try/except` block, and pins `trackio==0.45.1`.
  - `mevlanayalcin/mindalign-2605-24523-modal-repro` stores Trackio SQLite directly inside a Modal Volume (`TRACKIO_DIR=/vol/trackio`) across 81 Modal runs (`11` dev + `70` Wave-1 runs) via `sync_trackio_from_trials` and publishes the exported Trackio log alongside the results dataset.

### Quick-Start Commands
```python
# 1. Drop-in W&B replacement OR native Trackio synced to an HF Space + Bucket
import trackio  # or: import trackio as wandb

trackio.init(
    project="repro-2605-07119",
    name="seed-42",
    space_id="<user>/repro-trackio",       # syncs live to an HF Space
    bucket_id="<user>/repro-trackio-bkt",  # optional Storage Bucket backing
    config={"lr": 2e-4, "epochs": 5},
)
for step in range(100):
    trackio.log({"loss": 1.0 / (step + 1), "acc": 0.8}, step=step)
trackio.alert("loss diverged", level=trackio.AlertLevel.ERROR)  # + Slack/Discord webhook support
trackio.finish()
```
Agent-native interfaces & dashboards:
```bash
# Minimal HF Space app.py (requires trackio in requirements.txt)
# import trackio; trackio.show()

# Run Trackio as an MCP server for coding agents
trackio show --mcp-server

# Agent-friendly CLI with --json & raw SQLite queries
trackio list runs --project myproj --json
trackio get run --project myproj --run seed-42 --json
trackio get metric --project myproj --run seed-42 --metric loss --json
trackio get alerts --project myproj --since 1h --json
trackio query myproj --sql "SELECT * FROM metrics LIMIT 20"
```
IFrame embedding inside your submission Space or static HTML: query params supported include `project`, `metrics`, `sidebar`, `footer`, `xmin`, `xmax`, `x_axis`, `smoothing`, and `theme` (`trackio_github_readme.md`).
Performance note: background logging queue drains every `0.5s`; official Space benchmark logs `2,000` points in `<8s` and `32 threads x 1,000 logs` in `~14s`.

### Gotchas
- **Network glitch crashes your training script if unwrapped:** Always wrap `trackio.init/log/finish` in `try/except Exception` (or log post-hoc from saved JSON/Parquet trials like `mindalign` and `clsfields` did) so an HF Space cold-start/timeout never aborts a multi-dollar GPU run.
- **Missing `HF_TOKEN` loses container SQLite logs:** Inside ephemeral Modal or HF Jobs containers, `trackio.init(space_id=...)` needs write `HF_TOKEN` via Secrets, OR set `TRACKIO_DIR=/vol/trackio` on a persistent Modal Volume / Bucket and sync afterward!
- **Static export privacy constraint:** Static snapshots generated via `export_for_static_space` (`sdk="static"`) **cannot be `private=True`**.
- **`wandb` stub in upstream paper repos:** Remember some repos (`lr-matters`) disable W&B (`wandb disabled`); you can flip `wandb` imports to `import trackio as wandb` or pass `report_to="trackio"` in Transformers/TRL to recover clean loss curves automatically.

### How to Impress Judges / Sponsor Prize Angles
- Embed an **interactive Trackio Space or iframe** directly in your main submission Space comparing paper target baselines vs your faithful verbatim run vs fixed/ablated variants (e.g., `verbatim` vs `layer_matched` vs `clean_seed`), AND highlight **live alerting (`trackio.alert` / SQL queries)** in your agent trace so judges see autonomous agentic monitoring during training (`Open artifact` / `Best workflow app` / `Best Reproduction on Modal`).

---

## 6. Inference Providers (`huggingface.co/docs/inference-providers/en/index`)

### What It Is
**Hugging Face Inference Providers** is a unified, OpenRouter-backed serverless routing layer (`https://router.huggingface.co/v1`) providing **zero-markup** OpenAI-compatible and Anthropic-compatible API access to dozens of open-weight models hosted across providers (`together`, `baseten`, `novita`, `deepinfra`, `fireworks-ai`, `cerebras`, `groq`, etc.).
- **Monthly included credits:** Free account = `$0/mo` (use your **`$20` or `$10` hackathon HF coupon** or purchased credits); PRO = `$2.00/mo`; Team/Enterprise = `$2.00/seat/mo` (`inf_pricing.md`).

### How This Hackathon Uses It (and Competitor Usage)
1. **Drives HF ML Intern:** `chat-ui` pins explicit `{id, provider}` endpoints for ML Intern's 1M-token loops (`zai-org/GLM-5.3-Flash:together`, `moonshotai/Kimi-K3:baseten`).
2. **Powers `gr.Workflow` & interactive Spaces:** Official example `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` calls `openai/whisper-large-v3` and `Qwen/Qwen3-235B-A22B-Instruct-2507` through Inference Providers using `hf_oauth: true` + `inference-api` scope so **visitors run the workflow on their own HF token/quota** rather than draining the author's wallet (`ex_workflow_README.md`). Competitor `JohnnyGeorge-2603.01092-repro` uses `InferenceClient` in `app.py`.
3. **Backs Claude Code / terminal coding agents:** `hf extensions install hf-claude` configures `ANTHROPIC_BASE_URL="https://router.huggingface.co"` to run Claude Code on open models (`zai-org/GLM-5.3`, `google/gemma-4-31B-it:deepinfra`, `deepseek-ai/DeepSeek-V4.1-Flash:novita`, per `inf_claude_code.md`).
4. **LLM-as-a-judge / evaluation / paper baselines:** Fast, zero-GPU baseline evaluation or judge scoring across hundreds of prompts without provisioning vLLM GPUs.

### Quick-Start Commands
```python
# Python InferenceClient (requires huggingface_hub)
from huggingface_hub import InferenceClient
client = InferenceClient(provider="auto")  # or pin "novita", "together", "baseten"
resp = client.chat.completions.create(
    model="Qwen/Qwen3-235B-A22B-Instruct-2507:cheapest",  # or :fastest, :<provider>
    messages=[{"role": "user", "content": "Summarize claim in 2 sentences."}],
)

# OpenAI SDK drop-in + org billing
from openai import OpenAI
oa = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.environ["HF_TOKEN"],
    default_headers={"X-HF-Bill-To": "your-org-name"},  # optional Team/Ent org billing
)
```
```bash
# Discover live warm models & check pricing/throughput metadata
hf models ls --warm --json
curl -s https://router.huggingface.co/v1/models | jq '.data[0]'

# Run Claude Code backed by open models on Inference Providers
hf extensions install hf-claude
hf claude --bill-to your-org-name   # or set HF_BILL_TO
```

### Gotchas
- **`:<provider>` disables auto-failover:** Pinning `:novita` or `:together` guarantees deterministic tool-calling behavior (critical for 1M-token ML Intern loops!) but turns off automatic failover if that provider glitches; omitting `:provider` enables default price/latency/failover routing (`inf_claude_code.md:67`).
- **Missing `hf_oauth: true` in public Spaces drains your own quota:** For any `Best workflow app` or `Best explainer` Space calling Inference Providers, add `hf_oauth: true` and `hf_oauth_scopes: [inference-api]` in Space YAML frontmatter, AND cap clip/input sizes (e.g., `MAX_SECONDS = 30` in `ex_workflow_app.py`) so visitors don't burn out of Free quota.
- **ZeroGPU + Inference latency budget:** Calling multiple ZeroGPU Spaces + Inference Providers in a `gr.Workflow` requires sensible timeouts and fallback messages if anonymous/free visitors exceed rate limits.

### How to Impress Judges / Sponsor Prize Angles
- **Win `Best workflow app` (`$1,000 Modal credits`):** Build an authentic `gr.Workflow` (`workflow.json` + Python bound nodes) combining **HF Inference Providers** (`Qwen3-235B`, `Whisper`, etc.) with ZeroGPU Spaces or your reproduced paper's model/script, enable `hf_oauth: true` (`inference-api` scope), expose `/gradio_api/mcp/sse`, and write a compelling, personal human-written `"Why I built this"` story (following `neurips26-workflow-video-dubber` and `ddcam-2602-19274-workflow`).

---

## 7. Modal (`modal.com/docs`)

### What It Is
**Modal** is a serverless elastic GPU compute platform centered on containerized Python Functions (`@app.function`), distributed `.map`/`.starmap` parallelism, persistent `modal.Volume` storage, `modal.CloudBucketMount` (S3/R2/GCS/compatible), plus dedicated LLM post-training frameworks **Modal Dojo** (`modal-dojo`) and **Modal Spindle** (an open-source Tinker-compatible RL/SFT server running inside your workspace) and **Harbor** sandbox runner integration (`-e modal`).

### GPUs, Pricing, Plans, and Credits (`modal.com/pricing`, Dec 2026)

| Resource | Specification / Note | Per-Second Rate | Per-Hour Rate |
|---|---|---:|---:|
| **T4** | 16 GB | `$0.000150/s` | **$0.54/hr** |
| **L4** | 24 GB | `$0.000206/s` | **$0.74/hr** |
| **A10** | 24 GB (also scheduled when requesting `A10G`) | `$0.000275/s` | **$0.99/hr** |
| **L40S** | 48 GB | `$0.000553/s` | **$1.99/hr** |
| **A100-40GB** | 40 GB | `$0.000608/s` | **$2.19/hr** |
| **A100-80GB** | 80 GB | `$0.000747/s` | **$2.69/hr** |
| **RTX-PRO-6000** | 96 GB | `$0.000942/s` | **$3.39/hr** |
| **H100 SXM5** | 80 GB (`auto-upgrades free to H200 unless H100!`) | `$0.001192/s` | **$4.29/hr** |
| **H200 SXM** | 141 GB | `$0.001386/s` | **$4.99/hr** |
| **B200** | 192 GB (`B200+` upgrades to B300) | `$0.002081/s` | **$7.49/hr** |
| **B300** | 288 GB (`requires CUDA 13.1+`) | `$0.002497/s` | **$8.99/hr** |
| **CPU / Memory** | 1 physical core = 2 vCPU; Sandboxes billed 3x CPU/RAM | `$0.0000131/core/s` / `$0.00000222/GiB/s` | `$0.047/core/hr` / `$0.008/GiB/hr` |
| **Modal Volumes** | First 1 TiB free; 4-day retention after deletion | - | **$0.09/GiB/mo** |

- **Multi-GPU syntax:** Append `:2` .. `:8` (up to `:4` on A10, up to `:8` on others, e.g., `gpu="H200:8"`). Multi-node available via `@modal.cluster` (up to 4 B300 nodes noted in Modal Office Hours).
- **Starter plan (`$0/mo`):** Includes **`$30/mo` free compute credits** (effective Sep 1, 2026: excludes Modal Model APIs), `10 GPU` concurrency ceiling, and `250` concurrent containers.
- **Hackathon credits:** **`$100 in Modal credits`** for first 1,000 eligible participants; **requires a credit card on file** for account verification (`org_readme_raw.md`).

### How This Hackathon Uses It (and Competitor Usage)
Modal appears in **38 org repositories** and powers many of the strongest multi-seed sweeps:
- **`mevlanayalcin/mindalign-2605-24523-modal-repro`:** Ran **121 Modal GPU runs** (`56,690.6` GPU-s = `15.75` GPU-h across `67x A10`, `27x A10G`, `27x L4` using `gpu=["L4", "A10G"]`) for `$16.15` GPU-only (`~$19.92` incl. RAM/CPU), achieving a `9.8x` wall-clock speedup under Modal's 10-GPU concurrency limit (`Wave 1`: 70 runs in `3,491s`), plus deterministic Modal ledger reconstruction (`scripts/build_modal_ledger.py`) and `TRACKIO_DIR=/vol/trackio`.
- **`ArnavM10/modal-repro-2604.13081-forward-forward` (`comp_ff_modal_app.py`):** Full `546`-run hyperparameter grid & seed sweep over `50` concurrent `A10` containers using `ff_run.map(specs, return_exceptions=True)`, dataset pre-baked via `.run_function(_bake_data)`, `modal.Volume(version=2)`, `--smoke` cost estimator, `--dry-run`, and `--sync-only` Hub uploader.
- **`JohnnyGeorge-2606.23993-repro`:** `modal run reproduce.py` executed full 3-seed MC training, causal RL (`PPO+DQN`, `200k` steps) + CMS pileup re-runs (`--stage science`, `--stage causal_rl`) in `<15 min` per stage after quick `--max-chunks 3` smoke verification (`run_022..043`).
- **`Neurips-2026-MLIntern-Repro/tarl-repro-gym`:** Ran 5-seed Table 6 MinAtar reproduction (68 cells) on Modal AND validated all 6 Harbor tasks on Modal sandboxes via `harbor run -p <task> -a <agent> -e modal`.

### Quick-Start Commands
```python
# modal_app.py (pattern from ArnavM10/modal-repro-2604.13081-forward-forward)
import os, json, modal

def _bake_data():
    # Pre-download datasets during image build so 50 parallel workers don't DDoS mirrors
    ...

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch", "numpy", "huggingface_hub")
    .run_function(_bake_data, timeout=900)
)
volume = modal.Volume.from_name("repro-results", create_if_missing=True, version=2)
hf_secret = [modal.Secret.from_name("huggingface")] if os.environ.get("USE_HF_SECRET") == "1" else []
app = modal.App("paper-repro")

@app.function(image=image, gpu=["L4", "A10G"], max_containers=10, timeout=7200,
              retries=modal.Retries(max_retries=2), volumes={"/results": volume}, secrets=hf_secret)
def run_trial(spec: dict) -> dict:
    import torch  # lazy import so local `uvx modal run` works on CPU laptops without torch!
    ...
    volume.commit()
    return json.loads(json.dumps(result))  # strip TorchVersion/numpy scalars before local return!

@app.local_entrypoint()
def main(smoke: bool = False):
    results = list(run_trial.map(specs, return_exceptions=True))
```
```bash
# Authenticate & configure optional HF secret
modal setup
modal secret create huggingface HF_TOKEN="$HF_TOKEN"

# Smoke test, full detached run, and post-run sync
uvx modal run modal_app.py --smoke
USE_HF_SECRET=1 modal run --detach modal_app.py

# Modal Dojo (hands-off RL/SFT with Miles/Slime + built-in dashboard)
uv pip install modal-dojo && modal-dojo setup

# Modal Spindle (open-source Tinker server inside your workspace for 8-10x cheaper multi-LoRA sweeps)
spindle deploy

# Harbor RL evaluation inside Modal Sandboxes
harbor run -p tasks/my-task -a codex -m gpt-5.4 -e modal
```

### Gotchas (Verified From Real Competitor Failures)
1. **No payment card on file = instant refusal across ALL GPUs:** `lr-matters-lora-repro` tried Modal first (`2026-12-02`) for H100, A100-80GB, L40S, A10G, and L4; every single launch threw `InvalidError('Please add a payment method to use H100 GPU functions.')` and disqualified the submission from Modal's prize (`comp_lrmatters_space_README.md:89-98`). Verify billing/card setup immediately!
2. **`modal run --detach` / `.map()` drops remaining tasks if your laptop sleeps or loses DNS:** `mindalign-2605-24523-modal-repro` Wave-2 lost 30 LOSO tasks (`Temporary failure in name resolution`) after 40 in-subject runs finished because the local entrypoint loop died. Put long orchestration `.map()` loops *inside* an `@app.function` orchestrator (`orchestrator.spawn()`) when launching multi-hour batches!
3. **`TorchVersion` / missing `torch` breaks local entrypoint deserialization (`comp_ff_modal_app.py:138, 592-598`):** Returning `torch.__version__` or NumPy scalars from a Modal function crashes `uvx modal run` locally if the client lacks `torch` (`Deserialization failed ... 'torch' module is not available`). Lazy-import heavy libs inside functions and sanitize returns with `json.loads(json.dumps(result))`.
4. **Judge re-run trap on `Secret` and resume (`comp_ff_modal_app.py:467-473, 626-635`):** Never hardcode `secrets=[modal.Secret.from_name("huggingface")]` unconditionally (a judge running your code in their own Modal workspace doesn't have your secret name!), and do NOT auto-skip training by reading your already-published Hub results dataset when `HF_TOKEN` is absent!
5. **50 parallel workers trigger HF Hub API `429` rate limits (`comp_ff_modal_app.py:797-802`):** Don't let 50 workers simultaneously call `upload_file`; write JSONs to `modal.Volume`, call `volume.commit()`, and run a single `sync_to_hub()` `upload_folder` commit afterward.
6. **GPU preemption & A10 vs A10G:** GPU functions cannot pass `nonpreemptible=True` (always checkpoint + `vol.commit()`); requesting `A10G` also dispatches `A10` (both 24 GB); running `modal_repro.py` past workspace budget abruptly hits spend caps (`efla-2512-12602-audit` logged `modal_efla_102runs.log` hitting workspace spend limit).

### How to Impress Judges / Sponsor Prize Angles (`$5,000` Best Reproduction on Modal!)
In the **Dec 2 Modal Office Hours** ([`xIISDN1iFe8`](https://www.youtube.com/live/xIISDN1iFe8)), Modal training engineer **Kailash** explained *explicitly* what Modal judges look for:
- **Compute efficiency ("performance and throughput per fixed GPU dollar"):** Show how Modal let you accomplish *far* more science within your `$100` credit budget than single-GPU rental.
- **Parallel Multi-LoRA on Spindle (`8-10x` cost savings):** If reproducing LLM post-training / RL ablations or sweeps on Qwen/Llama, deploy **Modal Spindle** (`multi-lora`) to pack multiple hyperparameter/reward variants onto a single shared GPU server, OR use **Modal Dojo** (`TrainConfig` + exported observability step/reward dashboards).
- **Autoscaling fan-out & clean judge re-runnability:** Structure your `modal_app.py` like `ArnavM10/modal-repro-2604.13081-forward-forward`: instant `--smoke` cost estimator (`< $0.20`), `--dry-run`, graceful optional secrets (`USE_HF_SECRET=1`), baked data images (`.run_function`), per-run ledger (`mindalign` style), and don't forget to **tick `"The experiments ran on Modal"`** AND **submit >=1 build category**!

---

## 8. Maritime (`maritime.sh`)

### What It Is
**Maritime** (`https://maritime.sh`) is a cloud infrastructure platform providing ultra-fast **Firecracker micro-VMs** ("Agent boxes" waking in `~0.6s` median, ephemeral VMs, 5,000-10,000 VM "Swarms", and Linux/Windows/Android "Computers") alongside an **OpenAI-compatible LLM inference gateway (`Maritime LLM`)** (`https://maritime.sh/docs`, `/pricing`, `/docs/llm`, `/docs/hugging-face`).

### Compute, LLM Gateway, and Pricing (`maritime.sh/pricing`, `/docs/billing`)
- **Plans:** Starter `$20/mo` (5 awake), Growth `$100/mo` (25 awake), Scale `$500/mo` (60 awake; swarms up to 5,000 VMs), Dedicated `$5,000/mo` (500 awake; swarms up to 10,000 VMs). 7-day trial requires credit card (`$20` usage cap, 2 awake limit, VMs auto-paused after `2h`).
- **Agent boxes (persistent services/sandboxes):** `$1/mo per 2 GB RAM` (`5 GB SSD` included; billed awake or asleep; `~0.6s` wake latency).
- **Virtual machines (`ephemeral/on-demand`):** `$0.0055/vCPU-hr + $0.00275/GB-hr` (`small` 2 vCPU / 4 GB = `$0.022/hr`; default `5 min` idle timeout). Swarms add `$1/min` on 500 GB hosts. Computers: Linux `$0.12/hr`, Windows `$0.18/hr`, Android `$0.15/hr`.
- **Maritime LLM (`api.maritime.sh/api/llm/v1`):** OpenAI-compatible API key (`mllm_...`) per agent/session (`OPENAI_BASE_URL=https://api.maritime.sh/api/llm/v1`). OpenAI format only (does not translate Anthropic Messages API; Claude Code uses native `ANTHROPIC_API_KEY`).
- **Hackathon credits:** **`$50 in LLM credits on Maritime`** for the first 1,000 eligible participants (valid 1 year), plus **`$1,000 in Maritime LLM credits`** for **`Best RL environment`** (judged with the Maritime team).

### How This Hackathon Uses It (and Competitor Usage)
- **Official Hugging Face + Maritime guide (`maritime.sh/docs/hugging-face`):** Explicitly titled `"Made for the NeurIPS 2026 papers with ML Intern hackathon"`. Demonstrates taking any **OpenEnv** HF Space's built Docker image (`registry.hf.space/<owner>-<space>:latest`), deploying it as an isolated Maritime Agent box (`exposedPort: 8000`, `publicWeb: true`, `healthCheckPath: /health`, `MAX_CONCURRENT_ENVS` concurrency), and driving multi-turn **TRL `GRPOTrainer`** on **HF Jobs** (`a100-large`/`h200`) over WebSocket against that Maritime environment URL.
- **Competitor gold-standard integration (`Neurips-2026-MLIntern-Repro/tarl-repro-gym`):**
  1. Deployed its Space container (`registry.hf.space/neurips-2026-mlintern-repro-tarl-repro-gym:latest`, `2 vCPU`, `4096 MB` = `$2/mo`) via [`rl_env/deploy_maritime.py`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/tarl-repro-gym/blob/main/rl_env/deploy_maritime.py) with **`"network": {"internet": {"mode": "none"}}`**, verified that outbound `huggingface.co` calls fail inside episodes (preventing test-time answer lookup), and measured **`tarl-reproduce` grading in `5m 39s` on Maritime vs `12m 51s` on HF Spaces** (`2.3x` faster!).
  2. Evaluated baseline Harbor agents (`codex` with `gpt-5.4`, `gpt-5.4-mini`, `gpt-5-mini`, and `terminus-2` with `gpt-5.4`) **powered by Maritime LLM** (`$6.39` total spend across all benchmark trajectories).

### Quick-Start Commands
```python
# Deploy an HF Space OpenEnv container onto Maritime with internet disabled (from tarl-repro-gym/rl_env/deploy_maritime.py)
# MARITIME_API_KEY=mk_... python deploy_maritime.py
import os, json, urllib.request

body = {
    "name": "my-openenv-box",
    "framework": "custom",
    "imageName": "registry.hf.space/neurips-2026-mlintern-repro-my-openenv:latest",
    "exposedPort": 8000,
    "publicWeb": True,
    "healthCheckPath": "/health",
    "hasWebUi": False,
    "memMb": 4096,
    "vcpus": 2,
    "network": {"internet": {"mode": "none"}},  # stops policy cheating by fetching Hub answers!
}
req = urllib.request.Request(
    "https://api.maritime.sh/api/agents",
    method="POST",
    data=json.dumps(body).encode(),
    headers={"Authorization": f"Bearer {os.environ['MARITIME_API_KEY']}", "Content-Type": "application/json"},
)
agent = json.loads(urllib.request.urlopen(req).read())
print("OpenEnv URL:", agent.get("publicUrl") or f"https://api.maritime.sh/a/{agent['id']}")
```
```bash
# Use Maritime $50 LLM credits with Harbor agents / OpenAI SDK / Codex
export OPENAI_BASE_URL="https://api.maritime.sh/api/llm/v1"
export OPENAI_API_KEY="mllm_..."
harbor run -p tasks/my-task -a terminus-2 -m openai/gpt-5-mini
```
*Maritime also provides a CLI (`maritime`) and TypeScript/Python SDK (`maritime.sh/docs/cli`, `/docs/sdk/quickstart`) for managing sandboxes, snapshots, and swarms.*

### Gotchas
- **Agent boxes bill `$1/mo per 2 GB` awake OR asleep:** Remember to run `DELETE /api/agents/<id>` when finished with development boxes (`deploy_maritime.py --delete <id>`).
- **LLM credits != Swarm VM budget:** Your `$50` hackathon grant is **LLM credits** (`mllm_...`), whereas creating Maritime VMs/Swarms requires a paid tier or 7-day trial (card on file, 2 awake limit, 2h VM pause). Check account quota before deploying many VMs vs running Harbor containers locally/on Modal and using `$50` Maritime LLM credits for agent inference!
- **Disable internet on RL boxes:** Without `"network": {"internet": {"mode": "none"}}`, a smart coding agent or RL policy during rollout can literally `curl` your public Hub dataset or arXiv paper to cheat! (Keep verifier secrets in memory and `rm` from `/tests` before yielding to the agent, as `tarl-repro-gym` and `faq-adaptive-eval` demonstrate.)
- **OpenEnv Space must be public for `registry.hf.space` pull:** Maritime pulls `registry.hf.space/<owner>-<space>:latest` unauthenticated; private Spaces fail image pull `[INFERRED from deploy_maritime.py]`.
- **Maritime LLM speaks OpenAI format only:** It does not accept Anthropic Messages API payloads directly (use HF Inference Providers `hf claude` or Anthropic keys for Claude Code).

### How to Impress Judges / Sponsor Prize Angles (`$1,000 Maritime LLM` Best RL Environment)
To win **`Best RL environment`** (judged with the **Maritime team**), follow the verified playbook established by `tarl-repro-gym` and `neurips26-rl-env-faq-2601.20251`:
1. Ship **both Harbor AND OpenEnv formats** (`rl-environment`, `harbor`, `openenv` tags on a public Hub dataset), verifying identical grading rewards across both runtimes.
2. **Actually run and benchmark it on Maritime:** Include a clean `deploy_maritime.py` (`network: none`, `/health` check), test latency vs HF Spaces, AND evaluate multiple baseline coding agents (`codex`, `terminus-2`, `gpt-5-mini`, `gpt-5.4`) using **Maritime LLM** with exact per-model costs and reward tables!
3. **Prove anti-reward-hacking rigor:** Ship adversarial baseline solutions in `baselines/` (`nop`, `sandbox_probe`, `cheated` shortcut) proving each scores `0.0` while reference solutions score `1.0`, plus partial-credit reward shaping for GRPO.
4. **Close the loop with a post-trained public Hub model:** Train Qwen3-4B / Qwen3-8B / Qwen2.5-Coder-7B with TRL GRPO/RFT on HF Jobs (pointing at your OpenEnv/Maritime server or single-turn generator) and report **held-out before vs after reward** + KL/nudge reward-hacking diagnostics on the model card (`tarl-repro-gym-grpo-qwen3-4b`, `pbench-2608-07437-harbor-rl`).

---

## 9. Mirendil and Lor (`mirendil.com/news/meet-lor/`)

### What It Is
**Mirendil** (`https://mirendil.com`) is an AI research lab building **Lor**, a persistent multi-agent research and engineering harness (private beta across web, macOS, and Linux apps; docs at `lor.mirendil.dev/docs/` behind login) backed by Mirendil's long-context **`Fern 0.1`** model (`0.1-0.5T` params with **`10M-10.5M` token context** for ingesting entire codebases, training logs, and agent traces without compaction loss; [`mirendil.com/news/introducing-fern/`](https://mirendil.com/news/introducing-fern/)) alongside frontier models (`anthropic/claude-opus-5-5`, Fable 5.2, GPT-6.2 Sol/Astra, Gemini 4, Kimi K3.1 Pro, DeepSeek 4, GLM-5.3).

Unlike chat wrappers, Lor provisions **real cloud compute** (`1x L4`, CPU VMs, `8x H100 80GB`, `8x B300 288GB` via GCP/AWS/CoreWeave/Nebius/SkyPilot) with an explicit cost-approval gate, runs asynchronously for days across durable Task journals, and orchestrates subagents via a full `lor` CLI (`mirendil.com/news/meet-lor/`, `lor.mirendil.dev/privacy`, and published competitor trace `lr-matters-lora-repro-trace`).

### Hackathon Credits & Prize
- **Credits:** **`$200 in Lor credits`** for first `500` eligible* participants, then **`$100`** for next `1,000` (valid `1 month`, **`no credit card needed`**).
- **Prize:** **`$1,000 in Lor credits`** for **`Best falsification`**, **judged with the Mirendil team**. *(Note: Mirendil office hours occurred Dec 3 on YouTube `2Dn7iRX1S5U`; subtitle fetch returned HTTP 429 so spoken office-hours content is `[UNVERIFIED]`.)*

### How This Hackathon Uses It (and Competitor Usage)
Competitors have used Lor in **two distinct winning patterns**:
1. **Primary full-scale execution engine (`Neurips-2026-MLIntern-Repro/lr-matters-lora-repro`):** When Modal refused GPU containers for lacking a payment card, the participant pivoted entirely to Lor (`anthropic/claude-opus-5-5`) running on **`8x H100 80GB` non-preemptible nodes** (`$4/GPU-hr` billed per whole node, `$29.27` total across 3 jobs: `$6.10` smoke + early abort -> `$3.25` 96-CPU check -> `$19.93` final 8-run Qwen3-0.6B sweep). Published the scrubbed raw JSONL trace via `lor session inspect`.
2. **Independent cross-cluster falsification & verification auditor (`mevlanayalcin/ddcam-2602-19274-audit` and `efla-2512-12602-audit`):** Rather than relying on a single coding agent, the author spun up a **fresh Lor (`Claude Opus 5.5 High`) agent** on Mirendil compute:
   - On **DD-CAM**: ran all 984 NIH boxes live on `1x NVIDIA L4` (`42 min` VM / `33 min` compute, **`~$0.85-$0.86`**) + 3,936-box Parquet re-audit -> independently verified falsification AND uncovered **7 statistical/reporting corrections** in the primary audit!
   - On **EFLA**: ran 36 cross-cluster `5-epoch` / extreme-LR runs on **`8x NVIDIA H100 80GB`** (`gke-asia-northeast3-h100`, Job `9ddc5d6e`, `162s` wall, **`$0.85` total** = `$0.66` run + `$0.19` failed launch) to isolate small-sample seed variance from cluster differences.

### Quick-Start Workflow & Verified `lor` CLI (`lr-matters-lora-repro-trace`)
Because `lor.mirendil.dev/docs/` sits behind WorkOS login (`[UNVERIFIED]`), exact `lor` commands below are verified directly from Lor's system prompt inside `Neurips-2026-MLIntern-Repro/lr-matters-lora-repro-trace`:
```bash
# 1. Inspect available models, sandboxes, and Task state
lor model list
lor sandbox list
lor task get

# 2. Spawn subagents (fork existing context OR start fresh for an independent audit!)
lor session start --sandbox-id <id> --fork "$LOR_SESSION_ID" "..."
lor session start --no-reports --role-prompt "..." "..."   # fresh independent verifier (no shared bias!)
lor session send <session_id> "Update on ..."
lor session list --running

# 3. Record durable milestones (outside code/git) in the Task journal
lor task update --append-journal "2026-12-03: L4 verification complete at results_lor_l4/"

# 4. Export full JSONL session trace for the hackathon Submission Form!
lor session inspect --session-id <id> > raw_lor_trace.jsonl
# Scrub account IDs, job/pod IDs, login links, tokens, emails, and home paths before publishing!
python scrub.py raw_lor_trace.jsonl > scrubbed_trace.jsonl
```
Lor's agent behavior guidelines explicitly enforce: *"Before a long or costly run, such as GPU training or a large sweep, do a short, small run of the full setup first. For training, check that the loss goes down, the learning rate is in range, memory is sufficient, and a checkpoint saves and resumes. Then scale up in steps."*

### Gotchas
- **Whole-node billing on `8x H100` burns credits fast if unguarded:** As `lr-matters-lora-repro` discovered (`$4/GPU-hr billed per whole node`), aborting a bad throughput run `8 minutes` in still costs `$6.10`, and failed H100 container launches cost `$0.19` (`efla`). Implement throughput/loss smoke checks + early-abort guards (like `job_runner.py` in `lr-matters`) and default to **`1x L4`** (`~$0.85` for 40 min) whenever VRAM fits <=24 GB!
- **Does NOT qualify for Modal's `$5,000` prize:** `lr-matters-lora-repro-trace` learned the hard way: runs executed on Lor cloud GPUs cannot tick `"The experiments ran on Modal"` unless you actually run the experiment on Modal as well.
- **Documentation behind login + 1-month credit expiry:** Waitlist/authenticated portal (`lor.mirendil.dev/docs/`) means public setup examples are scarce (`[UNVERIFIED]` web UI screens); redeem and spend credits before the **1-month expiry**, and export traces early via `lor session inspect`.
- **Mandatory trace scrubbing:** Raw `lor session inspect` output captures the entire system prompt (incl. local client timezone), sandbox identity metadata, job/pod IDs, environment setup, and paths. Write a deterministic `scrub.py` sanitizer (as both `lr-matters` and `mevlanayalcin` did) before pushing to your public Hub dataset.

### How to Impress Judges / Sponsor Prize Angles (`$1,000 Lor Credits` Best Falsification)
Mirendil judges **`Best falsification`** alongside HF. Verified patterns from the strongest falsification entries (`ddcam-2602-19274-audit`, `efla-2512-12602-audit`):
1. **Separate "paper error" vs "upstream code bug" vs "attribution confound":** In DD-CAM (`FALSIFIED`), the audit isolated BOTH an unreproducible score gap (`0.1991` vs `0.263`, `0/20k` subsamples reach claimed margin) AND a `32x` target-layer mismatch bug (`conv2` vs `norm5`) + NIH label typo (`Infiltrate` vs `Infiltration`). In EFLA (`FALSIFIED`), a matched control (`efla_l2_k`) proved the claimed exact-ODE stability advantage actually came from removing/keeping key L2 normalization rather than Euler vs ZOH discretization.
2. **Pre-register readout rules (`READOUT_RULES.md`) before final runs** and run multiple seeds with exact statistical controls (bootstrap CIs + paired Wilcoxon + Holm-Bonferroni).
3. **Ship a `<3s` standalone CPU proof script (`prove_falsification.py`)** right inside the Space that recomputes your headline falsification p-values and CIs from committed raw Parquet/JSON results.
4. **Use Lor as an *independent second-opinion verifier*:** Give a fresh Lor agent (`no --fork`, `"give the problem, not your conclusion"`) your codebase and raw tables on a `$0.85` L4 VM to audit your own falsification (`lor_ddcam_report.md` model). Cross-cluster verification + catching your own edge-case nuances demonstrates scientist-grade rigor Mirendil judges love `[INFERRED]`.

---

## Recommended End-to-End Tech Stack & Reproduction Workflow

For a single 5-day sprint aiming to maximize winning odds across **`Best Reproduction on Modal` ($5k)** + **Build Category (`RL env` $1k Maritime LLM / `Workflow` $1k Modal / `Explainer` $1k Modal)** + **`Best Falsification` ($1k Lor)** while respecting the strict **public Hub + clean trace + human takeaway** rules:

### Recommended Tool Allocation
1. **Primary Coding Agent:** **Claude Code / Codex / Lor** equipped with `hf` CLI (`hf skills add --global` + HF MCP server) for repository engineering, OR **HF ML Intern (`?mode=ml-intern`)** for rapid paper triage, quick Hub Spaces/Trackio scaffolding, and effortless trace generation (`"ML Intern is the main focus"`).
2. **Secondary Adversarial Auditor (`~$1-$5` of `$200/$100` Lor credits):** **Mirendil Lor (`Claude Opus 5.5` or `Fern 0.1`)** spawned fresh on a `1x L4` (`~$0.85/run`) or `8x H100` to independently verify statistical parity, hunt upstream code bugs, and author an external audit report (`results_lor/`).
3. **Primary Compute Cloud (Targeting `$5,000` Best Reproduction on Modal):** **Modal** (`$100` hackathon credits + `$30` Starter credits - *attach credit card on Day 1!*).
   - Use **Modal Functions + `modal.Volume(v2)`** (or **Modal Spindle** `multi-lora` / **Modal Dojo** if post-training Qwen/Llama) with an orchestrator `@app.function`, baked dataset image (`.run_function`), `--smoke` cost estimator, and **optional** `USE_HF_SECRET=1` so judges re-run seamlessly.
   - Reserve **HF Jobs** (`a100-large` / `h200`, via `$20` HF credit) specifically for fast OpenEnv/GRPO loops or standalone `hf jobs uv run` scripts when tightly coupled to Hub models/Maritime URLs.
4. **Work-in-Progress Storage & Tracking:** **HF Storage Buckets** (`hf sync`) for noisy raw checkpoints/tarballs + **Trackio** (`TRACKIO_DIR=/vol/trackio` in Modal -> synced via `try/except` to a live public Trackio Space) for interactive curve comparison.
5. **Agent Evaluation / Sealed RL Serving:** **Maritime** (`$50` LLM credits via `OPENAI_BASE_URL=https://api.maritime.sh/api/llm/v1`) to evaluate Harbor/OpenEnv baseline agents (`codex`, `terminus-2`) cleanly against a **network-disabled** Maritime deployment (`network.internet.mode = "none"`) of your public Space Docker image.
6. **Submission Frontend & Build Category:** A polished **Gradio 6 Space (`mcp_server=True`)** inside `Neurips-2026-MLIntern-Repro` bundling:
   - Your single-command reproduction driver (`reproduce.py` / `modal_app.py`) + pinned `requirements.txt` / `uv.lock` / `Dockerfile`
   - Complete stdout/stderr logs including failed attempts (`logs/`)
   - Pre-registered `READOUT_RULES.md`, Parquet/JSON result artifacts, `<3s` `prove_*.py` verification script, embedded Trackio charts, and human-written `Verdict` + `Main Takeaway`
   - At least ONE high-craft build entry (ideally **2 complementary entries**: e.g., a `gr.Workflow` / interactive explainer Space using `hf_oauth: true` Inference Providers, OR a Harbor + OpenEnv RL dataset + post-trained LoRA model).

### End-to-End 7-Phase Execution Checklist
1. **Setup & Credits (Hour 0):**
   - Redeem all 4 credit emails; **add credit card to Modal** immediately and verify 1-GPU smoke (`modal run` -> `nvidia-smi`).
   - Run `hf auth login`, `hf skills add --global`, enable tools at `https://huggingface.co/settings/mcp`, create a staging **private** Storage Bucket (`hf buckets create wip-ckpt --private`), and verify `MARITIME_API_KEY` + Lor portal access.
2. **Claim Lock & Baseline Audit (Hours 1-4):**
   - Pick a paper from `Neurips-2026-MLIntern-Repro/papers` with clear open code/data; define exact quantitative falsification criteria in `READOUT_RULES.md` **before running experiments**.
   - Launch ML Intern (`?mode=ml-intern&prompt=...`) or local agent to pull upstream repo pinned to an exact commit hash and audit code lines for bugs (layer mismatches, leakage, dead normalization, wrong seeds).
3. **1-Seed Micro-Smoke & Cost Projection (`< $1`, Hours 4-8):**
   - Bake dataset download inside Modal `.run_function` (or HF Job). Run `--smoke` on small epochs/chunks; confirm loss decreases, `volume.commit()` persists, and compute dollar + wall-clock projection fits cleanly inside `$100` Modal credits.
4. **Full Multi-Seed Scaled Execution (Hours 8-36):**
   - Dispatch inside a Modal orchestrator function (`max_containers=10` on Starter, L4/A10/A10G; or Spindle multi-LoRA for LLM ablations) writing JSONs + Trackio DB to `modal.Volume(v2)` (never hammer HF Hub API from parallel containers).
   - Once complete, run one sequential `sync_to_hub()` `upload_folder` commit + Trackio sync.
5. **Independent Cross-Cluster Check on Lor (`~$1-$2`, Hours 36-44):**
   - Launch an un-forked **Lor** subagent on `1x L4` to re-run upstream vs your fixed code on real samples and re-audit your stats Parquet (`lor_verification_report.md`). If verdict flips to **FALSIFIED**, write a standalone `<3s` `prove_falsification.py` proving the exact defect type!
6. **Build Category Deliverable (Hours 44-72):**
   - *Path A (Best RL Env / `$1k Maritime`):* Package Harbor + OpenEnv dataset (`rl-environment`, `harbor`/`openenv`), prove `oracle=1.0` & `nop/probe=0.0`, deploy to Maritime (`internet=none`), benchmark `gpt-5-mini`/`gpt-5.4` via Maritime LLM, and GRPO/RFT post-train a Qwen model on HF Jobs (`a100-large`) reporting held-out lift & anti-hacking tests.
   - *Path B (`gr.Workflow` / Explainer / Open Artifact / Modal `$1k-$5k`):* Ship `gr.Workflow` (`workflow.json` + Inference Providers `hf_oauth: true`) or interactive paper-defect explorer + clean Parquet/LoRA dataset/model card.
7. **PII Scrub, Public Flip, Dry-Run, & Submit (Before Dec 13, 23:59 AoE):**
   - Export agent traces (`hf-chat-traces` / `lor session inspect` + `scrub.py`) -> strip tokens (`hf_`, `mk_`, `mllm_`, API keys), local home directories (`~`), emails, hostnames, and workspace/pod IDs -> verify clean with grep/scanner.
   - Flip trace dataset, artifacts, models, and main Space to **public** (double-check ML Intern's default-private trace dataset!), verify Modal `modal_app.py --smoke` runs *without* owner secrets (`USE_HF_SECRET` unset), write a genuine **human-authored takeaway & why-built story**, and submit via the Dec 5 Gradio/MCP form cleanly ahead of the deadline.

---

## Key takeaways for winning
- **Never skip a build category (`"No build entry, no award"`):** Even the `$5,000 Best Reproduction on Modal` and `Community choice` awards require submitting at least one of the 5 build categories; pair every Modal reproduction with an Open Artifact, `gr.Workflow`, Explainer, Falsification script, or Harbor+OpenEnv RL environment.
- **Verify Modal billing (card on file) before writing Modal code:** Missing a payment method fails before starting a single GPU container (`InvalidError`), disqualifying otherwise great runs from the `$5,000` Modal prize (`lr-matters-lora-repro`).
- **Stand out to Modal judges (`$5,000`) via Spindle/Dojo + self-contained judge-safe scripts:** Showcase compute efficiency per dollar (Spindle multi-LoRA for `8-10x` cheaper sweeps), bake datasets into `.run_function`, run orchestration inside an `@app.function` (never local laptop `.starmap` that dies on DNS/sleep), keep `modal.Secret` optional (`USE_HF_SECRET=1`), and flush Volume results in one sequential `upload_folder` commit.
- **Stand out to Mirendil judges (`$1,000` Best Falsification) via controlled attribution + independent Lor verification:** Pre-register criteria (`READOUT_RULES.md`), build matched causal controls isolating upstream code bugs vs paper claims, ship a `<3s` CPU proof script, and pay `~$0.85` on a `1x L4` in Lor (fresh un-forked agent, not blindly `$4/GPU-hr` whole `8x H100` nodes) to independently audit your findings.
- **Stand out to Maritime judges (`$1,000` Best RL Env) with dual Harbor + OpenEnv + sealed Maritime proof:** Include adversarial `probe`/`cheat`/`nop` baselines scoring `0.0`, deploy `registry.hf.space` with `"network": {"internet": {"mode": "none"}}` on Maritime, benchmark agents with Maritime LLM (`$50` grant), and publish a post-trained Hub model with held-out lift & anti-reward-hacking evidence.
- **Avoid automatic trace-privacy & PII disqualifications:** ML Intern's `"Publish Trace"` creates **private** datasets by default (and doesn't scrub PII), while `lor session inspect` dumps raw system paths/IDs/emails - always run a dedicated PII/token regex scrubber (`scrub.py`), verify trace datasets are explicitly **public**, save *failed* run logs too, and write your **final takeaway and `"Why I built this"` completely in your own human words**.
