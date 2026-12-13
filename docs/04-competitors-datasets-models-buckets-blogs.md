# 04 - Competitors, datasets, models, buckets, spaces, blogs (Neurips-2026-MLIntern-Repro)

Research date: 2026-12-05. Scope: everything under the org `Neurips-2026-MLIntern-Repro`, plus competitor artifacts found outside the org that target our two papers or nearby LLM reasoning / GRPO / steering work.

Method and sources:
- Org inventory and per-repo metadata (downloads, likes, last modified, file sizes): `huggingface_hub` `HfApi.list_datasets/list_models/list_spaces(author=..., full=True)`, `repo_info(files_metadata=True)`, and `list_buckets(namespace=...)`. Source: https://huggingface.co/Neurips-2026-MLIntern-Repro
- READMEs of all 80 datasets, 14 models and 110 spaces were downloaded with `hf_hub_download` and grepped for both target arXiv IDs and for GRPO / steering / reasoning keywords. 27 repos have no README (404), listed as "no README" in the tables.
- Sample agent-trace files were downloaded with `hf_hub_download` and their first lines inspected.
- Blog post and activity feed: WebFetch of https://huggingface.co/Neurips-2026-MLIntern-Repro and https://huggingface.co/organizations/Neurips-2026-MLIntern-Repro/activity/all. The feed page shows only relative timestamps, and the counts below come from a model-written summary of that page, so treat them as approximate [INFERRED from page summary].
- Org card rules: `docs/sources/org-card-plaintext.md` (ground truth, copied from https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README).

Counts (actual, not the "~72 / ~14 / ~20" estimate in the brief): **80 datasets** (includes the `papers` claim-list dataset and `hf-chat-traces`), **14 models**, **110 spaces**, **20 buckets**, **1 community blog post** found.

## 1. Headline findings for our team

1. **No org-owned artifact targets C-GRPO (2611.05591).** Neither the ID nor the title "C-GRPO" / "Conformal Group Relative Policy Optimization" appears in any org README. Hub search for `2611.05591` and `cgrpo` returns only unrelated repos (for example `dipta007/GanitLLM-*_CGRPO`, `KAICLIFE/CGRPO-20K`, which are name collisions, not conformal GRPO). [INFERRED: no competitor on C-GRPO yet.]
2. **The Master Key paper (2604.06377) is already contested by two outside-the-org artifacts, and the team's earlier note is out of date.** `docs/07-llm-two-paper-selection.md` says "0 org / 0 Hub" for 2604.06377. That is no longer true (see section 4):
   - `mevlanayalcin/masterkey-2604-06377-audit` (Gradio Space, created 2026-12-04, verdict **VERIFIED**, 232 A100 arms). Listed in a 6-paper portfolio collection by the same user. https://huggingface.co/spaces/mevlanayalcin/masterkey-2604-06377-audit
   - `henesduran/master-key-repro` (static Space, self-labelled "Hackathon Submission", verdict VERIFIED on Qwen1.5 GSM8K, FALSIFIED on Qwen2.5, universal OOD collapse on ARC-Challenge). https://huggingface.co/spaces/henesduran/master-key-repro
   Both are public and both are direct competition for the falsification and open-artifact categories on this paper.
3. **Nothing in the org targets 2611.05591 with GRPO code, but several org artifacts are GRPO-trained RL-environment checkpoints** (see section 6). These show what the RL-environment judges will see.
4. **The rules require an RL environment entry to include a model post-trained on it** (org card: "Also submit a public Hub model post-trained on the environment (GRPO or another RL or fine-tuning method). Its model card shows the base vs. trained reward on held-out tasks and how you checked for reward hacking."). Several teams skipped this part (for example ICRL: "we did not make [a trained model]").
5. **Activity is concentrated.** Feed summary: ArnavM10 has about 14 items (9 feed entries, mostly Forward-Forward, LoRA/LSTM and classification-fields updates), Auenchanters 3 items (EFLA trace and Space), SaadBinMasud 2 items (TGPO trace and STL explainer). The org is otherwise populated by many single-repo accounts (see section 8).

## 2. Org card rules that shape what competitors submitted

Quoted from `docs/sources/org-card-plaintext.md` (source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README):

- Award categories: "RL environment", "Workflow app", "Explainer", "Falsification", "Open artifact"; plus "Best Reproduction on Modal" and "Community choice". "No build entry, no award."
- RL environment: "Submit the environment as a public Hub dataset in Harbor or OpenEnv format, tagged `rl-environment` plus `harbor` or `openenv`, with the task prompt, the environment (for example a Dockerfile) and the verifier that computes the reward. Also submit a public Hub model post-trained on the environment ... Its model card shows the base vs. trained reward on held-out tasks and how you checked for reward hacking."
- Falsification: "A reproduction with a falsified verdict, the script in your Space that shows the problem, and what kind of problem it is."
- Verdict vocabulary: verified / falsified / inconclusive.
- Prizes: RL env $1000 Maritime LLM credits; Falsification $1000 Lor credits (judged with Mirendil); Workflow app, Explainer, Open artifact $1000 Modal each; Community choice $1000 Modal; Best Reproduction on Modal $5000 Modal.
- "Be honest about scale." "Write the takeaway yourself ... Answers that are clearly written by an agent are disqualified."
- Judging: "Numbers: we re-run your code and compare the result with the number in the paper." Full judging criteria are marked TBD on the card.
- Deadline: Dec 13, 23:59 Anywhere on Earth. Winners: late December.

## 3. Our two papers: artifacts that touch them

### 3a. C-GRPO (arXiv 2611.05591)

No org repo, Space, model or trace mentions 2611.05591 or "C-GRPO". Inventory check was done over all 204 READMEs plus Hub-wide search. Nearest work, none of it conformal:
- TGPO (arXiv 2510.00225) suite, see section 6: 2 datasets (`tgpo-codex-trace`, `tgpo-modal-open-artifact`) and 4 Spaces. This is the closest GRPO-family policy-optimisation work in the org.
- FAQ RL environment GRPO model (`neurips26-rl-env-faq-rl-qwen3-8b`, see section 6). Shows what a GRPO reward curve and a reward-hacking discussion look like in this hackathon.

