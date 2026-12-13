# Competitor Spaces (Hackathon Research)

Date of snapshot: 2026-12-05. Scope: every Space under https://huggingface.co/Neurips-2026-MLIntern-Repro (110 Spaces, enumerated via `HfApi().list_spaces(author=...)`), plus Spaces outside the org that carry the hackathon tags (`neurips-2026-repro`, `neurips-2026-repro-hackathon`, `neurips-2026-repro-spaces`) or that are linked from org READMEs. Ground-truth rules: `docs/sources/org-card-plaintext.md` (org card, https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README).

Method and caveats:
- Likes, created and modified dates, SDK and runtime stage come from the Hub API (`HfApi.list_spaces`, `get_space_runtime`). Stage values are the Hub's own (RUNNING or SLEEPING) at the time of the snapshot.
- Each README was downloaded with `hf_hub_download` and read. Verdicts are quoted from the Space's own README. Verdicts marked "not extracted [UNVERIFIED]" were not confirmed in the text I read.
- Quality (1-10) is my subjective score on polish, completeness, rigor and storytelling. It is [INFERRED] and only a relative guide. Scores of 1 mark empty template Spaces.
- The org listing does not say which team owns each Space. Team counts below are counts of Spaces per paper, not teams. Where the same person clearly owns several Spaces (author names in README headers), this is noted.
- Judging criteria are "TBD" in the org card, so the quality scores are not a prediction of award outcomes.

## Summary numbers

| Item | Count |
|---|---:|
| Spaces in the org | 110 |
| Spaces with a verdict (VERIFIED, FALSIFIED, INCONCLUSIVE or similar) | 64 |
| Empty or template-only Spaces (README under 300 chars, typically Trackio stubs) | 14 |
| Spaces outside the org carrying hackathon tags, plus 5 found by search (see section 6) | 32 |
| RL environment Spaces (OpenEnv or Harbor, by name) | 6 (org) |
| Explainer Spaces (by name) | 10 |
| Workflow app Spaces (by name) | 8 |

## 1. Every Space in the org

Runtime: RUNNING or SLEEPING as reported by the Hub. Hardware is in the README metadata when set.

