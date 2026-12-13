# 09 - Reproduction dossier: LYNX (arXiv 2512.05325)

Prepared 2026-12-05 for the NeurIPS 2026 ML Intern Repro hackathon (deadline 2026-12-13 23:59 AoE). Scope: paper, claim card, authors' code, Hub repo, reproduction recipe on Modal, build-entry designs, risks.

Conventions: every fact has a URL. `[INFERRED]` = our reasoning, not in a source. `[UNVERIFIED]` = not checked against a primary source by us. Paper numbers were read from the arXiv HTML through a summarizing fetch; the Table 2 GSM8K and MATH-500 rows were re-read in two separate fetches and agree with each other and with the claim card, but a human should still eyeball the HTML table once before any number goes on a slide.

Sources used:
- Paper HTML: https://arxiv.org/html/2512.05325 (abstract page: https://arxiv.org/abs/2512.05325)
- Claim card line (id 2512.05325) in `docs/sources/claimlist-llm-candidates.jsonl` of this worktree
- Authors' code: https://github.com/farukakgul/LYNX (pinned commit used by the card: https://github.com/farukakgul/LYNX/tree/e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f)
- Authors' Hub repo: https://huggingface.co/farukakgul/LYNX
- DEER official code: https://github.com/iie-ycx/DEER (GitHub API reports MIT: https://api.github.com/repos/iie-ycx/DEER); DEER paper: https://arxiv.org/abs/2504.15895
- Base model config: https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B (Hub license tag `mit`, 28 layers, hidden size 1536)

---

## 0. TL;DR for the team

- The claim to reproduce: on GSM8K (1,319 problems, T=0.0), DeepSeek-R1-Distill-Qwen-1.5B with LYNX at c=0.90 gets 78.70% accuracy at 792 mean tokens, vs DEER 69.14% at 716 tokens and full CoT 75.97% at 1,751 tokens. Source: claim card, Table 2.
- The verified-looking numbers match between the card and the paper HTML (c=0.90 row: 0.7870, 792.24, -54.8%).
- Licensing is the main non-technical risk: the GitHub repo has **no LICENSE file**, while the Hub model repo says `apache-2.0`. Re-implement from the paper for anything we publish; ask the authors in parallel (section 2.4).
- Their code is not self-contained for a reproduction: no probe weights, no feature NPZs, no DEER rollouts, README commands point at 4-GPU runs and 13k-token generations. Several code/paper mismatches exist (section 2.5).
- DEER is MIT-licensed and can be run directly, which removes the dependency on LYNX's external DEER rollouts.
- Recommended Modal path: one A100-80GB, vLLM for generation, HF for hidden states, replay c-sweeps offline (section 3). Estimated 12-18 A100-hours, about $32-48 at the Modal list rate (section 3.4) `[INFERRED]`.

---

## 1. Paper essentials

### 1.1 How LYNX works (plain language)

1. **Cue tokens.** While the model reasons, LYNX only considers exit points at the words "hmm", "wait", "alternatively" (cue set {"hmm", "wait", "alternatively"}). Source: https://arxiv.org/html/2512.05325 (Sec. 3, method); code: `lynx/early_exit_eval.py` lines ~549-553 uses exactly these three patterns.
2. **Forced-exit supervision (labels).** For each cue in a training rollout, the chain of thought is cut at that point, the model is prompted to give an answer, and the cue gets label 1 if that answer is correct, else 0. Code: `lynx/build_global_math_dataset.py` (label = `is_correct_answer_with_policy(early_text, gold, policy="zst")` for every event up to `--events-per-rollout`). The exit cue text is `</think> Final Answer: \boxed{` (`lynx/utils.py`, `get_exit_cue`).
3. **Hidden-state probe.** Features are the hidden states at the cue token from two intermediate layers plus the final layer (paper: "two middle layers and the final layer", l_sel = {l1, l2, L}, per the summarized fetch; paper does not give l1, l2 numerically `[UNVERIFIED]` against the PDF). The probe g is a small MLP with output p(correct | cue state). Code feature construction: `lynx/utils.py` `build_event_features`, default `(9,16)` plus last layer.
4. **Split conformal calibration.** On a held-out calibration set, nonconformity scores are s = 1 - g(z) for correct cues; the threshold q_delta is the (1-delta) quantile, with delta = 1 - c. Source: paper Sec. 3.3-3.4 per summarized fetch of https://arxiv.org/html/2512.05325 (paper states the threshold uses correct cues only: "nonconformity scores ... for all j with y_j=1"). Note the code differs, see section 2.5.
5. **Exit rule.** Exit at cue e if 1 - p(x,e) <= q_delta (paper, quoted in summarized fetch). The code uses a set-valued version: exit only when the predictive set is exactly {1} (`lynx/early_exit_eval.py` ~line 561-584, `predictive_set_binary`). See discrepancies.
6. **Confidence level c.** User-chosen, c in {0.97, 0.95, 0.90, 0.80, 0.70} in the paper (grid from paper Sec. 4 per summarized fetch). Higher c = more conservative = fewer exits and more tokens.
7. **Guarantee (what the paper claims).** If the test cue is exchangeable with the calibration set and we exit there, Pr[y=1] >= 1 - delta; i.e. the fraction of incorrect early exits is about delta. Quoted from paper Sec. 3.4 "Statistical guarantee and practical considerations" in the summarized fetch `[UNVERIFIED]` verbatim. Source: https://arxiv.org/html/2512.05325. The paper also says reuse on other benchmarks may cause "some miscalibration under domain shift" (same source).

### 1.2 Hyperparameters and setup (as stated in the paper)

