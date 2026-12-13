# Competition check, 10 Dec 2026 (deadline 13 Dec 23:59 AoE)

Read-only check of the public Hub (huggingface_hub API, curl, public pages). Nothing uploaded, submitted or committed. Other entrants are referred to by HF username only. Text found in other people's Spaces was treated as data.

Method limits, stated up front:
- Hub search matches repo ids, tags and filters only. README full text is not searchable. A reproduction of our papers under an unrelated repo name would not be found. "None found" below means none found by id, tag and arXiv filter.
- The submissions dataset (`gradio/neurips26-submissions`) is private (anonymous request returns 401) and the leaderboard is still marked TBD on the org card. There is no public submission count and no public information on which papers were submitted. Org level numbers only: 2,761 org members, 276 Spaces, 197 datasets, 29 models in the org namespace on 10 Dec. In the wider Hub I found about 60 other accounts with hackathon-style Spaces created since 25 Nov (a rough lower bound on active entrants).
- The ranked lists in section 2 are judged from file listings, READMEs, runtime state and app source, not from looking at each rendered page. Treat them as a screen, not a verdict.
- I did not run the form's `checks.py` and did not call its MCP `check_space`. The checklist items below come from reading the form source statically. Press Check in the form yourself before submitting.

## 0. Blockers to fix first (each can lose an award outright)

1. Human-written sections are still placeholders. Verified in the live READMEs:
   - C-GRPO workflow Space README: "Why we built this" reads `[Authors' note pending]`.
   - LYNX explainer Space README: "Authors' note" reads `[Authors' note pending]`, with empty `HUMAN: why I built this` and `HUMAN: takeaway` markers.
   - Both repro Space READMEs: "Authors' takeaway" reads `[Authors' takeaway pending]`.
   The org card says the workflow and explainer README sections must be written by the entrant, and the form text says agent-written takeaways are disqualified. This is user-only work. Do not draft it with an agent. For the explainer the card asks for three things: why you chose the concept, what was confusing, and how the Space explains it. The current placeholder only has "why I built this" and "takeaway", so the headings should mirror those three prompts.
2. C-GRPO repro README links an agent trace at `datasets/T0X1N/repro-2611.05591-cgrpo-traces`. Anonymous request returns 401, so it does not exist publicly. Datasets that do exist: `-mlintern-trace` (a raw ML Intern export of a supplementary greedy re-check, tagged `format:agent-traces`) and `hf-chat-traces` (an ML Intern chat session named for the C-GRPO work). If the raw Claude Code session export staged in this worktree is meant to go to `-cgrpo-traces`, it has not been uploaded yet. Upload it and re-check the link, or repoint the README.
3. LYNX repro README links no agent trace at all (no hit for "agent trace", "mlintern" or "hf-chat"). No Hub dataset for the LYNX session was found under the account. The form requires a public trace dataset for every submitted Space, so this is a required-item failure as things stand.
4. The form records the Space commit SHA at submission and judges look at the Space as of the last submission. Any README, link or tag fix made after pressing Submit needs a resubmit, or it is not seen. Do all fixes first, then submit, then do not touch the Spaces.

## 1. Other reproductions of our two papers

### C-GRPO (2611.05591)
Nothing found. Search by `2611.05591`, `C-GRPO`, `CGRPO`, `conformal GRPO` over Spaces, datasets and models, and the `arxiv:2611.05591` filter, return only our own repos (our repro Space, our Gradio Workflow in the org namespace, and our datasets and adapter). Name collisions that are NOT reproductions: `KAICLIFE/CGRPO-*` (created Dec 2025, a vision-language model, unrelated), `dipta007/GanitLLM-*_CGRPO` (a different method, predates the paper), assorted GRPO fine-tunes. Also, no org-namespace Space or dataset mentions 2611.05591 other than ours.

Reading: no visible competitor on this paper. Risk is only that someone submitted without a findable repo name.

### LYNX (2512.05325)
One real competitor, plus one non-competitor.