### 3b. The Master Key Hypothesis (arXiv 2604.06377)

No org-owned artifact uses the ID. Outside-the-org artifacts (all public):

| Artifact | Owner | Created / modified | Verdict and content | Notes for us |
|---|---|---|---|---|
| https://huggingface.co/spaces/mevlanayalcin/masterkey-2604-06377-audit | mevlanayalcin (solo) | created 2026-12-04, modified 2026-12-04 | **VERIFIED**. Full Table 5 protocol (144 A100 arms: GSM8K N=1319, SVAMP N=300, MATH-500 N=500; random_W M=20; target_mean_only control). GSM8K 9.78% to 55.27% (+45.49 pp, paper 56.0%). MATH-500 5.60% to 10.00% (+4.40 pp, matches paper Table 1 10.1%). SVAMP: lift only with verbatim uncanonicalised fp32 `sgesdd` SVD (70.00%); fails under sign-canonicalised PCA (45.33%) or fp64 `dgesdd` (43.00%). Claims the shipped `RANK=(1)` script collapses to a single direction (`prove_rank1_collapse.py`, cosine 0.99999917). Pre-registered readout rules (`results_exact_paper/READOUT_RULES.md`). | This is the strongest competitor. Its two sharp findings (SVD sign dependence, rank-1 collapse in the shipped default) are exactly the kind of "bug in the official code" a falsification entry needs. We should check them ourselves before using them. It is a verification, so it does not compete for the falsification prize on its own. |
| https://huggingface.co/spaces/henesduran/master-key-repro | henesduran | created 2026-12-01, modified 2026-12-02 | Self-labelled "Hackathon Submission". Verdict: VERIFIED on Qwen1.5 (GSM8K 9.6% to 43.1%, "+33.5 pp", full GSM8K test set N=1319; note this differs from the 55.27% reported by mevlanayalcin under the paper protocol), FALSIFIED on Qwen2.5 (-7 to -31 pp), and universal OOD collapse on ARC-Challenge (-24.4 pp all-layer, Qwen1.5). Proposes a late-layer (16..31) "mechanistic cure" that restores ARC-C. Runs on HF Jobs 1x A100 80GB. | Most direct falsification competitor for 2604.06377. Its falsifiable clause (OOD collapse, Qwen2.5 failure) is the one the falsification category rewards. Its GSM8K baseline (9.6%) and steering number disagree with the other audit, so a clean re-run on the paper protocol would be a useful tie-breaker. |
| https://huggingface.co/spaces/O96a/master-key-hypothesis-demo | O96a | created 2026-04-10 | Gradio demo, not a hackathon submission (created before the hackathon started on 2026-11-30). Quotes "+12.1% on MATH" from the abstract. | Background only. |
| https://huggingface.co/spaces/O96a/master-key-capability-demo | O96a | created 2026-04-12 | Gradio demo "exp-008", not a hackathon submission. | Background only. |

Also in the org (not on our paper, but activation-steering): see section 6, `repro-2602.04896-steering-externalities` (Gradio, tagged `activation-steering`, reproduction of Table 10 of 2602.04896, "Steering Externalities").

Note on the team note in `docs/07-llm-two-paper-selection.md`: that file rates 2604.06377 as "High" novelty-for-falsification and says there is "zero competition". Given the two artifacts above, that statement should be updated before the team commits compute.

## 4. Competitor artifacts that are NOT in the org (outside-org search results)

- `mevlanayalcin/masterkey-2604-06377-audit` (dataset) and `mevlanayalcin/neurips2026-repro-agent-traces` (dataset), plus the six-paper collection https://huggingface.co/collections/mevlanayalcin/neurips-2026-ml-intern-repro-portfolio-6-papers-6b0db8ef7e67dc1cfd086f09 . The collection's other Spaces are org Spaces: DD-CAM, Leela Chess, MindAlign, Fisher-R1/P-Bench (pbench-2608-07437-harbor-rl), and EFLA. This user is doing a multi-paper portfolio, so expect more submissions from them.
- `henesduran/master-key-repro` (static Space), see section 3b.
- Name-only collisions with C-GRPO (not related, ignore): `dipta007/GanitLLM-*_CGRPO`, `KAICLIFE/CGRPO-20K`, `KAICLIFE/CGRPO-VL-7B`.

## 5. Datasets (80) grouped by arXiv ID

Columns: arXiv ID (from repo name or tags, `-` if none), Repo, Kind (heuristic from repo name: agent trace, RL env, run outputs, repro data), Downloads and Likes (Hub API at 2026-12-05), Last modified (Hub API), Size (sum of file sizes from `repo_info`; `-` = not returned). Sorted by arXiv ID. Repo URLs: `https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/<Repo>`.