| Item | Paper value | Source |
|---|---|---|
| Models | DeepSeek-R1-Distill-Qwen-1.5B, QwQ-32B, Llama-3.1-Nemotron-Nano-8B-v1 | arXiv HTML Sec. 4.1 |
| Probe/calibration temperature | T = 0.6 on Hendrycks MATH (one long rollout per problem) | arXiv HTML Sec. 4.1 |
| Evaluation temperature | T = 0.0 (main, Table 2); T = 0.6 in appendix | arXiv HTML Sec. 4.1; claim card |
| Max CoT length | 13,000 tokens "for all models and methods" (App. B). Fig. 7 text says "16k token limit": inconsistent | arXiv HTML App. B |
| Probe training data (DeepSeek-1.5B) | 400 training and 200 calibration problems per category (7 categories = 2,800 / 1,400 problems); cue-level labels split into probe-training and calibration sets | arXiv HTML Sec. 4.1 |
| Probe training data (QwQ-32B, Nemotron-8B) | 200 train and 100 calibration per category | arXiv HTML Sec. 4.1 |
| Probe architecture | two-layer MLP, hidden [256, 64], GELU (App. B); code uses ReLU | arXiv HTML App. B; `lynx/train_probe.py` |
| Probe loss/optimizer | class-weighted BCE (code: sample weights), Adam lr 1e-3, weight decay 1e-4, early stopping on validation split; epoch count and batch size not stated | arXiv HTML App. B |
| Feature layers | "two middle layers and the final layer", indices not given in paper | arXiv HTML Sec. 3 `[UNVERIFIED]` |
| Feature layers (code, 1.5B) | (9, 16) + last (28) | `lynx/early_exit_eval.py` lines ~384-401; `lynx/utils.py` `build_event_features` |
| Confidence grid | c in {0.97, 0.95, 0.90, 0.80, 0.70} | arXiv HTML Sec. 4 (summarized fetch) |
| Hardware | "4x NVIDIA RTX A6000 (Blackwell, 96GB)" (App. B). The RTX A6000 is an Ampere-generation card, so the description is internally inconsistent `[INFERRED]` from general knowledge | arXiv HTML App. B; claim card flags this |
| Cost accounting | tokens = generated tokens up to exit, including the exit cue and short answer | paper Sec. 4.2 (summarized); `early_exit_eval.py` line ~605 `used_tokens` |

### 1.3 Claimed numbers

