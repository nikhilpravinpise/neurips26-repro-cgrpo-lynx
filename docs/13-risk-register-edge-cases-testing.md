# 13 - Risk Register, Edge Cases, and End-to-End Test Strategy

Prepared: 2026-12-05 (18:30 IST). Deadline: 2026-12-13 23:59 AoE (2026-12-14 17:29 IST) ([docs/00](00-README-winning-strategy.md) s1).

Scope: exhaustive register of edge cases, exceptions, and failure modes for reproducing **2611.05591 (C-GRPO)** and **2512.05325 (LYNX)** solo on Modal + Hugging Face Hub, plus the end-to-end (E2E) test strategy that exercises real code paths, real GPUs, and live Hub/Space deployments.

Conventions:
- Plain dash `-` is used everywhere (no em dashes, per `%USERPROFILE%\Agents.md`).
- `[INFERRED]` marks reasoning or estimates not directly stated in a primary source.
- Facts cite `docs/00`, `docs/08`, `docs/09`, `docs/10`, `docs/sources/org-card-plaintext.md`, or external URLs.

---

## Part 1: Risk Register, Edge Cases, and Failure Modes

### Risk Coverage Map

| Code | Domain | Scope |
|---|---|---|
| R-CMP | Compute & Modal | OOM, preemption, timeouts, `H100!` vs H200, multi-workspace credits, profiles, queues, vLLM vs HF speed |
| R-REP | Reproducibility | Seeds, non-deterministic kernels, tokenizer/chat-template drift, splits, graders, `pass@1`, token caps |
| R-MIS | Code-vs-Paper Mismatches | C-GRPO defaults (`3B`, `K`, `n_train`, partial reward) and LYNX defaults (`{1}` exit, `q_pos`/`q_neg`, ReLU, DEER) |
| R-LIC | Licensing | LYNX missing `LICENSE` vs Hub `apache-2.0`; C-GRPO and DEER MIT compliance |
| R-HUB | Hugging Face Hub | Rate limits, private-by-default traces, Trackio visibility, LFS/xet uploads, Space builds, hardware sleep |
| R-RUL | Hackathon Rules | 5-paper limit, build-entry gate, human-only prose, honest scale, public rule, PII scrubbing, falsification proof |
| R-SUB | Submission & Timeline | Unreleased form/MCP schema, AoE vs IST deadline, post-deadline edits ignored |
| R-WIN | Windows 11 Environment | Path separators, symlinks, CRLF line endings, `cp1252` encoding failures |
| R-AGT | Agent Execution | Quota limits, hallucinated metrics, agents editing results, `Agents.md` violations |
| R-JDG | Judge Re-run | Missing artifacts, hardcoded local paths, unpinned deps, >10h runtimes, owner-secret dependencies |
| R-UI | Demo, Video & Community | Gradio/Workflow breakages, mobile/desktop layout defects, community-choice spam perception |

### Risk Register