| arXiv | Repo | Kind | Downloads | Likes | Last modified | Size |
|---|---|---|---:|---:|---|---:|
| 2505.24791 | `neurips26-workflow-app-sjd-2505.24791-outputs` | run outputs / results | 29 | 0 | 2026-12-02 | 3020.0 MB |
| 2509.22818 | `llm-addiction-tbl17-llama-rerun` | repro data / artifact | 70 | 0 | 2026-12-03 | 1.5 MB |
| 2509.25783 | `agent-trace-sharpness-dmf-fig1` | agent trace | 56 | 0 | 2026-12-02 | 27 KB |
| 2509.25783 | `ml-intern-dmf-sharpness-fig1` | repro data / artifact | 43 | 0 | 2026-12-02 | 449 KB |
| 2510.00225 | `tgpo-codex-trace` | agent trace | 45 | 0 | 2026-12-05 | 7.4 MB |
| 2510.00225 | `tgpo-modal-open-artifact` | repro data / artifact | 69 | 0 | 2026-12-04 | 1663.5 MB |
| 2512.04601 | `nlac-math500hard-repro` | repro data / artifact | 46 | 0 | 2026-12-01 | 41 KB |
| 2512.12602 | `trace-2512.12602-efla-fig1` | agent trace | 0 | 0 | 2026-12-05 | 46.4 MB |
| 2601.20251 | `neurips26-rl-env-faq-2601.20251` | RL env / RL data | 135 | 0 | 2026-12-02 | 3.2 MB |
| 2601.20251 | `neurips26-rl-env-faq-2601.20251-outputs` | RL env / RL data | 33 | 0 | 2026-12-02 | 5.9 MB |
| 2601.22449 | `explainer-2601.22449-lorenz96-checks` | repro data / artifact | 36 | 0 | 2026-12-05 | 15 KB |
| 2601.23163 | `neurips26-explainer-reasoning-traces-2601.23163-outputs` | agent trace | 45 | 0 | 2026-12-02 | 29.4 MB |
| 2602.02304 | `xai-delta-behavioral-shift-repro` | repro data / artifact | 98 | 0 | 2026-12-02 | 1.6 MB |
| 2602.02819 | `causal-mia-2602-02819-table2-repro` | repro data / artifact | 87 | 1 | 2026-12-02 | 162 KB |
| 2602.05902 | `trace-2602.05902-coreq` | agent trace | 14 | 0 | 2026-12-04 | 1.2 MB |
| 2602.12923 | `annealed-vi-realnvp-fig3` | repro data / artifact | 50 | 0 | 2026-12-03 | 317 KB |
| 2602.20427 | `gaus-2602-20427-table2-repro` | repro data / artifact | 40 | 0 | 2026-12-03 | 75 KB |
| 2603.05432 | `smc-bbh-ensemble-repro` | repro data / artifact | 38 | 0 | 2026-12-02 | 18 KB |
| 2603.09229 | `neurips26-rl-env-flashkmeans-2603.09229` | RL env / RL data | 117 | 1 | 2026-12-02 | 979 KB |
| 2603.09229 | `neurips26-rl-env-flashkmeans-2603.09229-outputs` | RL env / RL data | 41 | 0 | 2026-12-01 | 142 KB |
| 2603.11749 | `neurips26-explainer-truth-compression-2603.11749-outputs` | run outputs / results | 37 | 0 | 2026-12-01 | 156.1 MB |
| 2603.20526 | `kondo-gate-mnist-repro` | repro data / artifact | 53 | 0 | 2026-12-04 | 984 KB |
| 2603.29501 | `ta-dqn-minatar-curves` | run outputs / results | 49 | 0 | 2026-12-03 | 4.2 MB |
| 2603.29501 | `ta-dqn-minatar-repro-trace` | agent trace | 105 | 0 | 2026-12-04 | 32.1 MB |
| 2603.29501 | `tarl-repro-gym` | RL env / RL data | 206 | 0 | 2026-12-04 | - |
| 2604.13081 | `repro-2604.13081-forward-forward-results` | run outputs / results | 209 | 0 | 2026-12-05 | 832 KB |
| 2604.13491 | `fire-2604.13491-agent-trace` | agent trace | 199 | 0 | 2026-12-04 | 322.5 MB |
| 2604.22355 | `repro-2604.22355-soc-icnn-results` | run outputs / results | 24 | 0 | 2026-12-01 | 3 KB |
| 2605.05755 | `neurips26-rl-env-icrl-2605.05755` | RL env / RL data | 186 | 0 | 2026-12-04 | 13.2 MB |
| 2605.06216 | `tide-repro-dclm1b` | model / checkpoint | 49 | 0 | 2026-12-01 | 4219.0 MB |
| 2605.07119 | `agent-trace-repro-2605.07119` | agent trace | 54 | 0 | 2026-12-01 | 17 KB |
| 2605.07119 | `nonlinear-ifs-hierarchies-2605.07119` | repro data / artifact | 91 | 0 | 2026-12-05 | 460 KB |
| 2605.07119 | `rl-env-2605.07119-agent-evals` | RL env / RL data | 119 | 0 | 2026-12-05 | 6.4 MB |
| 2605.09144 | `fedvssam-table1-repro` | repro data / artifact | 41 | 0 | 2026-12-01 | 17 KB |
| 2605.09209 | `trace-2605.09209-hg-ms-table6` | agent trace | 0 | 0 | 2026-12-05 | 42.9 MB |
| 2605.10442 | `stereotales-table7-codex-trace` | agent trace | 51 | 0 | 2026-12-02 | 65 KB |
| 2605.10664 | `neurips26-workflow-app-gcad-2605.10664-outputs` | run outputs / results | 33 | 0 | 2026-12-02 | 32.7 MB |
| 2605.12456 | `repro-2605-12456-textseal-outputs` | run outputs / results | 61 | 0 | 2026-12-03 | 181 KB |
| 2605.12922 | `attention-closes-repro` | repro data / artifact | 52 | 0 | 2026-12-04 | 52 KB |
| 2605.12978 | `repro-2605-12978-memory-collapse-traces` | agent trace | 35 | 0 | 2026-12-02 | 39 KB |
| 2605.19127 | `repro-2605-19127-polar-bench-reduced` | run outputs / results | 52 | 0 | 2026-12-02 | 49.1 MB |
| 2605.19127 | `repro-2605-19127-polar-bench-smoke` | run outputs / results | 40 | 0 | 2026-12-02 | 1.2 MB |
| 2605.21317 | `neurips26-repro-2605.21317-craft-trace` | agent trace | 14 | 0 | 2026-12-04 | 1.4 MB |
| 2606.13240 | `jeffrey-guidance-cifar10-fid-repro` | repro data / artifact | 37 | 0 | 2026-12-02 | 34 KB |
| 2607.05359 | `trace-2607.05359-gss-table2` | agent trace | 0 | 0 | 2026-12-05 | 43.4 MB |
| 2608.00967 | `trajwiki-table10-repro` | repro data / artifact | 33 | 0 | 2026-12-03 | 25 KB |
| 2609.31363 | `trace-2609.31363-icnn-dro` | agent trace | 14 | 0 | 2026-12-03 | 1.0 MB |
| 2609.39329 | `repro-2609-39329-patchkv-outputs` | run outputs / results | 59 | 0 | 2026-12-03 | 415 KB |
| 2610.04157 | `trace-2610.04157-flatnsd-fig4` | agent trace | 0 | 0 | 2026-12-05 | 44.8 MB |
| 2610.08026 | `lphb-2610-08026-codex-trace` | agent trace | 47 | 0 | 2026-12-02 | 25 KB |
| 2611.12769 | `fig3-sgd-annealing-2611.12769` | repro data / artifact | 62 | 0 | 2026-12-03 | 80 KB |
| 2611.13324 | `trace-2611.13324-robust-fm-table1` | agent trace | 0 | 0 | 2026-12-05 | 46.4 MB |
| - | `delayed-tree-expansion-qwen-repro` | model / checkpoint | 45 | 0 | 2026-12-01 | - |
| - | `dred-dda-sgd-paper-repro` | repro data / artifact | 47 | 0 | 2026-12-02 | 3.9 MB |
| - | `fire-baseline-images` | run outputs / results | 51 | 0 | 2026-12-04 | 894.3 MB |
| - | `fisher-r1-repro-traces` | agent trace | 45 | 0 | 2026-12-04 | 4.2 MB |
| - | `hf-chat-traces` | agent trace | 244 | 1 | 2026-12-05 | 13.7 MB |
| - | `karthur-agent-traces` | agent trace | 88 | 0 | 2026-12-05 | 25.6 MB |
| - | `lr-matters-lora-repro-runs` | run outputs / results | 34 | 0 | 2026-12-02 | 25 KB |
| - | `lr-matters-lora-repro-trace` | agent trace | 72 | 0 | 2026-12-02 | 2.4 MB |
| - | `memoryr-aimo-repro` | repro data / artifact | 27 | 0 | 2026-12-03 | 25 KB |
| - | `mkmeans-fig1-agent-trace` | agent trace | 64 | 0 | 2026-12-01 | 1.4 MB |
| - | `mkmeans-fig1-repro` | repro data / artifact | 67 | 0 | 2026-12-01 | 39.6 MB |
| - | `neurips26-fairsplit-trace` | agent trace | 26 | 0 | 2026-12-04 | 13 KB |
| - | `neurips26-kernel_conformal-trace` | agent trace | 24 | 0 | 2026-12-04 | 12 KB |
| - | `neurips26-repro-agent-trace` | agent trace | 73 | 0 | 2026-12-01 | 760 KB |
| - | `neurips26-rl-env-faq-rl-data` | RL env / RL data | 35 | 0 | 2026-12-02 | 41.2 MB |
| - | `neurips26-rl-env-faq-rl-outputs` | RL env / RL data | 50 | 0 | 2026-12-02 | 84.8 MB |
| - | `neurips26-rl-env-flashkmeans-rl-outputs` | RL env / RL data | 35 | 0 | 2026-12-02 | 51.4 MB |
| - | `neurips26-rmogp-trace` | agent trace | 24 | 0 | 2026-12-04 | 16 KB |
| - | `neurips26-structure_adaptive_cate-trace` | agent trace | 21 | 0 | 2026-12-04 | 13 KB |
| - | `neurips26-transformer_icrl-trace` | agent trace | 26 | 0 | 2026-12-04 | 12 KB |
| - | `papers` | claim list | 9304 | 7 | 2026-11-13 | - |
| - | `repro-traces-5-papers` | agent trace | 37 | 0 | 2026-12-02 | 73 KB |
| - | `rsp-table10-codex-trace` | agent trace | 34 | 0 | 2026-12-03 | 72 KB |
| - | `shap-multiplicity-gmsc-values` | run outputs / results | 40 | 0 | 2026-12-03 | 10.1 MB |
| - | `smc-ensembling-bbh-pilot` | repro data / artifact | 26 | 0 | 2026-12-01 | 3 KB |
| - | `trajwiki-locomo-multi-hop` | repro data / artifact | 37 | 0 | 2026-12-03 | 24.4 MB |
| - | `unidadet-table12-mvtec` | repro data / artifact | 26 | 0 | 2026-11-30 | 3 KB |
| - | `val-lorenz96-repro-outputs` | run outputs / results | 25 | 0 | 2026-12-01 | 3 KB |