| Space | Likes | Created | Modified | SDK | Runtime | Paper (arXiv) | What is reproduced | Verdict | Quality (1-10) [INFERRED] | Notes |
|---|---:|---|---|---|---|---|---|---|---:|---|
| [papers](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers) | 28 | 2026-11-10 | 2026-11-30 | static | RUNNING | - | Claim catalogue Space (2,075 claims) | n/a | n/a | platform |
| [neurips2026-repro-map](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips2026-repro-map) | 3 | 2026-11-20 | 2026-12-02 | static | RUNNING | - | Evidence map of the claim list (repo/compute risk scores) | n/a | n/a | not a submission |
| [hjerpe-empiria-runs](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/hjerpe-empiria-runs) | 1 | 2026-11-28 | 2026-11-28 | gradio | RUNNING | - | Placeholder gradio Space | none | 1 | no content |
| [repro-2601.12654-shap-multiplicity](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2601.12654-shap-multiplicity) | 1 | 2026-12-02 | 2026-12-03 | static | RUNNING | 2601.12654 SHAP explanation multiplicity | Fig. 4 (Random background, top-3 change) | VERIFIED | 8 | full scale rerun, exact counts |
| [stereotales-table7](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/stereotales-table7) | 1 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2605.10442 StereoTales | Table 7 (McNemar counts and p-values) | VERIFIED | 7 | exact match to published precision |
| [neurips26-explainer-razer](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-razer) | 1 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2501.04052 RaZeR | Explainer on NVFP4 code map | n/a (explainer) | 7 | single-screen, general audience |
| [ddcam-2602-19274-audit](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/ddcam-2602-19274-audit) | 0 | 2026-11-30 | 2026-12-04 | gradio | SLEEPING | 2602.19274 DD-CAM | Official protocol, IoU margin vs baselines | FALSIFIED | 8 | 10k-CI, Modal, layer-mismatch finding |
| [leela-chess-2508-21380-explainer](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/leela-chess-2508-21380-explainer) | 0 | 2026-11-30 | 2026-12-04 | gradio | SLEEPING | 2508.21380 Leela steering | Layer-13 steering recovery on 10k puzzles | VERIFIED | 8 | Modal sweep, very long README |
| [mindalign-2605-24523-modal-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/mindalign-2605-24523-modal-repro) | 0 | 2026-11-30 | 2026-12-04 | gradio | SLEEPING | 2605.24523 MindAlign | EEG zero-shot decoding, 281 GPU trials | VERIFIED | 8 | 3 upstream code defects documented |
| [pbench-2608-07437-harbor-rl](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/pbench-2608-07437-harbor-rl) | 0 | 2026-11-30 | 2026-12-04 | gradio | SLEEPING | 2608.07437 Fisher-R1 / P-Bench | Harbor RL environment + verdict | VERIFIED | 8 | also RL LoRA model |
| [RCAz-Trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/RCAz-Trackio) | 0 | 2026-11-30 | 2026-11-30 | gradio | SLEEPING | - | Trackio stub | none | 1 | no content |
| [privacysim-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/privacysim-trackio) | 0 | 2026-11-30 | 2026-11-30 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-repro-2605.05755](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2605.05755) | 0 | 2026-11-30 | 2026-12-05 | static | RUNNING | 2605.05755 ICRL transformer | Table 1 (cosine similarity of blocks) | VERIFIED | 8 | 5 seeds, 60-75 min CPU run |
| [repro-2604.27883-xor-dd-run](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2604.27883-xor-dd-run) | 0 | 2026-12-01 | 2026-12-01 | docker | SLEEPING | 2604.27883 | Docker Space, README is template | none | 2 | no content |
| [mindguard-table2-repro-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/mindguard-table2-repro-trackio) | 0 | 2026-12-01 | 2026-12-01 | gradio | RUNNING | (Table 2, paper not named) | Trackio stub | none | 1 | no content |
| [repro-2605.07119-classification-fields](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605.07119-classification-fields) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2605.07119 Classification Fields | Table 1 nonlinear IFS | VERIFIED | 8 | within rounding |
| [neurips26-repro-2610.10520](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2610.10520) | 0 | 2026-12-01 | 2026-12-01 | static | RUNNING | 2610.10520 G2MLP | Table 7 | INCONCLUSIVE | 6 | Holm correction, honest null |
| [repro-2604.22355-soc-icnn](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2604.22355-soc-icnn) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2604.22355 SOC-ICNN | Table 13 (d=50) | VERIFIED | 8 | fair-budget stress test added |
| [repro-2610.17582-chase](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2610.17582-chase) | 0 | 2026-12-01 | 2026-12-05 | gradio | RUNNING | 2610.17582 CHASE | Table 5, Music / GCN-GRU row only | VERIFIED | 7 | scope explicitly narrowed |
| [rl-env-2605.07119-classification-fields](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/rl-env-2605.07119-classification-fields) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2605.07119 | OpenEnv RL environment (easy + hard) plus leaderboard | n/a (env) | 7 | reward hacking discussed |
| [repro-2601.22449-lorenz96](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2601.22449-lorenz96) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2601.22449 Controllable information production | Table 2 Lorenz-96 | VERIFIED | 7 | caveat at N=25 documented |
| [explainer-2601.22449-lorenz96-chaos](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/explainer-2601.22449-lorenz96-chaos) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2601.22449 | Interactive explainer, client-side recompute | n/a (explainer) | 7 | runs static, recomputes checks in browser |
| [repro-2604.13081-forward-forward](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2604.13081-forward-forward) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2604.13081 Forward-Forward goodness | Table 1 (six configs) | VERIFIED | 7 | <=0.11 pp |
| [neurips26-repro-2605.27946](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2605.27946) | 0 | 2026-12-01 | 2026-12-04 | static | RUNNING | 2605.27946 sgprop | Table 4 reward claim | FALSIFIED (reward part) | 8 | gradient-MSE reproduces, reward does not |
| [delayed-tree-expansion-qwen-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/delayed-tree-expansion-qwen-repro) | 0 | 2026-12-01 | 2026-12-01 | static | RUNNING | 2602.16994 Delayed tree expansion | Tables 6-7 (Qwen) | FALSIFIED (Qwen) / inconclusive (selector) | 6 | no code or checkpoints released |
| [scar-nlc-table10](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/scar-nlc-table10) | 0 | 2026-12-01 | 2026-12-04 | static | RUNNING | 2505.11335 SCAR | Table 10 NLC ablation | partly reproduced (corrected) | 6 | verdict revised 2026-12-04 |
| [modal-repro-2604.13081-forward-forward](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/modal-repro-2604.13081-forward-forward) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2604.13081 | Table 1 on Modal (Best Reproduction on Modal entry) | VERIFIED | 8 | Modal path |
| [neurips26-repro-2508.18741](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2508.18741) | 0 | 2026-12-01 | 2026-12-04 | static | RUNNING | 2508.18741 Soft BRM | Table 6 (rate slope) | VERIFIED | 7 | independent 50-rep check |
| [2410.05902-mkmeans](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/2410.05902-mkmeans) | 0 | 2026-12-01 | 2026-12-02 | gradio | SLEEPING | 2410.05902 Mini-batch kernel k-means | Figure 1 | quality VERIFIED, speedup FALSIFIED | 7 | split verdict |
| [mkmeans-fig1-dashboard](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/mkmeans-fig1-dashboard) | 0 | 2026-12-01 | 2026-12-01 | gradio | RUNNING | 2410.05902 | Trackio dashboard (279 runs) | n/a | 5 | companion to 2410.05902-mkmeans |
| [repro-2602.02304-xai-delta](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2602.02304-xai-delta) | 0 | 2026-12-01 | 2026-12-02 | static | RUNNING | 2602.02304 XAI-Delta | Table 1 (p.7) | not extracted [UNVERIFIED] | 6 | uses GLM-5.3-Flash agent |
| [neurips26-repro-razer](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-razer) | 0 | 2026-12-01 | 2026-12-01 | static | RUNNING | 2501.04052 RaZeR | Table 3 perplexity | VERIFIED | 7 | A100 second run |
| [neurips26-repro-sharpness](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-sharpness) | 0 | 2026-12-01 | 2026-12-01 | static | RUNNING | 2509.25783 Sharpness of MF | Figure 1 | VERIFIED | 7 | Modal rerun agrees |
| [neurips26-repro-bandits](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-bandits) | 0 | 2026-12-01 | 2026-12-01 | static | RUNNING | 2502.01226 GP bandits prior selection | Table 2 | VERIFIED | 7 | 500 seeds per setting |
| [neurips26-repro-orca](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-orca) | 0 | 2026-12-01 | 2026-12-02 | gradio | RUNNING | 2410.13735 ORCA | Table 3 | FALSIFIED | 7 | 30 forest refits per dataset |
| [neurips26-repro-exploring-starts](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-exploring-starts) | 0 | 2026-12-01 | 2026-12-01 | static | RUNNING | 2606.15247 Exploring starts | Figure 1 counterexample | not extracted [UNVERIFIED] | 5 | CPU, synthetic |
| [neurips-repro-cumulant-mlp](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips-repro-cumulant-mlp) | 0 | 2026-12-01 | 2026-12-04 | gradio | RUNNING | 2605.05179 Cumulant propagation | Figure 2 | VERIFIED | 7 | gradio, Madgo123 entrant |
| [workflow-2604.13081-sos-vs-burstiness](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/workflow-2604.13081-sos-vs-burstiness) | 0 | 2026-12-01 | 2026-12-05 | static | RUNNING | 2604.13081 | Workflow app, SoS vs burstiness | n/a (workflow) | 7 | Pyodide static |
| [efla-2512-12602-audit](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/efla-2512-12602-audit) | 0 | 2026-12-01 | 2026-12-04 | gradio | SLEEPING | 2512.12602 EFLA | Fig. 1 OOD scale, LR sweep | FALSIFIED | 8 | 3 clusters, deep audit |
| [repro-2602.04896-steering-externalities](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2602.04896-steering-externalities) | 0 | 2026-12-01 | 2026-12-02 | gradio | SLEEPING | 2602.04896 Steering externalities | Table 10 | inconclusive | 7 | reproduces Llama-3/Gemma, not Llama-2 |
| [neurips26-workflow-app-sjd](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-app-sjd) | 0 | 2026-12-01 | 2026-12-02 | gradio | SLEEPING | 2505.24791 SJD (also 2412.06329) | Speed comparison SJD vs TarFlow | verified (big baseline caveat) | 7 | workflow side-by-side |
| [neurips26-workflow-app-gcad](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-app-gcad) | 0 | 2026-12-01 | 2026-12-02 | gradio | RUNNING | 2605.10664 GCAD | Persona steering workflow | n/a (workflow) | 4 | README 595 chars, thin |
| [neurips26-repro-2605.25267](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2605.25267) | 0 | 2026-12-02 | 2026-12-04 | static | RUNNING | 2605.25267 Latent Q-barrier | 3000-epoch claim | inconclusive | 7 | 4.3% of paper epochs |
| [neurips26-explainer-reasoning-traces-2601.23163](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-reasoning-traces-2601.23163) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2601.23163 Reasoning traces | Trace-injection control (GPQA) | VERIFIED (corrected claim) | 8 | 3 runs x 198 questions |
| [repro_FiRe-T2I-Reasoning](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro_FiRe-T2I-Reasoning) | 0 | 2026-12-02 | 2026-12-04 | gradio | RUNNING | 2604.13491 FiRe | Table 1 GenEval++ | VERIFIED | 8 | trace dataset, zero-a10g |
| [ta-dqn-minatar-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/ta-dqn-minatar-repro) | 0 | 2026-12-02 | 2026-12-03 | static | RUNNING | 2603.29501 Target-aligned RL | Table 6 (nAUC) | inconclusive | 7 | RMSprop constants matter |
| [neurips26-rl-env-flashkmeans-rl-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-rl-env-flashkmeans-rl-trackio) | 0 | 2026-12-02 | 2026-12-02 | gradio | SLEEPING | - | Trackio stub | none | 1 | no content |
| [repro-2605-19127-polar-bench-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605-19127-polar-bench-trackio) | 0 | 2026-12-02 | 2026-12-02 | gradio | RUNNING | 2605.19127 | Trackio stub | none | 1 | no content |
| [neurips26-explainer-truth-compression-2603.11749](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-truth-compression-2603.11749) | 0 | 2026-12-02 | 2026-12-02 | gradio | RUNNING | 2603.11749 Truth compression | Explainer | n/a (explainer) | 6 | gradio, cpu-basic |
| [falsify-2605.07119-classification-fields](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/falsify-2605.07119-classification-fields) | 0 | 2026-12-02 | 2026-12-05 | static | RUNNING | 2605.07119 | Table 1 falsification test | FALSIFIED | 8 | under-trained affine baseline |
| [repro-2604.16923-lapd-text-detection](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2604.16923-lapd-text-detection) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2604.16923 LAPD | Detection benchmarks | VERIFIED | 7 | RAID mismatch explained |
| [repro-2605.07979-optimal-screening](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605.07979-optimal-screening) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2605.07979 | Screening curves on ACS 2018 | VERIFIED | 7 | full data |
| [repro-2605.11841-scate-compression](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605.11841-scate-compression) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2605.11841 SCATE | Table 6 (SCATE side) | VERIFIED (LOP not rerun) | 7 | honest partial |
| [repro-2611.11712-optimal-ips](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2611.11712-optimal-ips) | 0 | 2026-12-02 | 2026-12-03 | static | RUNNING | 2611.11712 Optimal IPS | UCI experiment | VERIFIED (exact) | 8 | rows identical to authors' files |
| [lr-matters-lora-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/lr-matters-lora-repro) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2602.04998 LR matters for LoRA | LoRA learning-rate comparison | inconclusive (1 seed) | 7 | pre-stated decision rule |
| [dda-sgd-paper-repro-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/dda-sgd-paper-repro-trackio) | 0 | 2026-12-02 | 2026-12-04 | static | RUNNING | 2606.04757 DDA-SGD | Table 3 (dashboard) | not extracted [UNVERIFIED] | 6 | static dashboard, explainer style |
| [sharpness-matrix-factorization-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/sharpness-matrix-factorization-repro) | 0 | 2026-12-02 | 2026-12-02 | gradio | SLEEPING | 2509.25783 | Figure 1 (duplicate of neurips26-repro-sharpness) | VERIFIED | 6 | duplicate submission |
| [neurips26-repro-2509.23209](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2509.23209) | 0 | 2026-12-02 | 2026-12-04 | static | RUNNING | 2509.23209 CV-ICRL | Table 11 (own checkpoint) | verified for own checkpoint | 7 | pre-registered gate |
| [repro-2605-19127-polar-bench](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605-19127-polar-bench) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2605.19127 POLAR-Bench | Table 10 at reduced scale | VERIFIED (reduced) | 7 | 1,000 of 7,852 samples |
| [cvicrl-explainer](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/cvicrl-explainer) | 0 | 2026-12-02 | 2026-12-04 | static | RUNNING | 2509.23209 | Explainer on value token | n/a (explainer) | 6 | static |
| [lphb-2610-08026-reproduction](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/lphb-2610-08026-reproduction) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2610.08026 LPHB | Table 6 (kappa gains) | VERIFIED | 7 | fresh GPT-5-mini run |
| [repro-2605-12978-memory-collapse](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605-12978-memory-collapse) | 0 | 2026-12-02 | 2026-12-02 | gradio | SLEEPING | 2605.12978 Memory erosion | Memory collapse curves | VERIFIED | 6 | gradio, Modal |
| [repro-2609-39329-patchkv](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2609-39329-patchkv) | 0 | 2026-12-02 | 2026-12-03 | gradio | RUNNING | 2609.39329 PatchKV | Accuracy curve | not extracted [UNVERIFIED] | 5 | gradio + HF Jobs |
| [tarl-repro-gym](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/tarl-repro-gym) | 0 | 2026-12-02 | 2026-12-03 | docker | RUNNING | 2603.29501 TA-DQN | OpenEnv env for reproduction | n/a (env) | 7 | GRPO trainer hook, docker |
| [neurips26-explainer-leia-2605.28368](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-leia-2605.28368) | 0 | 2026-12-02 | 2026-12-02 | static | RUNNING | 2605.28368 LEIA | Explainer (unofficial) | n/a (explainer) | 4 | README 2.6 KB |
| [kondo-gate-mnist-repro-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/kondo-gate-mnist-repro-trackio) | 0 | 2026-12-02 | 2026-12-02 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-workflow-video-dubber](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber) | 0 | 2026-12-02 | 2026-12-02 | gradio | RUNNING | 2603.02641 Universal speech enhancement | Workflow: dubbing pipeline | n/a (workflow) | 6 | gr.Workflow |
| [repro-2605-12456-textseal](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605-12456-textseal) | 0 | 2026-12-03 | 2026-12-03 | gradio | SLEEPING | 2605.12456 TextSeal | Falsification + provenance explorer | not extracted [UNVERIFIED] | 5 | lor vm |
| [explainer-2601.12654-shap-multiplicity](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/explainer-2601.12654-shap-multiplicity) | 0 | 2026-12-03 | 2026-12-03 | static | RUNNING | 2601.12654 | Explainer for SHAP | n/a (explainer) | 7 | static |
| [neurips-repro-2610-02206](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips-repro-2610-02206) | 0 | 2026-12-03 | 2026-12-04 | static | RUNNING | 2610.02206 KaliBench | Table 1 | VERIFIED | 7 | falsification criteria not triggered |
| [workflow-2601.12654-shap-multiplicity](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/workflow-2601.12654-shap-multiplicity) | 0 | 2026-12-03 | 2026-12-03 | gradio | RUNNING | 2601.12654 | Workflow: four explainers side by side | n/a (workflow) | 6 | gradio |
| [rl-env-2611.11712-optimal-ips](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/rl-env-2611.11712-optimal-ips) | 0 | 2026-12-03 | 2026-12-03 | docker | RUNNING | 2611.11712 Optimal IPS | OpenEnv + Harbor RL env | n/a (env) | 7 | docker |
| [neurips26-repro-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-trackio) | 0 | 2026-12-03 | 2026-12-04 | gradio | RUNNING | 6 papers (2508.18741, 2509.23209, 2603.20103, 2605.05755, 2605.25267, 2605.27946) | Trackio dashboard of 6 reproductions | n/a | 6 | imported runs, no retraining |
| [neurips26-falsify-explorer-2605.27946](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-falsify-explorer-2605.27946) | 0 | 2026-12-03 | 2026-12-03 | gradio | RUNNING | 2605.27946 | Seed explorer, 40 seeds | supports falsification | 6 | gradio |
| [neurips26-workflow-app-icrl-2605.05755](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-app-icrl-2605.05755) | 0 | 2026-12-03 | 2026-12-04 | gradio | RUNNING | 2605.05755 | Workflow: transformer vs SARSA/AC | n/a (workflow) | 7 | 25 KB README |
| [trajwiki-executor](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/trajwiki-executor) | 0 | 2026-12-03 | 2026-12-04 | docker | RUNNING | 2608.00967 TrajWiki | Table 10 executor | not extracted [UNVERIFIED] | 4 | docker runner |
| [attention-closes-executor](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/attention-closes-executor) | 0 | 2026-12-03 | 2026-12-03 | docker | SLEEPING | 2605.12922 When attention closes | Table 1 (Mistral rows) executor | not extracted [UNVERIFIED] | 3 | sleeping |
| [2605.06466-diversity-curves](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/2605.06466-diversity-curves) | 0 | 2026-12-03 | 2026-12-03 | gradio | RUNNING | 2605.06466 Diversity curves | Table 1 | VERIFIED | 6 | CPU run |
| [rsp-table10-qwen-math](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/rsp-table10-qwen-math) | 0 | 2026-12-03 | 2026-12-03 | static | RUNNING | 2605.11936 random soft prompts | Table 10 | inconclusive | 5 | seed unspecified in paper |
| [2505.21938-bandit-fake-data-attack](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/2505.21938-bandit-fake-data-attack) | 0 | 2026-12-03 | 2026-12-03 | gradio | RUNNING | 2505.21938 Fake-data attacks | Figure 1 (UCB endpoint) | reproduced (20-seed rerun) [UNVERIFIED] | 6 | gradio |
| [repro-displacement-geometry](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-displacement-geometry) | 0 | 2026-12-03 | 2026-12-03 | static | RUNNING | - | Template README only | none | 1 | no content |
| [repro-2609.31363-icnn-dro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2609.31363-icnn-dro) | 0 | 2026-12-03 | 2026-12-03 | static | RUNNING | 2609.31363 ICNN-DRO | CartPole, all 7 variants | INCONCLUSIVE | 6 | two reconstructions, no falsification |
| [ta-dqn-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/ta-dqn-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-fairsplit-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-fairsplit-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-rmogp-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-rmogp-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-kernel-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-kernel-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-cate-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-cate-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [neurips26-icrl-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-icrl-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | - | Trackio stub | none | 1 | no content |
| [tgpo-research-space](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/tgpo-research-space) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2510.00225 TGPO | Table 1b, 3-seed partial | partial (verified subset) | 6 | CPU explorer |
| [tgpo-linear-openenv](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/tgpo-linear-openenv) | 0 | 2026-12-04 | 2026-12-04 | docker | RUNNING | 2510.00225 TGPO | OpenEnv Linear task set | n/a (env) | 6 | CPU only |
| [tgpo-stl-explainer](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/tgpo-stl-explainer) | 0 | 2026-12-04 | 2026-12-05 | static | RUNNING | 2510.00225 TGPO | Explainer: timing and STL | n/a (explainer) | 5 | short README |
| [tgpo-matched-replay-workflow](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/tgpo-matched-replay-workflow) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2510.00225 TGPO | Workflow: matched replay | n/a (workflow) | 5 | replays saved runs only |
| [JohnnyGeorge-2603.01092-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/JohnnyGeorge-2603.01092-repro) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2603.01092 Alien space of science | Table 1 / 14 diversity | verified | 7 | run 006 official |
| [JohnnyGeorge-2510.25110-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/JohnnyGeorge-2510.25110-repro) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2510.25110 AI debate | Debate convergence claim | inconclusive | 6 | 135 vs 136 groups |
| [repro-2602.05902-coreq](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2602.05902-coreq) | 0 | 2026-12-04 | 2026-12-04 | static | RUNNING | 2602.05902 CoreQ | Quantization results (5 seeds x 5 methods) | VERIFIED | 7 | REPORT.md caveats |
| [corectron-fig1-linear-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/corectron-fig1-linear-repro) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2603.20826 CoRectron | Figure 1 (left, linear) | VERIFIED | 7 | re-implementation from paper |
| [JohnnyGeorge-2606.23993-repro](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/JohnnyGeorge-2606.23993-repro) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2606.23993 Learning to trigger (LHC) | Table 2, GRPO/GFPO comparison | proposed verified | 7 | GRPO-family, static report, very relevant |
| [fisher-r1-reproduction](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/fisher-r1-reproduction) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2608.07437 Fisher-R1 | Table 1 (7B rows) | inconclusive | 7 | absolute scores 7-11 pts off |
| [neurips26-repro-2603.20103](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2603.20103) | 0 | 2026-12-04 | 2026-12-04 | static | RUNNING | 2603.20103 FB spectral alignment | Four-Rooms, 35 runs | verified | 8 | Claude Code agent, 35 runs |
| [ddcam-2602-19274-workflow](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/ddcam-2602-19274-workflow) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2602.19274 DD-CAM | Workflow (side by side) | n/a (workflow, FALSIFIED) | 6 | cpu-upgrade |
| [fisher-r1-trackio](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/fisher-r1-trackio) | 0 | 2026-12-04 | 2026-12-04 | gradio | RUNNING | 2608.07437 | Trackio dashboard | n/a | 5 | Modal L40S runs |
| [neurips26-repro-2605.21317-craft](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2605.21317-craft) | 0 | 2026-12-04 | 2026-12-04 | static | RUNNING | 2605.21317 CRAFT | Tables 2 and 3 | verified (qualified) | 7 | agent trace dataset |
| [repro-2605.22007-hallucination-commitment](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605.22007-hallucination-commitment) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2605.22007 | Hallucination commitment claim | verified in direction, size not | 7 | +7.5/+8.5 vs +15/+17.3 |
| [neurips26-falsify-adaftpl-2606.02948](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-falsify-adaftpl-2606.02948) | 0 | 2026-12-05 | 2026-12-05 | gradio | RUNNING | 2606.02948 AdaFTPL | Sec. 5 / Fig. 1 | FALSIFIED (p+=0 panel); p+=1 reproduced | 6 | lower bound r not stated |
| [repro-2611.13324-robust-fm](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2611.13324-robust-fm) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2611.13324 Robust flow matching | Table 1 (FM-TRS vs FM-DeepGUM) | FALSIFIED | 8 | undisclosed frozen warmup |
| [repro-2611.13324-robust-fm-explainer](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2611.13324-robust-fm-explainer) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2611.13324 | Explainer on the warmup | n/a (explainer) | 6 | static |
| [repro-2607.05359-gss](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2607.05359-gss) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2607.05359 GSS | Table 2 / Fig. 2b | VERIFIED | 7 | tuned trees |
| [repro-2605.09209-hg-ms](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2605.09209-hg-ms) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2605.09209 HG-MS | Table 6 | FALSIFIED | 7 | pre-declared falsifier |
| [repro-2610.04157-flatnsd](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2610.04157-flatnsd) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2610.04157 FlatNSD | Fig. 4 Enzymes | FALSIFIED | 7 | gap closed by tuned GIN |
| [repro-2512.12602-efla](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/repro-2512.12602-efla) | 0 | 2026-12-05 | 2026-12-05 | static | RUNNING | 2512.12602 EFLA | Fig. 1 sMNIST robustness | FALSIFIED | 7 | multi-seed |

## 2. Ranked strongest competitors

Ranking combines verdict strength (clear pre-registered criteria, reproduction at full scale), breadth across award categories, and presentation. Scores are [INFERRED].

| Rank | Owner / cluster | Spaces (paper) | Why it is strong | Artifacts linked | Score (1-10) [INFERRED] |
|---:|---|---|---|---|---:|
| 1 | `mevlanayalcin` (solo) | 6 Spaces: DD-CAM (2602.19274), Leela (2508.21380), MindAlign (2605.24523), Fisher-R1 / P-Bench Harbor env (2608.07437), Master Key (2604.06377, outside org), EFLA (2512.12602). A Modal-scale reproduction with 10k-puzzle and 281-trial GPU sweeps. | Multiple categories (reproduction, explainer, workflow, RL env, falsification). Full falsification write-ups with explicit clauses (Master Key Space). | Audit datasets, agent traces, open RL LoRA model, 6-paper collection | 9 |
| 2 | `repro-2605.07119` cluster | 3 Spaces on 2605.07119: reproduction (VERIFIED), RL environment (OpenEnv, with leaderboard), falsification (FALSIFIED) | Covers reproduction, RL env and falsification from one paper. Explicit reward-hacking discussion. | RL env dataset, leaderboard | 9 |
| 3 | `repro-2604.13081` cluster (upstream code by suayptalha, per the README) | 3 Spaces on 2604.13081: HF Jobs reproduction, Modal reproduction (Best Reproduction on Modal candidate), workflow app | Full coverage of the Modal award plus a workflow. Table 1 matches to 0.11 pp. | Trace dataset, results dataset | 8 |
| 4 | `repro-2601.12654` / SHAP multiplicity | 3 Spaces (reproduction VERIFIED, explainer, workflow) | Good user-facing explainer with a real credit dataset. | Trackio-free, static | 8 |
| 5 | `neurips26-repro-2605.05755` | Reproduction (VERIFIED) plus workflow app (ICRL transformer vs SARSA) | Clear numbers, 5 seeds, honest run time. | Checkpoints dataset, trace | 8 |
| 6 | `repro-2611.13324` | FALSIFIED reproduction plus explainer on the warmup detail | Strong falsification story with an undisclosed-warmup finding. | Trace | 8 |
| 7 | `neurips26-repro-2605.27946` / falsify explorer | FALSIFIED reward claim, 40-seed explorer | Separates the claim parts clearly (gradient MSE reproduces, reward does not). | Trackio-free | 8 |
| 8 | `neurips26-explainer-reasoning-traces-2601.23163` | VERIFIED (corrected claim), explainer | Best single explainer for an LLM reasoning paper in the org. Corrected v2 claim after re-run. | Outputs dataset | 8 |
| 9 | `repro_FiRe-T2I-Reasoning` (2604.13491) | VERIFIED, Table 1 GenEval++ with GPT-4.1 judge | Uses the paper's own judge. Full agent trace dataset. | Agent trace dataset | 8 |
| 10 | `repro-2601.22449` / lorenz96 | Reproduction VERIFIED with a documented two-stage check, explainer | Transparent about a failed first check and why the final verdict uses the paper's criterion. | Explainer | 7 |
| 11 | `olaphlol` (outside org, 10 Spaces) | 5 reproductions plus 5 explainers (2508.18741, 2509.25783, 2602.04774, 2605.05113, 2606.14560) | Highest volume of explainers for a single author, all tagged `neurips2026-repro`. Quality uneven (short READMEs). | none | 6 |
| 12 | `JohnnyGeorge-2606.23993-repro` | Learning-to-trigger (LHC), proposed verified, GFPO/GRPO comparison | The GRPO-family comparison is the closest existing work to C-GRPO style comparisons in the org. Honest about look-ahead in GFPO-F. | Static report, app code in repo | 7 |

## 3. Patterns of what top entries do

- Verdict first. Top entries put VERIFIED, FALSIFIED or INCONCLUSIVE in the first two lines, with a one-sentence reason. Examples: `repro-2605.07119-classification-fields`, `repro-2604.22355-soc-icnn`, `repro_FiRe-T2I-Reasoning`.
- Pre-registered criteria. Several Spaces state the falsification rule before running (`repro-2605.09209-hg-ms`, `neurips26-repro-2509.23209` "pre-registered gate", `lr-matters-lora-repro` "pre-stated decision rule", `mevlanayalcin/masterkey-2604-06377-audit` "READOUT_RULES.md" committed before inspecting the data). This is the strongest credibility signal in the set.
- Scope stated honestly. Partial reproductions say so in the title or first line (`repro-2610.17582-chase` "only the Music / GCN-GRU row", `repro-2605.11841-scate-compression` "VERIFIED for the SCATE side", `tgpo-research-space` "partial, three-seed").
- Separate claim parts. Entries that test several sub-claims report each part (`neurips26-repro-2605.27946`: gradient MSE reproduces, reward falsified).
- Agent trace and logs published. Almost every serious entry links a trace dataset (`*-trace`, `*-agent-trace`) and sanitized logs, which the org card requires.
- Modal and Trackio. Modal reproductions (`modal-repro-2604.13081-forward-forward`, `ta-dqn-minatar-repro`, `mindalign-2605-24523-modal-repro`) and Trackio dashboards are used for the Modal and experiment-tracking requirements.
- One-screen explainers. Explainers are static HTML with live in-browser recomputation (`explainer-2601.22449-lorenz96-chaos`, `cvicrl-explainer`, `neurips26-explainer-razer`). They keep to CPU-basic hardware.

## 4. Gaps and weaknesses nobody covers

- RL environments for LLM RL. Only about 6 org Spaces are RL environments, and they mostly target classic RL (TA-DQN, POMDP-style envs, TGPO STL tasks). No env targets GRPO or group-relative policy optimization on reasoning benchmarks. No env covers conformal or adaptive rollout budgets.
- GRPO and reasoning RL reproductions are thin. The GRPO-touching entries are `JohnnyGeorge-2606.23993-repro` (GFPO), `repro_FiRe-T2I-Reasoning` (FiRe-GRPO, image generation), `tarl-repro-gym` (TA-DQN, GRPO trainer hook only) and two RL model cards (`neurips26-rl-env-faq-rl-qwen3-8b`, `tarl-repro-gym-grpo-qwen3-4b`, which are datasets and models, not reproductions of a GRPO paper).
- Steering reproductions have three entries: Leela (2508.21380, also reproduced by `jerrydjin/leela-repro`), Steering Externalities (2602.04896, inconclusive), GCAD persona steering (2605.10664, workflow only). Only one (mevlanayalcin, Master Key) reproduces a cross-model steering transfer result, and it is outside the org.
- Compute-cost claims. Few entries measure compute saved by a method. C-GRPO's headline is a rollout reduction (49-70 percent per the NeurIPS poster listing), which none of the entries target.
- Stub Spaces. 14 Spaces are empty or template-only (for example `neurips26-cate-trackio`, `neurips26-icrl-trackio`, `repro-displacement-geometry`). They are unfinished or placeholder submissions.
- Judge-facing transparency. Entries with a "not extracted" verdict in this table (for example `repro-2609-39329-patchkv`, `repro-2605-12456-textseal`) may be missing a clear verdict line in their README. They should be checked.

## 5. Which papers are taken, and how many Spaces each

Counts are Spaces in the org plus Spaces outside the org tagged for the hackathon, as found in this snapshot. Team counts cannot be read from the listing [INFERRED: one owner can have several Spaces].

| Paper (arXiv) | Spaces in org | Spaces outside org | Owner(s) seen in README | Status |
|---|---:|---:|---|---|
| 2604.13081 Forward-Forward goodness | 3 | 0 | suayptalha is upstream; hackathon owner not named | VERIFIED |
| 2605.07119 Classification fields | 3 | 0 | not named | VERIFIED, FALSIFIED (falsify Space) |
| 2601.12654 SHAP multiplicity | 3 | 0 | not named | VERIFIED |
| 2608.07437 Fisher-R1 / P-Bench | 3 | 0 | mevlanayalcin (Harbor env) and another owner (fisher-r1 reproduction) | VERIFIED (Harbor), inconclusive (reproduction) |
| 2508.18741 Soft BRM | 1 | 2 (olaphlol) | olaphlol outside org | VERIFIED |
| 2509.25783 Sharpness MF | 2 | 2 (olaphlol) | olaphlol outside org | VERIFIED |
| 2509.23209 CV-ICRL | 2 | 0 | not named | verified for own checkpoint |
| 2605.05755 ICRL transformer | 2 | 1 (HLenu) | HLenu outside org | VERIFIED |
| 2512.12602 EFLA | 2 | 0 | mevlanayalcin and another owner | FALSIFIED |
| 2602.19274 DD-CAM | 2 | 0 | mevlanayalcin | FALSIFIED |
| 2508.21380 Leela steering | 1 | 1 (jerrydjin) | mevlanayalcin and jerrydjin | VERIFIED |
| 2510.00225 TGPO | 4 | 0 | not named | partial |
| 2601.22449 Lorenz-96 | 2 | 0 | not named | VERIFIED |
| 2611.11712 Optimal IPS | 2 | 0 | not named | VERIFIED |
| 2611.13324 Robust FM | 2 | 0 | not named | FALSIFIED |
| 2501.04052 RaZeR | 2 | 0 | not named | VERIFIED |
| 2603.29501 TA-DQN | 2 | 0 | not named | inconclusive |
| 2410.05902 Mini-batch kernel k-means | 2 | 0 | not named | mixed |
| 2605.19127 POLAR-Bench | 2 | 0 | not named | VERIFIED (reduced) |
| 2606.15247 Exploring starts | 1 | 1 (HLenu) | HLenu outside org | not extracted |
| 2604.06377 Master Key Hypothesis (our paper) | 0 | 1 (mevlanayalcin) | mevlanayalcin, outside org | VERIFIED (232 A100 arms) |
| 2611.05591 C-GRPO (our paper) | 0 | 0 | none found | unclaimed in this snapshot |

Other papers with one Space each are not listed individually. They are in the table in section 1.

## 6. Spaces outside the org

Listed because they carry hackathon tags or link to the hackathon. Not counted in the 110.

| Space | Owner | Paper | Content | Status |
|---|---|---|---|---|
| [mevlanayalcin/masterkey-2604-06377-audit](https://huggingface.co/spaces/mevlanayalcin/masterkey-2604-06377-audit) | mevlanayalcin | 2604.06377 Master Key Hypothesis | Full reproduction and audit: 232 A100 arms, pre-registered falsification clauses, SVD sign-dependence finding on SVAMP, MATH-500 Table 1 vs abstract discrepancy | VERIFIED (their verdict) |
| [O96a/master-key-hypothesis-demo](https://huggingface.co/spaces/O96a/master-key-hypothesis-demo) | O96a | 2604.06377 | Gradio demo, created 2026-04-10 (before the hackathon). Not a hackathon reproduction. | not a competitor entry |
| [HLenu/neurips26-repro-2605.05755](https://huggingface.co/spaces/HLenu/neurips26-repro-2605.05755) and three siblings (2604.21595, 2605.11841, 2606.15247) | HLenu | various | Logbook-style reproductions, created 2026-12-01 | not extracted |
| olaphlol (10 Spaces: 5 reproductions, 5 explainers) | olaphlol | 2508.18741, 2509.25783, 2602.04774, 2605.05113, 2606.14560 | Tagged `neurips2026-repro` | mixed |
| tjunjie1408 (5 reproductions) | tjunjie1408 | 2410.11648, 2602.08640, 2605.15959, 2606.19145, 2611.02174 | Audit-style reproductions | mixed (OrthoReg inconclusive) |
| binzhango (5 reproductions) | binzhango | 2605.17634 Prompt Guard, 2601.07329 BayesRAG, 2610.19472 MemCode, 2601.17668 Fast KVzip, AffordSim | Some verified, several inconclusive | mixed |
| Papajams (2 Spaces) | Papajams | 2605.19235 VRPO; audit workflow | Scoped support (VRPO) | scoped |
| Luc3019 (2 Spaces) | Luc3019 | 2610.26733 cross-fitting NPE, 2606.07890 PPP | Reproductions, created 2026-11-29 | not extracted |
| Sokheng/neurips-2026-repro | Sokheng | 2603.28130, 2605.06204, 2606.13221 | Index page with three "Verified" rows | verified (claimed) |
| jerrydjin/leela-repro | jerrydjin | 2508.21380 | Modal T4 reproduction, verified | VERIFIED |

Other tagged datasets (traces, outputs) exist in large numbers. The most relevant for our papers is `mevlanayalcin/masterkey-2604-06377-audit` (dataset with the same name) and `mevlanayalcin/neurips2026-repro-agent-traces`.

## 7. Implications for our two papers

- 2611.05591 (C-GRPO): no Space in the org or outside it reproduces it at the time of the snapshot. A web search also found the NeurIPS 2026 poster page and the arXiv paper, but no reproduction code and no independent reproduction. The closest work is the GRPO-family comparison in `JohnnyGeorge-2606.23993-repro` (GFPO on LHC trigger data, a different domain). Confidence that C-GRPO is open: moderate, since the claim list shows it as a candidate and the search was limited to these hubs.
- 2604.06377 (Master Key Hypothesis): taken. `mevlanayalcin/masterkey-2604-06377-audit` is a full reproduction with verdict VERIFIED, 232 GPU arms, and documented caveats. Their claim is sharp on two points: the SVAMP result depends on SVD sign handling, and the MATH-500 Table 1 value differs from the abstract. Any competing effort on this paper must go beyond their scope (for example a different model pair or a falsification at a different scale) to stand out. A web search found only the paper, the NeurIPS poster and the authors' GitHub repo (rishabbala/Steering-Vector-Transfer), with no independent replication.
- A pre-hackathon demo (`O96a/master-key-hypothesis-demo`, April 2026) exists. It is not a hackathon entry, so it does not count as a taken claim, but it is public and related.

## 8. Rule check to note

- The org card says "Up to 5 papers per person." `mevlanayalcin`'s 6-paper collection lists six items: DD-CAM, Leela, MindAlign, Fisher-R1 / P-Bench, Master Key and EFLA. The collection title says "portfolio 5 papers." This is an observation from the Space READMEs and not a verified rule breach. It should be checked against the submission form before we assume a limit or count the team's papers.

## Key takeaways for winning

- Claim 2604.06377 is not available as a clean reproduction. Choose a different angle if we keep it: a larger model pair, a more adversarial falsification, or a method comparison that `mevlanayalcin` did not run. Otherwise pick a different paper.
- C-GRPO (2611.05591) is open in this snapshot. Claiming it early and getting a full reproduction with a compute-saving measurement would fill a real gap: nobody measures rollout savings.
- Build a pre-registered decision rule in the README before running. Several top entries do this, and it is the clearest credibility signal in the set.
- Publish the agent trace and sanitized logs. Almost every serious entry does, and the org card makes it a requirement.
- For the RL environment category, a C-GRPO environment (adaptive rollout budget on a verifiable math task, with reward and a hacking check) would be the first of its kind in the org. Combine it with a trained model card that reports base vs trained reward on held-out tasks.
- For the explainer category, the reasoning-trace explainer (`neurips26-explainer-reasoning-traces-2601.23163`) is the bar to beat. A one-screen GRPO explainer with live in-browser numbers, CPU-basic, would be competitive.
- Avoid Trackio-only or template Spaces. 14 of the 110 are empty and do not count as a submission.
- Check the 5-paper limit before assuming a competitor's count. The 6-paper collection by `mevlanayalcin` is the main thing to verify.
