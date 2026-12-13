# What is left (as of 2026-12-10 16:00 IST)

Deadline: **2026-12-14 11:59:59 UTC** (17:29 IST), enforced by the form's server.

Each item below has an owner. "You" means only you can do it, because the rules disqualify agent-written takeaways and "why" text. "Agent" means I can do it if you say so.

---

## A. Required to be eligible (you)

The live Spaces still show these placeholders. I re-checked at 16:00 IST: nothing has changed on the Hub since 11:16 IST.

| # | Where | Section to write | Placeholder now |
|---|---|---|---|
| A1 | [C-GRPO results](https://huggingface.co/spaces/T0X1N/repro-2611.05591-cgrpo) README | Authors' takeaway: a few sentences on what you learned from the reproduction | `[Authors' takeaway pending]` |
| A2 | [LYNX results](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx) README | Authors' takeaway | `[Authors' takeaway pending]` |
| A3 | [Workflow app](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-cgrpo-2611.05591) README | Why we built this | `[Authors' note pending]` |
| A4 | [Explainer](https://huggingface.co/spaces/T0X1N/neurips26-explainer-lynx-2512.05325) README | Why I chose this concept / What was confusing / How this Space explains it (3 short answers) | `[Authors' note pending]` x3 |

There are two ways to fill them in:
- **Edit on the Hub yourself.** Open the Space, then Files, then README.md, then Edit, and replace the placeholder text between the `<!-- HUMAN ... -->` markers. After that, no agent may rebuild or republish that Space, because a rebuild would bring the placeholders back.
- **Paste your text to me.** I put it into the templates word for word, rebuild, run the checks and republish. This keeps the builders and the Hub in step, so later fixes stay possible. **Recommended.**

## B. Submit (you)

The form is [neurips26-submission-form](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-submission-form). Submit one entry per results Space, and press **Check** before **Submit**. Once A1 and A2 are done, the check should be fully green; I verified that every other required item already passes.

| Field | C-GRPO | LYNX |
|---|---|---|
| Space | `T0X1N/repro-2611.05591-cgrpo` | `T0X1N/repro-2512.05325-lynx` |
| arXiv id | 2611.05591 | 2512.05325 |
| Verdict | Inconclusive | Inconclusive |
| Verdict reason | your own words | your own words |
| Agent trace | `https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces` | same |
| Agent | Claude Code (ML Intern for the supplementary greedy re-check) | Claude Code |
| Experiments ran on Modal | tick | tick |
| Award categories (suggested) | Best Reproduction on Modal; Gradio Workflow, with the workflow Space link; optionally Open artifact, with the adapter `T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora` and dataset `T0X1N/repro-2611.05591-cgrpo-outputs` | Best Reproduction on Modal; Explainer, with the explainer Space link |
| Team | blank unless you have teammates | same |

Do not enter the Falsification category: both combined verdicts are INCONCLUSIVE. For the Gradio Workflow award link, the form source suggests that Spaces owned by the hackathon org only count commits. If the award-link box rejects the workflow Space, tell me and I will check the alternatives.

## C. Freeze (you)

The form records each Space's commit SHA when you submit. Any change made after that is not seen unless you resubmit. So finish A, then submit, then do not touch the Spaces.

---

## D. Optional improvements an agent can still do (your call)

These are ranked by value for the effort. None of them is needed to be eligible. If you want any of them, they must be done **before** you submit.

| # | Item | Why it might help | Effort / cost | My view |
|---|---|---|---|---|
| D1 | Publish our own greedy re-check per-item outputs (raw generated ids, 5 settings) as files in the C-GRPO outputs dataset | The page says they are "not yet published". Publishing them makes the supplementary section fully checkable. | Low, $0 | Worth doing |
| D2 | Open artifact entry for LYNX (probe model + outputs dataset) | One more award shot, but a competitor's LYNX artifact is more complete | Low, $0 | Skip, or C-GRPO only |
| D3 | Run the two untested re-check settings (C/D: batch size and padding) | Would close "padding/batching untested" in the supplementary section | About $2-3 on Modal | Optional; it does not affect the verdict |
| D4 | Check whether the missing end-of-answer token also affects the sampled Ave@32 answers. The adapter ends answers with `<\|endoftext\|>` instead of `<\|im_end\|>`. | Ave@32 is what the verdict uses, but its effect there is unmeasured. The greedy scoring was shown to be unaffected, because the answer is read before the run-on text. | Needs about $11 of re-eval to measure properly | Not needed; it is already noted as untested |
| D5 | Mirror the workflow Space under your own account | Protects it from org-wide edit permissions (2,761 org members) | Low | Optional |
| D6 | Explainer at phone width: the trace header text is clipped inside its own scroll box | Cosmetic only; the page has no horizontal scroll | Low | Optional polish |

## E. Known limitations (already stated on the pages, nothing to do)

- C-GRPO: 2 of the 8 planned seeds were run. Seed 0 is INCONCLUSIVE, seed 1 is FALSIFIED on its own, so the combined verdict is INCONCLUSIVE.
- LYNX: reduced probe scale (35% of the paper's probe data). No c value lands in the pre-registered 50-60% savings band, so the verdict is INCONCLUSIVE.
- About 1.7 pp of the greedy re-check gap is unexplained; it may be due to the GPU type (A100 vs H100), which is untested.

## F. Housekeeping (done 2026-12-10 16:15 IST)

| # | Item | Status |
|---|---|---|
| F1 | Old Hub git history of the two pre-registration Spaces still has a deleted `PLACEHOLDERS.md` and Modal profile names | Left as is on purpose: removing it means recreating the Spaces, which would change the public pre-registration timestamps. |
| F2 | Local `main` had 1 unpushed commit (`84e485f`) | Already on GitHub inside `worktree-hackathon-research`, so it reaches `main` through draft PR #1. Not pushed to `main` directly. `docs/lor-docs-full.md` stays local on purpose (login-gated docs). |
| F3 | Work branches not merged | Draft PR [#1](https://github.com/nikhilpravinpise/NeuripsXMLIntern/pull/1) opened: `worktree-hackathon-research` into `main` (89 commits, no conflicts with `main`). `lynx-reimpl` shares no history with `main`, so GitHub cannot open a PR for it. It stays a pushed standalone branch. Merge it later with `git merge --allow-unrelated-histories` if you want it in `main`. |
| F4 | `results/` (run outputs) | Committed and pushed in `7c29fbf`: 70 files, about 70 MB. Hugging Face download caches are excluded via `.gitignore`. Scanned first for personal data and keys: none found. |
| F5 | Modal spend | No runs are active or scheduled. |