Notes on the datasets:
- Agent traces are the largest group. Largest: `fire-2604.13491-agent-trace` (322.5 MB, 525 files), `tarl-repro-gym` (206 downloads, the most downloaded RL-env dataset).
- RL-env datasets (Harbor or OpenEnv): `neurips26-rl-env-faq-2601.20251` (135 downloads), `neurips26-rl-env-flashkmeans-2603.09229` (117 downloads, OpenEnv), `neurips26-rl-env-icrl-2605.05755` (186 downloads, Harbor), `tarl-repro-gym` (206, Harbor and OpenEnv), `rl-env-2605.07119-agent-evals` (119, LLM-agent transcripts), `rl-env-2611.11712-optimal-ips` (Docker space, see spaces table).
- `papers` (9304 downloads, 7 likes, created 2026-11-13) is the claim list dataset that the team picks papers from. https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/papers

## 6. Models (14) and the GRPO / RL-env checkpoints

| arXiv | Repo | Kind | Downloads | Likes | Last modified | Size |
|---|---|---|---:|---:|---|---:|
| 2402.03300 | `neurips26-rl-env-faq-rl-smoke` | RL env / RL data | 0 | 0 | 2026-12-02 | 2630.4 MB |
| 2402.03300 | `tarl-repro-gym-grpo-qwen3-4b` | RL env / RL data | 0 | 0 | 2026-12-04 | 2696.5 MB |
| 2604.25917 | `recursivemas-claim-repro` | repro data / artifact | 0 | 0 | 2026-12-01 | 38 KB |
| 2605.06216 | `tide-repro-base-200m` | model / checkpoint | 67 | 0 | 2026-12-01 | 191.1 MB |
| 2605.06216 | `tide-repro-tide8e-200m` | model / checkpoint | 51 | 0 | 2026-12-01 | 1241.8 MB |
| 2605.08285 | `ns128-five-way-fno` | model / checkpoint | 0 | 1 | 2026-11-29 | 35 KB |
| 2611.06438 | `cot-ood-atom-qwen3-4b-seed42` | model / checkpoint | 0 | 0 | 2026-12-02 | 288.9 MB |
| - | `neurips26-explainer-truth-compression-ckpts` | model / checkpoint | 0 | 0 | 2026-12-01 | 4430.4 MB |
| - | `neurips26-rl-env-faq-rl-qwen3-8b` | RL env / RL data | 10 | 0 | 2026-12-02 | 4599.0 MB |
| - | `neurips26-rl-env-faq-rl-qwen3-8b-shaped` | RL env / RL data | 23 | 0 | 2026-12-02 | 3539.4 MB |
| - | `neurips26-rl-env-flashkmeans-rl-qwen3-14b` | RL env / RL data | 0 | 0 | 2026-12-02 | 11430.9 MB |
| - | `neurips26-rl-env-flashkmeans-rl-qwen3-8b` | RL env / RL data | 0 | 0 | 2026-12-02 | 2129.6 MB |
| - | `tide-repro-scratch` | model / checkpoint | 29 | 0 | 2026-12-01 | 9.1 MB |
| - | `tide-repro-tide2e-200m` | model / checkpoint | 0 | 0 | 2026-12-01 | 2 KB |

