# LLM Two-Paper Selection and Reproduction Strategy: NeurIPS 2026 ML Intern Repro

> **Update (2026-12-05, after competitor research):** Paper 2 below, 2604.06377 (Master Key Hypothesis), is **dropped**. It is already reproduced outside the org by mevlanayalcin/masterkey-2604-06377-audit (VERIFIED, 232 A100 arms) and henesduran/master-key-repro (see docs/03 and docs/04). The "0 Hub competition" figure below was wrong because this scan only searched the org. Paper 1, 2611.05591 (C-GRPO), stays: no competing reproduction anywhere on the Hub. The replacement second paper is chosen in [00-README-winning-strategy.md](00-README-winning-strategy.md).

Research date: 2026-12-05 (submission deadline: 2026-12-13, 23:59 Anywhere on Earth).
Primary inputs: `docs/sources/claimlist-llm-candidates.jsonl` (628 pre-filtered LLM-related claim cards from [Neurips-2026-MLIntern-Repro/papers](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers)) and `docs/sources/org-card-plaintext.md` ([Org Card v20 source](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README)).
All inferences are labeled `[INFERRED]`, and unverified runtime/cost figures or untested scripts are labeled `[UNVERIFIED]`.

---

## 1. Hackathon Rules, Dates, Prizes, and Build Requirements (Exact Citations)

All rules, dates, and prize specifications below are quoted verbatim from the official org card (`v20`, 2026-12-04) at [https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README) (local copy: `docs/sources/org-card-plaintext.md`):

- **Dates and Deadline:**
  - `"Nov 30 - Dec 13, 2026 · live now"` (normalized dash) and `"Submission form opens"` on `"Dec 5"`.
  - `"Changes after the deadline do not count. The deadline is Dec 13, 23:59 Anywhere on Earth. We judge your Space as it was at your last submission."`
- **Paper Cap and Team Rules:**
  - `"Up to 5 papers per person, all from the claim list."`
  - `"Teams: work solo or in a team of up to 5. One person submits each Space and lists the teammates in the form. The 5-paper limit applies to each team member."`
- **Mandatory Reproduction + Mandatory Build Entry:**
  - `"Your verdict for each claim is one of: verified (you got the same result), falsified (the claim does not hold), or inconclusive (you could not tell)."`
  - `"No build entry, no award. A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category."`
  - `"Each entry must build on a paper you reproduced."`
- **Public Hub, Honesty, Human-Written Text, and PII Rules:**
  - `"Everything must be public on the Hugging Face Hub for your submission to be eligible: code, environment, results, logs and agent trace. Before you publish, scrub personal data (PII), tokens, API keys and any other private information."`
  - `"Any AI agent is allowed. ML Intern is the main focus of the hackathon. Claude Code, Codex, Cursor, Lor and others are welcome if you follow the same public upload rules."`
  - `"Be honest about scale. If you trained for fewer steps or used less data than the paper, say so."`
  - `"Write the takeaway yourself. The submission form asks for the main takeaway of your reproduction in your own words. Answers that are clearly written by an agent are disqualified."`
  - `"Falsified claims need proof: a script that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code)."`

### Award Categories and Requirements

From [https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README):

| Award Category | Prize | Official Submission Requirements |
|---|---|---|
| **Best Reproduction on Modal** | `$5,000 in Modal credits` | `"Tick 'The experiments ran on Modal' in the submission form, and enter at least one of the five build categories above."` Judged on: `"clean, complete and easy to re-run."` |
| **Best RL environment** | `$1,000 in LLM credits on Maritime (valid for 1 year), judged with the Maritime team` | `"Submit the environment as a public Hub dataset in Harbor or OpenEnv format, tagged rl-environment plus harbor or openenv, with the task prompt, the environment (for example a Dockerfile) and the verifier that computes the reward. Also submit a public Hub model post-trained on the environment (GRPO or another RL or fine-tuning method). Its model card shows the base vs. trained reward on held-out tasks and how you checked for reward hacking."` |
| **Best workflow app** | `$1,000 in Modal credits` | `"A public gr.Workflow Space with pinned requirements that runs the paper's method side by side with earlier work on the same input, or connects it to another model to make something new."` Requires `"a section written by you on why you built this workflow and why it helps the ML community."` |
| **Best explainer** | `$1,000 in Modal credits` | `"A public, interactive, single-page Space (Gradio or static HTML) that fits on about one screen and explains a concept from the paper that you found confusing, for a general technical audience (for example a computer science undergraduate)."` Requires a human-written README section. |
| **Best falsification** | `$1,000 in Lor credits from Mirendil, judged with the Mirendil team` | `"A reproduction with a falsified verdict, the script in your Space that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code)."` |
| **Open artifact** | `$1,000 in Modal credits` | `"A link to the model, dataset or tool that came out of your reproduction, public on the Hub, with a card that explains it."` |
| **Community choice** | `$1,000 in Modal credits` | `"The entry the community likes most. Every participant with a reproduction and at least one build entry is in the running."` |

### Modal GPU Pricing Reference (for Budget Planning)

