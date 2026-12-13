# 06 - Paper targets, competition coverage, and LLM opportunities

Research date: 2026-12-05. Scope: (1) the eligible claim pool and selection rules, (2) which claim-list papers competitors already work on, (3) an independent sanity check of our chosen LLM pair (`2611.05591`, `2604.06377`), (4) ten LLM backup papers.

Conventions: `[INFERRED]` = my inference from the sources; `[UNVERIFIED]` = not checked against a primary source. Local data: claim cards in `%USERPROFILE%\.claude\jobs\4893aafc\tmp\claimlist\space\data\p\` (1,747 files) and index `...\claimlist\index.json` (1,747 entries). Org repos and READMEs were pulled with `huggingface_hub` (204 repos).

---

## 1. Eligible pool and selection rules

### 1.1 Pool

- Org card v20 (local copy `docs/sources/org-card-verbatim.md`, live at https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README): "Choose up to 5 papers from our claim list" (line 191) and "Pick up to 5 papers from our claim list: 2,075 NeurIPS 2026 papers, each with its claim." (line 230).
- Claim-list Space README (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers, local `claimlist/space/README.md`): areas are the six Papers with Code areas (General, Vision, Video, Language, Audio, Other). The claim catalog is the "reviewed claim catalog" from https://huggingface.co/spaces/AdithyaSK/paper2env-claim-atlas, with "one central claim per paper". "Papers with verdict `include` or `borderline` are published; `skip` papers are left out" (`space/README.md` line 55, `build_data.py`).
- Local copy: 1,747 cards. Areas: General 874, Vision 393, Other 279, Language 98, Video 80, Audio 23.

**Discrepancy to resolve before final picks:** the org card says 2,075 papers, the local copy has 1,747 (about 328 missing). Either the local download is partial or the live list changed after download. [UNVERIFIED] Re-download the live Space data and re-run the coverage check; the competition picture for the missing ~328 papers is currently unknown.

### 1.2 Selection rules that bind us

- "Up to 5 papers per person, all from the claim list." (org card v20; the team doc `07` quotes the same rule). Team of up to 5, each member has the 5-paper limit.
- Card field `review` has values `revise` (502), `continue` (272), `blocked` (209), or none (764). Its meaning is not documented in the Space README. [UNVERIFIED] Treat `blocked` as a risk flag; 52 `blocked` cards also have `code=True`.
- Card field `code` is `False` for 454 cards. Every chosen or backup paper below has `code=True`.

### 1.3 Off-list arXiv ids referenced by org repos

Ten arXiv ids that org repos cite are NOT in the local 1,747-card claim list. Either they are in the missing ~328 papers of the 2,075 live list, or they break the "all from the claim list" rule. Check each against the live list before submitting.

| arXiv id | Org repo(s) |
|---|---|
| 2610.17582 | repro-2610.17582-chase, hf-chat-traces |
| 2601.22449 | repro-2601.22449-lorenz96, explainer-2601.22449-lorenz96-chaos, hf-chat-traces, explainer-2601.22449-lorenz96-checks |
| 2602.16994 | delayed-tree-expansion-qwen-repro |
| 2606.15247 | neurips26-repro-exploring-starts |
| 2412.06329 | neurips26-workflow-app-sjd |
| 2605.11936 | rsp-table10-qwen-math |
| 2505.21938 | 2505.21938-bandit-fake-data-attack |
| 2605.21317 | neurips26-repro-2605.21317-craft, neurips26-repro-2605.21317-craft-trace |
| 2603.14608 | kondo-gate-mnist-repro |
| 2402.03300 | neurips26-rl-env-faq-rl-smoke, tarl-repro-gym-grpo-qwen3-4b |

Notable: `2402.03300` (2024, appears in two model/dataset repo names) is most likely a method citation, not a target. [INFERRED]

---

## 2. Competition coverage: claim-list papers already taken by org repos

Method: `HfApi().list_spaces / list_datasets / list_models(author="Neurips-2026-MLIntern-Repro", limit=1000, full=True)` returned 204 repos (110 Spaces, 80 datasets, 14 models). Each README and repo name/tags/cardData was scanned for arXiv ids. 88 distinct arXiv ids were found, 78 of them in the local claim list.

Caveats:
- "Teams" is approximated by "org repos citing the id" [INFERRED]. All repos sit in one org, so the team boundary is not visible.
- "Artifact types" come from repo-name keywords (repro, trace, explainer, workflow, rl-env, falsify, audit, trackio, outputs). They say what kind of artifact exists, not what fraction of the claims is covered.
- "Remaining unreproduced claims" needs each repo's README and reproduction table read one by one. That was not done for the 78 papers, so the column is not filled in here. [UNVERIFIED]
- Hub-wide: the org search misses personal namespaces. Known personal Spaces (from the team doc `07`): `Papajams/repro-2609.09054-tftv`, `Papajams/explainer-2609.09054-tftv`, `Papajams/repro-2605.31494-corp`, `Praneeth/repro-2602.15200-compot`, `Papexorg/repro-2605.08083-autotts`.

| arXiv id | Title (truncated) | Area | Org repos | Artifact types seen (from repo names) |
|---|---|---|---|---|
| 2509.23209 | Context Value Informed In-Context Reinforcement Learning | Vision | 7 | explainer, repro, trackio |
| 2605.07119 | Classification Fields: Arbitrarily Fine Recursive Hierarchic | General | 7 | falsify, other, repro, rl-env, trace |
| 2510.00225 | TGPO: Temporal Grounded Policy Optimization for Signal Tempo | General | 6 | explainer, modal, other, trace, workflow |
| 2605.05755 | Transformers Provably Implement In-Context Reinforcement Lea | General | 6 | repro, rl-env, trackio, workflow |
| 2601.12654 | Explanation Multiplicity in SHAP: Characterization and Asses | General | 5 | explainer, other, repro, trace, workflow |
| 2603.29501 | Target-Aligned Reinforcement Learning | General | 5 | other, repro, trace |
| 2604.13081 | Selectivity and Shape in the Design of Forward-Forward Goodn | General | 5 | modal, repro, trace, workflow |
| 2605.27946 | Is Backpropagation Optimal? When Synthetic Gradients Improve | General | 5 | falsify, repro, trackio |
| 2410.05902 | Mini-batch kernel $k$-means | General | 4 | dashboard, other, repro, trace |
| 2508.18741 | Statistical Complexity of Soft Bellman Residual Minimization | General | 4 | repro, trackio |
| 2509.25783 | Sharpness of Minima in Deep Matrix Factorization | Other | 4 | other, repro, trace |
| 2605.25267 | Latent Q-Barrier Shielding for Safe In-Context Reinforcement | General | 4 | repro, trackio |
| 2608.07437 | Fisher-R1: Training LLM Agents for Reliable Hypothesis Testi | Other | 4 | other, repro, trace, trackio |
| 2512.12602 | Exact Flow Linear Attention: Exact Solution from Continuous- | General | 3 | audit, repro, trace |
| 2601.20251 | Efficient Evaluation of LLM Performance with Statistical Gua | General | 3 | rl-env |
| 2602.04998 | Learning Rate Matters: Vanilla LoRA May Suffice for LLM Fine | Language | 3 | repro, trace |
| 2603.09229 | Flash-KMeans: Fast and Memory-Efficient Exact K-Means | General | 3 | rl-env |
| 2604.13491 | FiRe: Fine-grained Multimodal Reasoning for Enhanced Image G | Vision | 3 | other, repro, trace |
| 2604.22355 | SOC-ICNN: From Polyhedral to Conic Geometry for Learning Con | General | 3 | repro, trace |
| 2605.06216 | TIDE: Every Layer Knows the Token Beneath the Context | General | 3 | repro |
| 2611.11712 | Variational Approach to Optimal IPS Estimator for Multi-logg | General | 3 | repro, rl-env, trace |
| 2611.13324 | Robust Flow Matching under Target Corruption and Label Noise | Vision | 3 | explainer, repro, trace |
| 2501.04052 | RaZeR: Pushing the Limits of NVFP4 Quantization with Redunda | General | 2 | explainer, repro |
| 2505.24791 | Accelerating Inference of Discrete Autoregressive Normalizin | Vision | 2 | workflow |
| 2601.23163 | Probing the Trajectories of Reasoning Traces in Large Langua | General | 2 | explainer |
| 2602.02304 | Comparing Explanations is not Enough,Explain the Change: New | General | 2 | repro |
| 2602.05902 | CoreQ: Learning-Free Mismatch Correction and Successive Roun | General | 2 | repro, trace |
| 2602.19274 | DD-CAM: Minimal Sufficient Explanations for Vision Models Us | Vision | 2 | audit, workflow |
| 2603.11749 | Truth as a Compression Artifact in Language Model Training | General | 2 | explainer |
| 2603.20103 | Spectral Alignment in Forward–Backward Representations via T | General | 2 | repro, trackio |
| 2604.16923 | Alignment Imprint: Zero-Shot AI-Generated Text Detection via | Language | 2 | repro, trace |
| 2605.07979 | The Limits of AI-Driven Allocation: Optimal Screening under  | General | 2 | repro, trace |
| 2605.09209 | Select-then-differentiate: Solving Bilevel Optimization with | General | 2 | repro, trace |
| 2605.10442 | StereoTales: A Multilingual Framework for Open-Ended Stereot | Language | 2 | table, trace |
| 2605.10664 | Prompt–Activation Duality: Improving Activation Steering via | General | 2 | workflow |
| 2605.11841 | Minimax Rates and Spectral Distillation for Tree Ensembles | Other | 2 | repro, trace |
| 2605.12456 | TextSeal: A Localized LLM Watermark for Provenance & Distill | Language | 2 | outputs, repro |
| 2605.12922 | When Attention Closes: How LLMs Lose the Thread in Multi-Tur | General | 2 | other, repro |
| 2605.12978 | Useful Memories Become Faulty When Continuously Updated by L | General | 2 | repro, trace |
| 2606.04757 | Near-Optimal Decentralized Stochastic Convex Optimization ov | General | 2 | repro, trackio |
| 2607.05359 | Graph Sparse Sampling: Breaking the Curse of the Horizon in  | General | 2 | repro, trace |
| 2608.00967 | TrajWiki: Source-Grounded Memory Trajectories for Long-Horiz | General | 2 | other, repro |
| 2609.31363 | Brenier Meets Adversarial Training: Optimal Transport Geomet | Vision | 2 | repro, trace |
| 2610.04157 | Mitigating Over-squashing without Rewiring: A Sheaf Effectiv | Other | 2 | repro, trace |
| 2610.08026 | The Labeling Problem in Hallucination Detection Benchmarks:  | Language | 2 | repro, trace |
| 2410.13735 | Generative Conformal Prediction with Optimized Coverage Allo | General | 1 | repro |
| 2502.01226 | Adaptive Prior Selection in Gaussian Process Bandits with Th | General | 1 | repro |
| 2505.11335 | Understanding and Mitigating Under-Confidence in GNNs from t | Other | 1 | table |
| 2508.21380 | The Algorithm Is Not the Behavior: Learned Priors Override L | General | 1 | explainer |
| 2509.22818 | Can Large Language Models Develop Gambling Addiction? | General | 1 | other |
| 2510.25110 | DEBATE: A Large-Scale Benchmark for Evaluating Opinion Dynam | General | 1 | repro |
| 2512.04601 | Natural Language Actor-Critic: Scalable Off-Policy Learning  | General | 1 | repro |
| 2602.02819 | Causal Evaluation of Membership Inference Attacks | Other | 1 | repro |
| 2602.04896 | Steering Externalities: Benign Activation Steering Unintenti | General | 1 | repro |
| 2602.12923 | Annealing in variational inference mitigates mode collapse:  | General | 1 | other |
| 2603.01092 | The Alien Space of Science: Sampling Coherent but Cognitivel | General | 1 | repro |
| 2603.02641 | Rethinking Training Targets, Architectures and Data Quality  | Audio | 1 | workflow |
| 2603.05432 | Ensembling Language Models with Sequential Monte Carlo | General | 1 | repro |
| 2603.20526 | Does This Gradient Spark Joy? | General | 1 | repro |
| 2603.20826 | Simple Projection-Free Algorithm for Contextual Recommendati | General | 1 | repro |
| 2604.25917 | Recursive Multi-Agent Systems | Language | 1 | repro |
| 2604.27883 | Decoupled Descent: Exact Test Error Tracking Via Approximate | Vision | 1 | repro |
| 2605.05179 | Estimating the expected output of wide random MLPs more effi | General | 1 | repro |
| 2605.06466 | Diversity Curves for Graph Representation Learning | Other | 1 | other |
| 2605.08285 | Exactness Matters for Physical Rule Enforcement | General | 1 | other |
| 2605.09144 | FedVSSAM: Mitigating Flatness Incompatibility in Sharpness-A | General | 1 | repro |
| 2605.19127 | POLAR-Bench: A Diagnostic Benchmark for Privacy-Utility Trad | General | 1 | repro |
| 2605.22007 | Hallucination as Commitment Failure: Larger LLMs Misfire Des | General | 1 | repro |
| 2605.24523 | MindAlign: Bridging EEG, Vision, and Language for Zero-Shot  | Other | 1 | modal |
| 2605.28368 | LEIA: Learned Environment for Interactive Architected Materi | General | 1 | explainer |
| 2606.02948 | From Non-Convex to Strongly Convex: Curvature-Adaptive FTPL  | General | 1 | falsify |
| 2606.13240 | Towards more general control of diffusion models using Jeffr | Vision | 1 | repro |
| 2606.23993 | Learning to Trigger: Reinforcement Learning at the Large Had | General | 1 | repro |
| 2609.39329 | PatchKV: Weight Space Compensation of KV Cache | General | 1 | repro |
| 2610.02206 | KaliBench: A Fine-Grained Benchmark for Cybersecurity Tool U | General | 1 | repro |
| 2610.10520 | Distilling Graph Geometry: Knowledge Gap from GNNs to MLPs | Other | 1 | repro |
| 2611.06438 | Understanding the Out-of-Distribution Generalization of Chai | General | 1 | other |
| 2611.12769 | Learning Rate Decay Can Exponentially Accelerate SGD for Glo | General | 1 | other |

Summary:
- 78 claim-list papers have at least one org repo. The most-covered are `2509.23209` (7 repos, cluster of ICRL/RL Spaces), `2605.07119` (7), `2605.05755` (6), and `2510.00225` (6, TGPO).
- Non-LLM papers dominate the coverage (ICRL, classification fields, forward-forward, SHAP, sharpness). Of the 78 taken papers, only about 12 are LLM-focused (see the LLM set in section 4). [INFERRED from titles/areas]
- The LLM-focused taken set includes `2601.20251` (RL-env FAQ, Qwen3-8B model), `2602.04998` (LoRA learning rate), `2608.07437` (Fisher-R1 agent), `2610.08026` (hallucination benchmark labels), `2605.12456` (TextSeal watermark), `2605.12978` (memory collapse), `2605.12922` (attention closes), `2605.10442` (StereoTales), `2605.10664` (activation steering), `2601.23163` (reasoning traces), `2603.11749` (truth compression), `2604.16923` (LAPD text detection), `2605.22007` (hallucination commitment).

---

## 3. Sanity check of the chosen pair

### 3.1 `2611.05591` - C-GRPO (Language, card `code=True`, review `continue`)

| Check | Finding | Source |
|---|---|---|
| Paper | "C-GRPO: Conformal Group Relative Policy Optimization", Arya Fayyazi et al., submitted 2026-11-03 | arXiv API, https://arxiv.org/abs/2611.05591 |
| Code | Public GitHub repo `AryaFayyazi/CGRPO`, 10 commits on `main`, MIT license (per repo page) | https://github.com/AryaFayyazi/CGRPO (WebFetch) |
| Entry points | `run_train.py --model-key QWEN2.5-7b --dataset-name openai/gsm8k`, `run_train_baseline.py --method grpo --n-rollouts 16`, `eval_pareto.py`; README says to regenerate numbers rather than copy them; `REPRODUCTION.md` has exact settings | repo README (WebFetch) |
| Weights/data | Qwen2.5-7B-Instruct is NOT bundled; `model_registry.py` resolves local snapshots, so set `CGRPO_MODEL_ROOT` or point to HF IDs. Data: `openai/gsm8k` (config `main`) | repo README (WebFetch) |
| Compute | Paper Table 7 (1x H100): C-GRPO 3.8 GPU-h vs G=32 at 11.7 GPU-h. `REPRODUCTION.md` 100-step setting gives about 1.3 h for C-GRPO [INFERRED from card] | claim card (`details`) |
| Competition | 0 org repos, 0 Hub Spaces/datasets/models for the arXiv id (Hub search) | section 2 and `hub_search.json` |
| Fragility | Single seed; token cap 256 vs 512 changes the regime; headline gap is small (57.2 vs 54.8 pass@1, 2.4 points) | claim card `Metric` and `Falsified if` |

Risks:
1. **Statistical:** a 2.4-point gain on one seed is inside typical GSM8K seed noise. A clean "verified" needs multi-seed evidence, and a "falsified" verdict is ambiguous if the gap is within noise. The verdict rubric (verified / falsified / inconclusive) makes "inconclusive" a likely outcome unless we run >=3 seeds. [INFERRED]
2. **Budget:** the full G=32 arm is about 11.7 H100-hours. The 300-step setting is the claim; the 100-step setting in `REPRODUCTION.md` is cheaper but is a different setting. Disclose any step-count change.
3. **Weights path:** the default `model_registry.py` uses `/data/models/...`. Pre-download to a Modal Volume.

Verdict: sound pick. Code is real and public, the compute is small, there is no competition, and the only real risk is statistical power. Mitigation: plan >=3 seeds for both arms (about 3 x 15 H100-h, [INFERRED]).

### 3.2 `2604.06377` - The Master Key Hypothesis (Language, card `code=True`, review `continue`)

| Check | Finding | Source |
|---|---|---|
| Paper | "The Master Key Hypothesis: Unlocking Cross-Model Capability Transfer via Linear Subspace Alignment", Rishab Balasubramanian, v1 submitted 2026-04-07, v3 revised 2026-05-05. The abstract reports a 12.1% MATH gain from moving CoT from a 14B to a 7B Qwen model (matches the card's 8.0 -> 20.1). The abstract does not mention code. | https://arxiv.org/abs/2604.06377 (WebFetch) |
| Code | Public repo `rishabbala/Steering-Vector-Transfer`, 23 stars, 9 commits. **No LICENSE file visible.** | https://github.com/rishabbala/Steering-Vector-Transfer (WebFetch) |
| Entry points | `hs_vector_simple.py` or `hs_vector_post_pca.py` (Master Key), `hs_svd.py` or `hs_svd_zero_centered.py` (alignment), `transfer_hs_arch.py` (test-time intervention); end-to-end example `sh/CoT_avg_tc.sh` (contents not visible to the fetch) | repo README (WebFetch) |
| Model/dataset names | The README names no models and no datasets; it uses role names (Source/Target Locked/Unlocked). README says the code is "build on top of Qwen2.5-Math". The card and the team doc say Qwen1.5-14B / Qwen1.5-7B and name SVAMP, GSM8K, MATH-500. **Mismatch** [UNVERIFIED which is right]. | repo README (WebFetch) vs card `details` |
| Seeds | README passes `--seed 0` in steps 1 and 3 only; step 2 sets no seed | repo README (WebFetch) |
| Compute | Not stated in the repo. Team estimate 5-8 A100-h [INFERRED, from `07`] | `07` doc section 4 |
| Competition | 0 org repos, 0 Hub hits for the arXiv id | section 2 and `hub_search.json` |

Risks:
1. **License:** no visible LICENSE. We should not copy the code into a public Space as a build entry. Reimplement the steps from the paper, or link to the repo and state the license status. [INFERRED from the missing file; check the repo's About section before we decide]
2. **Model mismatch:** the README points at Qwen2.5-Math, while the paper/card point at Qwen1.5. If the repo runs on a different base model, the reproduction is a different experiment. Confirm the exact model IDs from `sh/CoT_avg_tc.sh` and the paper before we commit GPU time.
3. **Falsification target is a surprise claim:** the headline is +46.8 points (9.2 -> 56.0) on GSM8K from a training-free vector. Our falsification plan (random-W control, 7B-self control, length diagnostic) is well-motivated. Real risk: the "falsified" verdict needs the controls to actually separate the effects, and the paper may already include the random-W control. Read the paper's control table before assuming novelty. [UNVERIFIED]
4. **Data gap:** the team doc says `./data/` is not committed to the repo. [UNVERIFIED] Our Modal script must export GSM8K and MATH; the data-prep step adds a risk of silent schema mismatch.

Verdict: good falsification target, but the fragility is higher than C-GRPO. Two gates before committing GPU hours: (a) confirm the exact base models from the example script, (b) resolve the license question.

### 3.3 Pair-level risks

- **Coverage gap:** our competition check (section 2) used the local 1,747-card list. If the live list has 2,075 papers, the same check must be redone on the full list.
- **Pair narrative:** both papers target GSM8K/MATH with 7B-scale models, so one failure mode (a shared GSM8K evaluation bug) would hit both. Keep the two evaluation harnesses independent.
- **Budget:** C-GRPO (3 seeds, about 45 H100-h) plus Master Key (5-8 A100-h plus controls) fits a modest Modal budget [INFERRED]; the cost estimates are from the cards and team doc and are [UNVERIFIED] until measured.

---

## 4. Ten LLM backup papers (restricted to LLM/language papers)

Filter: untaken (no org repo, no Hub hit), `area=Language` or LLM keywords in title/tags/claim, card `code=True`, single-GPU or cheap-enough compute, explicit falsification criterion. Pool: 520 untaken LLM-like cards (keyword filter, includes multimodal false positives). Ranking is my heuristic plus manual read of each card; it is not a learned predictor.

Win probability is a qualitative band, not a calibrated number: High (roughly >=50% to earn a verified or falsified verdict with clean evidence), Medium (25-50%), Low (<25%). [INFERRED]

| Rank | arXiv id | Title | Headline claim (card) | Compute (card / est.) | Falsification test (card) | Taken (org / Hub) | Win band | Rationale and risk |
|---|---|---|---|---|---|---|---|---|
| 1 | 2610.28393 | When Copying Is Hard: Copy-Constrained Decoding | Frozen Qwen3-8B greedy: EM Contract 34.75 vs 16.31, Literature 86.21 vs 77.93, Random Seq 90.40 vs 69.20; ~15x throughput | 1x RTX PRO 6000 in paper; est. 3-6 GPU-h [UNVERIFIED] | CopyGen fails to beat base and best baseline on Contract/Literature/Random Seq; gain on Random Seq under ~10 pts | 0 / 0 | High | Deterministic greedy, large effects, trains a light head on released splits. Risk: single run, no error bars. |
| 2 | 2512.05325 | LYNX: Learning Dynamic Exits | DeepSeek-R1-Distill-Qwen-1.5B, GSM8K T=0: 78.70% at 792 tok vs DEER 69.14% at 716 tok, CoT 75.97% at 1,751 tok | Paper says "4x RTX A6000" (unclear); 1.5B model; est. 3-6 GPU-h [UNVERIFIED] | LYNX not clearly more accurate than DEER at similar savings (gap < ~3 pts) | 0 / 0 | High | Small model, cheap probe training, clear token-accuracy plot. Risk: single greedy run; reproduction depends on probe calibration data (MATH). |
| 3 | 2605.18817 | Multi-Token Residual Prediction | On SDAR diffusion LMs at tau=0.5, MRP Remask +17.5 on SDAR-1.7B GSM8K (41.6 -> 59.1), +22.6 on SDAR-8B HumanEval | Paper reports one H100 for inference; training time unknown | Improvement under 5 pts on SDAR-1.7B GSM8K with released weights | 0 / 0 | Medium-High | Large effect, released weights make verification cheap. Risk: diffusion LM, not an autoregressive LLM; the claim's "lossless" framing needs separate checks. |
| 4 | 2509.23410 | PATCH: Tile-Level Hybrid Sparsity | 45% PATCH-Joint beats 50% 2:4 MaskLLM on WikiText2 PPL (14.57 vs 15.22 etc.) on <=1B models | Est. 3-8 GPU-h on A100 [UNVERIFIED]; mask-only HF checkpoints released | PATCH not better than MaskLLM by more than seed spread (~0.1-0.3 PPL) | 0 / 0 | Medium | Cheap models, clear metric. Risk: single run; the 45% vs 50% sparsity asymmetry is a headline issue (judges may see it as an unfair comparison). |
| 5 | 2602.15200 | COMPOT: Calibration-Optimized Procrustes Compression | Llama3.2-1B at CR 0.2: 48.5 avg vs CoSpaDi 42.7, SVD-LLM 37.6; WikiText PPL 25 vs 64 vs 170 | Paper: single layer on one A100; end-to-end est. <2 GPU-h [INFERRED] | COMPOT not clearly above CoSpaDi (gap < ~2 pts) | 0 / **1 personal Hub Space** (`Praneeth/repro-2602.15200-compot`) | Medium | Training-free, very cheap. Risk: a competitor already has a Space for this id, so our build entry would be a duplicate. Score down. |
| 6 | 2503.01820 | RSQ: Important Tokens for Quantized LLMs | LLaMA3-8B-Instruct 3-bit: WikiText-2 PPL 9.046 vs QuaRot 9.517; avg acc 65.4 vs 63.8 (3 seeds) | GPU and hours unknown [UNVERIFIED]; est. 2-6 GPU-h for 8B quant + eval [INFERRED] | RSQ PPL gap within seed std (~0.1) or acc gain under ~0.5 | 0 / 0 | Medium | Three seeds, clear metric, GPTQ-style quant is reproducible. Risk: calibration data size and token counts must match exactly. |
| 7 | 2605.23200 | Adaptive Mass-Segmented KV Compression | DeepSeek-R1-Distill-Qwen-7B MATH500 at T_keep=256: AMS-Expected 48.6 vs best baseline 37.2 | Paper uses 2x A800-80GB for evaluation; est. 4-10 GPU-h [UNVERIFIED] | AMS-Expected within a few points of 37.2 or AMS-TOVA not clearly above TOVA | 0 / 0 | Medium | Large headline gap, pinned repo. Risk: single seed on 500 problems; long-CoT eviction is sensitive to generation length. |
| 8 | 2606.25013 | Do Thinking Tokens Help with Safety? | Qwen3-8B: linear probe on first thinking token predicts refusal with AUROC 0.948 vs 0.492 TF-IDF | Paper on H100; probe from released artifacts takes minutes; from scratch est. 2-5 GPU-h [UNVERIFIED] | h0 probe AUROC well below ~0.93 or within-pool AUROC drops below ~0.75 on other models | 0 / 0 | Medium | Cheap probing, strong falsification design (text-only control). Risk: safety-evaluation datasets may need gated access; judgments on over-refusal are subjective. |
| 9 | 2605.06642 | StraTA: Strategic Trajectory Abstraction for Agentic RL | WebShop Qwen2.5-1.5B: 82.5 +/- 0.6 success vs compute-matched GRPO 62.2 +/- 1.2 (3 seeds) | Paper: 8x H100 for 7B; 1.5B est. 8-16 GPU-h [UNVERIFIED] | StraTA not clearly above GRPO (gap within ~3 seed stds or under ~5 pts) | 0 / 0 | Medium | Three seeds, RL-environment fit (Harbor/OpenEnv story). Risk: WebShop/rLLM setup friction; expensive per run. |
| 10 | 2605.17877 | PAIR: Prefix-Aware Internal Reward Model | ToolBench step-level AUROC 0.8129 +/- 0.006 vs best baseline probe 0.7821 +/- 0.007 (3 seeds) | Scoring 0.2 ms/step on A6000 with Qwen2.5-7B; probe training est. 2-4 GPU-h [INFERRED] | Some baseline probe within seed std of PAIR, or PAIR margin disappears | 0 / 0 | Medium | Cheap evaluation, 3 seeds. Risk: ToolBench access and trajectory generation may dominate cost; "contaminated trajectories" construction must be reproduced exactly. |

Considered but excluded from the top 10:
- `2605.31494` CoRP (Countdown; 4x A100 80GB; personal Hub Space `Papajams/repro-2605.31494-corp` exists).
- `2609.09054` TFTV (two personal Hub Spaces; the metric is a GPT-4.1-mini judge, which costs API money and is a fragility).
- `2605.07139` D-RPC (teacher is GPT-5.1, a paid API regeneration).
- `2605.08083` AutoTTS (personal Hub Spaces; discovery run costs about $39.9 and depends on a coding agent).
- `2605.04542` Power self-distillation (8x A100 with more than a day of teacher sampling per dataset).
- `2605.22869` FuRA (full SFT about 10 h per run on LLaMA-3-8B; LR tuning of baselines is a fragility).
- `2609.17376` Belief-state geometry (the card's own review notes that the imported claim is not supported by the curves; claim scope is unclear).
- `2606.10944` Thinformer Express (values read from a plot; claim not exact).
- `2605.18549` Monitoring internal monologue (study is about 3000 GPU-h; the Table 1 subset is cheaper, but a WildGuardMix access step is needed).
- `2609.36590` SEED (wall-clock throughput on one A6000; fragile to shared GPU load).
- `2605.10129` Synthetic pre-pre-training (about 1 h per 10k-step run on H200, 3 seeds; strong candidate if the LLM filter is relaxed to small LMs; it is a Pythia-160M study, so I did not count it as an LLM).

Hub-wide check for the top 10: `hub_search.json` (search by arXiv id across Spaces, datasets, models). Results: only `2602.15200` (personal Space) and `2605.08083` (personal Space and datasets) matched. The other eight returned no hits. Hub search by id can miss repos whose names and cards do not contain the id; treat "0" as weak evidence. [INFERRED]

---

## 5. Key takeaways for winning

- **Resolve the pool first.** The org card says 2,075 claim-list papers, the local copy has 1,747. Re-fetch the live list and rerun the coverage check before committing; the missing ~328 papers may already be taken.
- **Check the 10 off-list arXiv ids** (section 1.3) against the live list. A submission on a paper outside the list breaks the rules.
- **C-GRPO is the safer anchor.** Public code, clear compute (1x H100), no visible competition, and an MIT license. Its main risk is statistical: run at least three seeds per arm so a 2.4-point gap yields a verdict rather than "inconclusive".
- **Master Key is a high-reward but fragile falsification target.** Before spending GPU time: confirm the base models (repo says Qwen2.5-Math, paper/card say Qwen1.5), read the paper's own control table, and resolve the missing LICENSE. Do not copy the repo into a public Space without a license decision.
- **Prefer papers with multi-seed evidence and cheap compute.** CopyGen, LYNX, and PATCH have large or clear effects and small models. The current LLM backups are all single-GPU-scale or smaller.
- **Avoid papers with personal Hub duplicates** (COMPOT, AutoTTS, TFTV, CoRP). A duplicate Space makes our build entry look derivative.
- **Measure, do not trust, the compute estimates.** Most GPU-hour figures in the cards and team doc are marked `[UNVERIFIED]`; run a 10-minute smoke test per candidate before committing a full sweep.
- **Track the `review` field.** `blocked` (209 cards) is undocumented; avoid it for backups unless the reason is confirmed.