Key checkpoints for the RL-env entry (base models, all LoRA unless noted):
- `neurips26-rl-env-faq-rl-qwen3-8b`: Qwen3-8B + LoRA r=32, TRL GRPO on the FAQ task (run A, task reward only). Its dataset card reports base mean reward 0.0014 vs trained 0.0574 on the hidden official task (p < 1e-4), and 0.0004 vs 0.0532 on MMLU-Pro transfer. Dataset card: https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251 . Its own conclusion: the policy learned uniform-sampling estimators with too-narrow intervals and "two things leave free credit" (a history-free estimator scores 0.195; shrinking a uniform interval by 10% scores 0.29). This is an honest, useful reward-hacking analysis, and it is the template the judges describe.
- `neurips26-rl-env-faq-rl-qwen3-8b-shaped`: same, shaped reward (run B, diagnostic).
- `neurips26-rl-env-flashkmeans-rl-qwen3-14b`: Qwen3-14B LoRA GRPO on the FlashAssign OpenEnv env (private note says "private, experimental"; the README is public).
- `tarl-repro-gym-grpo-qwen3-4b`: GRPO on the TARL Harbor/OpenEnv gym (base Qwen3-4B), with completions parquet files. Its model card cites DeepSeekMath (arXiv 2402.03300) for GRPO.
- `cot-ood-atom-qwen3-4b-seed42` (arXiv 2611.06438): CoT vs no-CoT OOD generalisation on Atom-Task; reasoning-related, not GRPO.
- `recursivemas-claim-repro` (arXiv 2604.25917): reproduction of RecursiveMAS Table 2 claim (LLM multi-agent).

## 7. Spaces (110)

Full list. The Kind column is a heuristic. Use the Space README for the verdict. Spaces tagged `gradio` are runnable apps, `static` are report pages, `docker` are environments.

