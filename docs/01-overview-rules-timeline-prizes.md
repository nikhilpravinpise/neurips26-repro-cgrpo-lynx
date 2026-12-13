# NeurIPS 2026 ML Intern Reproduction Hackathon: Overview, Rules, Timeline, and Prizes

Research snapshot date: 2026-12-05 (07:52 UTC / 13:15 IST). All facts are sourced from the Hugging Face Hub API, official repository files, Hugging Face blog posts, GitHub repositories, YouTube office-hours livestreams, Discord invite metadata, and sponsor pages. Inferred items are marked `[INFERRED]` and unavailable/undetermined items are marked `[UNVERIFIED]`.

---

## 1. Quick Overview

- **Event Name:** Reproduce with ML Intern: NeurIPS 2026 Papers / NeurIPS 2026 ML Intern Reproductions ([Org Page](https://huggingface.co/Neurips-2026-MLIntern-Repro))
- **Hosts:** Gradio and Hugging Face (`@Gradio`, `@huggingface`, `@ysharma`, `@abidlabs`, `@nielsr`) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md), [README commits](https://huggingface.co/api/spaces/Neurips-2026-MLIntern-Repro/README/commits/main))
- **Sponsors:**
  - **Main Sponsor:** Modal ([modal.com](https://modal.com))
  - **Sponsors:** Maritime ([maritime.sh](https://maritime.sh)) and Mirendil ([mirendil.com](https://mirendil.com))
- **Dates:** November 30 - December 13, 2026 (registration closed November 29, 2026; live as of December 5, 2026) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
- **Submission Deadline:** December 13, 2026, 23:59 Anywhere on Earth (AoE, UTC-12) = December 14, 2026, 11:59 UTC / 17:29 IST ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
- **Paper Limit:** Up to 5 papers per person (applies to each team member) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
- **Team Size:** Solo or teams of up to 5 members ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
- **Total Prize Pool:** Over $11,000 in credits across 7 award categories ($11,000 sum across listed awards: $5,000 Modal + 4 x $1,000 Modal + $1,000 Maritime LLM + $1,000 Mirendil Lor) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
- **Participant Credits:** Up to $370 in credits per early eligible participant ($100 Modal + up to $200 Mirendil Lor + $50 Maritime LLM + $20 Hugging Face) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md))
- **Scale as of 2026-12-05 (07:45 UTC):** Over 2,500 org members (500 visible in truncated `/members` API page; Yuvi reported >2,500 members on Dec 2), 110 public Spaces, 72 public Datasets, 14 public Models, and 6 visible Storage Buckets ([HF Spaces API](https://huggingface.co/api/spaces?author=Neurips-2026-MLIntern-Repro&full=true&limit=1000), [HF Datasets API](https://huggingface.co/api/datasets?author=Neurips-2026-MLIntern-Repro&full=true&limit=1000), [HF Models API](https://huggingface.co/api/models?author=Neurips-2026-MLIntern-Repro&full=true&limit=1000), [Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8))
- **Separate from MLRC 2026:** Note that NeurIPS 2026 also hosts an official conference track, the Machine Learning Reproducibility Challenge (MLRC 2026, 16 accepted TMLR papers), which is an independent academic track and not this Hugging Face hackathon ([reproml.org](https://reproml.org/), [NeurIPS Blog](https://blog.neurips.cc/2026/11/04/mlrc-2026-announcing-the-accepted-papers/)).

---

## 2. Hackathon Goal & Background

### Official Goal
> "The goal of the hackathon is to do real AI research on Hugging Face infrastructure: your agent runs the experiments, keeps track of them, and publishes what it makes, all on the Hub." - [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L239)

> "Pick a NeurIPS 2026 paper and reproduce its main result with ML Intern. Share your code, logs and verdict so anyone can check your work. Then enter at least one build category: you need one to compete for any award." - [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L154)

> "We will publish the claim list, all submissions, award entries, agent traces and verdicts as open datasets on the Hub. Anyone will be able to see which NeurIPS 2026 results were reproduced." - [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L358)

### Broader Context (Predecessor ICML 2026 Challenge)
In July-August 2026 (July 15 - August 2, 2026), Hugging Face and alphaXiv ran the **ICML 2026 Open Reproductions** hackathon, where 1,221 community members published 6,816 Trackio logbooks across 2,226 ICML papers (34% of the conference), launching 2,962 HF Jobs and 274 agent-trace datasets, and finding that 51% had at least one verified claim while 23% had at least one falsified or contested claim ([ICML 2026 Open Reproductions blog](https://huggingface.co/blog/icml-2026-open-reproductions)). The NeurIPS 2026 ML Intern Repro hackathon builds directly on that format, adding ML Intern integration, mandatory open build artifacts (RL environments, `gr.Workflow` apps, explainers, falsifications, open artifacts), and sponsor compute/tooling ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md), [ICML 2026 blog](https://huggingface.co/blog/icml-2026-open-reproductions)).

---

## 3. What "ML Intern" Is

- **Current Product:** **ML Intern** is an experimental autonomous ML research agent mode built into **HuggingChat** at [`https://huggingface.co/chat/?mode=ml-intern`](https://huggingface.co/chat/?mode=ml-intern) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L171), [Chat UI ML Intern Docs](https://github.com/huggingface/chat-ui/blob/main/docs/source/ml-intern/getting-started.md)).
- **Code History:** The earlier standalone repo [`huggingface/ml-intern`](https://github.com/huggingface/ml-intern) (10,763 stars) and Docker Space [`smolagents/ml-intern`](https://huggingface.co/spaces/smolagents/ml-intern) are now archived/retired; the codebase moved into [`huggingface/chat-ui`](https://github.com/huggingface/chat-ui) ([GitHub `huggingface/ml-intern`](https://github.com/huggingface/ml-intern), [`smolagents/ml-intern` README](https://huggingface.co/spaces/smolagents/ml-intern/raw/main/README.md)).
- **Capabilities & Architecture:**
  - Powered by the **Hugging Face MCP Server** (`https://huggingface.co/settings/mcp`); users should enable all MCP tools for best results ([Chat UI ML Intern Docs](https://github.com/huggingface/chat-ui/blob/main/docs/source/ml-intern/getting-started.md), [`MlInternOnboardingModal.svelte`](https://github.com/huggingface/chat-ui/blob/main/src/lib/components/chat/MlInternOnboardingModal.svelte)).
  - Reads arXiv/HF papers, searches datasets/models, writes code, launches **Hugging Face Jobs** and sandboxes, trains/evaluates models, and pushes artifacts to the Hub ([Chat UI ML Intern Docs](https://github.com/huggingface/chat-ui/blob/main/docs/source/ml-intern/getting-started.md)).
  - **Budget Control:** Every ML Intern conversation begins with a **$0 compute budget**; users click the budget bar to raise the cap. Each Job reserves worst-case cost (`hardware_price * timeout`) and settles to actual usage ([Chat UI ML Intern Docs](https://github.com/huggingface/chat-ui/blob/main/docs/source/ml-intern/getting-started.md), [Building with ML Intern blog](https://huggingface.co/blog/building-with-ml-intern)). Chat LLM inference bills separately via Inference Providers; org billing can be selected in HuggingChat `Settings -> Application -> Billing`, though repos/Spaces created by ML Intern go under the user's personal account ([Chat UI ML Intern Docs](https://github.com/huggingface/chat-ui/blob/main/docs/source/ml-intern/getting-started.md)).
  - **Live Monitoring & Side Panels:** Displays a **Resources** panel (Jobs, sandboxes, repos/Spaces, scripts, generated plots/images), opens a live **Trackio** metrics side panel when logging with Trackio, and auto-deploys **`gr.Workflow`** Spaces when asked to compare models or chain outputs ([Chat UI ML Intern Docs](https://github.com/huggingface/chat-ui/blob/main/docs/source/ml-intern/getting-started.md)).
  - **Publish Trace Button:** ML Intern includes a trace publishing feature backed by [`traceToHub.ts`](https://github.com/huggingface/chat-ui/blob/main/src/lib/server/traceToHub.ts), which uploads `.jsonl` files in the Hub's [Session Traces Format](https://huggingface.co/docs/hub/session-traces-format) with YAML frontmatter `viewer_mode: traces` and tags `agent-traces`, `format:agent-traces`, `traces`, enabling the Hub's Agent Trace Viewer ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L274), [`traceToHub.ts`](https://github.com/huggingface/chat-ui/blob/main/src/lib/server/traceToHub.ts)).
- **Must You Use ML Intern?** No. While ML Intern is the main focus of the hackathon, **"Claude Code, Codex, Cursor, Lor and others are welcome if you follow the same public upload rules"** ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L286)).
- **Recommended Agent Setup (`hf` CLI + Skills):**
  - Install the Hugging Face CLI and run `hf skills add --global` (skills repo: [`huggingface/skills`](https://github.com/huggingface/skills), including `hf-cli`, `huggingface-papers`, `huggingface-trackio`, `huggingface-datasets`, `huggingface-spaces`, `huggingface-gradio`, `trl-training`) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L240), [HF CLI for Agents](https://huggingface.co/docs/hub/agents-cli)).
  - For ML Intern prompting tips from organizers (`ysharma` & `abidlabs`), see [Building with ML Intern](https://huggingface.co/blog/building-with-ml-intern) and [`yvrjsharma/ml-intern-prompts`](https://github.com/yvrjsharma/ml-intern-prompts) (specify exact pieces, add a "Verified facts, do not re-derive" section, request a baseline before training, require a small smoke test first, specify evaluation & deliverables, and state a hard dollar cap).

---

## 4. The Claim List & Paper Selection

- **Papers Space:** [`https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers)
  - Contains **2,075 unique NeurIPS 2026 papers** with released code or model weights, each paired with one central claim (table or figure) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L255), [`papers/index.html`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/raw/main/index.html)).
  - Exact area breakdown verified in `papers/index.html` (`INDEX` = 1,750 papers + `EXTRA` = 325 papers without cropped figure images, 0 overlap, including 3 hand-written entries in `tasks.json`):
    - **General:** 1,042 (876 main + 166 extra)
    - **Vision:** 458 (393 main + 65 extra)
    - **Other:** 335 (280 main + 55 extra)
    - **Language:** 114 (98 main + 16 extra)
    - **Video:** 98 (80 main + 18 extra)
    - **Audio:** 28 (23 main + 5 extra)
  - Sourced from [`AdithyaSK/paper2env-claim-atlas`](https://huggingface.co/spaces/AdithyaSK/paper2env-claim-atlas) (4,000 reviewed briefs across 2,208 papers) and [`ai-conferences/NeurIPS2026`](https://huggingface.co/datasets/ai-conferences/NeurIPS2026) ([`papers` Space README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/raw/main/README.md), [`papers` Dataset README](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/papers/raw/main/README.md)).
  - Clicking **Open in ML Intern** opens `https://huggingface.co/chat/?mode=ml-intern&prompt=...` pre-filled with the paper title, arXiv URL, claim, source, task description, details, and 4-step reproduction instructions ([`papers/index.html`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/raw/main/index.html)).
- **Papers Dataset:** [`https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/papers`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/papers) holds 1,046 first-batch papers (hidden on the current Space view via `HIDE_FIRST_BATCH = true`; 1,000 overlap with the 2,075 Space papers) with `presentation`, `track`, `difficulty`, `background`, `method`, `openreview_id`, and `falsification_criterion` ([`papers` Dataset README](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/papers/raw/main/README.md), [`gitgithan/neurips2026-repro-map` README](https://github.com/gitgithan/neurips2026-repro-map/blob/main/README.md)).
- **Companion Discovery Map:** [`Neurips-2026-MLIntern-Repro/neurips2026-repro-map`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips2026-repro-map) (mirrored from [`gitgithan/neurips2026-repro-map`](https://github.com/gitgithan/neurips2026-repro-map), dataset [`gitgithan/neurips2026-repro-map-evidence`](https://huggingface.co/datasets/gitgithan/neurips2026-repro-map-evidence)) indexes all 2,075 papers with GitHub links, hardware sentences, friction/blocker scans, and an "Ask ML Intern" button.
- **No Paper Claiming Lock:** Earlier versions had a placeholder "Claim this paper" button, which was removed when the task-paper catalog launched on Nov 30. Multiple participants/teams can work on the same paper ([`README` Discussion #6](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/6), [`papers` Discussion #2](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/discussions/2)).
- **Rule Conflict on Off-List Papers:**
  - **Org Card v20 (written Dec 4):** *"Up to 5 papers per person, all from the claim list."* ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L284))
  - **Office Hours (Dec 2 & Dec 3, spoken by `@ysharma`):** Stated participants *"can pick one of those papers and that central claim or you can pick something from the outside as well"* provided it is a NeurIPS 2026 paper and you reproduce its central claim ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8), [Mirendil Office Hours](https://www.youtube.com/live/2Dn7iRX1S5U)).
  - `[INFERRED]` Because Org Card v20 was revised on Dec 4 specifically for submission rules (and v9 explicitly noted *"FAQ on off-list papers removed"* in the HTML comment), assume the Dec 5 submission form validates against the 2,075-paper claim list and prioritize papers from `Neurips-2026-MLIntern-Repro/papers`.

---

## 5. Rules, Eligibility, and Team Size

### Official Rules (Exact Quotes from Org Card v20)
From [`Neurips-2026-MLIntern-Repro/README`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L280-L295) (4 Dec 2026):
1. **Paper Cap & Source:** *"Up to 5 papers per person, all from the claim list."*
2. **Mandatory Build Entry:** *"At least one build entry. To compete for any award, enter at least one of the five build categories. The submission form does not accept a submission without one."*
   - Callout: *"No build entry, no award. A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category."* ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L203))
3. **Allowed Agents:** *"Any AI agent is allowed. ML Intern is the main focus of the hackathon. Claude Code, Codex, Cursor, Lor and others are welcome if you follow the same public upload rules."*
4. **Public Hub Requirement:** *"Everything is public: code, environment, results, logs and agent trace."*
   - Banner callout: *"Everything must be public on the Hugging Face Hub for your submission to be eligible: code, environment, results, logs and agent trace. Before you publish, scrub personal data (PII), tokens, API keys and any other private information."* ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L152))
5. **Scale Honesty:** *"Be honest about scale. If you trained for fewer steps or used less data than the paper, say so."*
6. **Human-Written Takeaway & README Sections:** *"Write the takeaway yourself. The submission form asks for the main takeaway of your reproduction in your own words. Answers that are clearly written by an agent are disqualified."* (Also required for Workflow app and Explainer READMEs: *"a section written by you"*.) ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L217-L218), [L289](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L289))
7. **Falsification Proof:** *"Falsified claims need proof: a script that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code)."*
8. **PII & Secret Scrubbing:** *"Remove personal data from your logs and trace before you publish them. You are responsible for what you publish. The submission form flags keys, tokens, email addresses and home folders it finds in your Space."*
9. **Deadline Lock:** *"Changes after the deadline do not count. The deadline is Dec 13, 23:59 Anywhere on Earth. We judge your Space as it was at your last submission."*
10. **Teams & Legal Terms:** *"Teams: work solo or in a team of up to 5. One person submits each Space and lists the teammates in the form. The 5-paper limit applies to each team member. · Terms: the Hugging Face Terms of Service apply; hackathon terms and conditions Work in progress"*
    - Additional terms linked in footer: [HF Terms of Service](https://huggingface.co/terms-of-service), [HF Code of Conduct](https://huggingface.co/code-of-conduct), and [HF Content Policy](https://huggingface.co/content-policy). Open-source licensing applies to all submissions (*"All submissions are public and open-sourced, and may be used to build open datasets and benchmarks."*).

### Eligibility & Team Details
- **Registration:** Closed on **November 29, 2026** (*"No. Registration closed on Nov 29, the day before the start."*). The earlier registration Space `https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/registration` now returns HTTP 401 (closed/private).
- **Participant & Credit Eligibility:**
  > "Eligible participants: participant credits (from Hugging Face, Modal, Maritime and Mirendil) go only to real people who registered with their own, genuine Hugging Face account. Bot accounts, spam accounts, and duplicate or throwaway accounts created to collect credits are not eligible and will be removed from the count. The organisers decide eligibility and may review accounts before sending credits." - [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L379)
- **Team Requirements:**
  - Solo or teams of 1-5 members (changed from 2-5 in v9 to solo or up to 5 in v13; confirmed in [`README` Discussion #5](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/5)).
  - Per `@ysharma` in Discussion #5 (Nov 18): all team members must have separately registered and joined the `Neurips-2026-MLIntern-Repro` org, and all team members' HF usernames should be listed in the README of your submissions (Space, dataset, RL env, etc.) as well as in the submission form ([Discussion #5](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/5), [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L293)).
  - Per Org Card v20: one person submits each Space and lists teammates in the form; the 5-paper limit applies to each team member (so a team of 5 could `[INFERRED]` submit 5 papers per member if divided across member submissions, or up to 5 per individual account).
  - Prompting rule from office hours: include the paper's **arXiv ID** in the agent prompt ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8), [Mirendil Office Hours](https://www.youtube.com/live/2Dn7iRX1S5U)).

---

## 6. What Counts as a Valid Submission & Required Artifacts

### Step One: Mandatory Base Reproduction (One Public Space Per Paper)
Every entry must first reproduce (or attempt to reproduce) the paper's central claim and issue one of three verdicts: **`verified`**, **`falsified`**, or **`inconclusive`** ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L196)).

| Required Item | Official Definition ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L267-L275)) | Practical Notes |
|---|---|---|
| **Code** | *"One script that runs the experiment from start to finish."* | Include clear run instructions and pin upstream commit SHAs if using author code. |
| **Environment** | *"The exact software versions you used (for example `requirements.txt`, `uv.lock` or a Dockerfile)."* | Pin exact package versions / container digests. |
| **Results** | *"The number the paper reports and the number you got."* | Report side-by-side table, seeds/spread, and scale differences if scaled down. |
| **Logs** | *"The full output of each run, including runs that failed."* | Keep stdout/stderr logs in the Space or linked dataset. |
| **Verdict** | *"Verified, falsified or inconclusive, with a short reason."* | State explicitly in README/Space and in the submission form. |
| **Agent trace** | *"The log of your AI agent session, saved to a Hub dataset. ML Intern has a 'Publish Trace' button for this."* | Supported natively for ML Intern, Claude Code, Codex, Pi, Hermes Agent, Factory Droid ([Trace Viewer changelog](https://huggingface.co/changelog/agent-trace-viewer)). Note: Discussion #10 asks whether a factual trace summary is acceptable for platforms like ChatGPT Dot that lack raw export; organizers have not answered yet (`[UNVERIFIED]`) ([Discussion #10](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/10)). |

### Step Two: Mandatory Build Category Artifacts ("What Each Entry Needs")
Every submission **must** enter at least one of the five build categories below (each entry must build on a paper you reproduced). Entering any build category also makes you eligible for **Community choice**, and ticking *"The experiments ran on Modal"* enters **Best Reproduction on Modal** ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L214-L222)):

| Category | Required Artifacts & Official Rules ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L214-L222)) | Official Example(s) |
|---|---|---|
| **RL environment** | Turn a key skill from the paper (e.g., algorithm, kernel, estimator) into an automatically scored agent task.<br>1. **Public Hub dataset** in **Harbor** or **OpenEnv** format, tagged `rl-environment` plus `harbor` or `openenv`, with task prompt, environment (e.g., Dockerfile), and verifier computing the reward.<br>2. **Public Hub model** post-trained on the environment (GRPO or another RL/fine-tuning method); model card must show **base vs. trained reward on held-out tasks** and **how you checked for reward hacking**. | Harbor example: [`neurips26-rl-env-faq-2601.20251`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251) + model [`neurips26-rl-env-faq-rl-qwen3-8b`](https://huggingface.co/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-rl-qwen3-8b) (note: model card mentions private storage in early testing; submissions must be public!).<br>OpenEnv example: [`neurips26-rl-env-flashkmeans-2603.09229`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-flashkmeans-2603.09229) + [`neurips26-rl-env-flashkmeans-rl-qwen3-14b`](https://huggingface.co/Neurips-2026-MLIntern-Repro/neurips26-rl-env-flashkmeans-rl-qwen3-14b). |
| **Workflow app** | A **public `gr.Workflow` Space** with **pinned requirements** that runs the paper's method side by side with earlier work on the same input, or connects it to another model to make something new. Judged mostly on **creativity and design of the pipeline**, less on UI. The README must include a **section written by you** on why you built this workflow and why it helps the ML community. | [`neurips26-workflow-video-dubber`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber) (also see participant example [`neurips26-workflow-app-icrl-2605.05755`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-app-icrl-2605.05755)). |
| **Explainer** | A **public, interactive, single-page Space** (Gradio or static HTML) that **fits on about one screen** and explains a concept from the paper that you found confusing, for a general technical audience (e.g., CS undergrad). Judged on UX and how well it explains. The README must include a **section written by you** on why you chose this concept, what was confusing about it, and how your Space explains it. | [`neurips26-explainer-razer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-razer) ("The Wasted Zero"). |
| **Falsification** | A reproduction with a **`falsified`** verdict, the **script in your Space** that shows the problem, and **what kind of problem it is** (e.g., an error in the paper or a bug in the official code). | Observed org examples: [`repro-2512.12602-efla`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2512.12602-efla), [`neurips26-falsify-adaftpl-2606.02948`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-falsify-adaftpl-2606.02948). |
| **Open artifact** | A link to the **model, dataset, or tool** that came out of your reproduction, **public on the Hub**, with a **card that explains it**. | Observed org example: [`tgpo-modal-open-artifact`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/tgpo-modal-open-artifact). |
| **Best Reproduction on Modal** | Tick **"The experiments ran on Modal"** in the submission form, AND enter **at least one of the five build categories** above. Code, logs, results, and trace still go on the Hub. | Observed org example: [`tgpo-modal-open-artifact`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/tgpo-modal-open-artifact), [`repro-2602.04896-steering-externalities`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2602.04896-steering-externalities). |
| **Community choice** | Automatic for every participant with a reproduction and at least one build entry. | Evaluated via community likes ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8), [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L211)). |

### Optional / Ecosystem Artifacts (Trackio Dashboards & Blog Posts)
- **Trackio Dashboards:** Featured in the "Your research stack" section of the Org Card and ML Intern's live panel, though **not** listed as a strict requirement in the v20 "What to submit" table. As of Dec 5, 15 of 110 org Spaces are Trackio dashboards (e.g., [`neurips26-repro-trackio`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-trackio), [`fisher-r1-trackio`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/fisher-r1-trackio)) backed by Hub Storage Buckets. Note: in [`huggingface-trackio`](https://github.com/huggingface/skills/blob/main/skills/huggingface-trackio/SKILL.md), `trackio.init(space_id=...)` creates a public Gradio Space by default.
- **Blog Posts:** Not required, though community HF blog articles linked to the org are supported (1 observed: [The Weight-Space Programming Illusion](https://huggingface.co/blog/Neurips-2026-MLIntern-Repro/the-weight-space-programming-illusion-gradient-fre)).

---

## 7. Submission Process & Observed Naming Conventions

### Official Submission Process (Org Card v20, Dec 4)
- **Where to Host Repos:** Many participants publish Spaces, datasets, and models directly under the `Neurips-2026-MLIntern-Repro` organization (110 Spaces, 72 Datasets, 14 Models so far), while others host under their personal namespace (`<username>/...`, e.g., `ScAGI/...`, `Alaaeldin/...`, `olaphlol/...`) and link via the form.
- **Submission Form (Gradio App + MCP Server):**
  - Status as of 2026-12-05 (07:52 UTC): Marked **"Opens Dec 5"** in Org Card v20; no public `submit` or `submission` Space exists under `Neurips-2026-MLIntern-Repro` yet (`HTTP 401` on `/api/spaces/Neurips-2026-MLIntern-Repro/submit` and `/submission`).
  - **Fields required by the v20 form** ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L276), [L291](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L291)):
    1. Your public Space URL/ID and the paper's arXiv ID
    2. Your verdict (`verified`, `falsified`, or `inconclusive`)
    3. **The main takeaway in your own words** (agent-written takeaways are disqualified)
    4. The AI agent you used
    5. Whether your experiments ran on Modal
    6. Link to your public agent trace dataset on the Hub
    7. Your award categories (at least one of the 5 build categories) with links to your entries
    8. Your teammates (if working in a team)
  - **Automated Checks:** The form displays an automated checklist (intended as a guide - *"it reads your files automatically, so it can miss things. Judges look at your Space itself"*) and **scans your Space for keys, tokens, email addresses, and home folders** ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L277), [L291](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L291)).
  - **MCP Support:** *"AI agents can submit through the same form, because it is also an MCP server."* ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L276))
  - **Edits/Resubmissions:** Allowed as many times as you like until December 13, 23:59 AoE ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L232), [L369](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L369)).

### Note on the Earlier Oct 26 Draft Prototype (`ysharma/neurips26-repro-submit`)
An earlier public draft Space [`ysharma/neurips26-repro-submit`](https://huggingface.co/spaces/ysharma/neurips26-repro-submit) (last modified 2026-10-26) implements an Oct 20 draft spec (`schema: neurips26-repro/v1`, `submission.yaml`, `claims/<claim>/run.sh`, 3-seed `results.json`, `env/Dockerfile`, `data/fetch.sh`, and MCP tools `list_claims`, `create_space`, `validate`, `submit`, `status`, `withdraw`). In **Org Card v20 (Dec 4)**, the organizers explicitly removed the *"stale 'folder layout / starter template' callout and the old form questions"* ([Org Card v20 HTML comment](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L12)). Wait for the official Dec 5 form link rather than submitting to the Oct 26 prototype (`LEDGER_REPO` in the Oct 26 Space defaults to `ysharma/neurips26-repro-submissions` and runs in dry-run mode without `HF_TOKEN`), though using the clean layout (`README.md` + `env/` + `claims/` or `run_all.py` + `logs/` + `results.json`) remains strong engineering practice as seen in [`repro-2512.12602-efla`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2512.12602-efla).

### Observed Naming Conventions & Tags Across the 196 Public Org Repos
Analysis of all 110 Spaces, 72 Datasets, and 14 Models under `Neurips-2026-MLIntern-Repro` (plus external participant Spaces):

| Artifact Type | Observed Naming Patterns (Count in Org) | Representative Examples |
|---|---|---|
| **Base Reproduction Spaces** | `repro-<arxivid>-<slug>` (27)<br>`neurips26-repro-<arxivid>` (8)<br>`neurips26-repro-<slug>` (6)<br>Custom `<paper>-repro` / `<slug>` (35) | `repro-2512.12602-efla`, `repro-2601.12654-shap-multiplicity`<br>`neurips26-repro-2605.05755`<br>`neurips26-repro-razer`<br>`fisher-r1-reproduction`, `stereotales-table7` |
| **RL Environment Datasets & Models** | `neurips26-rl-env-<name>-<arxivid>` (8 datasets)<br>`neurips26-rl-env-<name>-rl-<model>` (5 models)<br>`rl-env-<arxivid>-<slug>` (2 spaces) | `neurips26-rl-env-faq-2601.20251` + `neurips26-rl-env-faq-rl-qwen3-8b`<br>`neurips26-rl-env-flashkmeans-2603.09229` + `neurips26-rl-env-flashkmeans-rl-qwen3-14b`<br>`rl-env-2611.11712-optimal-ips` |
| **Workflow Spaces** | `neurips26-workflow-<slug>` (4)<br>`workflow-<arxivid>-<slug>` (2) | `neurips26-workflow-video-dubber`, `neurips26-workflow-app-icrl-2605.05755`<br>`workflow-2604.13081-sos-vs-burstiness` |
| **Explainer Spaces** | `neurips26-explainer-<slug>` (4)<br>`explainer-<arxivid>-<slug>` (2) | `neurips26-explainer-razer`, `neurips26-explainer-leia-2605.28368`<br>`explainer-2601.12654-shap-multiplicity` |
| **Falsification Spaces** | `neurips26-falsify-<slug>` (2)<br>`falsify-<arxivid>-<slug>` (1) | `neurips26-falsify-adaftpl-2606.02948`, `neurips26-falsify-explorer-2605.27946`<br>`falsify-2605.07119-classification-fields` |
| **Trackio Spaces** | `*-trackio` / `neurips26-*-trackio` (15 total) | `neurips26-repro-trackio`, `fisher-r1-trackio`, `ta-dqn-trackio` |
| **Agent Trace Datasets** | `trace-<arxivid>-<slug>` (7)<br>`*-trace` / `*-traces` / `agent-trace-*` (13) | `trace-2512.12602-efla-fig1`, `trace-2611.13324-robust-fm-table1`, `trace-2602.05902-coreq`<br>`fire-2604.13491-agent-trace`, `neurips26-fairsplit-trace` |

- **Space SDK Distribution (110 org Spaces):** `static` (55), `gradio` (49), `docker` (6).
- **Commonly Observed Hub Tags:**
  - Spaces: `neurips2026-repro`, `paper-<arxivid>`, `ml-intern`, `neurips-2026`, `reproducibility`, `trackio`, `rl-environment`, `openenv`, `harbor`, `gradio-workflow`, `explainer`, `falsification`, `modal`
  - Datasets: `agent-trace` / `agent-traces`, `format:agent-traces`, `traces`, `arxiv:<arxivid>`, `paper-<arxivid>`, `rl-environment`, `harbor`, `openenv`, `reproducibility`, `neurips-2026`
  - Mandatory tags in Org Card v20 for RL environments: `rl-environment` plus `harbor` or `openenv` ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L216)).

---

## 8. Award Categories & Prizes

From [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L204-L212) and [Prizes Table](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L309-L323):

| Category | Type | Prize Amount & Currency | Sponsor | Notes / Validity |
|---|---|---|---|---|
| **Best Reproduction on Modal** | Special / Infra Award (requires Modal runs + >=1 build entry) | **$5,000 in Modal credits** | Modal | Judged with Modal team; code/logs/results/trace still go on Hub. |
| **Best RL environment** | Build Category 1 | **$1,000 in LLM credits on Maritime** | Maritime | Valid for 1 year; judged with the Maritime team. |
| **Best workflow app** | Build Category 2 | **$1,000 in Modal credits** | Modal | Must use `gr.Workflow` with pinned requirements. |
| **Best explainer** | Build Category 3 | **$1,000 in Modal credits** | Modal | Single-page interactive Space (~1 screen). |
| **Best falsification** | Build Category 4 | **$1,000 in Lor credits from Mirendil** | Mirendil | Judged with the Mirendil team; Org Card v20 states 1-month validity for Lor credits, though Ayush noted on Dec 3 livestream they are *"potentially revising that"* ([Mirendil Office Hours](https://www.youtube.com/live/2Dn7iRX1S5U)). |
| **Open artifact** | Build Category 5 | **$1,000 in Modal credits** | Modal | Public model, dataset, or tool with explanatory card. |
| **Community choice** | Community Award (requires reproduction + >=1 build entry) | **$1,000 in Modal credits** | Modal | Based on community likes ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8)). |

- **Total Prize Value:** **$11,000** sum across the 7 awards (Org Card states *"Over $11,000 in prizes"* / *"$11,000+ in credits across 7 awards"*).
- **Eligibility Rule Reminder:** You can enter as many build categories as you like, and you **must** enter at least one of the 5 build categories to compete for **any** award (including Best Reproduction on Modal and Community choice).

---

## 9. Judging Criteria, Weights & Judges

### Official Judging Framework (Org Card v20)
From [`Neurips-2026-MLIntern-Repro/README`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L297-L307):
- **Numbers:** *"we re-run your code and compare the result with the number in the paper."*
- **Figures and plots:** *"scored with a rubric, by AI judges and then by people. TBD"*
- **Award categories:** *"each category is judged separately, against what the entry needs (see What each entry needs under Award categories)."*
- **Leaderboard:** *"a live leaderboard will show submissions as they come in TBD"*
- **Numeric Weights:** *"Full judging criteria: TBD"* - Exact percentage weights and rubric point breakdowns are **`[UNVERIFIED]` / TBD** as of 2026-12-05.

### Judges
- **General / Build Categories:** Organizers at Hugging Face & Gradio (`@ysharma`, `@abidlabs`, `@nielsr` observed committing/moderating) plus AI judges and human reviewers ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L302), [README commits](https://huggingface.co/api/spaces/Neurips-2026-MLIntern-Repro/README/commits/main)).
- **Best Reproduction on Modal:** Judged with the **Modal team** (Kailash / Modal engineering & devrel) ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8)).
- **Best RL environment:** *"judged with the Maritime team"* ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L315)).
- **Best falsification:** *"judged with the Mirendil team"* ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L318)).
- **Community choice:** Community votes / likes on Spaces ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8), [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L211)).

### Sponsor Judging Insights from Office Hours
- **Modal (Kailash, Dec 2):** Highlighted **compute efficiency on a fixed budget** - *"what is the most in your training reproduction that you can do with that fixed budget"* - specifically calling out **Spindle** (open-source Tinker-compatible post-training server on Modal supporting multi-LoRA packing for 8-10x cheaper parallel ablations), **Modal Dojo**, and Modal autoscaling ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8)).
- **Mirendil (Nathan / Nati, Dec 3):** Stated Best Falsification is **not** judged by a fixed numeric tolerance (e.g., 0.37 vs 0.39) or nitpicky technicalities; judges look for *"a really interesting and meaningful falsification... something informative and interesting"* where *"the message they should take is different than the message maybe in the paper"* ([Mirendil Office Hours](https://www.youtube.com/live/2Dn7iRX1S5U)).

---

## 10. Timeline & Deadlines (with Timezones)

| Date & Time (Official) | UTC Equivalent | IST Equivalent (+05:30) | Event / Milestone | Source |
|---|---|---|---|---|
| **Nov 13, 2026 (00:00 GMT)** | Nov 13, 00:00 UTC | Nov 13, 05:30 IST | Registration opened | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L343) |
| **Nov 29, 2026** | Nov 29 (end of day `[UNVERIFIED]` tz) | - | Registration closed | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L344) |
| **Nov 30, 2026** | Nov 30 | Nov 30 | Hackathon started; claim list (`papers` Space) went live; credits emailed from Nov 30 | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L345-L346) |
| **Dec 2, 2026, 9:00 AM PT** (PST = UTC-8) | Dec 2, 17:00 UTC (actual stream: 17:01-17:30 UTC) | Dec 2, 22:30 IST | Modal Office Hours live on YouTube | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L347), [YouTube metadata](https://www.youtube.com/live/xIISDN1iFe8) |
| **Dec 3, 2026, 10:00 AM PT** (PST = UTC-8) | Dec 3, 18:00 UTC (actual stream: 18:03-18:40 UTC) | Dec 3, 23:30 IST | Mirendil Office Hours live on YouTube | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L348), [YouTube metadata](https://www.youtube.com/live/2Dn7iRX1S5U) |
| **Dec 5, 2026** | Dec 5 | Dec 5 | Submission form scheduled to open (`TBD Opens Dec 5`; not yet linked as of 07:52 UTC) | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L349) |
| **Dec 6 - Dec 13, 2026** | - | - | NeurIPS 2026 Conference (Sydney, Australia) | [Org Card v14](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/eb569994/README.md#L329), [NeurIPS Blog](https://blog.neurips.cc/2026/11/04/mlrc-2026-announcing-the-accepted-papers/) |
| **Dec 13, 2026, 23:59 AoE** (UTC-12) | **Dec 14, 2026, 11:59 UTC** | **Dec 14, 2026, 17:29 IST** | **Final Submission Deadline** (changes after this do not count) | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L350), [L292](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L292) |
| **Late December 2026** | - | - | Winners announced | [Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L351) |

*Historical note:* Org Card v9 originally targeted Nov 20 - Dec 5; on Nov 18 (v10) dates were shifted to Nov 30 - Dec 13 to accommodate Thanksgiving holidays ([`README` Discussion #5](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/5), [Org Card v20 HTML comment](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L12)).

---

## 11. Compute Credits & How to Claim Them

All four credit streams were sent by email to eligible registered participants starting Nov 30 / completed by Dec 2 ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L152), [L371](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L371)). If missing, check spam folders, verify you registered with the same email/account, or ask on [Discord](https://discord.gg/PPKUsJ9s9J) ([Mirendil Office Hours](https://www.youtube.com/live/2Dn7iRX1S5U)).

| Provider | Amount & Tier Cap | Requirements / Validity | How to Claim & Practical Notes |
|---|---|---|---|
| **Modal** | **$100** in GPU credits for each of the first **1,000** eligible participants | Requires a Modal account with a **credit card on file** (used for account verification). | Follow the private claim link emailed to eligible participants ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L329)). Authenticate Modal CLI token for agentic GPU runs ([Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8)). |
| **Mirendil (Lor)** | **$200** for first **500** eligible participants; **$100** for next **1,000** | Valid for **1 month** (Mirendil noted potential revision under review); **no credit card needed**. Covers both model tokens and GPU/TPU compute (preemptible GPUs are 0.5x price). | Redeem invite link from email; install desktop app (macOS/Linux) or use Web UI + WSL on Windows ([Mirendil Office Hours](https://www.youtube.com/live/2Dn7iRX1S5U)). **Warning from participants (`README` Discussion #8):** LLM inference drains credits faster than GPU hours, and direct SSH/CLI without the agent is not officially recommended ([Discussion #8](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/8)). |
| **Maritime** | **$50** in LLM credits for each of the first **1,000** eligible participants | Valid for **1 year**. | Instructions emailed to eligible participants ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L331)). |
| **Hugging Face** | **$20** for first **1,000** eligible registered participants; **$10** for registrants after that | Standard HF credits for HF Jobs, sandboxes, and Inference Providers. | Coupon link emailed to eligible participants ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L332)). **Known issue (`README` Discussion #7 & #9):** At least 15 participants reported the $20 coupon erroring with *"coupon has already been fully used"* on Dec 1-3 without an official reply in that thread yet; escalate on Discord if affected ([Discussion #7](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/7), [Discussion #9](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/9)). |

---

## 12. Office Hours Summaries (YouTube Livestreams)

*Note: Summaries and quotes below are extracted from YouTube auto-generated English captions (`ASR`). Obvious ASR misspellings (e.g., "Moodle/Model" -> Modal, "Mirandal" -> Mirendil, "Loar/Laura/lower" -> Lor, "UV/Yubi" -> Yuvi, "GPT 6.2 Soul" -> GPT-6.2 Sol, "8100s" -> A100s/H100s) have been corrected against official docs and annotated.*

### Dec 2, 2026: Modal Office Hours
- **URL:** [`https://www.youtube.com/live/xIISDN1iFe8`](https://www.youtube.com/live/xIISDN1iFe8)
- **Title:** `Neurips2026 ML Intern Repro Hackathon: Modal Office Hours` (Channel: Hugging Face)
- **Broadcast Window:** 2026-12-02 17:01:47 UTC to 17:30:22 UTC (9:00 AM PT slot; duration 28m 40s; 3,805 views)
- **Speakers:** Yuvi (`@ysharma`, Gradio/Hugging Face team) and Kailash (Modal training team)
- **Key Highlights:**
  - **Early Traction (Day 3):** Yuvi reported >2,500 org members, 38 Spaces, 31 Datasets, and 7 Models created in the first 3 days.
  - **Submission Framing:** Pick paper by arXiv ID, include arXiv ID in your agent prompt, reproduce the central claim, publish a public Space under the org with code, logs, and agent traces, scrub PII, and list all teammates' HF usernames in the README. (Note: Yuvi verbally mentioned outside papers were allowed if reproducing the central claim, which differs from Org Card v20's stricter *"all from the claim list"* rule.)
  - **Community Choice Criterion:** Yuvi stated Community Choice goes to the eligible reproduction Space with the *"maximum community likes"* (now subject to v20's *"No build entry, no award"* rule).
  - **Scale-down Guidance:** Yuvi confirmed that reproducing a sample or proof of concept is acceptable when full scale exceeds your budget, as long as you clearly state the scale reduction in your README and traces.
  - **Modal Training Stack (Kailash):**
    1. **Raw Functions & `@modal.cluster`:** Multi-node GPU functions (e.g., 4 nodes of B300s) with prepackaged PyTorch/Megatron/XLA images.
    2. **Modal Dojo:** High-level production LLM post-training in <100 lines of code with a built-in observability dashboard (step time, reward curves, run health).
    3. **Spindle:** Open-source implementation of the Tinker SDK/API running in your Modal workspace so you pay raw GPU cost rather than per-token pricing. Supports **multi-LoRA packing** (pack e.g. 8 parallel ablation jobs onto one shared node for ~8-10x cost savings; cited AlphaXiv/OpenResearch reproducing AgentStar).
  - **Agent Automation & Judging:** Modal is CLI-driven and provides agent Skills; once authenticated via token on CLI, an agent can launch GPUs, inspect container logs, and export Dojo/dashboard visuals end-to-end. For the $5,000 **Best Reproduction on Modal** award, Kailash emphasized **compute efficiency** (getting the most reproduction/ablations out of a fixed GPU budget using autoscaling or Spindle multi-LoRA).

### Dec 3, 2026: Mirendil Office Hours
- **URL:** [`https://www.youtube.com/live/2Dn7iRX1S5U`](https://www.youtube.com/live/2Dn7iRX1S5U)
- **Title:** `Neurips2026 ML Intern Repro Hackathon: Mirendil Office Hours` (Channel: Hugging Face)
- **Broadcast Window:** 2026-12-03 18:03:47 UTC to 18:40:45 UTC (10:00 AM PT slot; duration 37m 05s; 2,309 views)
- **Speakers:** Yuvi (`@ysharma`) and the Mirendil team (Ayush, Nathan "Nati", Amin, Arno)
- **Key Highlights:**
  - **Mirendil & Lor Overview (Ayush & Nati):** Mirendil is a frontier lab that pretrained its 10M-context coding model **Fern** with 1 researcher + agents in 3.5 months under $10M compute ([mirendil.com](https://mirendil.com)). **Lor** (`mirendil.com/news/meet-lor/`) is an integrated research environment where cloud-hosted agents control a persistent cloud **Lor computer**, your local machine, or external compute.
  - **Available Compute & Models:** Integrated GPUs/TPUs including A100s/H100s (ASR "8100s" / screenshot H100), B300s, and TPUs, with **preemptible compute at half price**. Supports frontier closed models (Claude Opus/Fable/Sonnet/Haiku, OpenAI GPT-6.2 Sol/Astra/Terra/Luna, Gemini 4 Argon/Carbon/Hydrogen/Neon, Grok 4.7) and open models (Kimi, DeepSeek, GLM, Fern) ([Meet Lor](https://mirendil.com/news/meet-lor/)).
  - **Windows Usage:** No native Windows desktop app yet; use the Lor **Web UI** and connect your Windows machine via **WSL** (instructions inside Lor).
  - **Live Demo (Amin):** Reproduced Figure 3 of *"A Mechanistic Analysis of Looped Language Models"* (256 GSM8K examples, 128-256 recurrence loops) using **GPT-6.2 Sol** on medium effort with the **Hackathon Skill** installed. Demonstrated live approval prompts (~$3-$4 estimate; total GPU cost ~$6 on preemptible H100), live HTML page artifacts, and secure HF write-token entry via Lor's encrypted **secure box** (while read access uses the Hugging Face connector in settings).
  - **CLI & Gated Docs Q&A:** While a CLI exists, Arno advised against direct CLI usage because it is in flux; instead ask the Lor agent for CLI commands / man pages or read gated docs via a signed-in computer.
  - **Best Falsification Judging Criteria (Nati):** No rigid numeric delta rule (e.g., 0.37 vs 0.39); judges look for *"a really interesting and meaningful falsification... something informative and interesting"* that changes the reader's scientific takeaway from the paper.
  - **Credits Validity:** Credits cover both LLM tokens and GPU compute; Ayush noted the 1-month expiration on the $1,000 Lor prize credits is under potential revision. Tag the **`@Mirendil team`** role on Discord for support.

---

## 13. Community Channels, Announcements, and Official Spaces

- **Discord:** [`https://discord.gg/PPKUsJ9s9J`](https://discord.gg/PPKUsJ9s9J)
  - Resolves via Discord API v9 to the official **Hugging Face Discord server** (`guild_id: 879548962464493619`, ~252,096 members, ~13,620 online), forum channel **`#neurips2026-ml-intern-repro-hackathon`** (`channel_id: 1570874180629700729`, type 15 forum), created by `yuviii_` (`@ysharma`).
- **Official Rules / FAQ Space:** There is **no separate rules or FAQ Space**; the rules and FAQ live directly in [`Neurips-2026-MLIntern-Repro/README`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README) (org card v20). Inside the `README` Space repo, there are no linked `.md` files (only `README.md`, `.gitattributes`, `thumbnail.png`, and `assets/*.png|webp`).
- **Leaderboard Space:** Marked **`TBD`** in Org Card v20 (*"a live leaderboard will show submissions as they come in TBD"*). [`Neurips-2026-MLIntern-Repro/leaderboard`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/leaderboard) returns `HTTP 401` (not yet public or does not exist as of 2026-12-05).
- **HF Forum & Space Discussions:**
  - `Neurips-2026-MLIntern-Repro/README/discussions`: 10 threads (#1-#10), covering team rules (`@ysharma` answers in [#5](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/5)), removal of paper claiming button ([#6](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/6)), HF $20 coupon "already fully used" issue ([#7](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/7)), Lor GPU vs inference drain ([#8](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/8)), missing coupon ([#9](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/9)), and trace summary question for ChatGPT Dot ([#10](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/10)).
  - `Neurips-2026-MLIntern-Repro/papers/discussions`: 2 threads ([#2](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/discussions/2) confirming no paper-claim lock).
  - External `discuss.huggingface.co` threads specifically dedicated to this hackathon: `[UNVERIFIED]` (none directly retrieved in search results).
- **HF Blog Posts & Social Posts:**
  - Related official HF blogs: [What We Learned by Reproducing 2,200 papers from ICML](https://huggingface.co/blog/icml-2026-open-reproductions) (Aug 13, 2026, `@abidlabs`), [The model that didn't exist, so you made it yourself](https://huggingface.co/blog/building-with-ml-intern) (Oct 8, 2026, `@ysharma` & `@abidlabs`), [Introducing Trackio](https://huggingface.co/blog/trackio) (Jul 29, 2025).
  - Org community blog article: [The Weight-Space Programming Illusion: Gradient-Free Weight Edits Did Not Beat Random Noise on Filipino](https://huggingface.co/blog/Neurips-2026-MLIntern-Repro/the-weight-space-programming-illusion-gradient-fre) (Nov 22, 2026, `@matthew-sudo2`).
  - HF Posts feed example: `@Alaaeldin` ([Dec 4 post](https://huggingface.co/posts)) showcasing 5 verified reproductions run on Modal L4 GPUs (51 jobs, ~17 GPU-hours) with an independent Opus verifier.
- **X / Twitter Announcements (`@Gradio`, `@huggingface`, `@_akhaliq`, `@abidlabs`, `@ysharma`):**
  - `@Gradio` (`https://x.com/Gradio`) is officially linked as the hackathon contact handle in the Org Card footer and referenced by `@ysharma` in both livestreams for office-hour announcements ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md#L377), [Modal Office Hours](https://www.youtube.com/live/xIISDN1iFe8)).
  - Individual X post URLs and verbatim tweet texts from `@Gradio`, `@huggingface`, `@_akhaliq`, `@abidlabs`, and `@ysharma` are **`[UNVERIFIED]`** because X/Twitter blocks automated indexing and unauthenticated scraping.

---

## 14. Submission Checklist

Use this checklist before submitting via the official Dec 5 Gradio/MCP submission form:

- [ ] **Account & Team:** All team members registered by Nov 29 and joined `Neurips-2026-MLIntern-Repro` (team size <= 5; max 5 papers per person). All teammates' HF usernames are listed in the Space README and ready for the submission form.
- [ ] **Paper Selection:** Paper is on the [official claim list](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers) (2,075 papers), identified by its exact **arXiv ID** (and arXiv ID appears in your Space README and agent prompt).
- [ ] **Central Claim & Honest Verdict:** Targeted the paper's central table/figure claim (not just a side ablation) and declared `verified`, `falsified`, or `inconclusive` with paper numbers vs. your numbers. Any reduced scale, fewer steps, or synthetic data is explicitly disclosed.
- [ ] **Public Reproduction Space Contains All 6 Required Items:**
  - [ ] **Code:** One end-to-end reproduction script (ideally offline-reproducible or with pinned dependencies/commits).
  - [ ] **Environment:** Pinned `requirements.txt`, `uv.lock`, or `Dockerfile`.
  - [ ] **Results:** Paper's reported value(s) vs. your measured value(s) (multi-seed mean/std where relevant).
  - [ ] **Logs:** Full stdout/stderr logs of **all** runs, including failed runs.
  - [ ] **Verdict:** Clear verdict + concise justification.
  - [ ] **Agent Trace:** Public HF Dataset containing your session trace (via ML Intern "Publish Trace" or uploaded `.jsonl` in HF Session Traces Format with `viewer_mode: traces`), linked from the Space and form.
- [ ] **Mandatory Build Category Entry (>= 1 of 5):**
  - [ ] **RL environment:** Public Harbor or OpenEnv dataset (tagged `rl-environment` + `harbor`/`openenv`, with prompt, Dockerfile/env, and reward verifier) **AND** public post-trained Hub model with base vs. trained held-out reward and reward-hacking checks.
  - [ ] **Workflow app:** Public `gr.Workflow` Space with pinned requirements comparing the paper against a baseline or chaining models **AND** a human-written README section explaining why you built it and how it helps the ML community.
  - [ ] **Explainer:** Public interactive single-page Space (Gradio or static HTML, ~1 screen) explaining a confusing paper concept to a general technical audience **AND** a human-written README section explaining why you chose the concept, what was confusing, and how the Space explains it.
  - [ ] **Falsification:** `falsified` verdict + proof script in your Space demonstrating the issue + defect classification (paper error, official code bug, etc.).
  - [ ] **Open artifact:** Public Hub model, dataset, or tool produced during reproduction with a clear explanatory card.
- [ ] **Modal Award Eligibility (Optional $5,000 Prize):** Experiments ran on Modal (check *"The experiments ran on Modal"* in the form) AND at least one of the 5 build categories is entered.
- [ ] **Human-Written Takeaway:** Written **100% by you in your own words** for the submission form (do NOT paste agent-generated prose, which triggers disqualification).
- [ ] **PII & Secret Scrubbing:** Inspected every Space file, log, and trace dataset to strip API keys, HF/GitHub/Modal tokens, email addresses, local usernames/home paths (`<HOME>`), GPU UUIDs, and private IPs.
- [ ] **Public Visibility:** Space, trace dataset, RL env dataset, post-trained model, and any artifact repos are all set to **Public** on Hugging Face Hub.
- [ ] **Submitted Before Deadline:** Submitted (and re-checked if updated) via the official submission form before **December 13, 2026, 23:59 AoE** (Dec 14, 11:59 UTC / 17:29 IST).

---

## 15. Full Verbatim Org Card (`Neurips-2026-MLIntern-Repro/README`)

Source: [`https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md) (commit `95d3fccbc71306ccdd57d1a5ba09860ca81e8a9e`, 2026-12-04T00:07:37Z, Org card v20). No other markdown files exist in the `README` Space repository (remaining files are `.gitattributes`, `thumbnail.png`, and `assets/*.png|webp`).

```html
---
title: README
emoji: 🔬
colorFrom: yellow
colorTo: blue
sdk: static
pinned: false
thumbnail: >-
  https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/thumbnail.png
---
<!--
Org card v20 (4 Dec 2026): submission rules. Everyone enters at least one of the five build categories after reproducing (Best Reproduction on Modal and Community choice come on top); new "What each entry needs" table with Abubakar's per-category rules and example entries; takeaway must be written by the participant; teams: one person submits and lists teammates; deadline Dec 13, 23:59 AoE; submission form opens Dec 5 (step 4, credits card, timeline row) with what it asks; "No build entry, no award" callout, rule and FAQ; TBDs removed: PII-tool promise (form flags keys/emails/home folders), category criteria (point to the table), NeurIPS-plans line, "more sponsors"; terms point to HF Terms of Service (hackathon T&Cs work in progress); winners late December and that its checklist is a guide; stale "folder layout / starter template" callout and the old form questions removed; FAQ on Modal and awards reworded. Previous: v19 (2 Dec 2026): credits are out (all four sent to eligible participants) - status box, step 1, credit cards, timeline, FAQ reworded; status box highlights that eligible submissions must be fully public on the HF Hub with PII scrubbed; Modal award no longer a full-width "Top prize" card - same-size tile placed just before Community choice, with its original text ("Details TBD" removed from it and from Best RL environment) (Abubakar); "top prize" removed from the Prizes fact; Modal row moved to the bottom of the prize table; Modal FAQ reworded (Yuvi); timeline: Modal office hours Dec 2 9am PT with YouTube link, Mirendil office hours Dec 3 10am PT with YouTube link. Previous: v18 (2 Dec 2026): dark-mode contrast fix (Abubakar). HF styles its own .prose .note class (grey text in dark mode, sky-blue in light, with !important), so our .note boxes are renamed .callout with explicit ink text; the hero .lead also gets explicit ink (HF dark mode greyed it). Do not use the class name "note" in this card. Previous: v17 (30 Nov 2026): Dec 1 timeline row trimmed to "Modal office hours, live on YouTube" (session content not confirmed). Previous: v16 (30 Nov 2026): claim list live (Papers Space public, 2,075 papers, one claim each): status bar line + "Pick your papers" button, step one / step 2 / claim-list section rewritten in the present tense, the two "coming" tags on the claim list removed, stale example ID replaced by the arXiv ID. Previous: v15 (30 Nov 2026): registration closed (Nov 29), hackathon live, status bar on top saying credits are being sent to eligible* participants; Register button replaced by a closed badge; step 1, timeline and FAQ updated; new banner (credits: up to $370 to eligible participants, $10k+ prizes); "more sponsors" tile removed; credit cards say claim info comes by email (HF credits via coupon link); claim list "live very soon". Previous: v14 (26 Nov 2026): Mirendil added as sponsor (Lor credits: $200 for first 500 eligible participants, $100 for next 1,000; Best falsification prize $1000 in Lor credits, judged with Mirendil); prize total now $11,000+; Lor named among allowed agents. Previous: v13 (26 Nov 2026): Modal added as main sponsor ($100 Modal credits for first 1000 eligible participants; new award Best Reproduction on Modal, $5k Modal credits; $1000 Modal credits each for Best workflow app, Best explainer, Open artifact, Community choice; Dec 1 livestream with Modal). Teams line: solo or up to 5. Previous: v11 (19 Nov 2026): tracks replaced by award categories (reproduce first, then compete in any; Best reproduction and Best integration removed), event banner on top, sponsor tiles (more coming), "eligible*" credits with anti-bot footnote, Maritime as sponsor ($50 LLM credits for first 1000 eligible participants, $1000 LLM credits for the RL environment track winner). Previous: v10 (18 Nov 2026): dates moved to Nov 30 - Dec 13, registration closes Nov 29. Previous: v9 (14 Nov 2026): tracks final, multiple tracks allowed, teams of 2-5, FAQ on off-list papers removed. Previous: v8 (14 Nov 2026). Dates final, registration + papers Space links, real Discord invite, credits $20 for first 1000, research stack section from live. Previous: v7 (6 Nov), v6 (2 Nov 2026). Based on the live v5 + feedback from Abubakar (core task for all, optional tracks with their own awards, one central claim per paper). Everything marked TBD or TENTATIVE is not decided yet.
Theme: warm "sticker board" - cream paper, solid HF orange and blue, cards with a hard offset shadow.
No gradient text, no dark background, no graph paper. Scoped to .nrh; no media queries.
-->
<style>
.nrh {
  --cream: #fffaf0;
  --ink: #1f2430;
  --muted: #5b6170;
  --orange: #ff9d00;
  --orange-soft: #ffe7bf;
  --blue: #3d5afe;
  --blue-soft: #e3e8ff;
  --green: #1f9d55;
  --green-soft: #dcf5e6;
  --red: #d64545;
  --red-soft: #fde2e2;
  --yellow-soft: #fff3c4;
  --edge: #1f2430;
  max-width: 980px;
  margin: 0 auto;
  background: var(--cream);
  color: var(--ink);
  font-family: ui-rounded, "SF Pro Rounded", "Nunito", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  font-size: 16px;
  line-height: 1.6;
  border: 2px solid var(--edge);
  border-radius: 22px;
  overflow: hidden;
}
.nrh * { box-sizing: border-box; }
.nrh .pad { padding: 30px clamp(18px, 4.5vw, 44px); }
.nrh h1, .nrh h2, .nrh h3 { margin: 0; padding: 0; border: 0; color: var(--ink); font-weight: 900; letter-spacing: -0.01em; }
.nrh h1 { font-size: clamp(34px, 6vw, 60px); line-height: 1.02; text-transform: uppercase; }
.nrh h1 .o { color: var(--orange); }
.nrh h2 { font-size: clamp(22px, 3vw, 28px); margin: 8px 0 12px; }
.nrh h3 { font-size: 17px; }
.nrh p { margin: 8px 0; }
.nrh a { color: var(--blue); font-weight: 700; }
.nrh b { color: var(--ink); }
.nrh ul, .nrh ol { margin: 8px 0; padding-left: 22px; }
.nrh li { margin: 5px 0; }
.nrh code { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.88em; background: var(--blue-soft); color: var(--ink); padding: 1px 6px; border-radius: 6px; }
.nrh .muted { color: var(--muted); }
.nrh .section { border-top: 2px dashed rgba(31, 36, 48, 0.18); }

/* pills and labels */
.nrh .pill { display: inline-block; background: var(--blue); color: #fff; font-weight: 900; font-size: clamp(18px, 2.6vw, 26px); padding: 4px 16px 6px; border-radius: 14px; }
.nrh .label { display: inline-block; background: var(--orange-soft); color: #8a4b00; border: 2px solid var(--edge); font-weight: 900; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; padding: 2px 10px; border-radius: 999px; }
.nrh .tbd { display: inline-block; font-size: 11px; font-weight: 900; letter-spacing: 0.06em; color: #7a5a00; background: var(--yellow-soft); border: 1.5px dashed #c99a00; border-radius: 999px; padding: 0 8px; vertical-align: 2px; text-transform: uppercase; }

/* banner + sponsor */
.nrh .banner { display: block; width: 100%; height: auto; margin: 0; border-bottom: 2px solid var(--edge); }
.nrh .by a { display: inline !important; }
.nrh img { margin: 0 !important; }
.nrh .by img.slogo { margin-left: 4px !important; }
.nrh .by img.slogo { height: 20px; width: auto; vertical-align: -3px; margin-left: 4px; display: inline; }
.nrh .sgrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); gap: 14px; margin-top: 14px; }
.nrh .stile { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 8px; min-height: 130px; background: #fff; border: 2px solid var(--edge); border-radius: 16px; padding: 16px; box-shadow: 4px 4px 0 var(--blue); }
.nrh .stile img { height: 34px; width: auto; display: block; }
.nrh .stile p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.45; }
.nrh .stile.soon { background: transparent; border-style: dashed; border-color: rgba(31, 36, 48, 0.4); box-shadow: none; color: var(--muted); font-weight: 800; }
.nrh .stile.soon .plus { font-size: 26px; line-height: 1; color: var(--orange); font-weight: 900; }
.nrh .fn { font-size: 13px; color: var(--muted); }
.nrh .stile.main { grid-column: 1 / -1; min-height: 150px; background: #fff; box-shadow: 6px 6px 0 var(--orange); }
.nrh .stile.main img { height: 46px; }
.nrh .stile.main p { font-size: 15px; color: var(--ink); max-width: 640px; }
.nrh .stile .tier { font-size: 11px; font-weight: 900; letter-spacing: 0.1em; text-transform: uppercase; color: #8a4b00; background: var(--orange-soft); border: 1.5px solid var(--edge); border-radius: 999px; padding: 0 10px; }
.nrh .card.feat { grid-column: 1 / -1; box-shadow: 6px 6px 0 var(--orange); background: #fff; }
.nrh .card.feat .tag { background: var(--orange); color: var(--ink); }
.nrh .card .by-sponsor { display: block; margin-top: 8px; font-size: 13px; font-weight: 800; color: var(--ink); }
.nrh .card .by-sponsor img { height: 15px; width: auto; vertical-align: -2px; display: inline; }

/* hero */
.nrh .hero { background: var(--cream); padding-top: 22px; }
.nrh .by { font-size: 15px; color: var(--muted); font-weight: 700; }
.nrh .with { font-size: clamp(22px, 3.4vw, 34px); font-weight: 900; color: var(--orange); margin-top: 4px; }
.nrh .lead { font-size: clamp(17px, 2.2vw, 19px); max-width: 720px; margin-top: 14px; }
.nrh .stickers { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; }
.nrh .sticker { display: inline-block; font-weight: 900; font-size: 13px; letter-spacing: 0.06em; padding: 5px 12px; border: 2px solid var(--edge); border-radius: 10px; box-shadow: 3px 3px 0 var(--edge); }
.nrh .sticker.v { background: var(--green-soft); color: var(--green); transform: rotate(-2deg); }
.nrh .sticker.f { background: var(--red-soft); color: var(--red); transform: rotate(1.5deg); }
.nrh .sticker.i { background: var(--yellow-soft); color: #8a6a00; transform: rotate(-1deg); }
.nrh .facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-top: 24px; }
.nrh .fact { background: #fff; border: 2px solid var(--edge); border-radius: 14px; padding: 10px 14px; box-shadow: 4px 4px 0 var(--orange); }
.nrh .fact .k { font-size: 12px; font-weight: 900; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.nrh .fact .v { font-size: 16px; font-weight: 900; margin-top: 2px; }
.nrh .btns { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 26px; }
.nrh .btn { display: inline-block; padding: 12px 22px; border: 2px solid var(--edge); border-radius: 14px; font-weight: 900; text-decoration: none; box-shadow: 4px 4px 0 var(--edge); }
.nrh .btn.main { background: var(--orange); color: var(--ink); }
.nrh .btn.alt { background: #fff; color: var(--ink); }

/* cards */
.nrh .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; margin-top: 10px; }
.nrh .card { background: #fff; border: 2px solid var(--edge); border-radius: 16px; padding: 16px 18px; box-shadow: 4px 4px 0 var(--edge); }
.nrh .card p { color: var(--muted); font-size: 15px; }
.nrh .card .tag { display: inline-block; font-size: 12px; font-weight: 900; letter-spacing: 0.08em; text-transform: uppercase; padding: 1px 10px; border-radius: 999px; margin-bottom: 6px; }
.nrh .t1 { box-shadow: 5px 5px 0 var(--blue); }
.nrh .t1 .tag { background: var(--blue-soft); color: var(--blue); }
.nrh .t2 { box-shadow: 5px 5px 0 var(--green); }
.nrh .t2 .tag { background: var(--green-soft); color: var(--green); }
.nrh .t3 { box-shadow: 5px 5px 0 var(--orange); }
.nrh .t3 .tag { background: var(--orange-soft); color: #8a4b00; }

/* steps */
.nrh .steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-top: 10px; }
.nrh .step { background: #fff; border: 2px solid var(--edge); border-radius: 16px; padding: 14px 16px; box-shadow: 4px 4px 0 var(--blue); }
.nrh .step .n { display: inline-block; width: 34px; height: 34px; line-height: 30px; text-align: center; border: 2px solid var(--edge); border-radius: 50%; background: var(--orange); font-weight: 900; }
.nrh .step h3 { margin-top: 8px; }
.nrh .step p { color: var(--muted); font-size: 15px; }

/* tables */
.nrh table { display: table; width: 100%; border-collapse: separate; border-spacing: 0; margin-top: 10px; font-size: 15px; background: #fff; border: 2px solid var(--edge); border-radius: 14px; overflow: hidden; }
.nrh th, .nrh td { padding: 9px 12px; text-align: left; vertical-align: top; border: 0; border-bottom: 1.5px solid rgba(31, 36, 48, 0.15); color: var(--ink); background: #fff; }
.nrh th { background: var(--orange-soft); font-weight: 900; }
.nrh tr:last-child td { border-bottom: 0; }
.nrh td:first-child { font-weight: 800; white-space: nowrap; }

/* status bar */
.nrh .status { margin: 0 0 16px; padding: 12px 16px; background: var(--green-soft); border: 2px solid var(--edge); border-radius: 14px; box-shadow: 4px 4px 0 var(--green); font-size: 16px; font-weight: 700; }
.nrh .status b { font-weight: 900; }
.nrh .pubreq { display: block; margin-top: 10px; padding: 8px 12px; background: var(--yellow-soft); border: 2px solid var(--edge); border-radius: 10px; box-shadow: 3px 3px 0 var(--orange); font-weight: 700; }
.nrh .btn.closed { background: #eceae4; color: var(--muted); cursor: default; box-shadow: 4px 4px 0 rgba(31, 36, 48, 0.35); }

/* callouts */
.nrh .callout { margin-top: 14px; padding: 12px 16px; background: var(--blue-soft); border: 2px solid var(--edge); border-radius: 14px; font-size: 15px; color: var(--ink); }
.nrh .lead { color: var(--ink); }

/* faq */
.nrh details { background: #fff; border: 2px solid var(--edge); border-radius: 14px; padding: 10px 14px; margin-top: 10px; }
.nrh summary { cursor: pointer; font-weight: 800; }
.nrh details p { color: var(--muted); }
.nrh .foot { font-size: 14px; background: var(--orange-soft); }
</style>

<div class="nrh">

<img class="banner" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/banner-v15.webp" alt="Reproduce with ML Intern: NeurIPS 2026 papers. Nov 30 to Dec 13, 2026. Register by Nov 29. Up to $370 credits to eligible participants. 5 papers per person. $10k+ prizes.">

<div class="pad hero">
  <div class="status">🟢 <b>The hackathon is live!</b> Registration closed on Nov 29. 📄 <b>The claim list is live:</b> <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">pick your papers</a>. 💸 <b>Credits are out:</b> we have emailed Hugging Face, Modal, Lor (Mirendil) and Maritime credits to our eligible* participants.<span class="pubreq">⚠️ <b>Everything must be public on the Hugging Face Hub for your submission to be eligible:</b> code, environment, results, logs and agent trace. Before you publish, scrub personal data (PII), tokens, API keys and any other private information.</span><div class="fn" style="margin-top:2px;font-weight:400;">* eligibility criteria at the bottom of the page</div></div>
  <div class="by">🤗 Hosted by Gradio and Hugging Face · Main sponsor: <a href="https://modal.com" target="_blank"><img class="slogo" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></a> · Sponsors: <a href="https://maritime.sh" target="_blank"><img class="slogo" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></a> <a href="https://mirendil.com" target="_blank"><img class="slogo" style="height:16px;vertical-align:-2px;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></a></div>
  <p class="lead">Pick a NeurIPS 2026 paper and reproduce its main result with ML Intern. Share your code, logs and verdict so anyone can check your work. Then enter at least one build category: you need one to compete for any award.</p>
  <div class="stickers">
    <span class="sticker v">✓ VERIFIED</span>
    <span class="sticker f">✗ FALSIFIED</span>
    <span class="sticker i">? INCONCLUSIVE</span>
  </div>
  <div class="facts">
    <div class="fact"><div class="k">Dates</div><div class="v">Nov 30 – Dec 13, 2026 · live now</div></div>
    <div class="fact"><div class="k">Registration</div><div class="v">Closed (Nov 29)</div></div>
    <div class="fact"><div class="k">Credits</div><div class="v">$100 Modal + up to $200 Lor + $50 Maritime LLM + $20 HF credits · eligible* participants</div><div class="fn" style="margin-top:2px;">* criteria at the bottom of the page</div></div>
    <div class="fact"><div class="k">Limit</div><div class="v">5 papers per person</div></div>
    <div class="fact"><div class="k">Awards</div><div class="v">7 categories · enter at least one</div></div>
    <div class="fact"><div class="k">Prizes</div><div class="v">$11,000+ in credits across 7 awards</div></div>
  </div>
  <div class="btns">
    <a class="btn main" href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">📄 Pick your papers</a>
    <span class="btn closed">🔒 Registration closed</span>
    <a class="btn alt" href="https://huggingface.co/chat/?mode=ml-intern" target="_blank">🤖 Meet ML Intern</a>
    <a class="btn alt" href="https://discord.gg/PPKUsJ9s9J" target="_blank">💬 Join our Discord</a>
  </div>
</div>

<div class="pad section">
  <span class="label">Sponsors</span>
  <h2>Thank you to our sponsors</h2>
    <div class="sgrid">
    <div class="stile main"><span class="tier">Main sponsor</span><a href="https://modal.com" target="_blank"><img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></a><p>Modal is the AI infrastructure platform for running inference, training and batch workloads at scale. $100 in Modal credits for each of the first 1000 eligible* participants, $5,000 in Modal credits for the Best Reproduction on Modal, and $1000 in Modal credits for each of four more award categories.</p></div>
    <div class="stile"><span class="tier">Sponsor</span><a href="https://maritime.sh" target="_blank"><img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></a><p>Managed cloud for AI agents. $50 in LLM credits for each of the first 1000 eligible* participants, and $1000 in LLM credits for the best RL environment.</p></div>
    <div class="stile"><span class="tier">Sponsor</span><a href="https://mirendil.com" target="_blank"><img style="height:26px;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></a><p>Mirendil is a frontier lab building systems to democratize AI R&amp;D. $200 in Lor credits for each of the first 500 eligible* participants, $100 for each of the next 1,000, and $1000 in Lor credits for the best falsification.</p></div>
  </div>
</div>

<div class="pad section">
  <span class="label">Step one: reproduce</span>
  <h2>Everyone does this: reproduce a paper's main result</h2>
  <p>For each paper, we pick its <b>central table or figure</b>. That is the paper's <b>claim</b>, for example “our model gets 94.1% accuracy (Table 2)”. Your job is to reproduce it. Every participant does this, and it is <b>required to qualify for any award</b>:</p>
  <ol>
    <li>Choose up to 5 papers from our <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">claim list</a>.</li>
    <li>Give the paper and its claim to ML Intern or another AI agent.</li>
    <li>Run the experiments and compare your result with the paper.</li>
    <li>Report your verdict and submit your work.</li>
  </ol>
  <p>Your verdict for each claim is one of: <b>verified</b> (you got the same result), <b>falsified</b> (the claim does not hold), or <b>inconclusive</b> (you could not tell).</p>
</div>

<div class="pad section">
  <span class="label">Step two: compete</span>
  <h2>Award categories</h2>
  <p>Once you have reproduced a paper, enter at least one of the five build categories: RL environment, workflow app, explainer, falsification or open artifact. Enter as many as you like. Each entry must build on a paper you reproduced.</p>
  <div class="callout">🚦 <b>No build entry, no award.</b> A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category.</div>
  <div class="grid">
    <div class="card t1"><span class="tag">Award category</span><h3>🏗️ Best RL environment</h3><p>Build an RL environment from a paper that lets AI agents practise reproducing its results, or be evaluated on it. Format: Harbor or OpenEnv.<span class="by-sponsor">🏆 $1000 in LLM credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></span></p></div>
    <div class="card t2"><span class="tag">Award category</span><h3>🧩 Best workflow app</h3><p>Build a Gradio workflow app that compares the paper with earlier work side by side, or connects it to another related model to make something new.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t3"><span class="tag">Award category</span><h3>📊 Best explainer</h3><p>Build a visualization or interactive Space that explains the paper to a general audience.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t1"><span class="tag">Award category</span><h3>🧨 Best falsification</h3><p>Show that a claim does not hold, with experiments that show the actual result and a clear explanation of the problem.<span class="by-sponsor">🏆 $1000 in Lor credits from <img style="height:13px;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></span></p></div>
    <div class="card t2"><span class="tag">Award category</span><h3>✨ Open artifact</h3><p>Anything else useful and open that comes out of your reproduction, for example a model, a dataset or a tool.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t1"><span class="tag">Award category</span><h3>⚡ Best Reproduction on Modal</h3><p>The best reproduction whose experiments run on Modal: clean, complete and easy to re-run. Any agent can drive it, and your code, logs, results and trace still go on the Hub like every other submission.<span class="by-sponsor">🏆 $5,000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t3"><span class="tag">Everyone</span><h3>🗳️ Community choice</h3><p>The entry the community likes most. Every participant with a reproduction and at least one build entry is in the running.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
  </div>
  <h3 style="margin-top:22px;">What each entry needs</h3>
  <table>
    <tr><th>Award category</th><th>What to submit</th></tr>
    <tr><td>🏗️ RL environment</td><td>Turn a key skill from the paper (for example an algorithm, a kernel or an estimator) into a task where an agent's attempt is scored automatically. Submit <b>the environment as a public Hub dataset</b> in Harbor or OpenEnv format, tagged <code>rl-environment</code> plus <code>harbor</code> or <code>openenv</code>, with the task prompt, the environment (for example a Dockerfile) and the verifier that computes the reward. Also submit <b>a public Hub model</b> post-trained on the environment (GRPO or another RL or fine-tuning method). Its model card shows the base vs. trained reward on held-out tasks and how you checked for reward hacking. Example: <a href="https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251" target="_blank">environment</a> and <a href="https://huggingface.co/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-rl-qwen3-8b" target="_blank">trained model</a>.</td></tr>
    <tr><td>🧩 Workflow app</td><td>A <b>public <code>gr.Workflow</code> Space</b> with pinned requirements that runs the paper's method side by side with earlier work on the same input, or connects it to another model to make something new. We look mostly at the creativity and design of the pipeline, less at the UI. The README has a <b>section written by you</b> on why you built this workflow and why it helps the ML community. <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber" target="_blank">Example</a>.</td></tr>
    <tr><td>📊 Explainer</td><td>A <b>public, interactive, single-page Space</b> (Gradio or static HTML) that fits on about one screen and explains a concept from the paper that you found confusing, for a general technical audience (for example a computer science undergraduate). We look at the UX and at how well it explains. The README has a <b>section written by you</b> on why you chose this concept, what was confusing about it and how your Space explains it. <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-razer" target="_blank">Example</a>.</td></tr>
    <tr><td>🧨 Falsification</td><td>A reproduction with a <b>falsified</b> verdict, the script in your Space that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code).</td></tr>
    <tr><td>✨ Open artifact</td><td>A link to the model, dataset or tool that came out of your reproduction, public on the Hub, with a card that explains it.</td></tr>
    <tr><td>⚡ Reproduction on Modal</td><td>Tick "The experiments ran on Modal" in the submission form, and enter at least one of the five build categories above.</td></tr>
  </table>
</div>

<div class="pad section">
  <span class="label">How to take part</span>
  <h2>Four steps</h2>
  <div class="steps">
    <div class="step"><span class="n">1</span><h3>Register</h3><p>Registration closed on Nov 29. If you registered, you are in. Eligible* participants have received their credits by email. Join us on <a href="https://discord.gg/PPKUsJ9s9J" target="_blank">Discord</a>.</p></div>
    <div class="step"><span class="n">2</span><h3>Choose papers</h3><p>Pick up to 5 papers from our <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">claim list</a>: 2,075 NeurIPS 2026 papers, each with its claim. Open any paper in ML Intern with one click.</p></div>
    <div class="step"><span class="n">3</span><h3>Reproduce</h3><p>Run the experiments. Keep your code, outputs and logs. Then build entries for the award categories you want.</p></div>
    <div class="step"><span class="n">4</span><h3>Submit</h3><p>Put your work in a public Space and send it through the submission form <span class="tbd">Opens Dec 5</span>. You can edit and resubmit until the deadline: Dec 13, 23:59 Anywhere on Earth.</p></div>
  </div>
</div>

<div class="pad section">
  <span class="label">Your research stack</span>
  <h2>Do the research on Hugging Face</h2>
  <p>The goal of the hackathon is to do real AI research on Hugging Face infrastructure: your agent runs the experiments, keeps track of them, and publishes what it makes, all on the Hub.</p>
  <div class="callout">🧰 <b>First, give your agent the Hugging Face CLI.</b> Install the <code>hf</code> CLI and its agent Skill so your agent knows how to work with everything below. Run <code>hf skills add --global</code> to add the Skill for Claude Code, Codex, Cursor and other agents. <a href="https://huggingface.co/docs/hub/agents-cli" target="_blank">Set up the CLI for agents</a></div>
  <div class="grid" style="margin-top:16px;">
    <div class="card t1"><span class="tag">Compute</span><h3>⚙️ Jobs</h3><p>Run training and evaluation scripts on CPUs and GPUs in the cloud. <a href="https://huggingface.co/docs/hub/jobs-overview" target="_blank">Jobs docs</a></p></div>
    <div class="card t2"><span class="tag">Work in progress</span><h3>🪣 Buckets</h3><p>Keep checkpoints, logs and other intermediate files while you work. <a href="https://huggingface.co/docs/hub/en/storage-buckets" target="_blank">Buckets docs</a></p></div>
    <div class="card t3"><span class="tag">Final artifacts</span><h3>📦 Model &amp; dataset repos</h3><p>Publish the models you train and the datasets you build, each with a card that explains it. <a href="https://huggingface.co/docs/hub/repositories" target="_blank">Repositories docs</a></p></div>
    <div class="card t1"><span class="tag">Experiment tracking</span><h3>📈 Trackio</h3><p>Log the metrics of every run and compare runs in a dashboard. <a href="https://github.com/gradio-app/trackio" target="_blank">Trackio on GitHub</a></p></div>
    <div class="card t2"><span class="tag">Models</span><h3>🔌 Inference Providers</h3><p>Call open models through one API, for example as baselines, judges or to generate data. <a href="https://huggingface.co/docs/inference-providers/en/index" target="_blank">Inference Providers docs</a></p></div>
    <div class="card t3"><span class="tag">Demos</span><h3>🚀 Spaces</h3><p>Show your results in an app or a page that anyone can open. Your submission goes in a public Space too. <a href="https://huggingface.co/spaces" target="_blank">Browse Spaces</a></p></div>
  </div>
  <div class="callout">⚡ <b>Need more GPUs?</b> Use your $100 in Modal credits to run experiments on <a href="https://modal.com" target="_blank">Modal</a>. Whatever compute you use, publish your code, logs, results and agent trace on the Hub. <a href="https://modal.com/docs" target="_blank">Modal docs</a></div>
</div>

<div class="pad section">
  <span class="label">The claim list</span>
  <h2>One paper, one central claim</h2>
  <p>The <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">claim list</a> is live: <b>2,075 NeurIPS 2026 papers</b> with released code or model weights. For each paper we picked one central claim, a table or figure in the paper. Each card shows the paper's background and method, the claim, what would falsify it, and the table or figure itself (or where to find it in the PDF). Search by keyword, filter by research area, or hit <b>Random paper</b>. One click on <b>Open in ML Intern</b> starts a session with the task filled in. Each paper is listed by its arXiv ID (for example <code>2410.13735</code>).</p>
  <ul>
    <li><b>Why one list?</b> Everyone works on clear, checked claims, and we can compare your result with other people who reproduced the same paper.</li>
    <li><b>Papers without a central result</b>, such as pure theory papers, are not on the list.</li>
  </ul>
  <div class="btns"><a class="btn alt" href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">📄 Browse the claim list</a></div>
</div>

<div class="pad section">
  <span class="label">What to submit</span>
  <h2>One public Space per paper</h2>
  <p>For each paper, your Space must contain:</p>
  <table>
    <tr><th>Item</th><th>What it means</th></tr>
    <tr><td>Code</td><td>One script that runs the experiment from start to finish.</td></tr>
    <tr><td>Environment</td><td>The exact software versions you used (for example <code>requirements.txt</code>, <code>uv.lock</code> or a Dockerfile).</td></tr>
    <tr><td>Results</td><td>The number the paper reports and the number you got.</td></tr>
    <tr><td>Logs</td><td>The full output of each run, including runs that failed.</td></tr>
    <tr><td>Verdict</td><td>Verified, falsified or inconclusive, with a short reason.</td></tr>
    <tr><td>Agent trace</td><td>The log of your AI agent session, saved to a Hub dataset. ML Intern has a “Publish Trace” button for this.</td></tr>
  </table>
  <p>Then fill in the <b>submission form</b>. It is a Gradio app that checks your Space and records your submission. AI agents can submit through the same form, because it is also an MCP server. The form asks for your Space and the paper's arXiv ID, your verdict, <b>the main takeaway in your own words</b>, the agent you used, whether your experiments ran on Modal, the link to your agent trace, your award categories (at least one) with links to your entries, and your teammates if you work in a team.</p>
  <div class="callout">✅ The form shows a <b>checklist</b> of what looks complete and what looks missing. It is a guide to help you send a complete submission: it reads your files automatically, so it can miss things. Judges look at your Space itself.</div>
</div>

<div class="pad section">
  <span class="label">Rules</span>
  <h2>Keep it open and honest</h2>
  <ul>
    <li><b>Up to 5 papers per person,</b> all from the claim list.</li>
    <li><b>At least one build entry.</b> To compete for any award, enter at least one of the five build categories. The submission form does not accept a submission without one.</li>
    <li><b>Any AI agent is allowed.</b> ML Intern is the main focus of the hackathon. Claude Code, Codex, Cursor, Lor and others are welcome if you follow the same public upload rules.</li>
    <li><b>Everything is public:</b> code, environment, results, logs and agent trace.</li>
    <li><b>Be honest about scale.</b> If you trained for fewer steps or used less data than the paper, say so.</li>
    <li><b>Write the takeaway yourself.</b> The submission form asks for the main takeaway of your reproduction in your own words. Answers that are clearly written by an agent are disqualified.</li>
    <li><b>Falsified claims need proof:</b> a script that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code).</li>
    <li><b>Remove personal data</b> from your logs and trace before you publish them. You are responsible for what you publish. The submission form flags keys, tokens, email addresses and home folders it finds in your Space.</li>
    <li><b>Changes after the deadline do not count.</b> The deadline is Dec 13, 23:59 Anywhere on Earth. We judge your Space as it was at your last submission.</li>
    <li><b>Teams:</b> work solo or in a team of up to 5. One person submits each Space and lists the teammates in the form. The 5-paper limit applies to each team member. · Terms: the <a href="https://huggingface.co/terms-of-service" target="_blank">Hugging Face Terms of Service</a> apply; hackathon terms and conditions <span class="tbd">Work in progress</span></li>
  </ul>
</div>

<div class="pad section">
  <span class="label">Judging &amp; leaderboard</span>
  <h2>How entries are judged</h2>
  <ul>
    <li><b>Numbers:</b> we re-run your code and compare the result with the number in the paper.</li>
    <li><b>Figures and plots:</b> scored with a rubric, by AI judges and then by people. <span class="tbd">TBD</span></li>
    <li><b>Award categories:</b> each category is judged separately, against what the entry needs (see <b>What each entry needs</b> under Award categories).</li>
    <li><b>Leaderboard:</b> a live leaderboard will show submissions as they come in <span class="tbd">TBD</span></li>
  </ul>
  <p class="muted">Full judging criteria: <span class="tbd">TBD</span></p>
</div>

<div class="pad section">
  <span class="label">Prizes</span>
  <h2>Prizes for each award category</h2>
  <div class="callout">🎉 Over $11,000 in prizes.</div>
  <table>
    <tr><th>Award category</th><th>Prize</th></tr>
    <tr><td>🏗️ Best RL environment</td><td><b>$1000 in LLM credits on Maritime</b> (valid for 1 year), judged with the Maritime team <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></span></td></tr>
    <tr><td>🧩 Best workflow app</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>📊 Best explainer</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>🧨 Best falsification</td><td><b>$1000 in Lor credits from Mirendil</b>, judged with the Mirendil team <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:13px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></span></td></tr>
    <tr><td>✨ Open artifact</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>🗳️ Community choice</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>⚡ Best Reproduction on Modal</td><td><b>$5,000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
  </table>
</div>

<div class="pad section">
  <span class="label">Credits &amp; tools</span>
  <h2>What you get</h2>
  <div class="grid">
    <div class="card"><h3>⚡ GPU credits on Modal</h3><p>$100 in <a href="https://modal.com" target="_blank">Modal</a> credits for each of the first 1000 eligible* participants. You need a Modal account with a credit card on file (used for account verification). How to claim: see the email we sent to eligible* participants.</p></div>
    <div class="card"><h3>🌳 Lor credits from Mirendil</h3><p>$200 in credits for <a href="https://mirendil.com/news/meet-lor/" target="_blank">Lor</a>, Mirendil's agentic coding and research tool, for each of the first 500 eligible* participants, then $100 for each of the next 1,000. Lor agents get access to compute, run experiments and can iterate for days. Valid for 1 month, no credit card needed. How to claim: see the email we sent to eligible* participants.</p></div>
    <div class="card"><h3>🚢 LLM credits on Maritime</h3><p>$50 in LLM credits on <a href="https://maritime.sh" target="_blank">Maritime</a> for each of the first 1000 eligible* participants, valid for 1 year. How to claim: see the email we sent to eligible* participants.</p></div>
    <div class="card"><h3>💳 Hugging Face credits</h3><p>$20 for each of the first 1000 eligible* registered participants, then $10 for each eligible* participant who registers after that. We emailed eligible* participants a coupon link to claim them.</p></div>
    <div class="card"><h3>🤖 ML Intern</h3><p>Hugging Face's AI agent for ML work. It can read papers, write code, run jobs and save results to the Hub. <a href="https://huggingface.co/chat/?mode=ml-intern" target="_blank">Try ML Intern</a></p></div>
    <div class="card"><h3>📮 Submission form</h3><p>A Gradio app and MCP server that checks your Space and records your submission. Link: <span class="tbd">Opens Dec 5</span></p></div>
  </div>
</div>

<div class="pad section">
  <span class="label">Timeline</span>
  <h2>Key dates</h2>
  <table>
    <tr><th>Date</th><th>What happens</th></tr>
    <tr><td>Nov 13 (00:00 GMT)</td><td>Registration opens</td></tr>
    <tr><td>Nov 29</td><td>Registration closed</td></tr>
    <tr><td>Nov 30</td><td>Hackathon starts · <b>live now</b></td></tr>
    <tr><td>From Nov 30</td><td>Credits emailed to eligible* participants ✅ sent</td></tr>
    <tr><td>Dec 2, 9am PT</td><td>Modal office hours, live on YouTube: <a href="https://www.youtube.com/live/xIISDN1iFe8" target="_blank">watch the stream</a></td></tr>
    <tr><td>Dec 3, 10am PT</td><td>Mirendil office hours, live on YouTube: <a href="https://www.youtube.com/live/2Dn7iRX1S5U" target="_blank">watch the stream</a></td></tr>
    <tr><td>Dec 5</td><td>Submission form opens</td></tr>
    <tr><td>Dec 13</td><td>Submission deadline (23:59 Anywhere on Earth)</td></tr>
    <tr><td>Late December</td><td>Winners announced</td></tr>
  </table>
</div>

<div class="pad section">
  <span class="label">After the hackathon</span>
  <h2>Everything stays open</h2>
  <p>We will publish the claim list, all submissions, award entries, agent traces and verdicts as open datasets on the Hub. Anyone will be able to see which NeurIPS 2026 results were reproduced.</p>
</div>

<div class="pad section">
  <span class="label">FAQ</span>
  <h2>Questions</h2>
  <details><summary>Do I have to use ML Intern?</summary><p>No. You can use any agent, for example Claude Code, Codex, Cursor or Lor. Say what you used in the submission form. ML Intern is the main focus of the hackathon.</p></details>
  <details><summary>Do I have to use Modal?</summary><p>No. Modal credits are extra GPU compute for anyone who wants it. You only need to run your experiments on Modal to compete for the Best Reproduction on Modal award. Like everyone, you also enter at least one of the five build categories (RL environment, workflow app, explainer, falsification or open artifact), so you are in the running for more than one award.</p></details>
  <details><summary>What if I cannot reproduce the result?</summary><p>Submit it anyway. A careful “falsified” or “inconclusive” verdict is a useful result.</p></details>
  <details><summary>Which awards can I compete for?</summary><p>Any of them. Reproducing at least one paper is the required first step. Then enter at least one of the five build categories (RL environment, workflow app, explainer, falsification or open artifact), or as many as you like. Without a build entry you cannot win any award. With one, you are also in the running for Community choice, and for Best Reproduction on Modal if your experiments ran on Modal.</p></details>
  <details><summary>Why only 5 papers?</summary><p>We want careful work on a few papers, not quick work on many.</p></details>
  <details><summary>Can I change my submission?</summary><p>Yes, as many times as you like until the deadline.</p></details>
  <details><summary>Can I still register?</summary><p>No. Registration closed on Nov 29, the day before the start.</p></details>
  <details><summary>When do I get my credits?</summary><p>They have been sent, to eligible* participants only. We emailed you a coupon link for your HF credits and how to claim each sponsor's credits (Modal, Lor and Maritime). Can't find the email or can't claim a credit? Ask on <a href="https://discord.gg/PPKUsJ9s9J" target="_blank">Discord</a>.</p></details>
  <details><summary>Who can get the participant credits?</summary><p>Only eligible participants: real people who registered with their own Hugging Face account. Bot, spam, duplicate or throwaway accounts do not get credits from Hugging Face or from any sponsor. See the note at the bottom of this page.</p></details>
  <details><summary>What happens to my submission?</summary><p>All submissions are public and open-sourced, and may be used to build open datasets and benchmarks.</p></details>
</div>

<div class="pad section foot">
  <p>Questions: <a href="https://discord.gg/PPKUsJ9s9J" target="_blank">Discord</a> · <a href="https://x.com/Gradio" target="_blank">@Gradio</a> on X</p>
  <p>By taking part you agree to the <a href="https://huggingface.co/terms-of-service" target="_blank">Hugging Face Terms of Service</a>, the <a href="https://huggingface.co/code-of-conduct" target="_blank">Hugging Face Code of Conduct</a> and the <a href="https://huggingface.co/content-policy" target="_blank">Content Policy</a>. Hackathon terms and conditions <span class="tbd">Work in progress</span></p>
  <p class="fn">* <b>Eligible participants:</b> participant credits (from Hugging Face, Modal, Maritime and Mirendil) go only to real people who registered with their own, genuine Hugging Face account. Bot accounts, spam accounts, and duplicate or throwaway accounts created to collect credits are not eligible and will be removed from the count. The organisers decide eligibility and may review accounts before sending credits.</p>
</div>

</div>
```

---

## 16. Key Takeaways for Winning

- **Do not submit a bare reproduction (`No build entry, no award`):** Every single submission must attach at least one of the 5 build categories (RL environment, Workflow app, Explainer, Falsification, or Open artifact). Without a build entry, the form rejects your submission and you cannot win **Best Reproduction on Modal** ($5,000) or **Community choice** ($1,000).
- **Stack multiple awards on one paper:** Pick 1-3 strong papers from the official [2,075-paper claim list](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers) (use [`neurips2026-repro-map`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips2026-repro-map) to filter out missing-repo or blocker papers first), run the experiments on **Modal** (`Spindle` multi-LoRA for parallel multi-seed ablations or `Dojo`), and build 2-4 complementary entries (e.g., an **RL environment** + **Workflow app** + **Explainer** + **Open artifact**, or a deep **Falsification**) all linked to that reproduction.
- **Target Best Reproduction on Modal ($5,000) via compute efficiency:** Kailash (Modal judge) explicitly highlighted getting the maximum science out of a fixed GPU budget using Spindle's multi-LoRA packing and autoscaling, plus clean, re-runnable code and exported Dojo/metric visuals.
- **For Best Falsification ($1,000), avoid nitpicks and false alarms:** Mirendil judges want meaningful scientific falsifications that overturn or qualify the paper's takeaway. Learn from the [ICML 2026 audit](https://huggingface.co/blog/icml-2026-open-reproductions) and [`repro-2512.12602-efla`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2512.12602-efla): test across 5+ matched seeds, check horizon/asymptotic scaling, verify units/loss formulas/padding tokens, write a standalone re-check script (`recheck.py`) to rule out your own bugs, and clearly classify the defect (`paper_error`, `official_code_bug`, `code_paper_mismatch`).
- **For Best RL environment ($1,000), build anti-reward-hacking into the verifier and prove RL learnability:** Study the official [`neurips26-rl-env-faq-2601.20251`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251) and [`neurips26-rl-env-flashkmeans-2603.09229`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-flashkmeans-2603.09229) repos: use an isolated verifier (`network_mode` off / separate subprocess), include negative/cheating baseline tests (e.g., `narrow_ci`, `sandbox_probe`, `wrong_fp16_distances`), post-train an open model (GRPO via TRL/Spindle) on held-out variants, and document base vs. trained reward + reward-hacking audits on the model card.
- **For Best Workflow App & Best Explainer ($1,000 each), nail the architecture and human writing:** Follow [`neurips26-workflow-video-dubber`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber) (two parallel `gr.Workflow` lanes on the same input with pinned requirements and quantitative test measurements) and [`neurips26-explainer-razer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-razer) (single-screen, zero-scroll, interactive visual scene that builds genuine intuition). Write the README motivation sections and the submission-form takeaway **yourself**; agent-written takeaways are disqualified.
- **Protect your eligibility and credits:** Keep everything (Space, scripts, pinned env, full failed+passing logs, agent trace dataset, build artifacts) **public** on the HF Hub, aggressively scrub secrets/emails/home paths (`<HOME>`, `<REDACTED>`) from raw JSONL traces before pushing, set a $0-protected spend cap in ML Intern and Modal before autonomous loops, and monitor Discord (`#neurips2026-ml-intern-repro-hackathon`) for the Dec 5 submission form URL and any credit coupon fixes.