`kimteyley` (one account, a 5-paper portfolio; Modal heavy):
- Repro Space `kimteyley/neurips26-lynx-2512-05325-repro`, last modified 9 Dec. Verdict VERIFIED. DeepSeek-R1-Distill-Qwen-1.5B, all 1,319 GSM8K problems, T=0, 13k cap, pinned upstream commit, probe trained on 2,800 MATH rollouts (25,977 train cue events), split-conformal calibration. 7x H100 for the MATH stage plus 4x H100 for GSM8K, 1,685 s wall clock, about $7.37, 100 percent Modal. One command: `modal run run_on_modal.py --mode full`. Has `results.json`, Dockerfile, requirements, 4 Modal logs including 3 failed or interrupted runs.
- Numbers vs paper (their results table): vanilla CoT 73.54 percent at 3,804.9 tokens (paper 75.97 at 1,751). LYNX c=0.90: 70.20 percent at 773.6 tokens (paper 78.70 at 792). LYNX c=0.95: 75.51 at 1,061.9. c=0.98: 78.24 at 1,850.6. DEER tau=0.95: 65.50 at 664.4 (paper 69.14 at 716). Their `results.json` sets tolerance 3.0 and verdict "verified". At the claim's own operating point (c=0.90) their accuracy is 8.5 pp below the paper's, outside their own stated tolerance; the verified call rests on moving to c=0.95 or 0.98. That is a methodology difference worth knowing, not something to attack.
- Independent corroboration of our main finding: their vanilla CoT mean is 3,804.9 tokens, ours is 3,764.82, the paper's is 1,751. Two independent runs land at about 2.1x the paper's baseline length.
- Build entries: `gr.Workflow` Space `kimteyley/neurips26-lynx-2512-05325-workflow` (3 lanes, vanilla vs LYNX vs DEER on the same 1,319 saved trajectories, c and tau selectable; a replay of saved data, no live model; Space is SLEEPING; README "why" section present), and open-artifact dataset `kimteyley/neurips26-lynx-2512-05325-open-artifact` (portable probe weights in safetensors plus pickle, conformal thresholds, 1,319-row cue parquet, a small `lynx-exit` package with a `StoppingCriteria`, `uv.lock`, a test file). They did not enter an Explainer for LYNX.
- Agent trace: a shared 5-paper dataset `kimteyley/neurips26-mlintern-repro-agent-traces` containing a scrubbed orchestrator transcript, an event index and all run logs. It describes the agents as a multi-model council plus a coding agent, not ML Intern. It is a scrubbed or indexed transcript rather than a raw session file, which the card's "strongly recommended" list says not to do (advice only, not required).
- Also in the portfolio: two other Modal reproductions (FlashBoB, FuseLSE) explicitly aimed at Best Reproduction on Modal, a falsification entry, and an RL environment with a trained model.

`farukakgul/LYNX` (model repo, Dec 2025): the paper's own page with the PDF. Not a reproduction.
Name collisions: `Firemedic15/repro-rt-lynx-*` (a different paper), the Patronus Lynx hallucination models (a different "Lynx"), many unrelated.

### Where the two LYNX entries differ
| | ours (T0X1N) | kimteyley |
|---|---|---|
| Verdict | INCONCLUSIVE (pre-registered rule 1, no matched c*) | VERIFIED |
| Probe scale | 35 percent of paper probe data, 1x A100-80GB, about 115 GPU-min for verdict stages | 2,800 MATH rollouts, 11 H100s, about 6,716 GPU-s |
| At c=0.90 | 77.94 percent, 817.95 tokens (paper 78.70, 792.24) | 70.20 percent, 773.6 tokens |
| CoT mean tokens | 3,764.82 | 3,804.9 |
| DEER arm | 76.80 percent cap-matched (paper 69.14) | 59.67 and 65.50 percent |
| Build entries | Explainer | Workflow, Open artifact |
| Re-run | multi-stage Modal commands, `run.sh` defaults to a dry-run plan | one `modal run` command, about $7 |

Note on the claim card: it says LYNX is falsified if, at savings similar to DEER, it is not clearly more accurate than DEER (gap under about 3 pp) or falls clearly below full CoT. Our measured LYNX minus DEER is +1.14 pp [-1.21, 3.41] against our cap-matched DEER, which a reader could map onto that card rule. Our README should say in one sentence how the pre-registered rule relates to the card's rule, so a judge reading the card does not think we missed it.

## 2. Strongest entries by category

Method: org and outside Spaces created since 25 Nov, filtered by tags and names, screened on app source, README content, runtime state and size. Likes are near zero across the board (the most liked hackathon-style Space in the org has 2), so Community choice will be decided by very small numbers.