| arXiv | Repo | Kind | Downloads | Likes | Last modified | Size |
|---|---|---|---:|---:|---|---:|
| 2410.05902 | `2410.05902-mkmeans` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2505.21938 | `2505.21938-bandit-fake-data-attack` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2508.18741 | `neurips26-repro-2508.18741` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2508.21380 | `leela-chess-2508-21380-explainer` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2509.23209 | `neurips26-repro-2509.23209` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2510.25110 | `JohnnyGeorge-2510.25110-repro` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2512.12602 | `efla-2512-12602-audit` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2512.12602 | `repro-2512.12602-efla` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2601.12654 | `explainer-2601.12654-shap-multiplicity` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2601.12654 | `repro-2601.12654-shap-multiplicity` | repro data / artifact | None | 1 | 2026-12-03 | - |
| 2601.12654 | `workflow-2601.12654-shap-multiplicity` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2601.22449 | `explainer-2601.22449-lorenz96-chaos` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2601.22449 | `repro-2601.22449-lorenz96` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2601.23163 | `neurips26-explainer-reasoning-traces-2601.23163` | agent trace | None | 0 | 2026-12-02 | - |
| 2602.02304 | `repro-2602.02304-xai-delta` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2602.04896 | `repro-2602.04896-steering-externalities` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2602.05902 | `repro-2602.05902-coreq` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2602.19274 | `ddcam-2602-19274-audit` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2602.19274 | `ddcam-2602-19274-workflow` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2603.01092 | `JohnnyGeorge-2603.01092-repro` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2603.11749 | `neurips26-explainer-truth-compression-2603.11749` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2603.20103 | `neurips26-repro-2603.20103` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2603.29501 | `ta-dqn-minatar-repro` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2603.29501 | `tarl-repro-gym` | RL env / RL data | None | 0 | 2026-12-03 | - |
| 2604.13081 | `modal-repro-2604.13081-forward-forward` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2604.13081 | `repro-2604.13081-forward-forward` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2604.13081 | `workflow-2604.13081-sos-vs-burstiness` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2604.16923 | `repro-2604.16923-lapd-text-detection` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2604.22355 | `repro-2604.22355-soc-icnn` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2604.27883 | `repro-2604.27883-xor-dd-run` | repro data / artifact | None | 0 | 2026-12-01 | - |
| 2605.05755 | `neurips26-repro-2605.05755` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2605.05755 | `neurips26-workflow-app-icrl-2605.05755` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2605.06466 | `2605.06466-diversity-curves` | run outputs / results | None | 0 | 2026-12-03 | - |
| 2605.07119 | `falsify-2605.07119-classification-fields` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2605.07119 | `repro-2605.07119-classification-fields` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2605.07119 | `rl-env-2605.07119-classification-fields` | RL env / RL data | None | 0 | 2026-12-05 | - |
| 2605.07979 | `repro-2605.07979-optimal-screening` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2605.09209 | `repro-2605.09209-hg-ms` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2605.11841 | `repro-2605.11841-scate-compression` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2605.12456 | `repro-2605-12456-textseal` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2605.12978 | `repro-2605-12978-memory-collapse` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2605.19127 | `repro-2605-19127-polar-bench` | run outputs / results | None | 0 | 2026-12-02 | - |
| 2605.19127 | `repro-2605-19127-polar-bench-trackio` | run outputs / results | None | 0 | 2026-12-02 | - |
| 2605.21317 | `neurips26-repro-2605.21317-craft` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2605.22007 | `repro-2605.22007-hallucination-commitment` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2605.24523 | `mindalign-2605-24523-modal-repro` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2605.25267 | `neurips26-repro-2605.25267` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2605.27946 | `neurips26-falsify-explorer-2605.27946` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2605.27946 | `neurips26-repro-2605.27946` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2605.28368 | `neurips26-explainer-leia-2605.28368` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2606.02948 | `neurips26-falsify-adaftpl-2606.02948` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2606.23993 | `JohnnyGeorge-2606.23993-repro` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2607.05359 | `repro-2607.05359-gss` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2608.07437 | `pbench-2608-07437-harbor-rl` | run outputs / results | None | 0 | 2026-12-04 | - |
| 2609.31363 | `repro-2609.31363-icnn-dro` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2609.39329 | `repro-2609-39329-patchkv` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2610.02206 | `neurips-repro-2610-02206` | repro data / artifact | None | 0 | 2026-12-04 | - |
| 2610.04157 | `repro-2610.04157-flatnsd` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2610.08026 | `lphb-2610-08026-reproduction` | repro data / artifact | None | 0 | 2026-12-02 | - |
| 2610.10520 | `neurips26-repro-2610.10520` | repro data / artifact | None | 0 | 2026-12-01 | - |
| 2610.17582 | `repro-2610.17582-chase` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2611.11712 | `repro-2611.11712-optimal-ips` | repro data / artifact | None | 0 | 2026-12-03 | - |
| 2611.11712 | `rl-env-2611.11712-optimal-ips` | RL env / RL data | None | 0 | 2026-12-03 | - |
| 2611.13324 | `repro-2611.13324-robust-fm` | repro data / artifact | None | 0 | 2026-12-05 | - |
| 2611.13324 | `repro-2611.13324-robust-fm-explainer` | repro data / artifact | None | 0 | 2026-12-05 | - |
| - | `RCAz-Trackio` | repro data / artifact | None | 0 | 2026-11-30 | - |
| - | `attention-closes-executor` | repro data / artifact | None | 0 | 2026-12-03 | - |
| - | `corectron-fig1-linear-repro` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `cvicrl-explainer` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `dda-sgd-paper-repro-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `delayed-tree-expansion-qwen-repro` | model / checkpoint | None | 0 | 2026-12-01 | - |
| - | `fisher-r1-reproduction` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `fisher-r1-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `hjerpe-empiria-runs` | run outputs / results | None | 1 | 2026-11-28 | - |
| - | `kondo-gate-mnist-repro-trackio` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `lr-matters-lora-repro` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `mindguard-table2-repro-trackio` | repro data / artifact | None | 0 | 2026-12-01 | - |
| - | `mkmeans-fig1-dashboard` | repro data / artifact | None | 0 | 2026-12-01 | - |
| - | `neurips-repro-cumulant-mlp` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips2026-repro-map` | repro data / artifact | None | 3 | 2026-12-02 | - |
| - | `neurips26-cate-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips26-explainer-razer` | repro data / artifact | None | 1 | 2026-12-02 | - |
| - | `neurips26-fairsplit-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips26-icrl-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips26-kernel-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips26-repro-bandits` | repro data / artifact | None | 0 | 2026-12-01 | - |
| - | `neurips26-repro-exploring-starts` | repro data / artifact | None | 0 | 2026-12-01 | - |
| - | `neurips26-repro-orca` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `neurips26-repro-razer` | repro data / artifact | None | 0 | 2026-12-01 | - |
| - | `neurips26-repro-sharpness` | repro data / artifact | None | 0 | 2026-12-01 | - |
| - | `neurips26-repro-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips26-rl-env-flashkmeans-rl-trackio` | RL env / RL data | None | 0 | 2026-12-02 | - |
| - | `neurips26-rmogp-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `neurips26-workflow-app-gcad` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `neurips26-workflow-app-sjd` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `neurips26-workflow-video-dubber` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `papers` | claim list | None | 28 | 2026-11-30 | - |
| - | `privacysim-trackio` | repro data / artifact | None | 0 | 2026-11-30 | - |
| - | `repro-displacement-geometry` | repro data / artifact | None | 0 | 2026-12-03 | - |
| - | `repro_FiRe-T2I-Reasoning` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `rsp-table10-qwen-math` | model / checkpoint | None | 0 | 2026-12-03 | - |
| - | `scar-nlc-table10` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `sharpness-matrix-factorization-repro` | repro data / artifact | None | 0 | 2026-12-02 | - |
| - | `stereotales-table7` | repro data / artifact | None | 1 | 2026-12-02 | - |
| - | `ta-dqn-trackio` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `tgpo-linear-openenv` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `tgpo-matched-replay-workflow` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `tgpo-research-space` | repro data / artifact | None | 0 | 2026-12-04 | - |
| - | `tgpo-stl-explainer` | repro data / artifact | None | 0 | 2026-12-05 | - |
| - | `trajwiki-executor` | repro data / artifact | None | 0 | 2026-12-04 | - |