**Table 2, GSM8K, T = 0.0, DeepSeek-R1-Distill-Qwen-1.5B** (quoted from the arXiv HTML table in a second targeted fetch, https://arxiv.org/html/2512.05325, and matching claim card):

| Method | c | Acc | Delta Acc vs base | Avg. tokens | Delta tokens vs base |
|---|---|---|---|---|---|
| Baseline (full CoT) | - | 0.7597 | - | 1751.23 | - |
| DEER | - | 0.6914 | -8.99% | 716.45 | -59.1% |
| LYNX | 0.97 | 0.7847 | +3.29% | 1265.35 | -27.7% |
| LYNX | 0.95 | 0.7877 | +3.69% | 1059.88 | -39.5% |
| LYNX | 0.90 | 0.7870 | +3.59% | 792.24 | -54.8% |
| LYNX | 0.80 | 0.7680 | +1.09% | 591.13 | -66.2% |
| LYNX | 0.70 | 0.7316 | -3.70% | 529.66 | -69.8% |

The card's headline line (78.70% at 792 tokens; DEER 69.14% at 716; full CoT 75.97% at 1,751) is consistent with this table. The card's "about 9.6 points more accurate than DEER" is 78.70 - 69.14 = 9.56 points (arithmetic `[INFERRED]`).

**Table 2, MATH-500, T = 0.0, DeepSeek-R1-Distill-Qwen-1.5B** (second targeted fetch):

| Method | c | Acc | Delta Acc | Avg. tokens | Delta tokens |
|---|---|---|---|---|---|
| Baseline | - | 0.6800 | - | 6090.96 | - |
| DEER | - | 0.6680 | -1.76% | 2446.44 | -59.8% |
| LYNX | 0.97 | 0.7460 | +9.71% | 4511.43 | -25.9% |
| LYNX | 0.95 | 0.7620 | +12.06% | 3930.17 | -35.5% |
| LYNX | 0.90 | 0.7580 | +11.47% | 3212.87 | -47.3% |
| LYNX | 0.80 | 0.7020 | +3.24% | 2427.41 | -60.1% |
| LYNX | 0.70 | 0.6020 | -11.47% | 1669.69 | -72.6% |

Other rows from the first summarized fetch, not re-checked: CommonsenseQA DeepSeek-1.5B LYNX c=0.70: 0.4062, +0.20%, 609.70 tokens, -73.9% `[UNVERIFIED]`. AIME 2024, AMC 2023 and QwQ-32B rows exist in Table 2 but were not extracted by us.

Also in the paper (summarized): QwQ-32B GSM8K baseline 0.9522 at 1406.12 tokens; DEER 0.9431 at 896.41 (-36.2%); LYNX c=0.90 0.9272 at 941.72 (-33.0%). Source: arXiv HTML Table 2 (second fetch).

**What the card calls the claim** (verbatim from the card, `claimlist-llm-candidates.jsonl`, id 2512.05325):
- "The claim is falsified if": "Re-running GSM8K with DeepSeek-R1-Distill-Qwen-1.5B at T = 0.0, LYNX at a confidence level with token savings similar to DEER (about 50-60%) is not clearly more accurate than DEER (e.g. the gap is under ~3 points), or LYNX's accuracy falls clearly below the full-CoT baseline at that operating point."
- Card: "single greedy (T = 0.0) run, no error bars or seeds reported."

### 1.4 DEER baseline and where its numbers come from

- The paper says it uses "authors' public implementations with matched prompts, decoding settings, and maximum CoT length (13,000 tokens)" and does not copy DEER's own paper numbers (arXiv HTML Sec. 4.2, summarized fetch `[UNVERIFIED]` verbatim).
- DEER official repo: https://github.com/iie-ycx/DEER, license MIT per the GitHub API (https://api.github.com/repos/iie-ycx/DEER). The repo README says it has vLLM and Transformers implementations (search snippet, `[UNVERIFIED]` by direct fetch).
- The LYNX repo does not include DEER rollouts. `lynx/eval_on_deer_rollouts.py` expects a JSONL "produced by a DEER-style generator" (argparse help, line ~43) and the README says to generate them with the original DEER repo (https://raw.githubusercontent.com/farukakgul/LYNX/main/README.md, section 6). The DEER hyperparameters the authors used (threshold, think ratio, prompt) are not listed in the paper as far as we extracted `[UNVERIFIED]`.
- DEER's own paper claims accuracy gains with shorter sequences (search snippet: "reduces sequence length by an average of 19.1% to 80.1% while improving accuracy by 0.3% to 5.0%", https://arxiv.org/abs/2504.15895). This is `[UNVERIFIED]` by direct fetch. It matters because LYNX's table shows DEER at -8.99% accuracy on GSM8K, which is much worse than DEER's own reported behavior. That is a fairness flag (section 4.2).

### 1.5 Hardware reported

4x NVIDIA RTX A6000 (paper App. B, https://arxiv.org/html/2512.05325). The GPU name is internally inconsistent (see table above). The code examples use `CUDA_VISIBLE_DEVICES=0,1,2,3` and `device-map auto`, consistent with a 4-GPU box (https://raw.githubusercontent.com/farukakgul/LYNX/main/README.md). No wall-clock times are reported in the parts we read `[UNVERIFIED]`.

---

## 2. Code walkthrough

### 2.1 What the repo contains

Fetched at branch `main` and at pinned commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f` (GitHub API tree listing at that commit: `.gitignore`, `README.md`, `docs/lynx.png`, `lynx/` with 9 modules + `__init__.py`, `requirements.txt`; no LICENSE). Repo: https://github.com/farukakgul/LYNX.

| File | Approx. lines (`lynx/*.py` counted from our downloads) | Role |
|---|---|---|
| `README.md` | - | Install, pipeline, examples (https://raw.githubusercontent.com/farukakgul/LYNX/main/README.md) |
| `requirements.txt` | 8 active lines | Unpinned: `torch`, `transformers>=4.43.0`, `datasets>=2.19.0`, `numpy`, `tqdm`, `scikit-learn`, `sympy`; `vllm>=0.4.0` commented-in (README says comment out if not used) |
| `lynx/build_global_math_dataset.py` | ~430 | HF-only builder of probe train/calib NPZ from `EleutherAI/hendrycks_math`; runs rollouts, finds cues, forced-exit labels every cue |
| `lynx/build_dataset_vllm_hybrid.py` | not read | Optional vLLM builder (not analyzed in detail `[UNVERIFIED]`) |
| `lynx/merge_datasets.py` | not read | Merges NPZ shards |
| `lynx/train_probe.py` | 115 | sklearn `MLPClassifier` (hidden 256,64, relu, adam, early stopping) in a `StandardScaler` pipeline; pickles the pipeline to `probe.pkl` |
| `lynx/calibrate_conformal.py` | 68 | Computes q_pos and q_neg (class-conditional) with `conformal_quantile`; writes JSON |
| `lynx/early_exit_eval.py` | 730 | Full HF-only eval: rollouts, cue detection, probe, set-valued exit, forced exit, grading, metrics; has dataset loaders for GSM8K, MATH-500, AIME, AMC, CSQA, JSONL |
| `lynx/eval_on_deer_rollouts.py` | ~390 | Applies probe and conformal to pre-generated DEER rollouts; writes a DEER-format JSONL |
| `lynx/probing_utils.py` | ~540 | Model load (`AutoModelForCausalLM`, `trust_remote_code=True`), prompts, hidden-state gather, forced-exit generation |
| `lynx/utils.py` | ~550 | Answer checking (strict/deer/zst), `get_exit_cue`, `build_event_features`, `predictive_set_binary`, `conformal_quantile`, `save_args_json` |
| `lynx/__init__.py` | - | Package marker |
| `.gitignore` | - | Ignores `outputs/` |

Raw files we downloaded to `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch09\repo\` for reading (scratch only): README, requirements, `train_probe.py`, `calibrate_conformal.py`, `early_exit_eval.py`, `utils.py`, `probing_utils.py`, `build_global_math_dataset.py`, `eval_on_deer_rollouts.py`. Not read in detail: `build_dataset_vllm_hybrid.py`, `merge_datasets.py`, `__init__.py`.

### 2.2 Pipeline as the README describes it

Source: https://raw.githubusercontent.com/farukakgul/LYNX/main/README.md (sections 1-6).

1. Build probe datasets: `python -m lynx.build_global_math_dataset --split train|calib ... --out-dir $EXP_ROOT/datasets/globalmath` (README 4.1; train uses `--subset-offset 0`, calib `--subset-offset 200`).
2. Merge shards: `python -m lynx.merge_datasets --inputs ... --out ...` (4.1).
3. Train probe: `python -m lynx.train_probe --train-npz ... --val-split 0.2 --seed 42 --out-dir $EXP_ROOT/probe` (4.2). Writes `probe.pkl` and `probe_metrics.json`.
4. Calibrate: `python -m lynx.calibrate_conformal --probe-path ... --calib-npz ... --delta 0.03 --out ...conformal_calib_003.json` (4.3). README suggests sweeping delta in {0.01, 0.02, 0.03, 0.05, 0.10}.
5. Evaluate: `python -m lynx.early_exit_eval --use-gsm8k --test-problems 1320 --test-rollouts 1 ... --conformal-path ...` and `--use-math500 ...` (4.4).
6. Optional vLLM builder (section 5) and DEER rollouts (section 6).

### 2.3 How to train, calibrate, evaluate (what the code actually does)

- **Dataset build.** For each problem: one generated rollout (sampling, T as given), then one forward pass with `output_hidden_states` (`forward_hidden_and_logits`), locate cue tokens by token ids (`find_pattern_positions_by_tokens`), and for each cue (up to `--events-per-rollout`) build features (layers + last), run a forced-exit generation (`make_exit_prompt_prefix` + `generate_from_prefix`, greedy, `--exit-max-new-tokens`), and label with the ZST-style checker. Saved as `X` (features), `y` (labels) in an NPZ. (`lynx/build_global_math_dataset.py` ~lines 273-434.)
- **Probe.** `StandardScaler` + `MLPClassifier(hidden=(256,64), activation="relu", adam, early_stopping, validation_fraction=max(0.1, val_split))`, sample weights to balance classes. Output: pickle of the sklearn pipeline (`lynx/train_probe.py`). Validation acc and AUC are printed and saved.
- **Calibration.** `probe.predict_proba`, nonconformity s = 1 - p for the true class, `q_pos` = quantile over positives, `q_neg` = quantile over negatives, `delta` = 1 - c; JSON with `q_pos`, `q_neg`, counts (`lynx/calibrate_conformal.py`).
- **Evaluation.** For each test problem: greedy or sampled baseline rollout with the cap; cue detection; at each cue compute p, the set S = `predictive_set_binary(p, q_pos, q_neg)`; exit (first cue with S == [1]) by forced completion with the exit cue; grade the forced answer; record `used_tokens = (pos_rel - 1) + cue_len + added_tokens`; output `early_exit_predictions.jsonl` and `early_exit_metrics.json` (`lynx/early_exit_eval.py` ~lines 540-730).
- **Exit cue.** `</think> Final Answer: \boxed{` (variant `paper`) or `</think><answer> The final answer is \boxed{` (variant `answer_tag`), `lynx/utils.py` `get_exit_cue`.

### 2.4 Licensing

- **LICENSE file: none.** Checked: the GitHub tree at `main` and at pinned commit `e62c6c2` lists no LICENSE (https://api.github.com/repos/farukakgul/LYNX/git/trees/e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f). The license endpoint returns 404 (https://api.github.com/repos/farukakgul/LYNX/license). The repo is public and not a fork. The description reads "NeurIPS 2026 - LYNX : Learning Dynamic Exits ...".
- **Hub model repo says apache-2.0.** https://huggingface.co/farukakgul/LYNX has `license: apache-2.0` in the card metadata. Its files: `.gitattributes`, `README.md`, `lynx_arxiv.pdf` (no weights, no code). Last modified 2025-12-10; 0 downloads, 0 likes at check time (Hub API via huggingface_hub, 2026-12-05).
- **Reading.** Without a LICENSE file in the code repo, default copyright applies: the code is not licensed for reuse or redistribution. The Hub tag is metadata on a repo that holds only a PDF and a README; it does not clearly license the GitHub code, and the two statements conflict. Treat as "unlicensed code, ambiguous Hub tag" `[INFERRED]` legal reading, not legal advice.
- **Other licenses in the stack.** DeepSeek-R1-Distill-Qwen-1.5B Hub tag: `mit` (https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B). DEER repo: MIT (https://api.github.com/repos/iie-ycx/DEER). MATH and GSM8K dataset licenses: not checked `[UNVERIFIED]`.
- **Safest approach (recommendation):**
  1. Build our own implementation from the paper's method (section 1.1-1.2), the README's pipeline description, and our own code. Do not copy the authors' files into any Space, artifact, or repo we publish.
  2. Open a GitHub issue or email the authors (contact in the paper) asking for an explicit license for research reuse, and ask whether they will publish the probe and calibration artifacts. Log the request in our repo.
  3. If they grant a license, switch to their code with attribution (paper citation + pinned commit). Until then, if we run their code for internal verification on Modal, keep it out of published artifacts and say so in the entry.

### 2.5 Gaps, discrepancies, and hardcoded assumptions

**Missing from the repo:** no probe weights, no feature NPZs, no conformal JSON, no DEER rollouts, no outputs, no seed-to-result logs, no pinned versions (torch and vllm unpinned, transformers lower bound only). Hub repo has no weights either.

**Paper vs code vs README (each one is a point where the reproduction can diverge):**

1. **Conformal threshold population.** Paper: scores over correct cues only ("for all j with y_j = 1") (arXiv HTML, summarized fetch). Code: class-conditional thresholds q_pos and q_neg from both classes (`lynx/calibrate_conformal.py`). A different threshold population changes exit rates.
2. **Exit rule.** Paper: exit at cue e iff 1 - p <= q_delta (summarized fetch). Code: exit only if the predictive set is exactly {1}, i.e., also requires not(1 - p_neg <= q_neg) (`lynx/utils.py` `predictive_set_binary`; `lynx/early_exit_eval.py` `confident_correct = (S == [1])`). The code is more conservative than the paper's stated rule. Direction of effect on savings and accuracy: [INFERRED] fewer exits.
3. **Probe activation.** Paper App. B: GELU. Paper Sec. 3.3 (per summarized fetch): ReLU. Code: `activation="relu"`. Not resolvable without the PDF `[UNVERIFIED]`.
4. **Feature layers for 1.5B.** Paper gives no indices. Code: (9, 16) + last (28). The docstring in `utils.py` says "(9,16,last) as in the original 1.5B setup". Accept as the working assumption and state it in the entry.
5. **Max CoT length.** Paper: 13,000 (App. B) and "16k" (Fig. 7 text). Code default `--max-new-tokens 4096`. README uses 12,048 for MATH builds and 13,000 for GSM8K eval and vLLM builder.
6. **Evaluation temperature.** Paper and card: T = 0.0 for the main table. README's GSM8K and MATH-500 eval examples use `--temperature 0.6` (and `--prompt-style zst`, `--eval-policy zst`). A reproduction that follows the README gets a different experiment from the card.
7. **Sample sizes.** README comment: "Train split: 400 problems per subset x 7 subsets", but the command uses `--limit-per-subset 200`. Paper: 400 train + 200 calib per category for 1.5B. Use the paper numbers and fix the command.
8. **README framing.** Section 4 calls the pipeline "the canonical pipeline used in the paper" and uses `MODEL_ID="Qwen/QwQ-32B"` as the running example, with 4 GPUs. Our card claim is about the 1.5B model.
9. **Calibration file name.** README eval uses `conformal_calib_030.json` for MATH-500 but the calibrate step writes `conformal_calib_003.json` for delta 0.03. Typo risk; check before running.
10. **Probe pickle.** `probe.pkl` is a Python pickle of the sklearn pipeline. Load only files we produced ourselves (`pickle.load` runs code).
11. **Sample weights.** `train_probe.py` passes `clf__sample_weight` to `MLPClassifier.fit`. Whether the installed sklearn version accepts this depends on version `[UNVERIFIED]`; pin sklearn and test.
12. **Eval defaults.** `early_exit_eval.py` defaults: `--dataset-id Maxwell-Jia/AIME_2024`, `--test-rollouts 20`, `--seed 123`, `--temperature 0.7`. Easy to run with wrong settings silently.
13. **Hardcoded layout assumption.** `lynx/utils.py` `_load_deer_equivalence_funcs()` looks for `Path(__file__).parents[2] / "DEER" / "utils"`, i.e., a sibling `DEER/` directory next to the LYNX repo. If missing, it silently falls back to its own grader. Any DEER-vs-LYNX grading comparison must pin one grader explicitly (`--eval-policy`), or the result depends on a directory layout.
14. **DEER rollouts.** `eval_on_deer_rollouts.py` expects `--deer-rollout-path` pointing to DEER output (`greedy_p*.jsonl`) with fields `question`, `generated_responses`, `gold_answer` (argparse help line ~43). No DEER output is provided, and the exact DEER run settings used by the authors are not in the repo.
15. **Probe dimensionality.** Feature dim for 1.5B = 3 layers x 1536 = 4,608 (layers 9, 16, 28; hidden size 1536 from https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B config.json). Probe input is standardized with `StandardScaler`.
16. **Abstract vs conclusion.** HF card abstract and the paper text disagree on GSM8K reductions: "40-65%" (abstract) vs "40-95%" (conclusion, summarized fetch). Use the table numbers, not the prose.
17. **Hardware text.** "RTX A6000 (Blackwell)" (see section 1.5).

Hardcoded paths: none to user directories found in `lynx/*.py` (grep for `/home`, `/mnt`, `C:`, `Users`, `/root`, returned no hits). Relative defaults `outputs/...` are used.

### 2.6 Reproduction-relevant code paths, summarized

- Generation for the baseline and for forced exits: HF `generate` (not vLLM) in `early_exit_eval.py` and `build_global_math_dataset.py`. Each forced exit is a full prefill of the prefix plus up to 64-120 decode tokens. This is the main runtime cost (section 3.4).
- Replay trick (ours): at T = 0 the baseline trajectory before any exit is identical for every c. One baseline run plus forced answers at every cue lets us evaluate all c values offline by replaying exit decisions. This is equivalent to the paper's procedure under greedy decoding `[INFERRED]`, and it turns the c-sweep into near-zero extra compute. Verify on 20 problems by comparing with a direct run.

---

## 3. Reproduction recipe on Modal (single GPU)

### 3.1 Choices

- **GPU:** A100-80GB. Modal list prices (https://modal.com/pricing, fetched 2026-12-05, page shows no "as of" date): A100 80GB $0.000747/sec (about $2.69/hr `[INFERRED]` from per-second rate); H100 SXM5 $0.001192/sec (about $4.29/hr); H200 $0.001386/sec. The 1.5B model is about 3.55 GB of bf16 weights (sum of safetensors files, Hub API), so A100-80GB has large headroom for KV cache. A cheaper GPU may work; check Modal's price list for smaller cards `[UNVERIFIED]`.
- **Generation engine:** vLLM for rollouts and forced-exit completions, HF transformers for hidden states (one forward pass per rollout). vLLM is the only way to fit the forced-exit count in budget `[INFERRED]`. Pin the vLLM and torch versions together.
- **Code source:** our re-implementation for the artifacts (section 2.4). For the reproduction, we also run the authors' code at the pinned commit internally as a cross-check, if the team accepts that licensing risk. Decision: make it explicit in the entry.
- **Baseline DEER:** run the official DEER (MIT) on GSM8K at T = 0 with a 13,000 max token cap. Do not rely on LYNX's external DEER rollouts.

### 3.2 Pinned environment (resolve on day 1, then freeze)

PyPI latest versions at check time (2026-12-05; https://pypi.org/pypi/<name>/json): `vllm` 0.34.0, `transformers` 5.26.0, `torch` 2.15.0, `scikit-learn` 1.9.1, `sympy` 1.14.0, `gradio` 6.33.0, `trackio` 0.46.0, `modal` 1.7.0, `huggingface_hub` 2.6.0, `accelerate` 1.16.0. Requires-python for modal: >=3.11, <3.16.

Plan:
- Python 3.11 in the Modal image.
- `transformers`: the authors' code targets 4.43+ and uses `torch_dtype=`, and `trust_remote_code=True`. Transformers 5.x is untested with this code `[INFERRED]`. Pin the newest 4.x release that supports the chosen vLLM and is stable with DeepSeek-R1-Distill-Qwen (exact 4.x version to be picked on day 1, `[UNVERIFIED]`).
- `vllm`: pick the release whose torch pin matches the image CUDA; record both.
- `scikit-learn`: pin a version where `MLPClassifier.fit` accepts `sample_weight`; test on a 100-row NPZ before the main run `[UNVERIFIED]`.
- `datasets`, `numpy`, `tqdm`, `sympy`: pin on day 1.
- Write a lock file (`pip freeze` output) into the repo and into the Trackio run config.

### 3.3 Steps

Day 1-2 (setup and smoke):
1. Create a Modal app with an image (`modal.Image.debian_slim(python_version="3.11")`) and the pinned pip list. Mount a Modal Volume `lynx-outputs` for NPZ, probe, conformal JSON and eval outputs.
2. Store the HF token in a Modal Secret (`hf-token`) for Trackio Space writes; the datasets used are public.
3. Smoke test (time-boxed, 30 min): generate 5 GSM8K rollouts with vLLM at T = 0.0, check the baseline accuracy is plausible (0.76 is the paper's full-CoT figure, not a target), check cue detection finds `hmm/wait/alternatively`.
4. Smoke the forced-exit path on 5 rollouts and check the exit cue text is `</think> Final Answer: \boxed{` after the prompt, and that the forced answers grade correctly with `--eval-policy zst`.

Day 3-5 (probe data and training):
5. Build the MATH train and calibration sets: 2,800 train and 1,400 calib problems (paper numbers) at T = 0.6, max 13,000 tokens, cues capped at `--events-per-rollout` (decide: 40 per rollout to keep budget; paper's events count not stated `[UNVERIFIED]`). Use the vLLM hybrid builder if it reproduces the forced-exit labels, else an in-house builder `[UNVERIFIED]`.
6. Train the probe (2 layers of MLP [256, 64], ReLU as in the code, adam lr 1e-3, weight decay 1e-4, early stopping on 20% validation, seed 42). Log val acc and AUC to Trackio.
7. Calibrate at delta in {0.03, 0.05, 0.10} (c = 0.97, 0.95, 0.90) on the calibration NPZ. Also run the paper's exit rule (1 - p <= q, correct-cue thresholds) as an ablation.

Day 6-8 (main evaluation):
8. GSM8K test (1,319 problems), T = 0.0, max 13,000 tokens, one baseline rollout per problem, forced exits at every cue (replay gives all c). Record per problem: cue positions, p at each cue, forced answer correctness, tokens.
9. DEER on GSM8K, official MIT repo, same model, T = 0.0, max 13,000 tokens, DEER default hyperparameters from its README; record tokens and accuracy with the same grader.
10. Replay exits for c in {0.97, 0.95, 0.90, 0.80, 0.70}; compute accuracy, tokens, savings, paired bootstrap CIs vs full CoT and vs DEER.
11. MATH-500 transfer (500 problems, same settings) for LYNX c = 0.90 and c = 0.95 and CoT baseline, to test F4 in section 3.6.

Day 9-10 (ablations and writing):
12. Cue-set ablation: "wait" only.
13. Grader ablation: `strict` vs `zst` vs `deer` on the same predictions (cheap, no new generation).
14. Temperature check: T = 0.6 for c = 0.90 only (README setting), to show the sensitivity the authors' README implies.

### 3.4 Runtime and cost estimates

All estimates `[INFERRED]` from model size and typical vLLM throughput for a 1.5B model on one A100, not measured. Measure in the smoke test and update.

| Step | Work | Est. GPU time (A100-80GB) | Est. cost at $2.69/hr |
|---|---|---|---|
| Smoke (5 problems, both paths) | small | 0.3 h | $0.8 |
| MATH probe build, 2,800 train + 1,400 calib rollouts at T=0.6, avg maybe 3-5k tokens (`[INFERRED]`), vLLM | ~ 15-20M generated tokens | 3-5 h | $8-13 |
| Forced exits for probe labels, capped at 40 cues per rollout (~112k forced exits, each up to 120 tokens with prefix caching) | dominates | 4-6 h | $11-16 |
| GSM8K baseline + forced exits at all cues (1,319 problems) | ~2.3M tokens + ~ 30-50k forced exits | 1-2 h | $3-5 |
| DEER on GSM8K (official code, vLLM) | ~1M tokens | 0.5-1 h | $1-3 |
| MATH-500 transfer (500 problems, LYNX + CoT) | ~3-4M tokens | 1-2 h | $3-5 |
| Ablations (grader, cue set, T=0.6 check) | small-medium | 1-2 h | $3-5 |
| **Total** | | **about 12-18 A100-h** | **about $32-48** |

Budget check: fits the $40-80 assumption in the brief with margin for one retry. If the forced-exit step is slower than estimated (HF-only path), it can exceed budget; that is the main risk and why vLLM is required for that step. Modal CPU and memory costs are small compared with GPU (per-second rates CPU $0.0000131/core/s, memory $0.00000222/GiB/s, Modal pricing page).

Modal Starter gives $30/month in credits and Team $100/month (https://modal.com/pricing). Our pool is shared; check credit validity dates with the Mirendil channel (per brief, budget is shared $300) `[UNVERIFIED]`.

### 3.5 Trackio logging

- Trackio is a local-first library from Gradio. `trackio.init(project="lynx-repro", space_id="<org>/lynx-repro-trackio")` logs to a Hugging Face Space; requires `huggingface-cli` login with write permission. Source: https://github.com/gradio-app/trackio/blob/main/README.md.
- Log per run: config (model, T, max tokens, cue set, layers, probe architecture, delta, seed, events-per-rollout, git commit of the code), code and package lock hash, GPU type.
- Log per c: accuracy, mean tokens, exit rate, token savings vs CoT, paired CI, DEER comparison.
- Save artifacts (probe, calibration JSON, predictions JSONL) to the Modal Volume and to a private HF dataset repo; log the paths.

### 3.6 Pre-registered verdict rule

Write this into the repo before the GSM8K run. Based on the card's "falsified if" text (section 1.3), made operational:

- **Operating point (primary):** c = 0.90, which is the paper's card point (-54.8% tokens on the paper's run). Secondary: c = 0.95 and c = 0.80 for the sensitivity view.
- **Savings match:** the card compares at "token savings similar to DEER (about 50-60%)". Pre-register: if our c = 0.90 savings fall in 50-60%, use c = 0.90. If not, use the single c in {0.95, 0.90, 0.80} whose savings fall in 50-60%. If none does, the verdict is INCONCLUSIVE and we report the curve.
- **Test V1 (accuracy vs DEER):** paired difference LYNX minus DEER at the matched operating point, with a paired bootstrap 95% CI (n = 1,319).
  - Falsified if the gap is under 3 points (card: "gap is under ~3 points").
- **Test V2 (accuracy vs full CoT):** paired difference LYNX minus CoT at the same operating point.
  - Falsified if the point estimate is below CoT and the paired 95% CI excludes zero. (Our operationalization of "clearly below"; card does not define "clearly" `[INFERRED]`.)
- **Verdict:**
  - REPRODUCED if V1 gap >= 3 points and V2 is not falsified.
  - FALSIFIED if V1 gap < 3 points, or V2 falsified, at a matched savings operating point. State which condition.
  - INCONCLUSIVE if savings match fails, or DEER runs fail, or the paired CI is wide enough to cross both thresholds.
- Record the defect class for any mismatch before looking at the final run: `grading artifact`, `token-counting convention`, `paper error`, `code bug`, `operating-point mismatch`.

### 3.7 Where falsification could realistically show up

Ordered by our estimate of likelihood `[INFERRED]`:

1. **DEER baseline fairness.** DEER's paper claims accuracy gains with shorter sequences (search snippet, https://arxiv.org/abs/2504.15895, `[UNVERIFIED]` by fetch). LYNX's table shows DEER at -8.99% accuracy on GSM8K. If the official DEER run lands near baseline accuracy, the 9.6-point gap shrinks below 3 points, and the card's falsification condition holds. Check DEER's hyperparameters (threshold, think ratio, prompt) against the DEER README before running.
2. **Token-counting conventions.** LYNX counts `(pos_rel - 1) + cue_len + added_tokens` (code line ~605), which includes the exit cue and the short forced answer. DEER's count may include trial answers differently. At similar token counts, a few-percent convention difference moves the operating point. Count both systems with the same tokenizer and the same rule: completion tokens of the reasoning trace plus any exit or trial text.
3. **Grader.** LYNX reports under `--eval-policy zst` in the README and `strict` by default in code. DEER's grader differs. The 9.6-point gap is partly a grading question. Run all three policies on the same predictions (cheap, section 3.3 step 13).
4. **Sensitivity to c and the flat top of the curve.** Accuracy at c = 0.97, 0.95, 0.90 is 78.5-78.8% (paper table), so the claim sits on a plateau. The drop at c = 0.80 (76.8%) and c = 0.70 (73.2%) is steep. Small shifts in calibration (sampling noise, different calibration size) can move c = 0.90 across the 50-60% savings band. Report the full curve.
5. **Cue-token choice.** The cue set {hmm, wait, alternatively} is the paper's choice. "wait"-only or "hmm"-only changes the exit opportunities. Run the ablation.
6. **Single greedy run, no seeds (card).** With T = 0 and one rollout per problem, sampling noise is absent, but numerical differences between vLLM and HF generate can flip borderline answers. With 1,319 problems, one flipped problem is 0.076 points. A 3-point gap is about 40 problems. Report the paired flip count.
7. **Distribution shift to MATH-500.** Probe is trained on MATH train. Paper's MATH-500 LYNX c=0.90 row is 0.7580 vs baseline 0.6800, i.e. +7.8 absolute points, which the table reports as +11.47% relative. The abstract's "improves accuracy by up to 12 points" matches the relative figure at c=0.95 (+12.06%), so "points" there is relative `[INFERRED]`; quote absolute points in our entry. Our MATH-500 transfer run is section 3.3 step 11.
8. **Max length cap.** 13k cap vs 16k (paper Fig. 7 text). Truncated generations count as wrong; a cap change moves the baseline.
9. **Prompt style.** Code has `ours` (system prompt) vs `zst` (user-only). Paper's prompt for the table is not stated in the parts we read `[UNVERIFIED]`. The README uses `zst`. Pick one and state it.
10. **Probe/threshold population mismatch.** Code calibrates class-conditionally on both classes and exits only with set {1}; paper uses correct-cue thresholds with a plain 1 - p <= q rule (section 2.5 items 1-2). The results may differ from the paper's exact procedure.

---

## 4. Build entries (keep feasible)

### 4.1 One-screen explainer Space: what the conformal guarantee does and does not promise

Target concept: the guarantee is per exit decision, not per answer or per token.

Promises (under exchangeability of calibration and test cues, per the paper's Sec. 3.4 as summarized, `[UNVERIFIED]` verbatim):
- Among exits LYNX takes, the fraction that are wrong (forced answer incorrect) is about delta = 1 - c.
- A user-tunable knob (c) trades exits against premature-exit risk.

Does not promise:
- Final accuracy vs full CoT. The 78.7% vs 76.0% gain is an empirical result on GSM8K, not a theorem.
- Any token savings. If the probe never crosses the threshold, LYNX exits never and saves nothing.
- Guarantees on benchmarks other than the calibration distribution (paper itself says reuse may miscalibrate under domain shift).
- That the model would have been wrong later. A "correct" exit is one where the forced answer is correct, not one that the full trace would give.
- Per-problem guarantees. The statement is over cue-level decisions, while one problem can have several cues and the exit is the first one that passes `[INFERRED]` caveat about how the guarantee composes.

Explainer layout (one screen): a slider for c; a single trace with cue marks; the probe score at each cue; the threshold line; a verdict "exit here: forced answer is correct with probability >= c (per calibration)". Include a red box "What this does NOT promise" with the list above.

Feasible: static traces from our own GSM8K run plus the probe weights we train; no live LLM. Gradio Blocks or a Workflow node.

### 4.2 gr.Workflow app: LYNX vs DEER vs full CoT on one prompt

Source for gr.Workflow: https://gradio.app/guides/workflows (`gr.Workflow(graph="workflow.json", bind={...}).launch()`; `bind=` exposes Python functions as nodes; deploy with `gradio deploy`; `hf_oauth: true` for owners to edit). The Context7 docs for gr.Workflow were fetched at version-agnostic docs level `[UNVERIFIED]` for the version we would pin (PyPI latest gradio 6.33.0).

Design (feasible, no live GPU in the Space):
- Input: a GSM8K-style prompt picked from a dropdown (we have traces for ~20 prompts) or pasted text that matches a cached trace; otherwise say "not in cache".
- Nodes: (a) CoT trace source; (b) LYNX replay node with c slider (bound Python function: `replay_lynx(trace, probe, q, c)`); (c) DEER trace source (cached from the DEER run); (d) token counter (same rule as our eval); (e) side-by-side output: answer, correct?, tokens, savings, exit cue location.
- Why cached: a live DEER or LYNX generation needs a GPU; a free Space cannot. Use the cache of our own runs. If the team wants live, a ZeroGPU or paid GPU Space is needed `[INFERRED]`.
- Gradio version: pin the version where `gr.Workflow` exists (check on day 1; latest on PyPI is 6.33.0).

### 4.3 Open artifact: trained probe weights + calibration data

- Ours only (re-implemented, licensed by us): `probe` weights (MLP weights and scaler mean/std as `.npz` or safetensors; avoid pickle), the calibration feature NPZ with metadata (problem ids, cue positions, labels), the conformal JSON per delta, a dataset card explaining the exit cue and labels, and the eval traces for the 1.5B GSM8K run.
- Do not publish: the authors' code, the authors' artifacts, DEER outputs we did not produce under DEER's MIT license with attribution (MIT permits redistribution with notice; still keep attribution).
- Upload to a HF model repo (weights) and dataset repo (NPZ + metadata). Include the exact package versions and the DeepSeek-R1-Distill-Qwen-1.5B revision hash used.
- Our probe depends on hidden states at layers 9, 16, 28 of the 1.5B model. Document that a different revision or dtype changes features.

---

## 5. Risks and mitigations

| Risk | Likelihood `[INFERRED]` | Impact | Mitigation |
|---|---|---|---|
| No license on the authors' code | certain | blocks publishing their code | Re-implement; ask authors; keep their code out of artifacts |
| Hub `apache-2.0` tag conflicts with no GitHub LICENSE | certain | confusing for judges | State both facts and our choice in the entry |
| Missing probe/NPZ/DEER data | certain | must build from scratch | Budgeted in section 3.4 |
| Paper vs code mismatches (sections 2.5 items 1-6) | high | results differ from paper | Ablate exit rule and threshold population; pin paper numbers as the target |
| Forced-exit labeling dominates runtime on HF-only path | high | budget overrun | vLLM for forced exits; cap cues per rollout; replay c-sweep |
| DEER baseline unfair or mis-tuned | medium-high | verdict flips | Use official DEER (MIT) with its defaults; document settings; report DEER's own reported range |
| sklearn/transformers/vLLM version breakage | medium | lost day | Pin on day 1; smoke test; avoid transformers 5.x until tested |
| Grader difference (strict/zst/deer) | medium | 9.6 pt gap moves | Run all three on same predictions |
| Modal credits pooling and validity | medium | cannot finish main run | Confirm pool and expiry with the Mirendil channel; run cheapest steps first |
| Trackio Space visibility | low-medium | private metrics leak | Check Space visibility default (per doc 01 s6 in this repo) before logging |
| Replay trick not equivalent | low-medium | wrong c-sweep | Verify on 20 problems against a direct sampled run at c=0.90 |
| gr.Workflow API version mismatch | medium | build entry fails | Pin gradio; keep fallback `gr.Blocks` plan |

---

## 6. First 2 hours checklist

1. (10 min) Read this file, section 1.3 (card falsification text) and section 3.6 (verdict rule). Write the verdict rule into the repo before any run.
2. (10 min) Email or GitHub-issue the authors for a license and artifacts (draft in section 2.4). Non-blocking.
3. (15 min) Check Modal workspace, pool credits and per-second rates; create the Volume and Secret.
4. (20 min) Resolve pinned versions (`pip index versions` for vllm, transformers 4.x, torch matching vllm, scikit-learn, datasets). Write the lock file.
5. (20 min) Modal image build with the pinned list; import check (`vllm`, `transformers`, `sklearn`, `trackio`).
6. (20 min) Smoke: 5 GSM8K problems through vLLM at T=0.0; cue detection; one forced exit; grade with zst.
7. (15 min) Confirm DEER repo runs on one GSM8K problem (MIT, https://github.com/iie-ycx/DEER); record its settings.
8. (10 min) Record in Trackio: smoke run config and token counts, so the logging path is tested.
9. Stop and report: smoke results vs estimates (section 3.4), any mismatch found, and whether the authors' reply has arrived.

---

Summary numbers for the paper-vs-card check: card and paper HTML agree on the c=0.90 GSM8K row (0.7870 / 792.24 / -54.8%) and DEER (0.6914 / 716.45 / -59.1%), baseline (0.7597 / 1751.23). Card gives 78.70, 69.14, 75.97 and tokens 792, 716, 1,751, all consistent.