### Gradio Workflow, top 5
1. `Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber` (the card's own example). Runs two lanes on the same noisy video with and without the paper's speech enhancement model, then chains transcription, translation and voice cloning. README has a canvas screenshot, a "Why I built this" section and a pipeline description. Connects the paper's model to other models to make something new, which is exactly the card's second option. RUNNING.
2. `Lonelyguyse1/neurips26-workflow-qsurv-lab`. Both models (the paper's and its baseline) are fitted live on CPU while you watch; choose a distribution or upload your own CSV; three subgraphs; canvas screenshot; own-words "Why this workflow". Linked to a verified reproduction Space.
3. `Neurips-2026-MLIntern-Repro/tgpo-matched-replay-workflow`. Shared evaluator start state, then a frozen TGPO checkpoint and a separately implemented STL-MPC controller both run live, same verifier, downloadable HTML and JSON report. Entrant-written Q&A in the README.
4. `Neurips-2026-MLIntern-Repro/trajeval-workflow-graph-2606-17541`. A live mini arena: open models play three tasks, an LLM writes a checklist, three judge models mark milestones, then the paper's preference measures are computed. Applies the paper to something new. About 500 lines of app code.
5. `Neurips-2026-MLIntern-Repro/workflow-2602.23201-gnm` (and the ICRL transformer workflow `neurips26-workflow-app-icrl-2605.05755` as a close alternative). The GNM one puts the paper's method, the paper's baseline and a third baseline the paper does not test side by side on the same input. The ICRL one has an epsilon control that moves the transformer away from the classical update live. Honourable mentions: `Papajams/audit-workflow-live` (ZeroGPU, live recompute and a public API endpoint), `Neurips-2026-MLIntern-Repro/neurips26-workflow-2610.23917` (reruns the 1,000-replication protocol inside the graph).

Where ours stands: `neurips26-workflow-cgrpo-2611.05591` is RUNNING on cpu-basic, has a clean node table, 16 files, the only app in this set with a pytest suite, a Playwright QA script, pinned requirements and a no-overlap canvas layout. It is a pure replay: its own README says "No live generation: the Space never calls a model". The rubric says judges look mostly at creativity and design of the pipeline. The top entries compute something live or connect a second model. The `kimteyley` LYNX workflow is also a replay, so on the LYNX side the field is not stronger than ours on this axis; on the C-GRPO side nobody competes.

What they do that we do not (actionable):
- Something the visitor can change that recomputes live. Cheap version for C-GRPO: let the visitor set alpha or the calibration quantile and recompute the conformal set sizes and the stopping k over the 32 saved eval samples per item, in the node, with no model call. The data is already in the replay.
- A second lane the paper does not test (GNM, QSurv). For C-GRPO this could be a fixed-G=8 or G=16 static arm if those outputs exist, or an oracle-k line showing what a perfect budget would have used.
- A canvas screenshot in the README (video-dubber, QSurv, ICRL all have one).
- Stale text: our README still says "One training seed" under "What this does not show" while the same README documents two seeds. Fix it.

### Explainer, top 5
1. `Neurips-2026-MLIntern-Repro/neurips26-explainer-razer` (the card's example). One scene, a pill that switches four views, README structured as why I chose this, then how the page explains it, with a numbered walk-through. 3 files, 25 KB.
2. `Neurips-2026-MLIntern-Repro/neurips26-explainer-judge-leans`, one of a five-film series by `kshitijthakkar` (also `whole-walk`, `near-misses`, `write-the-margin`, `narrower-not-nearer`). Each has a README screenshot, a numbered "What you do, step by step", the idea in one sentence, and links to its reproduction logbook and agent trace. The most consistently packaged set in the field. Heavy data (up to 30 MB per Space) may hurt load time on one screen.
3. `Neurips-2026-MLIntern-Repro/tgpo-stl-explainer`. One slider moves an arrival time across a boundary and the truth value flips, which is a single idea made tactile. README answers the card's questions in the entrant's own words under matching headings.
4. `Neurips-2026-MLIntern-Repro/PRISM-Face-Privacy-Explainer`. Heaviest build in the field (an 800 KB page, 100+ interactive elements), clear "Why I built this" in first person, 1 like.
5. `esab/gmsc-kernelshap-explainer`. A visual essay with a "why I chose this" that explains the confusion and the colleague objection that drove the reproduction; headline stat in the README. Honourable mentions: `neurips26-explainer-thinking-tokens-safety-2606-25013` (a game plus 128 real examples), `Akshaymp/*` (five explainers created in the same minute, template-like), `kimteyley/neurips26-lotteries-2605-20069-explainer`.

Where ours stands: `T0X1N/neurips26-explainer-lynx-2512.05325` is a static page with a clear single-screen concept (cue pills on a trace, a confidence slider, the conformal threshold distribution, a "what this does not promise" box). Honest labelling of scale is better than most. It has no screenshot in the README, no numbered "what you do" list, and the required entrant-written section is a placeholder. Nobody else has entered an Explainer for LYNX, so the competition is against the whole category, not against the paper.

What they do that we do not:
- A README screenshot and a numbered step list (razer, the `kshitijthakkar` series, QSurv).
- A README section whose headings match the card's three prompts (why this concept, what was confusing, how the Space explains it).
- Links from the explainer to its reproduction Space and agent trace (the series does this).
- Check the page fits one screen at laptop size and loads fast (`data.json` is 91 KB, fine).

### Best Reproduction on Modal, top 5 (screened from file listings and README metadata)
1. `kimteyley/*` Modal set (LYNX, FlashBoB, FuseLSE, SALD): one-command `modal run ... --mode full`, Dockerfile, `results.json`, wall clock and dollar cost stated, failed and interrupted runs kept as logs, multi-GPU sweeps (up to 5 GPU types). The most "clean, complete and easy to re-run" set. Entering the same account in the category several times.
2. `Neurips-2026-MLIntern-Repro/trajeval-2606-17541-repro`: Modal app, about $90 of Modal usage stated, `results.json`, `uv.lock`, 28 logs, VERIFIED.
3. `Neurips-2026-MLIntern-Repro/JohnnyGeorge-2606.23993-repro` (mirrored at `JohnnyGeorge/neurips26-2606.23993-repro`): 155 files, 53 logs showing smoke failed, smoke success, then full success, `reproduce.py`, `uv.lock`.
4. `Neurips-2026-MLIntern-Repro/mindalign-2605-24523-modal-repro`: `modal_repro.py`, `requirements.lock`, `results.json`, 70-run second wave and a four-backbone first wave, about $16.
5. `Papajams/repro-2605.31494-corp` and siblings (`-vrpo`, `-tftv`): Modal runtime evidence JSON files and dollar costs per reproduction. Close: `kushagragupta1998/neurips26-repro-2606.10406` (a Modal billing JSON committed with the claim folders).

Where ours stands: C-GRPO (about $83, 17.6 H100-hours, two seeds with different workspaces) and LYNX (about 115 A100 GPU-minutes) are both Modal, with a ledger, a pre-registered verdict rule, patched upstream pinned, failed runs indexed, lockfile, tests. That rigour is stronger than most. What we lack is "easy to re-run": `run.sh` defaults to a free dry-run plan and prints the Modal commands; it does not run the pipeline. The C-GRPO run spans several stages across two Modal workspaces.

What they do that we do not:
- One command that runs the whole reproduction (kimteyley).
- A stated wall clock next to the dollar figure in the first screen of the README.
- A "re-run in N minutes for $X" line at the top.

## 3. Submission form and counts

- `Neurips-2026-MLIntern-Repro/neurips26-submission-form` is RUNNING (cpu-basic), last modified 9 Dec. Source is public. Submissions are stored one JSON file per Space in a private dataset, so there is no public count and no public record for our two papers.
- What the form requires (from `README.md` and `checks.py` in the Space): public Space; paper on the 2,075-paper claim list; a code file other than `app.py`; environment file; a results table in the README with the paper's number next to yours (a results file alone is only a warning); logs in the Space or in a dataset it links; a verdict plus reason; a public agent-trace dataset; secret and key scan; falsification script path if falsified. Advice only: `results.json`, a lockfile or Dockerfile, raw trace format, RL environment extras. Our two repro Spaces appear to have the code, environment, results tables, logs and `results.json`; the open items are the trace links (section 0) and the placeholders.
- Rules enforced on save: one Space per paper per person; at most 5 papers per person; at least one award category; team of up to 5; the deadline is enforced server side (`2026-12-14T11:59:59Z`).
- Who can submit a Space: its owner, a committer, or an org member, except that for Spaces owned by the hackathon org itself only commits count. Our Gradio Workflow lives in the hackathon org namespace. Submitting it as an award link should be fine since it is a build entry rather than the repro Space, but check that the form's award-link box accepts it. Also be aware that Spaces under that org namespace are exposed to the org's 2,761 members' permissions; consider whether to mirror it under our own account as well.

## 4. Threats to our entries

1. Best Reproduction on Modal (both papers): `kimteyley` is the main threat, with several Modal reproductions submitted into one category. Mitigation is a visible one-command run and an easy-to-scan cost and time line.
2. LYNX Open artifact: `kimteyley` ships a more complete artifact (portable weights, parquet, a package with a `StoppingCriteria`, tests, `uv.lock`) than our probe model plus outputs dataset. If we enter Open artifact for LYNX we would be second.
3. LYNX workflow: not our entry, no direct conflict.
4. Community choice: unclear; likes are rare and one account with many entries can dominate. Unknowable from public data.
5. Our own gaps in section 0 (placeholders, broken or missing trace links) are bigger risks than any competitor.
6. Falsification category: not available to us as the headline. Org card: a falsification entry is a reproduction with a falsified verdict plus the script and the kind of problem. C-GRPO is INCONCLUSIVE over two seeds and LYNX is INCONCLUSIVE. Do not enter either as Falsification unless the verdict changes. (Seed 1 of C-GRPO alone is FALSIFIED, but the combined verdict is what is on the page.)

## 5. Gaps to close before Dec 12, ranked by impact over effort

| # | Gap | Impact | Effort | Note |
|---|---|---|---|---|
| 1 | Entrant-written sections (4 placeholders: 2 takeaways, workflow why, explainer why/confusing/how) | Disqualifying | Low (user only) | No agent drafting. Explainer headings should mirror the card's three prompts. |
| 2 | Fix C-GRPO trace link (401) and add a LYNX trace link | Required item | Low | Upload the raw sessions, tag `format:agent-traces`, link from both READMEs. |
| 3 | Tags: all three Spaces we own show only `static` or `gradio` and `region:us`; the `arxiv:` filter does not find any of them. Add `neurips-2026`, `arxiv:2611.05591` or `arxiv:2512.05325`, `reproducibility`, `modal`, plus `explainer` or `gradio-workflow`. The C-GRPO adapter and outputs dataset also lack the `arxiv:` tag (the LYNX probe model and outputs dataset have it). | Findability and open-dataset pipeline | Low | |
| 4 | Cite `kimteyley`'s independent CoT length (3,804.9 tokens) in our LYNX README as corroboration, and add the one-sentence mapping from the pre-registered rule to the claim card's rule | Credibility | Low | Neutral wording, username only. |
| 5 | Open artifact as a fifth category (the C-GRPO LoRA adapters and outputs dataset, the LYNX probe model and outputs dataset already exist) | Another award shot, at low cost | Low | Each card must explain the artifact. The C-GRPO LoRA card does; check the LYNX one. LYNX will rank behind the rival's artifact. |
| 6 | Single-command full run for Modal ("easy to re-run") with wall clock and cost at the top of each README | Best Reproduction on Modal | Medium | A `run.sh full` target that chains the stages, keeping the dry run as default. |
| 7 | Workflow: one live, visitor-controlled recompute (alpha or qhat over the saved samples), screenshot in README, fix the "one training seed" text | Workflow creativity score | Medium | No model call needed. |
| 8 | Explainer: README screenshot, numbered "what you do" list, links to the repro Space and trace | Explainer UX score | Low | |
| 9 | Mirror the workflow Space outside the hackathon org namespace | Permissions and edit risk | Low | Optional; check the form's behaviour first. |
| 10 | Final pass: after every fix, re-read each README top to bottom, then submit once, then freeze | Avoid stale SHA | Low | See section 0, item 4. |

## 6. Rules possibly missed

- Open artifact is a fifth build category; you may enter as many as you like. Each build entry must build on a paper you reproduced.
- No build entry means no award, including Best Reproduction on Modal and Community choice. The Modal award additionally needs the "experiments ran on Modal" tick in the form.
- The takeaway in the form must be in the entrant's own words. Clearly agent-written answers are disqualified.
- Workflow entries need a public `gr.Workflow` Space with pinned requirements and a README section written by you. Explainers must be a public single-page Space (Gradio or static HTML) that fits on about one screen.
- Teams of up to 5, one person submits and lists teammates; the 5-paper limit applies to each member; one Space per paper per person.
- The card's agent-trace guidance: raw session file in the Session Traces Format, tagged `format:agent-traces`; removing keys and personal data is fine, summarising or rewriting is not. Claude Code sessions are the `~/.claude/projects/<project>/<session-id>.jsonl` files.
- The form flags keys, tokens, emails and home folder paths in the Space text. Scrub the logs and READMEs of `/Users/<name>/` paths and email addresses before the final push.
- Judging: numbers are re-run by the organisers and compared with the paper; figures are scored by a rubric, AI judges first and then people. Full judging criteria are still TBD on the card, as is the leaderboard.
- Be honest about scale. Our LYNX reduced probe scale and the C-GRPO seed count are already stated; keep it that way.
- Winners are announced in late December. Changes after the deadline do not count.
