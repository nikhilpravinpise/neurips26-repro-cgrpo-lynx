# Launch post fact sheet (facts only - the post text is yours to write)

Everything below is checked against the published pages. Write the posts in your own voice; use whichever facts you want.

## Links

- C-GRPO results (arXiv 2611.05591): https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo
- C-GRPO workflow app: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-cgrpo-2611.05591
- LYNX results (arXiv 2512.05325): https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx
- LYNX explainer: https://huggingface.co/spaces/T0X1N/neurips26-explainer-lynx-2512.05325
- Models: https://huggingface.co/T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora , https://huggingface.co/T0X1N/repro-2512.05325-lynx-probe-1.5b
- Data: https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-outputs , https://huggingface.co/datasets/T0X1N/repro-2512.05325-lynx-outputs
- ML Intern re-check: https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-mlintern-check , trace https://huggingface.co/datasets/T0X1N/hf-chat-traces
- Tags to consider: @huggingface @Gradio @modal (hackathon hosts and sponsor)

## C-GRPO (conformal rollout budgets for GRPO)

- Claim tested: Qwen2.5-7B-Instruct, GSM8K, LoRA, 300 steps; C-GRPO uses 10.4 rollouts per prompt vs 32 for static GRPO (G=32) while reaching pass@1 57.2% vs 54.8%.
- Pre-registered before any main run (after smoke and gate runs): verdict rule, margin -3 pp on D = C-GRPO minus G=32 (Ave@32), paired bootstrap 95% CI.
- Rollouts reproduce: k-bar 9.95 [8.15, 11.75] (seed 0) and 8.90 [7.25, 10.70] (seed 1); paper's 10.4 inside both CIs. Roughly 70% fewer rollouts than G=32.
- Accuracy does not: D = -2.87 pp [-3.34, -2.40] (seed 0, INCONCLUSIVE) and -3.62 pp [-4.11, -3.12] (seed 1, FALSIFIED). Paper's +2.4 pp is outside both CIs.
- Combined over seeds (pre-registered rule: seeds disagree): INCONCLUSIVE.
- Both trained arms score far above the paper's absolute numbers (about 69-73% Ave@32 vs 55-57%).
- Cost on Modal: about $81 per verdict (2 seeds, train + eval, both arms).
- ML Intern independent greedy re-check: 73.54% vs our 77.03%; likely cause a repetition-penalty default (1.05 vs our 1.0) - being confirmed on Modal.

## LYNX (conformal early exit for reasoning)

- Claim tested: DeepSeek-R1-Distill-Qwen-1.5B, GSM8K, c = 0.90: LYNX 78.70% at 792 tokens (-54.8% vs CoT); DEER 69.14%; CoT 75.97% at 1,751 tokens.
- Ours at c = 0.90 (reduced probe scale, 35% of the paper's probe data): LYNX 77.94% at 818 tokens - close to the paper.
- Savings differ: 78.3% vs paper's 54.8%, because our CoT baseline averages 3,765 tokens (2.15x the paper's); 22% of CoT traces hit the cap, all repetition loops.
- DEER cap-matched 76.8% (paper 69.14%), so the "about 9.6 points over DEER" gap does not appear in our run.
- Verdict under the pre-registered rule: INCONCLUSIVE (no c with savings in the 50-60% band).
- Cost on Modal: $6.41 for the run.

## Process

- Agents: Claude Code (orchestrating Sonnet subagents) for both reproductions; ML Intern for an independent re-check.
- Everything public: code, exact environments, full run logs including failed runs, agent traces, pre-registration kept verbatim on each page.
