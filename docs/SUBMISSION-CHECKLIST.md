# Submission checklist

## SUBMITTED 2026-12-13 12:14 UTC (17:44 IST), both complete - Spaces frozen

| Entry | Recorded Space commit | Agent | Awards |
|---|---|---|---|
| T0X1N/repro-2611.05591-cgrpo | a0d60afd | Several agents (Claude Code; ML Intern for the greedy re-check, named in notes) | Best Reproduction on Modal, Best workflow app, Open artifact |
| T0X1N/repro-2512.05325-lynx | ca055594 | Claude Code | Best Reproduction on Modal, Best explainer, Open artifact |

Do not change the four Spaces or the linked models and datasets: the form recorded the commits above. Any change needs a resubmit before 2026-12-13 23:59 AoE (2026-12-14 17:29 IST).

The history below is kept as it was before submission.

## Before submission (state 2026-12-10 11:30 IST, deadline 2026-12-14 11:59:59 UTC)

Everything an agent can do is done and live. What is left is yours, because the rules disqualify agent-written takeaways and "why" sections.

## Live state

| Space / repo | Commit | Official check |
|---|---|---|
| T0X1N/repro-2611.05591-cgrpo (C-GRPO results) | 3c915217 | all required items pass except the takeaway |
| T0X1N/repro-2512.05325-lynx (LYNX results) | 0ea93a10 | all required items pass except the takeaway |
| Neurips-2026-MLIntern-Repro/neurips26-workflow-cgrpo-2611.05591 (Gradio Workflow) | 199fcdf8 | RUNNING, live Playwright QA 0 problems |
| T0X1N/neurips26-explainer-lynx-2512.05325 (Explainer) | 455b98e0 | RUNNING |
| T0X1N/neurips26-claude-code-traces (agent traces, format:agent-traces) | | public, independent privacy scan CLEAN |

## 1. Write the human sections (you only)

Placeholders still on the Hub (edit them in the Hub web editor, "Edit" on README.md):

1. C-GRPO results README, section "Authors' takeaway" (`[Authors' takeaway pending]`).
2. LYNX results README, section "Authors' takeaway".
3. Workflow README, section "Why we built this" (`[Authors' note pending]`).
4. Explainer README, three sections: "Why I chose this concept", "What was confusing", "How this Space explains it".

After you edit on the Hub, no agent should rebuild or republish those Spaces (a rebuild would put the placeholders back). If you would rather paste your text here, the agent can put it into the templates verbatim and republish.

## 2. Submit (form: Neurips-2026-MLIntern-Repro/neurips26-submission-form)

One submission per results Space. Press "Check" first; it should be all green.

| Field | C-GRPO | LYNX |
|---|---|---|
| Space | T0X1N/repro-2611.05591-cgrpo | T0X1N/repro-2512.05325-lynx |
| arXiv | 2611.05591 | 2512.05325 |
| Verdict | Inconclusive | Inconclusive |
| Verdict reason / takeaway | your own words | your own words |
| Agent trace | https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces | same |
| Agent | Claude Code (plus ML Intern for the greedy re-check) | Claude Code |
| Ran on Modal | yes | yes |
| Award categories (suggested) | Best Reproduction on Modal, Gradio Workflow (link the workflow Space), optionally Open artifact (adapter + outputs dataset) | Best Reproduction on Modal, Explainer (link the explainer Space) |

Do not enter Falsification: both combined verdicts are INCONCLUSIVE.

## 3. Freeze

The form records each Space's commit SHA at submission. Any change after you press Submit needs a resubmit or the judges will not see it. Do all edits, then submit, then touch nothing.

## Facts to know

- C-GRPO: seed 0 INCONCLUSIVE (D -2.87 pp [-3.34, -2.40]), seed 1 FALSIFIED alone (D -3.62 pp); combined INCONCLUSIVE. k-bar 9.95 vs paper 10.4.
- Greedy re-check (supplementary, not a verdict input): our 77.03 reproduces (77.41); ML Intern's 73.54 is explained mainly by its prompt (no newline after "Answer:", about -4 pp) and the inherited repetition penalty 1.05 (about -3 to -4.5 pp); the unmerged adapter adds back about +3 pp; about +1.7 pp is unexplained. Cost $5.27.
- LYNX: INCONCLUSIVE (no grid value in the 50 to 60% savings band); $6.41, 2.04 GPU-hours.
- Earlier public Hub git history still contains a removed PLACEHOLDERS.md and Modal profile names in old commits of the pre-registration Spaces. Scoring does not depend on it; rewriting history would need deleting and recreating those Spaces, which would also change the public pre-registration timestamps. Recommended: leave it.