Spaces most relevant to our papers and to LLM reasoning / GRPO / steering:
- `repro-2602.04896-steering-externalities` (gradio, tag `activation-steering`): reproduction of Table 10 of arXiv 2602.04896, "Steering Externalities", a from-paper reproduction. https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2602.04896-steering-externalities
- `tgpo-research-space`, `tgpo-linear-openenv` (docker), `tgpo-matched-replay-workflow` (gradio), `tgpo-stl-explainer` (static): the TGPO (arXiv 2510.00225) suite, GRPO-family.
- `repro_FiRe-T2I-Reasoning` (gradio, tag `multimodal-reasoning`), `neurips26-explainer-reasoning-traces-2601.23163` (static, "Does a reasoning model's thinking actually matter?"): reasoning-related.
- `rl-env-2611.11712-optimal-ips` (docker): `oips-repro-gym`, an RL environment for arXiv 2611.11712 (optimal IPS estimator). Docker-based, so it follows the Harbor/OpenEnv pattern.
- `tarl-repro-gym` (docker, OpenEnv Space for the TARL gym), `pbench-2608-07437-harbor-rl` (Fisher-R1 / P-Bench Harbor RL Space, Verdict VERIFIED per its README title).
- `rl-env-2605.07119-classification-fields` (static, "Classification Fields RL Environment v2") and `falsify-2605.07119-classification-fields` (gradio): an RL env with a falsification companion.
- `mevlanayalcin/masterkey-2604-06377-audit` (gradio, outside org), `henesduran/master-key-repro` (static, outside org): see section 3b.

## 8. Buckets (20)

Buckets are the Hub storage for intermediate files (checkpoints, logs, trackio). All 20 are public. Size and file counts from `HfApi.list_buckets(namespace)`. Docs: https://huggingface.co/docs/hub/en/storage-buckets

| Bucket | Created (UTC) | Size | Files |
|---|---|---|---|
| `fisher-r1-trackio-bucket-2` | 2026-12-04 18:47 | 2.6 MB | 2 |
| `neurips26-transformer-icrl-bucket` | 2026-12-04 05:36 | 5.9 MB | 34 |
| `neurips26-structure-adaptive-cate-bucket` | 2026-12-04 05:35 | 1.2 MB | 40 |
| `neurips26-kernel-conformal-bucket` | 2026-12-04 05:15 | 0.8 MB | 59 |
| `neurips26-rmogp-bucket` | 2026-12-04 05:14 | 0.6 MB | 40 |
| `neurips26-fairsplit-bucket` | 2026-12-04 04:46 | 0.5 MB | 76 |
| `ta-dqn-trackio-bucket` | 2026-12-04 01:09 | 62.5 MB | 4 |
| `neurips26-repro-trackio-bucket` | 2026-12-03 09:21 | 32.8 MB | 12 |
| `kondo-gate-mnist-repro-trackio-bucket` | 2026-12-02 20:16 | 1.0 MB | 2 |
| `repro-2605-19127-polar-bench-trackio-bucket` | 2026-12-02 02:23 | 1.2 MB | 2 |
| `neurips26-rl-env-flashkmeans-rl-trackio-bucket` | 2026-12-02 02:04 | 38.0 MB | 2 |
| `mkmeans-fig1-dashboard-bucket` | 2026-12-01 13:06 | 1.3 MB | 6 |
| `smc-ensembling-bbh-pilot-out` | 2026-12-01 05:58 | 0 B | 0 |
| `smc-bbh-ensemble-repro-data` | 2026-12-01 05:57 | 9.0 MB | 57 |
| `mindguard-table2-repro-trackio-bucket` | 2026-12-01 02:34 | 0.2 MB | 2 |
| `gsae-table17-repro-trackio-bucket-2` | 2026-12-01 00:54 | 3.7 MB | 423 |
| `gsae-table17-repro-trackio-bucket` | 2026-11-30 22:40 | 0 B | 0 |
| `privacysim-trackio-bucket` | 2026-11-30 22:08 | 0.5 MB | 4 |
| `mindguard-repro-out` | 2026-11-30 16:33 | 1.1 MB | 8 |
| `hjerpe-empiria-runs-bucket` | 2026-11-28 18:43 | 0.4 MB | 2 |

Observations: two empty placeholder buckets (`smc-ensembling-bbh-pilot-out`, `gsae-table17-repro-trackio-bucket`) and a superseded `-2` variant for two others. Most buckets are trackio dashboards or per-paper run outputs; none is an RL-env artifact.

## 9. Agent traces: schema and what a good trace looks like

Samples inspected (first 3 lines each, via `hf_hub_download`):

