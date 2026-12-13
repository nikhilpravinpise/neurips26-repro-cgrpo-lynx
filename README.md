# Reproducing C-GRPO and LYNX on Modal

Pre-registered, fully logged reproductions of two LLM reasoning papers, built for the
[NeurIPS 2026 Reproduce with ML Intern](https://huggingface.co/Neurips-2026-MLIntern-Repro) hackathon.
Each verdict rule was written and published before any main run (only small smoke and gate runs came first), and every run (failed ones included) is logged.

| Paper | Claim tested | Verdict | Results page |
|---|---|---|---|
| **C-GRPO** ([arXiv 2611.05591](https://arxiv.org/abs/2611.05591)), conformal rollout budgets for GRPO | Qwen2.5-7B-Instruct, GSM8K: about 10.4 training rollouts per prompt instead of 32, with higher pass@1 (57.2% vs 54.8%) | **Inconclusive** | [T0X1N/repro-2611.05591-cgrpo](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo) |
| **LYNX** ([arXiv 2512.05325](https://arxiv.org/abs/2512.05325)), conformal early exit for reasoning models | DeepSeek-R1-Distill-Qwen-1.5B, GSM8K: at c = 0.90, LYNX beats DEER by at least 3 points at comparable token savings | **Inconclusive** | [T0X1N/repro-2512.05325-lynx](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx) |

## What we found

**C-GRPO.** The rollout savings reproduce: 9.95 rollouts per prompt (95% CI 8.15 to 11.75) against the paper's 10.4,
about 69% fewer than static GRPO (G=32). The accuracy gain does not: C-GRPO minus G=32 is -2.87 pp (seed 0) and
-3.62 pp (seed 1), against the paper's +2.4 pp. Seed 0 alone is inconclusive and seed 1 alone falsified, so the
pre-registered combined verdict is inconclusive. About $83 of Modal GPU per verdict (both arms, train and eval).

An independent greedy re-check by ML Intern scored our C-GRPO adapter at 73.5% against our 77.0%. Most of the gap comes
from evaluation settings (prompt formatting and an inherited repetition penalty), not the model; see
[`docs/recheck-greedy-findings.md`](docs/recheck-greedy-findings.md).

**LYNX.** At c = 0.90 our LYNX reaches 77.9% accuracy (paper 78.7%), but our DEER baseline scores 76.8% (paper 69.1%),
so the large margin over DEER does not appear. Our chain-of-thought baseline is 2.15 times longer than the paper's, so
savings land at 78% instead of the pre-registered 50 to 60% band, and the verdict is inconclusive. Reduced probe scale
(35% of the paper's probe data); $6.41 and 2.04 GPU-hours on Modal.

## Everything public

| Kind | C-GRPO | LYNX |
|---|---|---|
| Results page (code, pinned env, logs, verdict) | [repro-2611.05591-cgrpo](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo) | [repro-2512.05325-lynx](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx) |
| Build entry | [Gradio workflow app](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-cgrpo-2611.05591) | [Interactive explainer](https://huggingface.co/spaces/T0X1N/neurips26-explainer-lynx-2512.05325) |
| Model | [LoRA adapter](https://huggingface.co/T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora) | [Exit probe](https://huggingface.co/T0X1N/repro-2512.05325-lynx-probe-1.5b) |
| Outputs | [dataset](https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-outputs) | [dataset](https://huggingface.co/datasets/T0X1N/repro-2512.05325-lynx-outputs) |
| Agent traces | [Claude Code sessions](https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces), [ML Intern re-check](https://huggingface.co/datasets/T0X1N/repro-2611.05591-cgrpo-mlintern-check) | [Claude Code sessions](https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces) |

## Repository layout

| Path | What it is |
|---|---|
| [`cgrpo-repro/`](cgrpo-repro/) | C-GRPO runner: one Modal app (`repro_cgrpo.py`), verdict rule, vendored upstream code with patches |
| [`cgrpo-workflow/`](cgrpo-workflow/) | The `gr.Workflow` app that replays saved outputs: base vs static GRPO vs C-GRPO |
| [`lynx/`](lynx/) | LYNX re-implementation from the paper (`lynx-repro/`), the explainer (`lynx-explainer/`) and its own tools and tests |
| [`spaces/`](spaces/), [`lynx/spaces/`](lynx/spaces/) | The exact files of the published pre-registration and results Spaces |
| [`results/`](results/) | Saved run outputs: both seeds, gate runs, the greedy re-check |
| [`logs/`](logs/) | Full Modal logs of every run, including failed and smoke runs |
| [`tools/`](tools/), [`tests/`](tests/) | Page builders, consistency checks, trace export and scrubbing, and their tests |
| [`docs/`](docs/) | Research notes, paper dossiers, the plan and its review rounds |

## Run it

Everything below is free and runs on CPU.

```bash
python -m pip install -r requirements-dev.txt

# C-GRPO: validate the pins, print the plan and projected cost (no Modal call, $0)
python cgrpo-repro/repro_cgrpo.py --stage none
python -m pytest -q tests

# LYNX: same dry run and tests
cd lynx
python -m pip install -r requirements-dev.txt
python lynx-repro/repro_lynx.py --stage none
python -m pytest -q
```

GPU stages need a Modal account and spend money; each one requires `--confirm-gpu-cost`, an explicit `--run-id` and
stays under a hard dollar cap. The full command lists are in [`cgrpo-repro/README.md`](cgrpo-repro/README.md) and in
`run.sh` of each results Space ([C-GRPO](spaces/E1-final/run.sh), [LYNX](lynx/spaces/P2-final/run.sh)).

## How it was built

Claude Code orchestrated the work (planning, code, Modal runs, pages, trace scrubbing), with Claude subagents for
parallel tasks; ML Intern ran the independent greedy re-check. Modal workspace names in logs and docs are shown as
labels (W1 to W3), and local paths as `<home>`.

## License

MIT for the code written for this project (see [LICENSE](LICENSE)). Vendored third-party code keeps its own license:
[`cgrpo-repro/upstream/`](cgrpo-repro/upstream/) (C-GRPO, MIT) and [`lynx/lynx-repro/grader/`](lynx/lynx-repro/grader/)
(DEER grader, MIT). The papers belong to their authors.