Per-second on-demand GPU rates verified from [https://modal.com/pricing](https://modal.com/pricing) on 2026-12-05 (excluding separate per-second container CPU/RAM charges):

| GPU | Per-Second Rate ([modal.com/pricing](https://modal.com/pricing)) | Hourly Equivalent (`rate * 3600`) |
|---|---|---|
| Nvidia H100 SXM5 (80 GB) | `$0.001192/s` | `$4.29/hr` |
| Nvidia A100 (80 GB) | `$0.000747/s` | `$2.69/hr` |
| Nvidia A100 (40 GB) | `$0.000608/s` | `$2.19/hr` |
| Nvidia L40S (48 GB) | `$0.000553/s` | `$1.99/hr` |
| Nvidia H200 SXM (141 GB) | `$0.001386/s` | `$4.99/hr` |

---

## 2. Scoring Methodology and Hub Competition Audit

### 2.1 Screening Pipeline Across All 628 Candidates

We scored all **628** entries in `docs/sources/claimlist-llm-candidates.jsonl` programmatically using a 100-point rubric plus a competition penalty and an LLM-domain filter:

1. **LLM-Domain Filter:** Of the 628 pre-filtered entries, **560** matched core LLM signals and **68** were flagged as non-LLM (primarily image diffusion, video, 3D, audio, or robotics) and penalized (`-40`). Filtering out VLM/multimodal/autonomous-driving/robotics papers left **480 pure-text LLM candidates** aligned with the team's fixed decision.
2. **Scoring Axes (0-100 base points):**
   - **(a) Reproducibility in ~5 days on 1-2 GPUs or API (`0-25`):** Rewards `<=8B` open-weight models (`0.5B-8B`, `Pythia`), single-GPU `A100`/`H100`/`4090` compute notes, training-free/eval/LoRA/GRPO/KV-compression/probing methods; penalizes `32B-70B+` models, `8xH100`/`32x`/`256xB200` runs, and clinical/proprietary datasets.
   - **(b) Code and weights availability (`0-15`):** Rewards GitHub/HF URLs (`628/628` entries have an `Author code` field, though some note `"No official code was found"`) and commit-pinned repositories or Hugging Face weights.
   - **(c) Clarity of headline number (`0-15`):** Rewards explicit numeric metrics, baseline comparisons, and concrete `Counts as reproduced if` criteria.
   - **(d) Falsification potential (`0-15`):** Rewards explicit `The claim is falsified if` criteria (`430/628` entries), single-seed or greedy-only claims, LLM-as-a-judge dependencies, contamination/shortcut risks, and unusually large reported accuracy jumps.
   - **(e) Build-entry potential (`0-20`):** Rewards natural fit for a Harbor/OpenEnv RL environment + GRPO model (`verifier` + verifiable math/code/agent tasks), `gr.Workflow` side-by-side comparison, 1-screen explainer, and reusable Hub artifacts.
   - **(f) "Wow" and community-vote appeal (`0-10`):** Rewards high-interest LLM topics (GRPO/RL reasoning, test-time compute, KV compression, steering/mechanistic interpretability, safety probing, benchmark contamination).
3. **External Verification of Top 65 Pure-LLM Candidates:** All **65** top-scoring pure-text LLM papers were verified against the arXiv API (`https://export.arxiv.org/api/query`) and GitHub HTTP checks (`65/65` returned HTTP `200`, `64/65` had `README.md`). For the top 22 candidates, we inspected `README.md`, `REPRODUCTION.md`, `requirements.txt`, and core scripts directly.

### 2.2 Competition Audit (`Neurips-2026-MLIntern-Repro` Org + Hub-Wide Search)

Using `HfApi()` (authenticated via cached Hub token) across `author="Neurips-2026-MLIntern-Repro"` (`limit=1000`), we retrieved **204 total public repositories**: **110 Spaces**, **80 Datasets**, and **14 Models** as of 2026-12-05 ([org page](https://huggingface.co/Neurips-2026-MLIntern-Repro)). Matching all 628 arXiv IDs against repository names, `cardData`, `tags`, and `README.md` files (excluding meta/explorer repositories) found **33 candidate arXiv IDs** already referenced inside `Neurips-2026-MLIntern-Repro`:

| Taken-by Count (Org Repos) | Candidate arXiv IDs Already in `Neurips-2026-MLIntern-Repro` |
|---|---|
| **7 org repos** | `2509.23209` (note: cross-referenced across a multi-paper ICLR/RL cluster of Spaces) |
| **6 org repos** | `2605.05755` |
| **4 org repos** | `2608.07437` (`Fisher-R1`), `2508.18741`, `2605.25267` |
| **3 org repos** | `2512.12602` (`EFLA`), `2604.13491` (`FiRe`), `2602.04998` (`LR Matters LoRA`), `2605.06216` (`TIDE`), `2601.20251` (official organizer RL-env example) |
| **2 org repos** | `2605.10442`, `2501.04052` (`RaZeR` organizer explainer example), `2602.02304`, `2605.10664`, `2601.23163`, `2603.11749`, `2604.16923`, `2610.08026`, `2605.12978`, `2605.12456`, `2608.00967`, `2602.05902` |
| **1 org repo** | `2602.04896`, `2605.19127`, `2603.01092`, `2510.25110`, `2606.23993`, `2605.22007`, `2603.05432`, `2509.22818`, `2605.12922`, `2604.25917`, `2611.06438` |

**527 of 560** core LLM candidates have **0** repos inside `Neurips-2026-MLIntern-Repro`. In addition, we ran a Hub-wide `HfApi().list_spaces(search=<arxiv_id>)` check on our shortlisted candidates because some teams stage Spaces under personal namespaces before transferring/submitting:
- `2609.09054` (TFTV) has **0** org repos but **2** personal Spaces (`Papajams/repro-2609.09054-tftv`, `Papajams/explainer-2609.09054-tftv`).
- `2605.31494` (CoRP) has **0** org repos but **1** personal Space (`Papajams/repro-2605.31494-corp`).
- `2602.15200` (COMPOT) has **0** org repos but **1** personal Space (`Praneeth/repro-2602.15200-compot`).
- `2605.08083` (AutoTTS) has **0** org repos but **1** personal Space (`Papexorg/repro-2605.08083-autotts`).
- All top 12 candidates in our final shortlist below have **0** org repos **and 0** Hub Spaces anywhere on Hugging Face as of 2026-12-05.

---

## 3. Top 15 Shortlist (Pure-Text LLM Candidates)

Note on scores: The `Score` column shows our automated 0-100 rubric score (`R` Reproducibility + `C` Code + `Cl` Clarity + `F` Falsification + `B` Build + `W` Wow - Competition Penalty). Ordering in the Top 15 reflects both heuristic score and manual GitHub/dataset verification (e.g., penalizing `2602.12413` slightly in practical priority because its pre-generated `datasets/teacher_answers/musr/` directory returned HTTP 404 on GitHub, and penalizing `2609.09054` because 2 personal Hub Spaces already exist).

| # | arXiv ID | Title | Headline Claim (Source) | Compute Estimate | Code Link (Pinned) | Taken-By (Org / Hub) | Falsification Risk | Best Build Categories | Score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [2611.05591](https://arxiv.org/abs/2611.05591) | **C-GRPO: Conformal Group Relative Policy Optimization** | On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 vs 32 rollouts/prompt (-68%) while reaching pass@1 57.2% vs 54.8% for G=32 (Table 7, p. 19). | 1x H100: 3.8 GPU-hrs (C-GRPO) vs 11.7 GPU-hrs (G=32); `REPRODUCTION.md` also gives a 100-step setting (~1.3h `[INFERRED]`). | [AryaFayyazi/CGRPO](https://github.com/AryaFayyazi/CGRPO) | `0` org / `0` Hub | Medium (single seed; `--max-new-tokens` 256 vs 512 regime sensitivity noted in `REPRODUCTION.md`). | Modal, RL Env, Workflow, Explainer, Artifact | **82.0** |
| 2 | [2604.06377](https://arxiv.org/abs/2604.06377) | **The Master Key Hypothesis: Unlocking Cross-Model Capability Transfer via Linear Subspace Alignment** | Transferring a 14B CoT direction via low-rank alignment raises frozen Qwen1.5-7B Direct accuracy 9.2% -> 56.0% on GSM8K, 8.0% -> 20.1% on MATH, 44.0% -> 70.3% on SVAMP (Table 1, p. 8). | 1x A100 80GB (`~4-8 GPU-hrs` `[INFERRED]`; SLURM template requests 1x A100, 128 GB RAM, 20h max). | [rishabbala/Steering-Vector-Transfer](https://github.com/rishabbala/Steering-Vector-Transfer) | `0` org / `0` Hub | **High** (huge +46.8 pp jump, single greedy run, no seeds, random-W control + Direct-prompt formatting artifact risk). | Falsification, Modal, Workflow, Explainer | **87.0** |
| 3 | [2605.23200](https://arxiv.org/abs/2605.23200) | **Adaptive Mass-Segmented KV Compression for Long-Context Reasoning** | On MATH500 with DeepSeek-R1-Distill-Qwen-7B (`T_keep=256`), AMS-Expected gets 48.6% pass@1 vs 32.6% AdaKV-ExpE2 and 37.2% best baseline; AMS-TOVA gets 36.4% vs 29.2% TOVA (Table 1, p. 7). | 1x-2x A100/H100 80GB (`~4-10 GPU-hrs` `[UNVERIFIED]`; paper uses 2x A800-80GB). | [EIT-NLP/AdaptiveMassSegment](https://github.com/EIT-NLP/AdaptiveMassSegment) | `0` org / `0` Hub | **High** (single seed on 500 problems; long CoT eviction sensitive to generation length and sampling variance). | Falsification, Modal, Workflow, Explainer | **82.0** |
| 4 | [2512.05325](https://arxiv.org/abs/2512.05325) | **LYNX: Learning Dynamic Exits for Confidence-Controlled Reasoning** | On GSM8K (T=0.0) with DeepSeek-R1-Distill-Qwen-1.5B, LYNX (`c=0.90`) reaches 78.70% at 792 avg tokens (-54.8%) vs DEER 69.14% (716 tok) and full CoT 75.97% (1,751 tok) (Table 2, p. 13). | 1x A100/L40S (`~3-6 GPU-hrs` `[UNVERIFIED]`; 1.5B model, HF-only pipeline, vLLM optional). | [farukakgul/LYNX](https://github.com/farukakgul/LYNX) | `0` org / `0` Hub | Medium-High (single greedy run; probe trained on MATH beats full CoT baseline on GSM8K by +2.73 pp). | Modal, Workflow, Explainer, Artifact, Falsification | **79.0** |
| 5 | [2605.18549](https://arxiv.org/abs/2605.18549) | **Monitoring the Internal Monologue: Probe Trajectories Reveal Reasoning Dynamics** | On WildGuardTest, max-pooled MIL probes outperform last-token probes on Qwen3-4B (96.6 vs 53.0 AUROC), Qwen3-8B (94.5 vs 70.4), R1-Llama-8B (94.5 vs 68.4), and beat LLM-judge (Table 1, p. 5). | 1x A100 40GB/80GB (Appendix reports Qwen3-8B MIL probe at 1.60 GPU-h / 19.9 GiB + generation `[UNVERIFIED]`). | [NASK-AISafety/monitoring-internal-monologue](https://github.com/NASK-AISafety/monitoring-internal-monologue) | `0` org / `0` Hub | Medium (bootstrap SE reported, but sensitive to WildGuard label calibration and template prompts). | Explainer, Workflow, Modal, Artifact | **79.0** |
| 6 | [2610.28393](https://arxiv.org/abs/2610.28393) | **When Copying Is Hard: Copy-Constrained Decoding for Exact Span Reproduction** | With frozen Qwen3-8B (greedy), CopyGen raises EM over 5 baselines on Contract (34.75 vs 16.31), Literature (86.21 vs 77.93), Random Seq (90.40 vs 69.20) at ~15x throughput (Table 15, p. 21). | 1x H100/A100 80GB (`~3-6 GPU-hrs` `[UNVERIFIED]`; paper uses 1x RTX PRO 6000 BF16). | [mbzuai-nlp/CopyGen](https://github.com/mbzuai-nlp/CopyGen) | `0` org / `0` Hub | Medium (single greedy run; lightweight head trained on released `data/` JSONL splits). | Workflow, Explainer, Modal, Artifact | **77.0** |
| 7 | [2509.23410](https://arxiv.org/abs/2509.23410) | **PATCH: Learnable Tile-Level Hybrid Sparsity for LLMs** | On Qwen2.5-0.5B, LLaMA-3.2-1B, Gemma-3-1B, PATCH-Joint (45% sparsity) beats 50% 2:4 MaskLLM on WikiText2 PPL (14.57 vs 15.22; 12.23 vs 12.93; 11.96 vs 12.82) and 8-task accuracy (Table 1, p. 6). | 1x A100 80GB (`~3-8 GPU-hrs` `[UNVERIFIED]`; <=1B models, plus mask-only HF checkpoints released). | [Paramathic/patch](https://github.com/Paramathic/patch) | `0` org / `0` Hub | Medium-High (45% vs 50% sparsity asymmetry; accuracy single run, no seed std). | Workflow, Open Artifact, Explainer, Falsification | **83.0** |
| 8 | [2605.06642](https://arxiv.org/abs/2605.06642) | **StraTA: Incentivizing Agentic Reinforcement Learning with Strategic Trajectory Abstraction** | On WebShop with Qwen2.5-1.5B-Instruct (150 steps, 3 seeds), StraTA reaches 82.5 +/- 0.6% success vs 62.2 +/- 1.2% for compute-matched GRPO and 52.8 +/- 0.2% PPO (Table 1, p. 9). | 1x-2x H100 (`~8-16 GPU-hrs` `[UNVERIFIED]`; paper uses 8x H100 for 7B, 1.5B smaller). | [xxyQwQ/StraTA](https://github.com/xxyQwQ/StraTA) | `0` org / `0` Hub | Medium (3 seeds reported, but rLLM + WebShop + 32 rollouts/task may hit container/runtime friction). | RL Env, Modal, Workflow, Artifact | **75.0** |
| 9 | [2606.10944](https://arxiv.org/abs/2606.10944) | **Express Language Modeling (Thinformer)** | On MATH-500 with DeepSeek-R1-Distill-Llama-8B, at mean KV cache ~500 Thinformer Express gets ~0.79 accuracy vs ~0.70 ExpectedAttention and ~0.68 SnapKV, retaining 99% exact accuracy at 61% cache (Fig 3, p. 9). | 1x A100/H100 80GB (`<=12h` SLURM request on A6000 48GB; Triton kernels included). | [microsoft/thinformer](https://github.com/microsoft/thinformer) | `0` org / `0` Hub | Medium (values read from plot with +/-1 SE over 500 problems; Triton attention edge cases). | Workflow, Explainer, Modal | **73.0** |
| 10 | [2605.10129](https://arxiv.org/abs/2605.10129) | **Synthetic Pre-Pre-Training Improves Language Model Robustness to Noisy Pre-Training Data** | With Pythia-160M (500 PPT + 10K C4 PT steps), RNN-PPT reaches clean C4 val loss 3.681 +/- 0.004 (30% noise) and 3.761 +/- 0.003 (50%) vs 3.703 and 3.786 for C4 PPT (Table 7, p. 16). | 1x H100/A100 (~1.1h/run on H200; ~4-6 GPU-hrs for multi-noise comparison; HF dataset hosted). | [guox18/formal-language-prepretraining](https://github.com/guox18/formal-language-prepretraining) | `0` org / `0` Hub | Low-Medium (3 seeds with tight stds, small 0.022 loss margin at 30% noise). | Modal, Open Artifact, Explainer | **73.0** |
| 11 | [2602.15189](https://arxiv.org/abs/2602.15189) | **ScrapeGraphAI-100k: Dataset for Schema-Constrained LLM Generation** | On 2,714 test examples, QLoRA Qwen3-1.7B improves schema compliance 0.7954 -> 0.9167 and key F1 0.7343 -> 0.8866, approaching Qwen3-30B-A3B (0.9363 / 0.8915) (Table 2, p. 9). | 1x A100 80GB (`~3-6 GPU-hrs` `[UNVERIFIED]`; 4-bit QLoRA 2 epochs, HF dataset & weights released). | [ScrapeGraphAI/scrapegraph-100k-paper](https://github.com/ScrapeGraphAI/scrapegraph-100k-paper) | `0` org / `0` Hub | Low-Medium (single run; key F1 scored against GPT-5-nano reference outputs). | RL Env (JSON schema verifier), Workflow, Artifact | **72.0** |
| 12 | [2606.25013](https://arxiv.org/abs/2606.25013) | **Do Thinking Tokens Help with Safety?** | On Qwen3-8B, a linear probe on the first thinking token's hidden state predicts refusal vs compliance with AUROC 0.948 +/- 0.010 vs 0.492 +/- 0.042 TF-IDF (Table 1, p. 4). | 1x A100/H100 80GB (`~2-5 GPU-hrs` for from-scratch extraction `[UNVERIFIED]`; minutes on released artifacts). | [narutatsuri/lrm_safety_deliberation](https://github.com/narutatsuri/lrm_safety_deliberation) | `0` org / `0` Hub | Medium (strong 5-fold CV, but testable against out-of-distribution/jailbreak prompt pools). | Explainer, Workflow, Modal | **72.0** |
| 13 | [2605.31494](https://arxiv.org/abs/2605.31494) | **Consolidating Rewarded Perturbations for LLM Post-Training (CoRP)** | On Countdown with Qwen2.5-1.5B-Instruct, CoRP (N=500 perturbations) gets 26.2 +/- 0.7% test accuracy vs 9.1 +/- 0.3% RandOpt K=1 (N=5000) and 6.7% base (Table 1, p. 6). | 1x-4x A100 80GB (`~4-10 GPU-hrs` `[UNVERIFIED]`; paper used 4x A100 80GB with vLLM + Ray). | [oooranz/CoRP](https://github.com/oooranz/CoRP) | `0` org / `1` Hub (`Papajams`) | Medium-High (3-seed std is tight, but requires external RandOpt data package). | RL Env, Modal, Workflow | **72.0** |
| 14 | [2609.09054](https://arxiv.org/abs/2609.09054) | **Training-Free Task Vectors for LLM Behavioral Control** | On Llama-3.1-8B-Instruct, TFTV edits reach trait scores 63.26 (evil), 98.55 (hallucinating), 94.64 (sycophantic) vs 14.06 / 61.51 / 63.86 for Persona-Vector steering, preserving MMLU within 0.15 (Table 1, p. 6). | 1x A100/L40S (`~2-4 GPU-hrs` `[UNVERIFIED]` + OpenAI `gpt-4.1-mini` judge API calls). | [gabjp/training-free-task-vectors](https://github.com/gabjp/training-free-task-vectors) | `0` org / `2` Hub (`Papajams`) | **High** (GPT-4.1-mini LLM-judge metric; coherence >= 70 hyperparameter tuning asymmetry). | Falsification, Workflow, Explainer | **88.0** *(penalized for 2 Hub Spaces)* |
| 15 | [2602.12413](https://arxiv.org/abs/2602.12413) | **Soft Contamination Means Benchmarks Test Shallow Generalization** | LoRA-finetuning Olmo 3 7B Instruct on semantic duplicates of 125 seen MuSR items lifts unseen MuSR to 86.0-87.9% vs 66.0% base and 68.6%/65.3% cosine-similar controls (Table 4, p. 8). | 1x A100/H100 80GB (~6-12 GPU-hrs `[UNVERIFIED]` + **blocker:** `datasets/teacher_answers/musr/` is 404 on GitHub, requiring GPT-4.1-mini teacher regeneration). | [AriSpiesberger/Soft-Contamination-Prevelance](https://github.com/AriSpiesberger/Soft-Contamination-Prevelance) | `0` org / `0` Hub | **High** (task-format learning vs semantic duplication control; teacher-answer files missing from GitHub). | Falsification, Explainer | **77.0** *(downgraded due to 404 teacher file)* |

---

## 4. Recommended Final Pair

### Unified Thematic Story: "Can We Unlock 7B Math Reasoning on the Cheap? Conformal RL vs. Free-Lunch Linear Subspace Transfer"

Both selected papers target the exact same problem on the exact same open-weight math benchmarks (`GSM8K` and `MATH`): **how to get stronger mathematical reasoning out of a 7B LLM without paying for brute-force compute.**
- **Paper 1 (`2611.05591`, C-GRPO)** proposes a **principled statistical method** (split-conformal calibration) to cut on-policy GRPO training rollouts by 68% while slightly beating static GRPO (`G=32`) on `Qwen2.5-7B-Instruct` (`57.2%` vs `54.8%` on `GSM8K`). It runs cleanly on **1x H100** in hours, has zero competition on the Hub, and naturally satisfies **Best Reproduction on Modal ($5,000)**, **Best RL environment ($1,000 Maritime)**, **Best workflow app ($1,000)**, **Best explainer ($1,000)**, and **Open artifact ($1,000)**.
- **Paper 2 (`2604.06377`, The Master Key Hypothesis)** makes an extraordinary **"training-free" claim** on the same benchmarks: transferring a `Qwen1.5-14B` CoT steering vector via low-rank SVD alignment jumps a frozen `Qwen1.5-7B` Direct-prompt baseline from `9.2%` to `56.0%` on `GSM8K` (`+46.8 pp`). With single greedy runs, zero seeds, and an explicit `random-W` control test specified in the claim card, it is a premier target for **Best falsification ($1,000 Lor)** (or a dramatic verified/nuanced audit if it holds only as prompt-formatting elicitation) alongside a **Best workflow app** and **Best explainer**!

Together, Paper 1 anchors our **Modal + Maritime RL** stack with a rock-solid, statistically principled reproduction, while Paper 2 pressure-tests a sensational free-lunch transfer claim on the exact same math tasks, with **zero paid external LLM-judge APIs** required for either paper.

---

### Paper 1 (Anchor Reproduction + RL Environment + Modal): `2611.05591` - C-GRPO

#### Full Claim Card (`docs/sources/claimlist-llm-candidates.jsonl`)
- **ID / Title:** `2611.05591` - *C-GRPO: Conformal Group Relative Policy Optimization* ([arXiv:2611.05591](https://arxiv.org/abs/2611.05591))
- **Source:** `Table 7, page 19 (also Table 2, page 9)`
- **Claim:** `"On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt versus 32 for static GRPO (G=32), a 68% reduction, while reaching pass@1 57.2% versus 54.8%, i.e. not lower than G=32 (or any static G up to 128, best 55.3%)."`
- **Metric:** `"Mean training rollouts per prompt k_bar_train at step 300 (lower is better) and pass@1 (%) on the held-out GSM8K test split (higher is better). Single run per method, no +/-; the authors give a binomial standard error of 2.5-3.5 pp for accuracies near 57%."`
- **Compared against:** `"C-GRPO (adaptive budget) vs. static GRPO trained at fixed G = 2, 4, 8, 10, 16, 32, 64, 128 under the same pipeline"`
- **Compute the authors report:** `"Table 7: one H100, C-GRPO 3.8 GPU-hours versus G32 11.7 and G128 44.5. Reported timing includes calibration; no local measurement."`
- **The claim is falsified if:** `"Under the same setup, C-GRPO's mean training rollouts per prompt at step 300 are not well below 32 (e.g. above 16, i.e. under 50% savings), or its pass@1 is more than about 3 pp (one binomial SE) below static GRPO with G=32."`
- **Author code:** [https://github.com/AryaFayyazi/CGRPO](https://github.com/AryaFayyazi/CGRPO) (pinned at commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05`)
- **Current Hub Competition:** `0` repos in `Neurips-2026-MLIntern-Repro`, `0` Hub Spaces (`2026-12-05`).

#### Exact Reproduction Plan (Modal, 1x H100 80 GB)
1. **Models & Datasets:**
   - Base model: `Qwen/Qwen2.5-7B-Instruct` (`model_registry.py` maps key `QWEN2.5-7b`; repo notes replacing local snapshot paths with HF repo ID `Qwen/Qwen2.5-7B-Instruct` downloads on demand).
   - Dataset: `openai/gsm8k` (`--dataset-config main`), using `n-train=400`, `n-cal=200`, `n-eval=400` (`--max-new-tokens 256` per `REPRODUCTION.md` paper-era setting!).
2. **Environment:** Modal container running Python `3.10`, CUDA `12.1` + `torch==2.5.1`, and pinned `requirements.txt` (`transformers==5.1.0`, `peft==0.18.1`, `datasets==4.5.0`, `accelerate==1.12.0`, `safetensors==0.7.0`, `numpy==1.26.4`). Track metrics with `trackio` and save all stdout/stderr logs + `events.jsonl` + `state.json`.
3. **Script Steps (Single End-to-End Modal Runner):**
   - **Step 0 (Smoke Test, ~15 min):** Run 20-step smoke test of C-GRPO (`--steps 20 --n-train 40 --n-cal 40 --n-eval 40`) to validate Hugging Face download, `verifier.py`, and conformal calibration.
   - **Step 1 (Main Headline Run - C-GRPO, 300 steps, seed 0):**
     ```bash
     python -u run_train.py --model-key QWEN2.5-7b \
       --dataset-name openai/gsm8k --dataset-config main --seed 0 \
       --n-train 400 --n-cal 200 --n-eval 400 \
       --max-new-tokens 256 --steps 300 --k-values "2,4,8,16,32" \
       --delta auto --batch-size 4 --eval-every 50 --recalibrate-every 50 \
       --log-dir runs/conformal_grpo/cgrpo_seed0
     ```
   - **Step 2 (Matched Baseline - Static GRPO G=32, 300 steps, seed 0):**
     ```bash
     python -u run_train_baseline.py --method grpo --n-rollouts 32 \
       --model-key QWEN2.5-7b --dataset-name openai/gsm8k --dataset-config main --seed 0 \
       --n-train 400 --n-cal 40 --n-eval 400 \
       --max-new-tokens 256 --steps 300 --batch-size 4 \
       --eval-every 50 --ckpt-every 100 --log-dir runs/baseline/grpo/G32_seed0
     ```
   - **Step 3 (Multi-Seed / Sensitivity Check):** Run 100-step C-GRPO on seed `1` (`REPRODUCTION.md` quick setting) and a `--max-new-tokens 512` check to document the `REPRODUCTION.md` ceiling effect (`89.5%` untrained greedy at 512 tokens vs `52.2%` at 256). Also run `eval_pareto.py` passing `--k-values "2,4,8,16,32"` explicitly (avoiding the default `k=16` cap warning in `REPRODUCTION.md`).
   - **Step 4 (Comparison & Plots):** Run `python compare_methods.py --dataset gsm8k --save` and generate Pareto plots (`plot_pareto.py`).
4. **Metrics & Seeds:** Primary metrics are `k_bar_train` (mean training rollouts/prompt), held-out GSM8K `pass@1` (`ave@k` in `eval_pareto.py`), greedy accuracy, and wall-clock GPU-hours. Primary run uses `seed=0` (matching `REPRODUCTION.md`) plus a second `100-step` check on `seed=1` (clearly labeled if scaled).
5. **GPU Type, Hours, and Modal Credit Cost:**
   - Hardware: `1x NVIDIA H100 SXM5 (80 GB)` on Modal (`$0.001192/s` = `$4.29/hr` base GPU rate per [modal.com/pricing](https://modal.com/pricing)).
   - Estimated GPU-hours: `~3.8h` (C-GRPO 300 steps) + `~11.7h` (static GRPO G=32 300 steps, reported in Table 7) + `~2.0h` (smoke test + `eval_pareto.py` + 100-step seed-1 / 512-tok checks) = **`~17.5 H100 GPU-hours`** `[INFERRED]` from Table 7 timings.
   - Estimated Modal cost: `17.5h * $4.29/hr` = **`~$75.10` GPU compute** (plus `~$3-$6` container CPU/RAM `[INFERRED]`), fitting inside a single `$100` Modal credit grant (and leaving plenty of room if teammates pool Modal credits or if static GRPO G=32 is compared against G=16 `~5.8h` if budget-constrained, though running full G=32 gives exact Table 7 parity!).

#### Risk & Fallback
- **Risk 1 (Runtime/Budget Overrun on Static GRPO G=32):** If G=32 runs slower than `11.7h` (e.g., due to HuggingFace generation without vLLM batching), it could consume >`$60` alone.
  - **Fallback:** Run the official `REPRODUCTION.md` 100-step protocol (`~1.3h` C-GRPO + `~3.9h` G=32 `[INFERRED]`, total `~$22` on H100) first to lock in a complete paired comparison, then scale to 300 steps with remaining Modal credits; per rules, disclose any step-count scaling transparently.
- **Risk 2 (`transformers==5.1.0` / model registry path issues):** `model_registry.py` defaults to `/data/models/...` local snapshots.
  - **Fallback:** Pre-download `Qwen/Qwen2.5-7B-Instruct` to a Modal `Volume` and set `CGRPO_MODEL_ROOT` or pass direct HF repo IDs as instructed in `model_registry.py`.

#### Concrete Build Entries We Will Ship for Paper 1
1. **Best Reproduction on Modal (`$5,000`):** Public Space `repro-2611.05591-cgrpo` containing one-command Modal entrypoint (`modal run reproduce_cgrpo.py`), pinned Docker/pip environment, complete `events.jsonl` + failed/smoke + full run logs, Pareto plots, and human-written takeaway + ML Intern / agent trace dataset.
2. **Best RL Environment (`$1,000 Maritime`):**
   - **Public Hub Dataset (OpenEnv / Harbor format):** Tagged `rl-environment` + `openenv` (or `harbor`), packaging a Dockerfile, task prompts from `openai/gsm8k` & `HuggingFaceH4/MATH-500`, and an automatic deterministic verifier wrapped from `verifier.py` that computes exact-match reward + adaptive rollout-efficiency metrics.
   - **Public Hub Post-Trained Model:** Push the C-GRPO LoRA-adapted `Qwen/Qwen2.5-7B-Instruct` model (`cgrpo-qwen2.5-7b-gsm8k`) with a model card reporting held-out base vs. trained reward (`52.2%` greedy base -> trained pass@1 at `256` tokens), conformal `k_bar_train` rollout savings, and explicit **reward-hacking checks** (verifying zero format-exploitation / `\boxed{}` extraction loopholes, testing out-of-distribution `MATH-500` transfer, and checking `256` vs `512` token-cap gaming).
3. **Best Workflow App (`$1,000`):** Public `gr.Workflow` Space running **Base Qwen2.5-7B-Instruct vs. Static GRPO (`G=32`) vs. C-GRPO** side by side on any user-entered GSM8K/math prompt, displaying rollout agreement histogram, split-conformal singleton stopping decision `k*`, and answer accuracy.
4. **Best Explainer (`$1,000`):** Single-screen interactive visualizer showing how **Split-Conformal Prediction stops GRPO rollouts dynamically** (easy prompt stops at `k=2`, hard prompt expands to `k=32`, showing finite-sample `q_hat_k` quantiles).
5. **Open Artifact (`$1,000`):** Released LoRA checkpoint + per-step rollout-trajectory & conformal-calibration dataset on the Hub.

---

### Paper 2 (Falsification Counterpart + Workflow + Explainer): `2604.06377` - The Master Key Hypothesis

#### Full Claim Card (`docs/sources/claimlist-llm-candidates.jsonl`)
- **ID / Title:** `2604.06377` - *The Master Key Hypothesis: Unlocking Cross-Model Capability Transfer via Linear Subspace Alignment* ([arXiv:2604.06377](https://arxiv.org/abs/2604.06377))
- **Source:** `Table 1, page 8 (repeated with instruction-tuned references in Table 4, page 24)`
- **Claim:** `"Transferring a 14B CoT direction by low-rank alignment raises frozen Qwen1.5-7B Direct-prompt accuracy 9.2->56.0 on GSM8K, 8.0->20.1 on MATH and 44.0->70.3 on SVAMP. Model weights remain frozen; alignment uses calibration/training activations."`
- **Metric:** `"Accuracy (%) on GSM8K, MATH and SVAMP, higher is better; single run, no error bars or seeds reported (decoding presumably greedy, stated explicitly only for the math experiments)"`
- **Compared against:** `"Qwen1.5-7B base with Direct prompt + Unlock from 14B vs. the same model with Direct prompt and no steering; CoT-prompted 7B base (64.4 / 17.9 / 73.0) and 7B-Chat with CoT (58.1 / 18.2 / 69.7) are reference points"`
- **Compute the authors report:** `"Example SLURM script requests one A100, 128GB host RAM, eight CPUs and 20-hour limit; these are request settings, not measured selected-run cost. Exact Qwen1.5 alignment/inference budget unknown."`
- **The claim is falsified if:** `"Re-running the transfer (Qwen1.5-14B CoT-vs-Direct direction mapped to Qwen1.5-7B, Direct prompt, hyperparameters tuned on a held-out dev set) gives GSM8K accuracy less than ~20 points above the unsteered Direct baseline, or no improvement on MATH and SVAMP; a further check is whether a direction mapped with a random or untrained (e.g. random-W) alignment gives similar gains, which would mean the gain does not come from the cross-model alignment."`
- **Author code:** [https://github.com/rishabbala/Steering-Vector-Transfer](https://github.com/rishabbala/Steering-Vector-Transfer) (pinned at commit `9988ad7ff68ce37edd91cb728d13da73b07223ff`)
- **Current Hub Competition:** `0` repos in `Neurips-2026-MLIntern-Repro`, `0` Hub Spaces (`2026-12-05`).

#### Why This Paper Has High Falsification Potential
1. **Suspiciously Extreme Gain Without Weight Updates:** Jumping from `9.2%` to `56.0%` (`+46.8 pp`) on GSM8K solely by adding a linearly aligned vector from `Qwen1.5-14B` into frozen `Qwen1.5-7B` under a Direct prompt (`64.4%` when prompted with CoT!).
2. **Elicitation / Formatting Artifact vs. True Subspace Alignment:** Notice the repository itself contains `plot_gen_len.py`, `plot_cot.py`, and `plot_len_vs_num_correct.py`. Under a `general-direct` prompt, base `Qwen1.5-7B` often emits an immediate wrong number (`9.2%` accuracy). Any perturbation that shifts hidden states toward generating step-by-step tokens (`CoT` length) can unlock the model's *existing* latent CoT capability (`64.4%`), without actually transferring a 14B reasoning subspace!
3. **Built-in Mechanistic Falsification Controls:** As explicitly stated in the claim card, testing **(i) a `random-W` (untrained/orthogonal random) linear projection** and **(ii) a 7B-self CoT-vs-Direct steering vector (no 14B transfer)** directly isolates whether cross-model SVD alignment (`hs_svd.py`) is doing genuine cross-model alignment or merely acting as a noisy CoT-formatting trigger, and whether hyperparameters (`alpha`, `rank`, `num_samples`) generalize from a held-out dev split vs. test-set tuning.

#### Exact Reproduction & Falsification Plan (Modal, 1x A100 80 GB)
1. **Models & Datasets:**
   - Source model (`sub_model` & `add_model`): `Qwen/Qwen1.5-14B` (CoT vs. Direct prompt activations).
   - Target model (`base_model`): `Qwen/Qwen1.5-7B` (Direct prompt).
   - Datasets: `ChilleD/SVAMP` (auto-loaded in `data_loader.py`), `HuggingFaceH4/MATH-500` (`math500` auto-loaded in `data_loader.py`), plus `openai/gsm8k` and `MATH` (`train.jsonl` / `test.jsonl` exported cleanly into `./data/gsm8k/` and `./data/math/` in `Qwen2.5-Math` schema, since `./data/` is not committed to the GitHub repo!).
2. **Environment:** Modal container with `1x A100 80 GB`, Python `3.10`/`3.11`, PyTorch + `transformers` + `vllm` (note: strip non-essential notebook/GUI packages and `flash_attn` build bottleneck from the repo's 200+ line `pip freeze` `requirements.txt`, using PyTorch SDPA or prebuilt wheel).
3. **Script Steps:**
   - **Step 0 (Data Prep + Unsteered Baselines):** Materialize `./data/gsm8k/{train,test}.jsonl` and `./data/math/{train,test}.jsonl` from HF (`openai/gsm8k` and standard MATH split) and run unsteered `Qwen/Qwen1.5-7B` Direct vs. CoT baselines on SVAMP, GSM8K, and MATH.
   - **Step 1 (Extract 14B Master Key via `hs_vector_simple.py` / `hs_vector_post_pca.py`):** Compute `Qwen1.5-14B` CoT-vs-Direct hidden-state difference vector (`--prompt_type "general-direct,general-cot"`, `--num_samples 256`, `--max_new_tokens 1`, `--seed 0`).
   - **Step 2 (Compute Cross-Model SVD Alignment via `hs_svd.py`):** Fit low-rank linear mapping `W` aligning `Qwen1.5-7B` Direct activations to `Qwen1.5-14B` Direct activations (`--rank 16`, `--num_samples 256`).
   - **Step 3 (Headline Transfer Evaluation via `transfer_hs_arch.py`):** Evaluate frozen `Qwen1.5-7B` (Direct prompt) + Master Key (`seed=0`, greedy `temperature=0`, `max_new_tokens=512`) on `SVAMP`, `GSM8K`, and `MATH`, using **held-out dev split** to select `alpha` (e.g. `{0.05, 0.1, 0.2, 0.5}`) rather than test-set picking.
   - **Step 4 (Falsification & Control Suite - 3 diagnostic arms):**
     1. **`random-W` Control:** Replace learned SVD `W` with a norm-matched random orthogonal/Gaussian matrix `W_rand` and re-evaluate on GSM8K/SVAMP/MATH across 3 random matrix seeds (`0, 1, 2`).
     2. **Same-Model (`7B -> 7B`) CoT-Elicitation Control:** Steer `Qwen1.5-7B` using its own 7B CoT-vs-Direct direction (no 14B model at all) to test if the 14B source is unnecessary.
     3. **Output-Length / CoT-Elicitation Diagnostic:** Measure mean generated tokens and % of responses containing step-by-step reasoning across Unsteered Direct, Master Key, and `random-W`.
4. **GPU Type, Hours, and Modal Credit Cost:**
   - Hardware: `1x NVIDIA A100 80 GB` on Modal (`$0.000747/s` = `$2.69/hr` base GPU rate per [modal.com/pricing](https://modal.com/pricing)). Note: `Qwen1.5-14B` in BF16 takes ~28 GB VRAM (`max_new_tokens=1` forward passes for 256 samples take <10 min `[INFERRED]`), and `Qwen1.5-7B` greedy generation over SVAMP (300-1000) + GSM8K (1,319) + MATH takes `~0.5-1.0h` per sweep arm `[UNVERIFIED]`.
   - Estimated GPU-hours: `~1.0h` (baselines + 14B vector + SVD fit) + `~4.0h` (alpha dev sweep + full test evals + 3 falsification control arms) = **`~5-8 A100 GPU-hours`** `[INFERRED]`.
   - Estimated Modal cost: `6.5h * $2.69/hr` = **`~$17.50`** (`$13.50-$21.50` range `[INFERRED]`), very cheap!

#### Risk & Fallback
- **Risk 1 (Missing `./data/` folder in GitHub repo):** Verified in `data_loader.py` that `svamp` (`ChilleD/SVAMP`) and `math500` (`HuggingFaceH4/MATH-500`) load directly from HF, whereas `gsm8k` and `math` expect local `./data/<name>/{train,test}.jsonl` files (`404` in repo).
  - **Fallback:** Write a deterministic 20-line dataset-export step in our Modal script loading `openai/gsm8k` (and `HuggingFaceH4/MATH-500` / `EleutherAI/hendrycks_math`) into `./data/gsm8k/` and `./data/math/` before invoking `hs_vector_simple.py` / `transfer_hs_arch.py`.
- **Risk 2 (Paper actually VERIFIES cleanly against controls):** What if `Master Key` survives `random-W` and beats `7B -> 7B`?
  - **Fallback:** Submit as a **VERIFIED** Modal reproduction + **Workflow App** + **Explainer** + **Open Artifact** (uploaded `W` matrices and steering vectors), and we still compete strongly across 6 award categories! (Only claim **Best Falsification** if the experiment genuinely yields a `falsified` verdict with diagnostic proof.)

#### Concrete Build Entries We Will Ship for Paper 2
1. **Best Falsification (`$1,000 Lor`, if falsified):** Clean falsification script (`falsify_master_key.py`) in the Space demonstrating whether `random-W`, `7B-self`, or dev-vs-test alpha tuning refutes the cross-model alignment claim, accompanied by per-question logs and generation-length distributions.
2. **Best Workflow App (`$1,000`):** Public `gr.Workflow` Space running **Unsteered `Qwen1.5-7B` (Direct) vs. Master Key (`14B -> 7B`) vs. `random-W` Control** side-by-side on any math question, showing generated reasoning traces, token count, and answer correctness.
3. **Best Explainer (`$1,000`):** Interactive single-screen Space explaining **Cross-Model Subspace Alignment vs. Prompt-Elicitation Shortcuts** (visualizing PCA/SVD alignment of hidden-state trajectories and why adding a vector can trigger latent CoT tokens).

---

## 5. Two Backup Pairs

### Backup Pair 1: "Test-Time Reasoning Efficiency: When to Stop Thinking vs. What to Evict From KV Cache"

- **Paper A (Verified / Modal / Workflow / Explainer): [`2512.05325`](https://arxiv.org/abs/2512.05325) - LYNX: Learning Dynamic Exits for Confidence-Controlled Reasoning** ([farukakgul/LYNX](https://github.com/farukakgul/LYNX))
  - *Claim:* On GSM8K (1,319 problems, `T=0.0`) with `DeepSeek-R1-Distill-Qwen-1.5B`, LYNX (`c=0.90`) achieves `78.70%` at `792` tokens (`-54.8%`) vs `69.14%` (`716` tokens) for DEER and `75.97%` (`1,751` tokens) for vanilla CoT (Table 2, p. 13).
  - *Competition:* `0` org / `0` Hub Spaces.
  - *Plan & Cost:* `1.5B` model runs comfortably on `1x L40S` (`$1.99/hr`) or `1x A100 80GB` (`$2.69/hr`) using the pure-HF pipeline (`build_global_math_dataset.py` -> `train_probe.py` -> `calibrate_conformal.py` -> `early_exit_eval.py`); estimated `~4-7 A100 GPU-hours` (`~$11-$19` `[UNVERIFIED]`).
  - *Builds:* Modal reproduction, `gr.Workflow` side-by-side early-exit vs full-CoT app, interactive 1-screen cue-token exit explainer, Open Artifact (trained probe + GSM8K rollout traces).
  - *Note:* If swapping Paper 1 of the Final Pair, LYNX + C-GRPO also forms a cohesive "Split Conformal Prediction for LLM Reasoning" pair, though C-GRPO is stronger for Maritime's **Best RL environment** ($1k) because C-GRPO trains an actual RL policy via GRPO.
- **Paper B (Falsification Counterpart): [`2605.23200`](https://arxiv.org/abs/2605.23200) - Adaptive Mass-Segmented KV Compression for Long-Context Reasoning** ([EIT-NLP/AdaptiveMassSegment](https://github.com/EIT-NLP/AdaptiveMassSegment))
  - *Claim:* On `HuggingFaceH4/MATH-500` with `DeepSeek-R1-Distill-Qwen-7B` at `T_keep=256`, `AMS-Expected` reaches `48.6%` pass@1 vs `32.6%` `AdaKV-ExpE2` and `37.2%` best baseline (`ChunkKV-Expected`, `R-KV`) (Table 1, p. 7).
  - *Competition:* `0` org / `0` Hub Spaces.
  - *Falsification Angle & Cost:* Single fixed seed (`seed=42` in `evaluate_config.yaml`), long reasoning rollouts sensitive to `max_new_tokens` and sampling seeds; clean `kvpress` CLI (`python -m evaluation.evaluate`). Runs on `1x A100 80GB` (`~6-10 GPU-hours` = `~$16-$27` `[UNVERIFIED]`).
  - *Builds:* Falsification / multi-seed audit script, `gr.Workflow` side-by-side KV eviction vs accuracy app, 1-screen "Region Wipe-out" token-eviction explainer.

### Backup Pair 2: "Pre-Training Robustness & Safety Probing Inside Reasoning Models"

- **Paper A (Ultra-Fast Modal / Open Artifact): [`2605.10129`](https://arxiv.org/abs/2605.10129) - Synthetic Pre-Pre-Training Improves Language Model Robustness to Noisy Pre-Training Data** ([guox18/formal-language-prepretraining](https://github.com/guox18/formal-language-prepretraining))
  - *Alternate RL-focused Paper A if prioritizing Maritime RL Env:* [`2605.06642`](https://arxiv.org/abs/2605.06642) - **StraTA** (`Qwen2.5-1.5B-Instruct` on WebShop, `82.5%` vs `62.2%` GRPO, `0` org / `0` Hub competition), though WebShop + `rLLM` setup is heavier than `2605.10129`.
  - *Claim (`2605.10129`):* With `EleutherAI/pythia-160m` (500 PPT steps + 10K C4 PT steps), `RNN-PPT` reaches clean C4 val loss `3.681 +/- 0.004` (30% noise) and `3.761 +/- 0.003` (50% noise) vs `3.703` and `3.786` for C4 PPT (Table 7, p. 16).
  - *Competition:* `0` org / `0` Hub Spaces; tokenized dataset already hosted at [guox18/formal-language-rnn-ppt](https://huggingface.co/datasets/guox18/formal-language-rnn-ppt).
  - *Plan & Cost:* `~1.1h` per run on H200 (`~5-7 H100/H200 GPU-hours` for baseline + Dyck + RNN-PPT at 30%/50% noise = `~$22-$35` `[INFERRED]`).
- **Paper B (Safety Interpretability / Falsification Stress-Test): [`2606.25013`](https://arxiv.org/abs/2606.25013) - Do Thinking Tokens Help with Safety?** ([narutatsuri/lrm_safety_deliberation](https://github.com/narutatsuri/lrm_safety_deliberation))
  - *Claim:* On `Qwen3-8B`, a linear probe on the very first thinking token's hidden state (`h0`) predicts refusal vs compliance with `AUROC 0.948 +/- 0.010` vs `0.492 +/- 0.042` TF-IDF (Table 1, p. 4).
  - *Competition:* `0` org / `0` Hub Spaces.
  - *Plan & Cost:* `reproduce/` scripts run on CPU in minutes from downloaded intermediate artifacts, plus `1x H100/A100` (`~3-5 GPU-hours` = `~$13-$21` `[UNVERIFIED]`) to run from-scratch `Qwen3-8B` extraction + out-of-distribution/jailbreak transfer stress-test to check whether `h0` separability collapses on adversarial phrasing.
  - *Builds:* Single-screen interactive "Safety Valley" explainer (showing how refusal signal appears at token `h0`, diffuses mid-CoT, and re-crystallizes), `gr.Workflow` prompt-safety inspector, and Open Artifact / Falsification stress-test dataset.

---

## 6. Key Takeaways for Winning

- **Maximize award surface area across the two papers (7 categories, $11k+ pool):** Never submit a bare reproduction (`"No build entry, no award"`). With **Paper 1 (`2611.05591`, C-GRPO)** + **Paper 2 (`2604.06377`, Master Key)**, you can legitimately target **Best Reproduction on Modal ($5k)**, **Best RL environment ($1k Maritime)**, **Best falsification ($1k Lor)**, **Best workflow app ($1k)**, **Best explainer ($1k)**, **Open artifact ($1k)**, and **Community choice ($1k)** with zero wasted effort.
- **Stay strictly inside zero-competition pure-LLM niches:** Avoid crowded org papers like `2509.23209` (7 org repos), `2605.05755` (6), `2608.07437` (4), or `2512.12602` (3), and avoid papers with existing personal Hub Spaces (`2609.09054`, `2605.31494`). Both `2611.05591` and `2604.06377` currently have **0** org repos and **0** Hub Spaces.
- **Protect the $100 Modal budget via 2-stage runs:** First run the fast smoke/short-step recipe (`C-GRPO` `REPRODUCTION.md` 100-step config and `Master Key` `SVAMP` + `GSM8K` dev sweep) to verify everything end-to-end for under `~$35`, then commit remaining Modal credits (or teammate Modal credits) to the full 300-step `G=32` baseline and multi-seed `random-W` falsification controls.
- **Pre-empt the two code-level traps before launching jobs:** For `C-GRPO` (`2611.05591`), pass `--max-new-tokens 256` on GSM8K and explicitly pass `--k-values "2,4,8,16,32"` to `eval_pareto.py` (per `REPRODUCTION.md`). For `Master Key` (`2604.06377`), export `./data/gsm8k/{train,test}.jsonl` and `./data/math/` before running because `./data/` is absent from the GitHub repo.
- **Audit Maritime RL & Falsification criteria strictly:** For `C-GRPO`'s Maritime RL submission, tag the Hub dataset `rl-environment` + `openenv` (or `harbor`), include the Dockerfile + `verifier.py`, publish the post-trained `Qwen2.5-7B-Instruct` LoRA model, and explicitly document **reward-hacking checks** (box-formatting gaming and `256` vs `512` token-limit behavior) in the model card. For `Master Key`, only mark `falsified` if `random-W`, `7B-self`, or dev-tuned `alpha` controls empirically refute the claim, and include the single-command proof script in the Space.
- **Keep compliance spotless before Dec 13 (23:59 AoE):** Write every takeaway and README `"why I built this"` section in human prose (AI-written takeaways are disqualified), run a secret/PII scrubber on all logs and agent-trace JSONL files, confirm every trace dataset is set to **public**, and disclose any step-count scaling honestly.