| ID | Phase | What can go wrong | Likelihood | Impact | Early-warning signal | Prevention | Recovery |
|---|---|---|---|---|---|---|---|
| R-CMP-01 | Smoke / Train | **Modal H100 auto-upgraded to H200**, skewing GPU-h and VRAM comparisons against C-GRPO's 1x H100 baseline ([docs/00](00-README-winning-strategy.md) s0; [modal.com/docs/guide/gpu](https://modal.com/docs/guide/gpu)). | High | Medium | Billed GPU or `nvidia-smi` in container logs shows `NVIDIA H200` instead of `NVIDIA H100`. | Always specify `gpu="H100!"` in `@app.function(...)` ([docs/08](08-repro-dossier-cgrpo.md) s3.1). Log `torch.cuda.get_device_name(0)` at startup. | Abort run if H200 is detected; re-launch with `gpu="H100!"` and disclose the failed smoke log. |
| R-CMP-02 | Train / Eval | **CUDA OOM** during C-GRPO `G=32` rollouts or LYNX 13,000-token prefill/hidden-state extraction. | Medium | High | `torch.OutOfMemoryError` or vLLM KV-cache allocation failure in container stderr. | Use `A100-80GB` for LYNX (1.5B bf16 weights ~3.55 GB leave >70 GB for KV cache, [docs/09](09-repro-dossier-lynx.md) s3.1) and `H100!` (80 GB) for C-GRPO. Set `gpu_memory_utilization=0.85` in vLLM and cap `--events-per-rollout 40`. | Reduce batch/micro-batch size or vLLM `max_num_seqs`; enable gradient checkpointing; resume from last saved step. |
| R-CMP-03 | Train | **Modal container timeout kills 11.7h G=32 arm**, losing uncheckpointed training state ([docs/08](08-repro-dossier-cgrpo.md) s3.2, s5 row 12). | Medium | High | Container exits with Modal timeout error before step 300; default timeout is unverified. | Set explicit `timeout=64800` (18h, >=1.5x the 11.7h estimate) on the Modal function. Save LoRA checkpoints every 50-100 steps to the Modal Volume. | Resume `run_train_baseline.py` from the latest Volume checkpoint; log both partial and resumed runs in `logs/`. |
| R-CMP-04 | Train | **Spot/preemption or transient node failure** interrupts a multi-hour Modal job. | Medium | Medium | Modal logs show `WorkerLost` or unexpected SIGTERM mid-step. | Checkpoint every 50-100 steps (`--save-every 50`) to persistent Modal Volume (`cgrpo-outputs` / `lynx-outputs`), and flush Trackio/CSV metrics per step. | Re-invoke the Modal entrypoint with `--resume-from <latest_ckpt>`. Keep the failed log per org card rule ([docs/sources/org-card-plaintext.md](sources/org-card-plaintext.md)). |
| R-CMP-05 | All GPU | **Credit exhaustion per Modal workspace or wrong profile** (`<W1>` vs `<W2-profile>` vs 3rd account; ~$350 total across 3 workspaces, ~$100-115 core plan). | Medium | High | `modal profile current` points to the wrong workspace, or job fails mid-run with billing/quota error. | Run each paper's jobs from one designated Modal workspace ([docs/00](00-README-winning-strategy.md) s0). Set Modal workspace spend alerts/caps; run `modal profile current` and `modal run ... --smoke` cost estimator first. | Switch `modal profile activate <other_profile>`, mirror Volume/artifacts via Hub private Bucket, or fall back to C-GRPO 100-step protocol (disclosed) or Lor/HF Jobs for non-Modal-award work ([docs/00](00-README-winning-strategy.md) s5.10). |
| R-CMP-06 | Train | **Modal concurrency limits or region GPU queues** block parallel C-GRPO + G=32 runs ([docs/08](08-repro-dossier-cgrpo.md) s3.4). | Medium | Medium | Second container stays in `Pending` state for >15 min. | Launch C-GRPO (3.8h) first or check Modal workspace GPU concurrency quota before launching both arms simultaneously. | Run arms sequentially (3.8h + 11.7h = 15.5h wall-clock, still fits Dec 7-8 schedule). |
| R-CMP-07 | Data / Eval | **LYNX forced-exit labeling exceeds budget on HF-only path** (~112k forced exits for 2,800+1,400 MATH problems) ([docs/09](09-repro-dossier-lynx.md) s3.4, s5). | High | High | Smoke test on 5 problems extrapolates >$60 or >20 A100-h for MATH build. | Use vLLM with prefix caching for rollouts and forced-exit completions, HF transformers only for the single hidden-state forward pass, and cap `--events-per-rollout 40` ([docs/09](09-repro-dossier-lynx.md) s3.1, s3.3). | Reduce `--events-per-rollout` to 20-25, or use Lor/HF Jobs for dataset generation (disclosing compute in README, while keeping main repro on Modal). |
| R-CMP-08 | All GPU | **CPU/RAM container overhead silently inflates Modal bill** (4 cores + 32 GiB adds ~$0.45/h, ~$7/seed, [docs/08](08-repro-dossier-cgrpo.md) s3.4). | Low | Low | Actual Modal invoice exceeds GPU-only `rate * hours` by >15%. | Request `cpu=2, memory=16384` unless dataset prep requires more RAM. Log total Modal job cost from billing/elapsed time. | Trim CPU/RAM on subsequent seeds; report both GPU-$ and total container-$. |
| R-REP-01 | Eval / Verdict | **C-GRPO 2.4 pp accuracy gap is swamped by single-seed variance** (binomial SE ~2.5-3.5 pp, 1-seed diff SE ~4 pp) ([docs/08](08-repro-dossier-cgrpo.md) s3.7). | High | Medium | Seed 0 shows C-GRPO within +/-3 pp of G=32 while k-bar <= 16. | Pre-register the exact 3-seed / CI rule ([docs/00](00-README-winning-strategy.md) s5.7). Run Seed 0 first; spend remaining credits on Seeds 1-2 only if budget gate passes ([docs/08](08-repro-dossier-cgrpo.md) s3.5). | Report `Verified` on rollout savings (k-bar <= 16) and `Inconclusive` (or single-seed caveat) on accuracy gain per pre-registered rule. |
| R-REP-02 | Eval | **Non-deterministic vLLM / CUDA kernels flip borderline greedy answers** in LYNX (`T=0.0`, 1 flipped item = 0.076 pp on n=1,319) ([docs/09](09-repro-dossier-lynx.md) s3.7 item 6). | Medium | Low | Repeated `T=0.0` runs on 20 items differ by 1+ answers between vLLM and HF `generate`. | Pin `torch`, `vllm`, and `transformers` versions; set `seed=42` and `VLLM_ENABLE_V1_MULTIPROCESSING=0` (if applicable) `[INFERRED]`. | Report exact paired flip count between vLLM and HF on a 20-50 item check; use paired bootstrap CIs. |
| R-REP-03 | Train / Eval | **Tokenizer or chat-template drift** (e.g. `Qwen2.5-7B-Instruct` or `DeepSeek-R1-Distill-Qwen-1.5B` `trust_remote_code=True` or `transformers` 4.x vs 5.x change). | Medium | High | Untrained baseline accuracy is >10 pp off paper (`75.97%` LYNX CoT; `89.5%` at 512 tok C-GRPO) or cue tokens `hmm/wait/alternatively` fail to match. | Pin exact HF model revision hashes (e.g. C-GRPO `a09a35458c702b33eeacc393d103063234e8bc28`, [docs/08](08-repro-dossier-cgrpo.md) s3.1) and pin `transformers` (5.1.0 for C-GRPO; 4.x compatible with vLLM for LYNX, [docs/09](09-repro-dossier-lynx.md) s3.2). | Inspect rendered prompt strings in smoke logs (`repr(prompt)`); align `prompt-style` (`zst` vs `ours`) and template explicitly. |
| R-REP-04 | Data | **Dataset version, split, or leakage drift** (`openai/gsm8k` main, `EleutherAI/hendrycks_math`, `MATH-500` overlap, or train/cal overlap). | Medium | High | `n_train` and `n_cal` share problem IDs, or GSM8K eval uses 200 items instead of full 1,319. | Assert disjoint problem IDs (`set(train_ids).isdisjoint(cal_ids)`) in data prep; evaluate final numbers on full 1,319 GSM8K test split (`n_eval=1319` for LYNX, full test + paper's 200-400 view for C-GRPO). | Re-split with fixed seed and re-run affected calibration/eval; disclose exact split sizes in `REPORT.md`. |
| R-REP-05 | Eval | **Grader / answer-extraction mismatch** (`strict` vs `zst` vs `deer`, or `lynx/utils.py` silently falling back when sibling `../DEER/utils` is missing) ([docs/09](09-repro-dossier-lynx.md) s2.5 item 13). | High | High | LYNX vs DEER accuracy gap shifts by >3 pp depending on `--eval-policy`. | Pin one explicit grader (`--eval-policy zst` for LYNX and DEER) and verify both systems are graded by the exact same function on saved predictions. | Run all three graders (`strict`, `zst`, `deer`) on the saved JSONL predictions (no GPU cost) and report sensitivity ([docs/09](09-repro-dossier-lynx.md) s3.3 step 13). |
| R-REP-06 | Eval | **C-GRPO `pass@1` definition conflict**: paper Sec. 5.1 defines `p@1` as `Ave@32` at `T=1`, whereas `eval_pareto.py` labels greedy `T=0` as `pass@1` ([docs/08](08-repro-dossier-cgrpo.md) s2.4). | High | High | Greedy `pass@1` differs from `Ave@32` `T=1`, making Table 7 comparison ambiguous. | Pre-register `Ave@32` at `T=1` as primary (matching paper text) and compute greedy `T=0` in the same eval pass; report both side by side. | Re-run `eval_pareto.py` on saved LoRA checkpoints (eval-only, ~$10-25) if one metric was omitted. |
| R-REP-07 | Train / Eval | **Max-token truncation distorts accuracy** (C-GRPO untrained greedy `52.2%` at 256 tokens vs `89.5%` at 512 tokens; LYNX 4,096 code default vs 13,000 paper vs 16,000 Fig. 7) ([docs/08](08-repro-dossier-cgrpo.md) s2.4; [docs/09](09-repro-dossier-lynx.md) s2.5 item 5). | High | High | >10% of completions hit `max_new_tokens` without `</think>` or `####`. | Use `max_new_tokens=256` for C-GRPO main run (matching `config.py`) + 512-token sensitivity eval; use `13000` for LYNX (matching App. B). Log truncation rate `%`. | Run 512-token eval sensitivity on saved checkpoints and state truncation rate prominently in `REPORT.md`. |
| R-REP-08 | Eval | **LYNX offline replay trick diverges from online `c`-sweep** (e.g., KV-cache state or cue matching differs slightly) ([docs/09](09-repro-dossier-lynx.md) s2.6, s5). | Low-Med | Medium | Online `c=0.90` run on 20 items produces different exit indices or answers than offline replay. | Verify offline replay against a direct online `c=0.90` run on 20 GSM8K items before scaling to 1,319 items. | If replay diverges, run direct online `early_exit_eval` for the primary `c=0.90` point only and use replay for secondary curve points (disclosed). |
| R-MIS-01 | Setup / Train | **C-GRPO `config.py` / `REPRODUCTION.md` silent default drift**: `qwen2.5-3b`, `steps=100`, `n_train=4000`, `n_cal=400`, `k_values=2,4,8,16`, `K_MAX=64`, baseline `n_rollouts=16` ([docs/08](08-repro-dossier-cgrpo.md) s2.4, s2.6). | High | High | Training starts with 3B model, 100 steps, or `K` stopping at 16. | Build `repro_cgrpo.py` with startup `assert` checks refusing to launch unless `model_key=="QWEN2.5-7b"`, `k_values==[2,4,8,16,32]`, `k_max==32`, `n_train==2000`, `n_cal==200`, `steps==300`, `n_rollouts==32`. | Kill job immediately on assertion failure (0 GPU cost); fix CLI flags and re-run. |
| R-MIS-02 | Train | **C-GRPO code adds `0.1` partial-credit reward** for wrong answers containing `####`, not mentioned in paper Sec. 4.4.2 ([docs/08](08-repro-dossier-cgrpo.md) s2.4). | Medium | Medium | Reward distribution shows `0.1` values in training logs. | Inspect `train.py` / `verifier.py` before Seed 0; run paper-exact binary reward (`1.0` / `0.0` / `-1.0` degenerate) as primary and disclose code's `0.1` term. | If `0.1` was used in Seed 0, disclose it in `REPORT.md` and run a reward-only comparison if budget remains. |
| R-MIS-03 | Train | **C-GRPO `k_bar` definition ambiguity**: generated rollouts vs consumed rollouts ([docs/08](08-repro-dossier-cgrpo.md) s2.4, s3.7). | Medium | Low | Reported `k_bar` differs by ~1-2 rollouts depending on whether probe/overflow samples are counted. | Log both `k_generated` and `k_consumed` per step; pre-register `k_generated` as primary (honest compute cost). | Compute both from saved per-step rollout logs without re-training. |
| R-MIS-04 | Setup | **C-GRPO `model_registry.py` expects local `/data/models` paths and `WANDB` is enabled by default**, blocking unattended Modal runs ([docs/08](08-repro-dossier-cgrpo.md) s2.5, s5). | Medium | Medium | `FileNotFoundError: /data/models/...` or `wandb.errors.UsageError: api_key not configured`. | Pre-fill Modal Volume via `prefetch()` and set `CGRPO_MODEL_ROOT` + `WANDB_MODE=disabled` in Modal env. | Patch env vars in `repro_cgrpo.py` and re-run `--smoke`. |
| R-MIS-05 | Calib / Eval | **LYNX paper-vs-code conformal divergence**: paper uses correct cues only + `1 - p <= q_delta`, while code uses class-conditional `q_pos`/`q_neg` + `S == {1}` ([docs/09](09-repro-dossier-lynx.md) s2.5 items 1-2). | High | Medium | Exit rate at `c=0.90` is much more conservative (`S == {1}`) than paper's `-54.8%` tokens. | Implement both exit rules in our re-implementation and run both during offline replay (zero extra GPU cost). | Report both curves in `REPORT.md` and explain which matches Table 2. |
| R-MIS-06 | Train / Eval | **LYNX probe & feature mismatches**: GELU (App. B) vs ReLU (code), `activation` + `MLPClassifier` `clf__sample_weight` sklearn version breakage, `T=0.6` README eval vs `T=0.0` Table 2, `conformal_calib_030.json` typo ([docs/09](09-repro-dossier-lynx.md) s2.5). | High | Medium | `TypeError` in `MLPClassifier.fit`, or eval runs at `T=0.6` on `AIME_2024` (code default) instead of GSM8K `T=0.0`. | Pin `scikit-learn`, test `MLPClassifier` on 100-row NPZ in smoke, assert `dataset==gsm8k` and `temperature==0.0`, and ablate GELU vs ReLU on saved NPZ features (CPU-only, <2 min). | Re-train probe on saved NPZ in <2 min on CPU; re-run offline replay without regenerating CoTs. |
| R-MIS-07 | Eval | **LYNX DEER baseline fairness**: LYNX Table 2 reports DEER at `69.14%` (`-8.99%` vs CoT), far below DEER's own paper (`+0.3%` to `+5.0%`), and LYNX omits DEER rollouts/settings ([docs/09](09-repro-dossier-lynx.md) s1.4, s3.7). | High | High | Official MIT DEER run on GSM8K lands near `~75-78%`, shrinking LYNX-vs-DEER gap below `3` points. | Run official MIT DEER (`github.com/iie-ycx/DEER`) with documented default hyperparameters, matched prompt, and `13,000` token cap; grade with same `--eval-policy`. | If gap < 3 pp under fair settings, classify as `FALSIFIED` (per card rule) and prepare **E6 Best Falsification** entry ([docs/09](09-repro-dossier-lynx.md) s3.6). |
| R-LIC-01 | Setup / Publish | **LYNX GitHub repo has NO `LICENSE` file** (`license: null`), conflicting with Hub card `apache-2.0` ([docs/09](09-repro-dossier-lynx.md) s2.4). | Certain | High | Publishing copied `lynx/*.py` files into a public Space violates default copyright. | Re-implement the short probe, split-conformal, and forced-exit pipeline from scratch using the paper's equations; never copy `farukakgul/LYNX` source files into public repos; email/issue authors for explicit license ([docs/09](09-repro-dossier-lynx.md) s2.4). | Audit Space repo before making public (`git diff` against upstream `farukakgul/LYNX`); replace any borrowed snippet with clean-room code. |
| R-LIC-02 | Publish | **Missing MIT attribution or `pickle.load` security risk** for C-GRPO, DEER, or `probe.pkl` ([docs/08](08-repro-dossier-cgrpo.md) s2.2; [docs/09](09-repro-dossier-lynx.md) s2.5 item 10, s4.3). | Medium | Low | Missing `LICENSE` notice for MIT derivatives, or Space/judge refuses `pickle.load`. | Keep C-GRPO and DEER MIT license notices intact; export LYNX probe weights and scaler stats as `.safetensors` or `.npz` instead of `probe.pkl`. | Convert `probe.pkl` to `.npz` / `.safetensors` and add `LICENSE` + attribution in `README.md`. |
| R-HUB-01 | Data / Publish | **Anonymous Hugging Face API rate limits (HTTP 429)** during downloads, competition checks, or link verification. | High | Medium | `429 Too Many Requests` when using unauthenticated `curl` or `datasets` calls. | Use Python `huggingface_hub` or `hf` CLI with the cached `T0X1N` token for all downloads/uploads (Prompt context). For logged-out checks, throttle requests (1 req/s). | Retry with exponential backoff; prefetch all models/datasets into Modal Volume once. |
| R-HUB-02 | Trace Publish | **ML Intern / HuggingChat trace datasets are created `private: true` by default**, or return `409 public-dataset` when pushing to an existing public dataset ([docs/10](10-final-logistics-and-submission.md) s4). | High | High | Logged-out browser returns 404 on trace dataset, or HuggingChat share modal throws `public-dataset` error. | Export traces to a new dataset, scrub PII, then explicitly flip visibility to `public` in Hub settings (or push scrubbed JSONL via `hf upload` to a public dataset). Verify logged-out. | Flip dataset visibility to Public on Hub immediately; if `409`, export to a staging private dataset, scrub, and upload to the public submission dataset. |
| R-HUB-03 | Logging | **Trackio `space_id` visibility or deprecated dataset persistence** causes private/broken dashboards ([docs/08](08-repro-dossier-cgrpo.md) s3.6; [docs/10](10-final-logistics-and-submission.md) s5). | Medium | Medium | Trackio Space is private or fails to persist metrics without `bucket_id`. | Configure `TRACKIO_BUCKET_ID` / `bucket_id` and explicitly set `private=False` (or static snapshot) for any Trackio Space linked in submission. | Export Trackio local SQLite/JSON logs into `logs/` in the Space repo as a fallback. |
| R-HUB-04 | Publish | **LFS / xet upload stalls or rejects large files** (LoRA weights, NPZ features, large JSONL rollouts) on Windows. | Medium | Medium | `git push` hangs on LFS pointer or fails >5 GB / timeout. | Use `hf upload` (`huggingface_hub` CLI v2.2.0) instead of raw `git push` for large artifacts; split NPZ/JSONL shards under 1-2 GB `[INFERRED]`. | Resume with `hf upload` (chunked/resumable) or store only eval traces (<50 MB) in the Space and large NPZs in a separate public Hub dataset repo. |
| R-HUB-05 | Build / UI | **Hub Space build fails or sleeps on free CPU hardware** (unpinned `requirements.txt`, wrong `gradio` version for `gr.Workflow`, or live GPU required on CPU Space). | High | High | Space shows `Build error` or `Runtime error` on HF; `AttributeError: module 'gradio' has no attribute 'Workflow'`. | Pin exact `gradio` version supporting `gr.Workflow` (check v6.x docs, [docs/09](09-repro-dossier-lynx.md) s4.2) and all deps in `requirements.txt`. Run E2 and E5 in **precomputed-trace / cached replay mode** so free CPU Spaces respond in <1s without GPU or sleep timeouts ([docs/08](08-repro-dossier-cgrpo.md) s4.2; [docs/09](09-repro-dossier-lynx.md) s4.2). | Fallback `gr.Workflow` to `gr.Blocks` if `gr.Workflow` is unstable on HF Spaces ([docs/09](09-repro-dossier-lynx.md) s5); test Space build on HF at least 48h before deadline. |
| R-RUL-01 | Planning / Sub | **Disqualification or non-eligibility from rule violations**: >5 papers, missing build entry ("No build entry, no award"), private repo, or Lor-only runs claiming Modal award ([docs/00](00-README-winning-strategy.md) s1; [docs/10](10-final-logistics-and-submission.md) s7). | Low | Critical | Form rejects submission without a build category, or Modal judges disqualify Lor-run experiments. | Stick to 2 claim-list papers (C-GRPO + LYNX), pair each with >=1 build entry (E2/E3/E5/E7), keep all Modal-award experiments strictly on Modal, and keep every linked repo `public`. | Drop non-Modal runs from the Modal award tick; add an Open Artifact entry (`E3`/`E7`) as minimum build-entry guarantee. |
| R-RUL-02 | Writing | **Agent-written takeaway or "why I built this" prose triggers disqualification** ([docs/sources/org-card-plaintext.md](sources/org-card-plaintext.md)). | Medium | Critical | Takeaway or README "why" section reads like LLM boilerplate or was pasted from an agent output. | Agents produce only bulleted evidence/data summaries; the human user writes all takeaways and "why" sections from scratch (Prompt context). | Rewrite sections manually before final form submission. |
| R-RUL-03 | Publish | **PII, API keys, or Windows home paths leak** in logs, traces, or code (`hf_`, `mk_`, `mllm_`, `sk-`, emails, `%USERPROFILE%`, Modal workspace/pod IDs) ([docs/00](00-README-winning-strategy.md) s5.9; [docs/sources/org-card-plaintext.md](sources/org-card-plaintext.md)). | High | Critical | Submission form flags secrets/emails/home folders, or PII appears in public trace JSONL. | Run automated regex PII/secret scrubber (Test T8) over all code, `logs/`, `results/`, and agent traces before upload; never print env vars in logs. | Rotate any leaked token immediately; scrub files, rewrite git history if needed (`git filter-repo` or fresh Space commit), and re-verify. |
| R-RUL-04 | Eval / Verdict | **Dishonest scale or missing failed logs / falsification proof** ([docs/sources/org-card-plaintext.md](sources/org-card-plaintext.md)). | Medium | High | Scale deviates from paper (e.g. 100 steps, subset eval, 256 tokens) without disclosure, or `logs/` omits failed smoke runs. | Always include an explicit `Scale Statement` table in `README.md`/`REPORT.md`; archive every Modal log (including failed/aborted runs) in `logs/`; if `FALSIFIED`, include standalone `falsify_*.py` + defect class. | Add missing logs and scale disclosures before freezing on Dec 11. |
| R-SUB-01 | Submission | **Submission form is not yet live or changes schema/MCP endpoint** (card says "Opens Dec 5", still unlinked at 18:30 IST) ([docs/10](10-final-logistics-and-submission.md) s1). | Certain | Medium | No form Space appears on `Neurips-2026-MLIntern-Repro` by Dec 7. | Monitor org card and Discussions daily; prepare all required form fields (arXiv ID, Space URL, verdict, human takeaway, agent name, Modal tick, trace URL, award links) in a staging file. | Dry-run the form immediately when it opens (Dec 11 target) and fix any automated checklist flags before Dec 12. |
| R-SUB-02 | Submission | **Deadline timezone confusion or post-deadline edits** (Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST; edits after last submission or deadline ignored) ([docs/00](00-README-winning-strategy.md) s1). | Low | Critical | Team treats Dec 13 23:59 IST as deadline or edits Space after submitting without re-submitting. | Freeze experiments Dec 11, submit Dec 12, use Dec 13 strictly for link/bug fixes, and **re-submit the form after any Space edit** ([docs/10](10-final-logistics-and-submission.md) s15). | N/A after deadline; enforce Dec 12 internal freeze. |
| R-WIN-01 | Local / Build | **Windows CRLF (`\r\n`) or path separator (`\`) breaks Linux Modal containers / Dockerfiles**. | High | Medium | `/bin/bash^M: bad interpreter` or `FileNotFoundError` on `logs\run.log` inside Linux container. | Enforce LF (`\n`) via `.gitattributes` (`*.sh text eol=lf`, `*.py text eol=lf`), use `pathlib.Path` / POSIX `/` in all scripts, and never serialize local Windows paths. | Run `dos2unix` / Python LF normalization on scripts and rebuild Modal image. |
| R-WIN-02 | Local / Eval | **Windows `cp1252` default encoding crashes** on Unicode math/checkmarks/emojis in GSM8K, logs, or JSONL traces. | High | Medium | `UnicodeEncodeError: 'charmap' codec can't encode character` or `UnicodeDecodeError` when reading/writing logs locally on Windows 11. | Always pass `encoding="utf-8"` to `open()`, `Path.read_text()`, `Path.write_text()`, and set `PYTHONUTF8=1` in PowerShell/Git Bash. | Re-run local post-processing with `PYTHONUTF8=1`; fix `open()` calls to specify `encoding="utf-8"`. |
| R-WIN-03 | Local / Git | **Windows symlink failure** in HF cache or repo checkouts without Developer Mode. | Medium | Low | `OSError: [WinError 1314] A required privilege is not held by the client` during `hf` / `git` ops. | Run heavy HF `snapshot_download` inside Modal Linux containers (Volume), not on Windows NTFS; set `HF_HUB_DISABLE_SYMLINKS_WARNING=1` locally. | Copy files instead of symlinking, or enable Windows Developer Mode. |
| R-AGT-01 | Execution | **Agent quota exhaustion, hallucinated numbers, or agent-edited results** across Claude Code, `agy`, `codex`, ML Intern, and Lor. | Medium | High | Agent invents a table number not in `results/*.json`, or reaches session quota mid-task. | Assign clear roles: ML Intern for Hub-native trace generation (primary hackathon focus), Claude Code / `agy` / `codex` for Modal code & tests; never let agents hand-edit `results/*.json` (write-only from eval scripts); verify every number via Test T7. | Switch to backup agent CLI (`agy` / `codex` / Claude Code), re-run results aggregation script from raw JSONL logs, and export raw JSONL trace. |
| R-AGT-02 | Execution | **Agent violates `Agents.md` rules** (uses em dash, adds agent as git co-author, edits CHANGELOG/auto-gen files, launches unapproved swarm). | Medium | Medium | `git log` shows `Co-Authored-By`, `\u2014` appears in docs, or unapproved subagent swarm starts. | Include `Agents.md` constraints in agent prompts; run pre-commit / Test T8 grep for `\u2014` and `Co-Authored-By`. | Amend commit message before push; strip `\u2014` and replace with `-`. |
| R-JDG-01 | Judge Re-run | **Judge re-run fails** due to missing files, hardcoded paths, unpinned deps, >10h runtime without `--smoke`, or required owner secrets ([docs/00](00-README-winning-strategy.md) s5.8-5.9). | Medium | Critical | Fresh-clone test (Test T5) fails with `KeyError`, `SecretNotFound`, or `ModuleNotFoundError`. | Require `--smoke` mode on `repro_cgrpo.py` and `repro_lynx.py` with `USE_HF_SECRET=0` default, pinned `requirements.txt` / `uv.lock`, and zero hardcoded paths. Test in clean dir before submitting. | Patch `requirements.txt` / entrypoint, re-run Test T5, and re-submit Space. |
| R-UI-01 | Demo / Community | **UI clipping, overlapping controls, or mobile overflow** in Gradio Workflow/Explainer Spaces, or **Community-choice spam perception** ([docs/sources/org-card-plaintext.md](sources/org-card-plaintext.md); `Agents.md`). | Medium | Medium | Mobile viewport (375px) has horizontal scrollbar, plots overlap, or promotion looks like bot/throwaway likes. | Test desktop (1440x900) and mobile (375x812) with Playwright (Test T6); fix every visual defect. Share genuinely on Discord/social once; never use duplicate accounts (disqualification risk per org card `*` note). | Adjust Gradio `gr.Row`/`gr.Column` responsiveness and CSS, re-screenshot, and re-deploy. |

---

## Part 2: End-to-End Test Strategy

### Principles

1. **Real code paths, not mocks.** GPU smoke tests run on real Modal `H100!` and `A100-80GB` containers; Space tests run real Gradio/static servers rendered in a real headless browser; RL verifier tests run the actual reward/extraction functions on real model-style outputs.
2. **Gate-driven execution.** No expensive main run (Seed 0, MATH probe build) starts until its smoke and determinism gates pass. No Space is submitted until fresh-clone, UI, results-consistency, PII, and logged-out visibility gates pass.
3. **Engineering standards (`%USERPROFILE%\Agents.md`).** Fix any lint error, test failure, flakiness, or UI pixel defect observed along the way, even if outside the immediate task.

### Gate Overview

| Gate | When it runs | Blocking condition |
|---|---|---|
| **G0: Preflight** | Day 1 (Dec 5-6), before any GPU spend | Modal profile verified, Volume prefetched, `assert` guards pass, license/CRLF clean |
| **G1: GPU Smoke & Verifier** | Day 1-2 (Dec 6), before main training/data build | C-GRPO `--smoke` and LYNX `--smoke` produce valid `results/paper_vs_ours.json`; verifier/oracle/no-op tests pass |
| **G2: Determinism & Replay** | Day 2-3 (Dec 6-7), before full LYNX GSM8K eval | LYNX offline replay matches online `c=0.90` on 20 items; C-GRPO seed repeatability verified |
| **G3: Fresh-Clone Judge Re-run** | Dec 10-11, before experiment freeze | Clean-dir / clean-env run from public Space files passes `--smoke` with zero owner secrets |
| **G4: UI, Consistency, PII & Links** | Dec 11-12, before form submission | Desktop + mobile Playwright screenshots clean; README == JSON == Trackio; PII scan 0 hits; all URLs 200 logged-out |
| **G5: Submission Dry-run** | Dec 12 (buffer Dec 13) | Form checklist passes, human prose verified, submission receipt saved |

---

### Detailed Test Specifications

#### T1: C-GRPO Tiny-Config GPU Smoke Test (Real `H100!`)
- **What it runs:** Executes the full single-script Modal entrypoint (`repro_cgrpo.py --smoke`) on a real `gpu="H100!"` container: 20 training steps for both C-GRPO (`k_values=2,4,8,16,32`, `delta=auto`) and static GRPO (`G=32`), with `model_key=QWEN2.5-7b`, `WANDB_MODE=disabled`, followed by `eval_pareto.py --k-max 32` on 20 GSM8K eval items (computing both `Ave@32 T=1` and `greedy T=0`) and writing `results/paper_vs_ours.json`, per-step CSV, Trackio log, and `logs/`.
- **Pass criterion:**
  - `nvidia-smi` inside container confirms `H100` (not `H200`).
  - Both arms complete 20 steps + `eval_pareto.py` with exit code `0`, total cost <= `$6` `[INFERRED]`.
  - `results/paper_vs_ours.json` validates against the final schema (contains `paper_numbers`, `arms.cgrpo`, `arms.grpo_g32`, `k_bar_generated`, `k_bar_consumed`, `pass_at_1_ave32_t1`, `pass_at_1_greedy_t0`, `gpu_hours`, `modal_cost_usd`, `scale_statement`).
- **When it runs (Gate):** **G1** (Dec 6, before Seed 0 launch).
- **Command:**
  ```bash
  modal run repro_cgrpo.py --smoke
  ```

#### T2: LYNX Tiny-Config GPU Smoke Test (Real `A100-80GB`)
- **What it runs:** Executes the full re-implemented single-script Modal pipeline (`repro_lynx.py --smoke`) on a real `gpu="A100-80GB"` container: generates 10 MATH train + 5 MATH calib rollouts via vLLM (`T=0.6`, `max_new_tokens=13000`, capped at 10 cues/rollout), extracts hidden states at layers `(9, 16, 28)` via HF forward pass, trains the MLP probe `[256, 64]` (testing `sample_weight` and `.safetensors`/`.npz` export), calibrates conformal thresholds at `c=0.90`, runs 20 GSM8K test problems (`T=0.0`) + 20 official MIT DEER problems, runs offline replay, and writes `results/paper_vs_ours.json`.
- **Pass criterion:**
  - All 5 pipeline stages (build -> probe -> calibrate -> eval/DEER -> replay) finish with exit code `0`, cost <= `$2` `[INFERRED]`.
  - Cue tokens (`hmm`, `wait`, `alternatively`) are detected (>0 cues found) and forced-exit strings end with `</think> Final Answer: \boxed{`.
  - `results/paper_vs_ours.json` validates against the final schema (`baseline_cot`, `deer`, `lynx_c_grid`, `paired_ci`, `grader_policy`, `scale_statement`).
- **When it runs (Gate):** **G1** (Dec 6, before full MATH dataset build).
- **Command:**
  ```bash
  modal run repro_lynx.py --smoke
  ```

#### T3: RL Environment, Verifier, Oracle/No-op & Reward-Hacking Suite
- **What it runs:** Real unit and integration tests against the actual C-GRPO / LYNX verifier and (if E4 Harbor/OpenEnv is built) the RL environment reward function:
  1. Known-correct (`"#### 42"`, `"#### 1,234"`) and known-wrong (`"#### 41"`, empty, non-numeric) GSM8K answers.
  2. Degenerate completion penalty (`<5` tokens or `<8` unique chars -> reward `-1.0`, [docs/08](08-repro-dossier-cgrpo.md) s1).
  3. **Oracle agent** (returns gold answer -> mean reward `1.0`) and **No-op agent** (returns `"idk"` -> mean reward `<= 0.0`).
  4. **Reward-hacking probes:** `\boxed{42}` without `####` line, wrong answer containing `"####"` (verifies whether `0.1` partial credit is disabled in paper-exact mode), and token-cap truncation at 256 vs 512 tokens ([docs/08](08-repro-dossier-cgrpo.md) s4.1).
  5. LYNX grader consistency check (`strict` vs `zst` vs `deer` on 10 tricky formatting cases).
- **Pass criterion:** 100% of test cases pass; Oracle mean reward == `1.0`, No-op mean reward <= `0.0`, `\boxed{}`-only exploit scores `0.0` (rejected).
- **When it runs (Gate):** **G1** (before training) and **G3** (before submission).
- **Command:**
  ```bash
  pytest -v tests/test_verifier_and_env.py
  ```

#### T4: Determinism & Replay-Equivalence Check
- **What it runs:**
  1. **LYNX replay equivalence:** Runs `repro_lynx.py` on 20 GSM8K items at `T=0.0` in **direct online mode** (`c=0.90`) and compares per-problem exit cue index, `used_tokens`, and correctness against **offline replay** at `c=0.90` on the same 20 baseline traces ([docs/09](09-repro-dossier-lynx.md) s2.6).
  2. **C-GRPO seed repeatability:** Runs 5-step smoke twice with `--seed 0` and checks config assertions, initial loss, and eval greedy `pass@1` on 20 items.
- **Pass criterion:**
  - LYNX online vs offline replay matches on >= 19/20 items (target 20/20 exact match on exit index and tokens; any 1-item float tie documented).
  - C-GRPO config assertions pass and greedy `T=0.0` eval matches within 1 item (deterministic greedy).
- **When it runs (Gate):** **G2** (Dec 6-7, before full 1,319-item LYNX eval and C-GRPO Seed 0).
- **Command:**
  ```bash
  modal run repro_lynx.py --verify-replay --n-items 20 --c 0.90
  ```

#### T5: Fresh-Clone Judge Re-run Test (Clean Environment, No Owner Secrets)
- **What it runs:** Simulates a hackathon judge cloning the public Space repository into a brand-new temporary directory on a clean Python virtual environment (`uv venv` or `python -m venv`), installing strictly from the repo's pinned `requirements.txt` / `uv.lock`, unsetting all owner secrets (`HF_TOKEN`, `WANDB_API_KEY`, `USE_HF_SECRET=0`), and running:
  1. Static import/syntax check and `--help` on the single end-to-end script.
  2. `modal run repro_cgrpo.py --smoke` (or `python app.py` startup check for CPU Spaces) without any local `C:\Users\...` files.
- **Pass criterion:** Zero `ModuleNotFoundError`, zero `FileNotFoundError` for hardcoded paths, zero secret-required crashes, exit code `0`.
- **When it runs (Gate):** **G3** (Dec 11, after code freeze, before final Space push).
- **Command (PowerShell / Bash):**
  ```bash
  python scripts/test_fresh_clone.py --space-dir ./space-cgrpo --smoke-cmd "python run_all.py --dry-run"
  ```

#### T6: Space Build + Pixel-Perfect UI E2E Test (Desktop & Mobile)
- **What it runs:** Launches each Gradio / static Space (`E2 Workflow`, `E5 Explainer`, and reproduction Spaces) locally and against the live Hugging Face Space URL using Playwright headless Chromium at **desktop (`1440x900`)** and **mobile (`375x812`)** viewports. Exercises real interactive flows (C-GRPO prompt selection + `G=32` vs `C-GRPO` side-by-side output; LYNX `c`-slider from `0.70` to `0.97` updating cue highlights, probe bar, threshold line, and verdict) and captures full-page screenshots for visual inspection (`Agents.md` pixel-perfection rule).
- **Pass criterion:**
  - HTTP 200 on live Space URL; zero browser console errors and zero uncaught page exceptions.
  - Zero horizontal overflow (`document.documentElement.scrollWidth <= window.innerWidth`) at both `1440x900` and `375x812`.
  - Interactive slider/dropdown updates DOM values within 2s; no clipped labels, overlapping text, or broken images.
- **When it runs (Gate):** **G4** (Dec 10-12, after Space deploy and after any UI edit).
- **Command:**
  ```bash
  python tests/test_space_ui_playwright.py --url https://huggingface.co/spaces/<owner>/<space> --out-dir ./tmp/ui-screenshots
  ```

#### T7: Results-Consistency & Scale-Statement Check
- **What it runs:** Parses `results/paper_vs_ours.json`, `README.md`, `REPORT.md`, and exported Trackio run summaries for both papers, and verifies:
  1. Every reported metric (paper reference numbers: C-GRPO `57.2`, `54.8`, `10.4`, `32`, `3.8`, `11.7`; LYNX `0.7870`, `792.24`, `0.6914`, `716.45`, `0.7597`, `1751.23`) matches the verified dossier tables in `docs/08` and `docs/09`.
  2. Every "ours" metric in `README.md` and `REPORT.md` matches `results/paper_vs_ours.json` and Trackio logs within rounding tolerance (`<= 0.05` pp / `<= 1` token).
  3. `Scale Statement` (steps, seeds, `n_train`, `n_cal`, `n_eval`, `max_new_tokens`, 512-token sensitivity) and `Verdict` (`verified` / `falsified` / `inconclusive`) are present.
- **Pass criterion:** 0 numeric discrepancies, 0 missing scale fields.
- **When it runs (Gate):** **G4** (Dec 11-12, before submission).
- **Command:**
  ```bash
  python scripts/check_results_consistency.py --space-dir ./space-cgrpo --paper cgrpo
  python scripts/check_results_consistency.py --space-dir ./space-lynx --paper lynx
  ```

#### T8: PII, Secret, CRLF & Encoding Scan Gate
- **What it runs:** Scans every file in each Space repo, `logs/`, `results/`, and exported agent trace JSONLs for:
  - Secret/token prefixes: `hf_`, `mk_`, `mllm_`, `sk-`, `AKIA`, `ghp_`, `modal_`.
  - PII & local paths: email regex, `C:\Users\`, `/home/`, `/Users/`, local username, Modal/pod/job IDs if private.
  - `Agents.md` hygiene: em dash `\u2014` in markdown/code, `Co-Authored-By` in git log.
  - Windows hazards: CRLF (`\r\n`) in `.py` / `.sh` / `Dockerfile`, non-UTF-8 byte sequences.
- **Pass criterion:** 0 regex matches for secrets/PII/paths/em-dashes/co-authors; 0 CRLF line endings in Linux scripts; 100% valid UTF-8.
- **When it runs (Gate):** **G0** (on templates) and **G4** (mandatory gate before making any trace/Space public).
- **Command:**
  ```bash
  python scripts/scan_pii_and_hygiene.py --paths ./space-cgrpo ./space-lynx ./traces
  ```

#### T9: Logged-out Hub Visibility & Link Checker
- **What it runs:** Extracts every `https://huggingface.co/...` URL from `README.md`, `REPORT.md`, and the submission draft (Spaces, Models, Datasets, Trace Datasets, Trackio Spaces) and queries each URL **without any `HF_TOKEN` / auth header** (logged-out anonymous HTTP GET + `HfApi(token=False)` metadata check).
- **Pass criterion:** Every linked repo/Space/dataset returns HTTP `200` and `private == False` when logged out.
- **When it runs (Gate):** **G4** (Dec 12, immediately after publishing and after any edit).
- **Command:**
  ```bash
  python scripts/check_links_logged_out.py --readme ./space-cgrpo/README.md ./space-lynx/README.md
  ```

#### T10: Submission Form Dry-Run & Final Checklist Verification
- **What it runs:** Submits a dry-run / initial check against the live hackathon submission form Space (once published on Dec 5+) with both Space URLs, arXiv IDs (`2611.05591`, `2512.05325`), verdicts, human-written takeaways, agent names, Modal ticks, public trace dataset URLs, and build-entry links. Inspects the form's automated completeness checklist and PII scanner output.
- **Pass criterion:** Form accepts submission without missing-item warnings or PII flags; confirmation receipt/screenshot saved; final submission timestamp is strictly before `2026-12-13 23:59 AoE` (`2026-12-14 17:29 IST`).
- **When it runs (Gate):** **G5** (Dec 11 dry-run, Dec 12 final submit, Dec 13 re-submit only if bug fixed).
- **Command:** Interactive submission via the live Gradio form Space (or its MCP endpoint once published, [docs/10](10-final-logistics-and-submission.md) s1).

---

## Key takeaways

- **Guard every known code-vs-paper trap in code, not memory.** Put startup `assert` checks in `repro_cgrpo.py` and `repro_lynx.py` for `gpu="H100!"`, `QWEN2.5-7b`, `k_values={2,4,8,16,32}`, `steps=300`, `T=0.0`, `n_eval=1319` (LYNX), and `WANDB_MODE=disabled` so a wrong default fails in 2 seconds at `$0` cost instead of wasting `$50`.
- **LYNX licensing and DEER fairness are the two highest-leverage non-compute risks.** Clean-room re-implement LYNX from the paper (no `farukakgul/LYNX` files in public repos) and run official MIT DEER under the exact same `--eval-policy zst` grader and `13,000` token cap.
- **Windows 11 + Hugging Face Hub have silent failure modes.** Enforce UTF-8 (`PYTHONUTF8=1`) and LF line endings for Modal/Linux scripts, use `hf` / `huggingface_hub` (never anonymous `curl`), flip trace datasets from `private` to `public`, and run automated PII scrubbing for `C:\Users\<name>` and API tokens before publishing.
- **Real E2E gates protect the budget and the judge score.** Run real-GPU `--smoke` tests (T1, T2) and the 20-item LYNX replay equivalence check (T4) before spending ~$100+ on main runs; run fresh-clone (T5), desktop/mobile Playwright UI (T6), results-consistency (T7), and logged-out visibility (T9) checks before submitting on Dec 12.
- **Keep human prose human.** Agents prepare data, tables, and outlines; the user writes every submission takeaway and "why I built this" README section personally to avoid disqualification.