| Dataset | Format | Schema seen |
|---|---|---|
| `neurips26-repro-agent-trace` (1811 lines, 5 reproductions, sanitised) | JSONL, one event per line | `{time_utc, kind: "message" \| "tool_call", speaker, text \| tool, activity, sequence}` |
| `fisher-r1-repro-traces` (`agent_trace.jsonl`, 1410 lines, plus `task_results.jsonl`) | chat-log JSONL | `{timestamp, turn_id, role, content, tool_calls: [{id, type, function: {name, arguments}}]}` |
| `karthur-agent-traces` (8 files, 25.6 MB, incl. subagents) | chat-ui export | session header `{type: "session", harness, id, name, chatUi: {model, services: [{kind: "sandbox", flavor: "a10g-small", ...}]}}` then `{type: "message", message: {role, content, reasoningContent}}`; model `zai-org/GLM-5.3-Flash` |
| `trace-2602.05902-coreq` (580 lines, Lor-style event stream) | event stream | `{event_id, parent_event_id, turn_id, recorded_at, event: {index, created_at, notification \| agent_spec ...}}` |
| `repro-traces-5-papers` (63 lines) | shell-command log | `{date, papers: [...], command, result}` |
| `neurips26-transformer_icrl-trace` (6 lines, audit-style) | audit JSONL | `{actor: "agent" \| "tool", event: "protocol_freeze" \| "verified_attempt" \| "science_review", detail, evidence, seq}` |
| `fire-2604.13491-agent-trace` (525 files, 322.5 MB) | sessions/*.jsonl plus README and PLAN.md | multi-session export with `manifest.json` (session roles), `claim.md`, `PLAN.md`, `recovered/` |

Observations:
- Formats differ across teams. The grader does not require one. What matters is that the trace is public, scrubbed, and ties each verdict to evidence.
- Good traces (the fire trace, the transformer_icrl audit trace) do four things: record the model and harness per session; log every tool call with its arguments and outcome; keep failed and smoke runs; and link each verdict to a concrete evidence file, with a digest or hash where possible. The fire README also states the verdict table up front (initial 0.379 vs paper 0.379, gain +0.1098 vs paper +0.112), and discloses that the judge model differed from the paper's (gpt-4.1 via OpenRouter).
- Weak traces are chat exports with no tool outputs, or single sanitised event files with no evidence links.
- Submitted traces must be scrubbed. The form "flags keys, tokens, email addresses and home folders it finds". The fire trace shows the expected disclosure note ("Scrubbed traces", sanitizer-report.json in the transformer_icrl dataset).

## 10. Competitor activity (org feed) and blog post

Activity feed (https://huggingface.co/organizations/Neurips-2026-MLIntern-Repro/activity/all, WebFetch summary; timestamps are relative, so no absolute dates):
- ArnavM10: about 14 items over 9 feed entries, all within the last 35 minutes of the snapshot. Updates include `hf-chat-traces`, `rl-env-2605.07119-agent-evals`, `repro-2604.13081-forward-forward`, `explainer-2601.22449-lorenz96-chaos`, `workflow-2604.13081-sos-vs-burstiness`, `rl-env-2605.07119-classification-fields`, `falsify-2605.07119-classification-fields`, `repro-2605.07119-classification-fields`.
- Auenchanters: 3 items (`trace-2512.12602-efla-fig1` published, `repro-2512.12602-efla`).
- SaadBinMasud: 2 items (`tgpo-codex-trace`, `tgpo-stl-explainer`).

Blog posts (only one found on the org page; https://huggingface.co/Neurips-2026-MLIntern-Repro):

**"The Weight-Space Programming Illusion: Gradient-Free Weight Edits Did Not Beat Random Noise on Filipino"**
URL: https://huggingface.co/blog/Neurips-2026-MLIntern-Repro/the-weight-space-programming-illusion-gradient-fre
- Author: Matthew John T. Bote (`matthew-sudo2`), community article, published 2026-11-22 (page shows "13 days ago").
- Argument: a frontier LLM reads a small model's architecture and diagnostics and proposes targeted weight edits ("weight-space programming"), with no gradients or data. Tested on Filipino, using only the Global MMLU Tagalog subset of FilBench.
- Method: Qwen3-1.7B, Llama-3.2-1B, Gemma-3-1B; variants: baseline, LLM-edited, random control (same Frobenius norm and max-entry bound, random location), sign-flip, layer-shuffle. The harness is "fail-closed".
- Results (accuracy %, baseline / LLM edited / random control): Qwen3-1.7B 44.74 / 41.23 / 42.98; Llama-3.2-1B 21.93 / 23.68 / 24.56; Gemma-3-1B 22.81 / 21.93 / 21.93. Each question moves the score about 0.88 points, so gaps are "one to four questions".
- Conclusion (author's words): "This is a null result in our setup. It is not a proof that gradient-free weight editing cannot work." The author says the bottleneck is "the intervention space ... and not the proposer's reasoning" (a hypothesis, not tested).
- Limitations stated: one benchmark subset; three small models, two near chance; one proposer and prompt design; no repeated random-control seeds.
- Community comments: wanvideo praised the norm-matched control; Twu31 asked about per-item overlap (not released). Code: github.com/Hextech-AI-Labs/filbench-wsp.
- Relevance to us: a useful template for a negative result with a matched random control, which is the same control our Master Key falsification needs (random-W).

## Key takeaways for winning

- Treat the Master Key paper as contested. Two public artifacts already exist (mevlanayalcin VERIFIED with a 232-arm audit; henesduran "VERIFIED on Qwen1.5, FALSIFIED on Qwen2.5"). A falsification entry needs a clear, reproducible failure that neither has shown. The most promising angle is the one the two disagree on: GSM8K baseline and steering numbers differ (9.6% vs 9.78% baseline, 43.1% vs 55.27% steered). Reproduce on the paper protocol and report which number holds, with the random-W control.
- Verify, do not copy, the two sharp claims in the mevlanayalcin audit: the SVAMP SVD sign dependence (verbatim fp32 `sgesdd` vs canonicalised PCA) and the rank-1 collapse in the shipped `RANK=(1)` script. If they hold, they are exactly the "bug in the official code" a falsification needs. Note the judges want a script that shows the problem and what kind of problem it is.
- For C-GRPO, the field is open (no org artifact, no conformal-GRPO repo in the org). The cost is compute: the team note in `docs/07` estimates about 17.5 H100 GPU-hours for the full protocol. Budget the 100-step fallback first.
- RL environment entry: copy the structure of the best examples. Harbor or OpenEnv format, tags `rl-environment` + `harbor` or `openenv`, task prompt, Dockerfile, verifier, oracle reward 1.0, nop reward 0.0, and negative baselines (the FAQ and ICRL tasks both publish these). The FAQ card's reward-hacking analysis is the template for the second half of the requirement.
- The RL-env judges will look for a trained model with base vs trained reward on held-out tasks. The FAQ GRPO run is the cautionary example: its reward rose from 0.0014 to 0.0574, but the policy learned to skip the paper's method. Show held-out transfer (the FAQ card used MMLU-Pro) and report the reward-hack check explicitly.
- Keep the RL environment honest about what it measures. ICRL's card says its tasks "do not separate current models" (21/21 agent trials scored 1.0). A task that every model solves is less useful to the judges than one with a clear gap, and saying so is better than overclaiming.
- Blog-style negative results are valued in this hackathon (the Weight-Space post explicitly reports a null result with matched controls). A clean inconclusive or falsified verdict with a matched random control is a legitimate entry.
- Traces: publish a scrubbed, complete trace (every tool call and output, model id, failed runs) and link each verdict to an evidence file. The best examples in the org do this.
- Competitors to watch: mevlanayalcin (portfolio of six papers, includes Master Key), henesduran (Master Key hackathon submission), ArnavM10 (most active org member), and the TGPO team (SaadBinMasud, `tgpo-*` suite) for GRPO-family work.
