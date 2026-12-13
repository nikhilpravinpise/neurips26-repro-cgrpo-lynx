# 00 - Master index and winning strategy: NeurIPS 2026 ML Intern Repro hackathon

Research snapshot: 2026-12-05 (about 13:15 IST, the same snapshot time as [01](01-overview-rules-timeline-prizes.md)). Lead strategist document. It reads every file in `docs/` (01 to 07) and the org card (`sources/org-card-plaintext.md`, v20 of 4 Dec 2026). Where a doc contradicts the org card, the org card wins.

Conventions: `[INFERRED]` = my inference from the sources. `[UNVERIFIED]` = not checked against a primary source. Every fact cites a doc, the org card, or a URL.

**Team decision (updated by this document)**
- Paper 1 stays: **2611.05591 C-GRPO** (Conformal Group Relative Policy Optimization). No competing reproduction found anywhere on the Hub. Code: [AryaFayyazi/CGRPO](https://github.com/AryaFayyazi/CGRPO) (MIT per [06](06-paper-targets-and-opportunities.md)). Its single-seed 2.4-point gain means we must run at least 3 seeds per arm.
- Paper 2 is replaced. **2604.06377 Master Key Hypothesis is dropped**: two outside-the-org teams already reproduced it ([mevlanayalcin/masterkey-2604-06377-audit](https://huggingface.co/spaces/mevlanayalcin/masterkey-2604-06377-audit), VERIFIED, 232 A100 arms; [henesduran/master-key-repro](https://huggingface.co/spaces/henesduran/master-key-repro), VERIFIED on Qwen1.5 and FALSIFIED on Qwen2.5). See [04](04-competitors-datasets-models-buckets-blogs.md) section 3b.
- **New Paper 2 = 2512.05325 LYNX: Learning Dynamic Exits for Confidence-Controlled Reasoning** (section 5.2 explains the choice). Backup: 2605.23200 AMS-KV. Third backup: 2610.28393 CopyGen.

---

## 0. FINAL STATUS (Dec 5, 16:30 IST) - read this first

This section is the last research round. It overrides anything older in this file or in docs 01-07.

**Reading order:** this section, then [10](10-final-logistics-and-submission.md) (how we submit), [08](08-repro-dossier-cgrpo.md) (C-GRPO recipe), [09](09-repro-dossier-lynx.md) (LYNX recipe), then sections 5.6-5.10 below (day plan, QA, cut lines). Docs 01-07 are background.

**Pair is frozen:** C-GRPO (2611.05591) + LYNX (2512.05325). Re-checked Dec 5 against every Hub repo tagged `arxiv:<id>` and every Space tagged `neurips-2026-repro`: no reproduction of either. The only `arxiv:2512.05325` hits are the authors' own card (`farukakgul/LYNX`, PDF only) and two unrelated GGUF models. Re-check on Dec 11.

**Team:** one person, no teammates, with 3 accounts holding about **$350 of Modal** in total (plus Lor, Maritime and HF credits). Each Modal credit sits in one account, so run each paper's jobs from a single Modal workspace and note it in the README.

**Budget, corrected** (Modal prices from modal.com/pricing on Dec 5: H100 about $4.29/h, A100-80GB about $2.69/h):

| Item | Estimate | Source |
|---|---|---|
| C-GRPO seed 0, both arms (C-GRPO + static G=32) | about $67 | [08](08-repro-dossier-cgrpo.md) |
| C-GRPO 3 seeds, both arms, with smoke tests and eval | about $240-260 | [08](08-repro-dossier-cgrpo.md) |
| LYNX full reproduction on 1x A100-80GB (12-18 GPU-h) | about $32-48 | [09](09-repro-dossier-lynx.md) |
| **Core plan** (C-GRPO seed 0 + LYNX) | **about $100-115** | |
| Extra C-GRPO seeds | the remaining ~$235, used one seed at a time, only if the seed-0 result is near a verdict threshold | |

Correction: doc 07 says "3 seeds of C-GRPO is about $200". That figure is for both arms. The C-GRPO arm alone is about $49 and the G=32 arm about $151 ([08](08-repro-dossier-cgrpo.md)).

**Resolved in the final round**
- Modal `gpu="H100"` may run on an H200 at the same price (Modal docs, modal.com/docs/guide/gpu). Use **`gpu="H100!"`** so our GPU-hours compare with the paper's H100-hours.
- C-GRPO: the paper's Table 7 and Table 2 numbers match the claim card. The code is **MIT** at commit `dd4af76`, which matches the card's pin. LoRA settings, lr, KL and recalibration interval match the paper ([08](08-repro-dossier-cgrpo.md)).
- LYNX: the paper's Table 2 numbers match the card. There is **no LICENSE on GitHub**, so re-implement the probe and calibration from the paper. The DEER baseline is MIT and can be run as-is ([09](09-repro-dossier-lynx.md)).
- Org card is unchanged since v20 (Dec 4): the live copy is byte-identical to `sources/org-card-verbatim.md` ([10](10-final-logistics-and-submission.md)).
- Trace datasets exported from HuggingChat / ML Intern are created **private**. Make them public before submitting and check from a logged-out browser ([10](10-final-logistics-and-submission.md)).

**Code vs paper mismatches we must handle (these become "honest scale" notes or falsification material)**
- C-GRPO: the paper's pass@1 is the average of 32 samples at T=1, but `eval_pareto.py` reports greedy decoding. Report the paper's metric. The code defaults (qwen2.5-3b, K grid, 4,000/400 train/cal split, 100-step REPRODUCTION.md, a 0.1 partial-credit reward) differ from the paper, so pin every flag to the paper's values ([08](08-repro-dossier-cgrpo.md) section 2).
- C-GRPO statistics: with a standard error of about 3 points, the 2.4-point accuracy gain cannot be separated from zero at 3 seeds. Expect "inconclusive" on accuracy, and "verified" or "falsified" on the rollout reduction (k-bar of 10.4 vs 32). The pre-registered rule is in [08](08-repro-dossier-cgrpo.md).
- LYNX: the code's exit rule (exit only when the set is exactly {1}) is stricter than the paper's. The calibration is class-conditional in the code but uses correct cues only in the paper. The activation is GELU in the paper and ReLU in the code. Temperature, max length and layer indices also differ. The **DEER baseline is reported below DEER's own published numbers**, which is our strongest falsification route ([09](09-repro-dossier-lynx.md) section 3.7).

**Still open (ask on Discord, or watch the org page)**
1. The submission form Space is not published yet (it was due Dec 5), and the leaderboard is "TBD". Its exact checks are unknown beyond the org card's list.
2. Whether two members may each submit a separate build entry on the same paper (team rules: [10](10-final-logistics-and-submission.md)).
3. Community choice mechanics: likes are the working assumption, not confirmed.
4. Harbor / OpenEnv exact schema for the RL environment (copy the org example `neurips26-rl-env-faq-2601.20251`).
5. LYNX license: email or open an issue with the authors. Until they reply, re-implement and do not publish their code.

---

## 1. Hackathon at a glance

Source for every row: the org card, [https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README) (v20), unless a different source is given.

| Item | Fact | Source |
|---|---|---|
| What | "Reproduce with ML Intern: NeurIPS 2026 papers". Pick a NeurIPS 2026 paper, reproduce its central claim, then enter at least one of five build categories. | org card |
| Who runs it | Gradio and Hugging Face (hosts). Main sponsor Modal. Sponsors Maritime and Mirendil (Lor). Organizer handles `@ysharma`, `@abidlabs`, `@nielsr` seen in the repo commits. | [01](01-overview-rules-timeline-prizes.md) section 1 |
| Registration | Opened Nov 13 (00:00 GMT). **Closed Nov 29.** No new registrations. | org card timeline |
| Hackathon window | Nov 30 to Dec 13, 2026 ("live now"). | org card |
| Submission form | "Opens Dec 5". At snapshot it was not yet linked; `papers` Space is live. | org card step 4; [01](01-overview-rules-timeline-prizes.md) section 7 |
| **Deadline (exact)** | **Dec 13, 2026, 23:59 Anywhere on Earth (AoE, UTC-12)** = Dec 14, 11:59 UTC = **Dec 14, 17:29 IST** (Monday afternoon in India). | org card; [01](01-overview-rules-timeline-prizes.md) section 10 |
| Time left (from 2026-12-05 13:15 IST) | About **9 days 4 hours** to the deadline. Dec 5 is a Saturday and Dec 13 a Sunday, so plan to freeze on Dec 12. | computed `[INFERRED]` weekday |
| Edits | Unlimited until the deadline. "We judge your Space as it was at your last submission." | org card |
| Paper limit | Up to 5 papers per person, all from the claim list. Applies to each team member. | org card |
| Team | Solo, or a team of up to 5. One person submits each Space and lists teammates. All members must register and join the org; list all HF usernames in the README. | org card; [01](01-overview-rules-timeline-prizes.md) section 5 |
| Claim list | Papers Space: "2,075 NeurIPS 2026 papers ... each with its claim". Local copy: 1,747 main cards + 325 extra + 3 hand-written entries. | [01](01-overview-rules-timeline-prizes.md) section 4; [06](06-paper-targets-and-opportunities.md) section 1.1 |
| Entry rule | "No build entry, no award." A reproduction alone cannot win, including Best Reproduction on Modal and Community choice. | org card |
| Build categories | RL environment, Workflow app, Explainer, Falsification, Open artifact (enter as many as you like; each must build on a paper you reproduced). | org card |
| Verdict vocabulary | verified / falsified / inconclusive. | org card |
| Per-Space items | Code (one end-to-end script), Environment (pinned), Results (paper number and yours), Logs (all runs, failed too), Verdict (+reason), Agent trace (Hub dataset). | org card "What to submit" |
| Form fields | arXiv ID and Space, verdict, **main takeaway written by you**, agent used, "experiments ran on Modal" tick, agent-trace link, award categories with links, teammates. Also an MCP server for agents. | org card |
| Public rule | Everything public on the Hub: code, environment, results, logs, agent trace. Scrub PII, tokens, keys. Form flags keys, tokens, emails, home folders. | org card |
| Human-written text | Takeaway, and the "why I built this" README section for workflow and explainer, must be written by a human. Agent-written takeaways are disqualified. | org card |
| Honest scale | "If you trained for fewer steps or used less data than the paper, say so." | org card |
| Falsification proof | Script showing the problem and the defect type (paper error, official-code bug, etc.). | org card |
| Credits (per eligible participant) | Modal **$100** (first 1,000; card on file needed). Lor (Mirendil) **$200** (first 500), then $100 (next 1,000); 1 month; no card. Maritime **$50** LLM (first 1,000; 1 year). Hugging Face **$20** (first 1,000), then $10; coupon. Up to $370 combined. Emailed from Nov 30. | org card; [01](01-overview-rules-timeline-prizes.md) section 11 |
| Office hours (already held) | Modal: Dec 2, 9am PT ([video](https://www.youtube.com/live/xIISDN1iFe8)). Mirendil: Dec 3, 10am PT ([video](https://www.youtube.com/live/2Dn7iRX1S5U)). | [01](01-overview-rules-timeline-prizes.md) section 12 |
| Discord | [discord.gg/PPKUsJ9s9J](https://discord.gg/PPKUsJ9s9J), forum `#neurips2026-ml-intern-repro-hackathon`. | [01](01-overview-rules-timeline-prizes.md) section 13 |
| Results | "Late December" (org card). After: all submissions, traces and verdicts go to open Hub datasets. | org card |
| Sponsor compute tools | HF Jobs, Buckets (WIP storage), Trackio, Inference Providers (ML Intern is "the main focus" but any agent is allowed). | [02](02-tooling-ml-intern-sponsors-compute.md) |

### 1.1 Awards

| Award | Prize | Judged by | Entry requirement (org card "What each entry needs") | Our target |
|---|---|---|---|---|
| Best Reproduction on Modal | **$5,000 Modal** | Modal team | Tick "The experiments ran on Modal" + at least one build entry. Judged on "clean, complete and easy to re-run". Office hours: "most science per fixed GPU budget", Spindle or autoscaling. | **Paper 1 (C-GRPO)** primary |
| Best RL environment | $1,000 LLM credits, Maritime (1 year) | Maritime team | Harbor or OpenEnv **public Hub dataset** tagged `rl-environment` + `harbor` or `openenv` (prompt, Dockerfile, verifier) **and** a public Hub model post-trained on it, with base vs trained reward on held-out tasks and a reward-hacking check. | Paper 1, **stretch** |
| Best workflow app | $1,000 Modal | Organizers, judged separately (org card: "creativity and design of the pipeline, less at the UI"; judges not named) | Public `gr.Workflow` Space, pinned requirements, side by side with earlier work on the same input or chained with another model; human "why" section. | Paper 1 (C-GRPO vs static GRPO vs base) |
| Best explainer | $1,000 Modal | Organizers (UX, how well it explains) | Public single-page interactive Space (Gradio or static) of about one screen; a concept the author found confusing; human README section. | Paper 2 (LYNX) |
| Best falsification | $1,000 Lor credits | Mirendil team | Falsified verdict + script showing the problem + defect type. Judges want a finding "that changes the reader's scientific takeaway" (office hours). | Paper 2 (LYNX), only if the test truly falsifies |
| Open artifact | $1,000 Modal | Organizers | Public Hub model, dataset or tool from the reproduction, with a card. | Both (LoRA, probe, rollout datasets) |
| Community choice | $1,000 Modal | Community likes (Modal office hours: "maximum community likes") | Automatic for anyone with a reproduction and at least one build entry. | Both, by promotion |

Judging: numbers are re-run and compared to the paper. Figures are "scored with a rubric, by AI judges and then by people" (rubric "TBD"). Full criteria "TBD". Each category is judged on what its entry needs (org card). Prize total: $5,000 + 4 x $1,000 (Modal) + $1,000 (Maritime) + $1,000 (Lor) = $11,000.

---

## 2. Index of the docs

| File | What it covers | Key facts | Status after this review |
|---|---|---|---|
| [00-README-winning-strategy.md](00-README-winning-strategy.md) | This file: index, contradictions, landscape, plan | Pair decision, deadlines, plan | Current |
| [01-overview-rules-timeline-prizes.md](01-overview-rules-timeline-prizes.md) | Rules, timeline, prizes, verbatim org card (section 15), submission checklist (section 14) | Deadline math, judges, credits, office-hour facts | Current, authoritative for rules |
| [02-tooling-ml-intern-sponsors-compute.md](02-tooling-ml-intern-sponsors-compute.md) | ML Intern internals, `hf` CLI, HF Jobs, Buckets, Trackio, Inference Providers, Modal, Maritime, Lor | GPU prices, trace privacy gotcha, Modal billing gotchas | Current; prices still need re-check (section 6 below) |
| [03-competitors-spaces.md](03-competitors-spaces.md) | All 110 org Spaces, ranked competitors, paper-to-Space map | Verdict map, outside-org Spaces | Current; its "unclaimed" C-GRPO finding holds |
| [04-competitors-datasets-models-buckets-blogs.md](04-competitors-datasets-models-buckets-blogs.md) | 80 datasets, 14 models, 20 buckets, blog, traces | Master Key outside-org artifacts, RL-env checkpoints | Current; its "Master Key taken" finding is the reason for the swap |
| [05-past-hackathons-winners-judging-patterns.md](05-past-hackathons-winners-judging-patterns.md) | Gradio/HF hackathons 2025-2026, ICML 2026 reproductions | Judging patterns, falsification awards, late announcements | Current |
| [06-paper-targets-and-opportunities.md](06-paper-targets-and-opportunities.md) | Competition coverage of the claim list; C-GRPO and Master Key sanity checks; 10 LLM backups | Org-taken paper list; backup ranks | Partly superseded: Master Key verdict now "drop" |
| [07-llm-two-paper-selection.md](07-llm-two-paper-selection.md) | Earlier LLM pair (C-GRPO + Master Key), reproduction plans, backup pairs | C-GRPO plan (Modal commands, costs) | Partly superseded: Paper 2 replaced by LYNX; its "0 competition" line for Master Key is out of date |
| [08-repro-dossier-cgrpo.md](08-repro-dossier-cgrpo.md) | C-GRPO: method, verified numbers, code walkthrough and mismatches, Modal recipe, seed and budget plan, verdict rule, build entries | Metric conflict (Ave@32 vs greedy), `H100!`, ~$67 per seed for both arms | Final round, current |
| [09-repro-dossier-lynx.md](09-repro-dossier-lynx.md) | LYNX: method, verified numbers, code walkthrough and 9 mismatches, license, single-GPU recipe, 10 falsification routes, build entries | No LICENSE, so re-implement; DEER fairness | Final round, current |
| [10-final-logistics-and-submission.md](10-final-logistics-and-submission.md) | Live org card diff, submission form status, team rules, trace privacy, prices, Lor, how a 3-person team submits 2 papers | Form not yet live; traces default private | Final round, current |
| [sources/org-card-plaintext.md](sources/org-card-plaintext.md) | Plain-text org card v20 (ground truth) | Rules | Ground truth |
| [sources/org-card-verbatim.md](sources/org-card-verbatim.md) | Raw org card HTML | Reference only | Reference |
| [sources/claimlist-llm-candidates.jsonl](sources/claimlist-llm-candidates.jsonl) | 628 pre-filtered LLM claim cards (main series) | Claims, falsification criteria, code links | Source for C-GRPO and LYNX cards |
| [sources/claimlist-llm-candidates-additional-series.jsonl](sources/claimlist-llm-candidates-additional-series.jsonl) | 65 LLM cards from the "additional" series (325-paper extra set); not scored by anyone before this review | Cards without a separate falsification field | Screened in section 5.2 |

---

## 3. Contradictions and open questions, with a resolution path

| # | Issue | Where | Status | How to resolve |
|---|---|---|---|---|
| 1 | Deadline wording: "Dec 13 23:59 AoE" vs "Dec 14" | org card, [01](01-overview-rules-timeline-prizes.md) | **Resolved**: Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST. | Use the AoE time in every plan. |
| 2 | Claim-list size: org card 2,075 vs local 1,747 main cards | [01](01-overview-rules-timeline-prizes.md) s4, [06](06-paper-targets-and-opportunities.md) s1.1 | **Likely resolved** `[INFERRED]`: the 328 gap is exactly the 325 "extra" series cards plus 3 hand-written entries (1,747 + 325 + 3 = 2,075). Doc 06 treated the extra series as missing; it is a separate local file (65 LLM cards are in the additional-series JSONL). | Before picking final IDs, confirm each arXiv ID on the live `papers` Space. Both LYNX and C-GRPO are in the local main series. |
| 3 | Off-list papers: org card says "all from the claim list"; Dec 2 and 3 office hours said outside papers were allowed | org card vs [01](01-overview-rules-timeline-prizes.md) s4 | Open. Following the card. | Pick only from the list. Post a Discord question only if we ever need an off-list paper. |
| 4 | Master Key arm count: 232 (doc 03, verdict VERIFIED) vs 144 (doc 04) | [03](03-competitors-spaces.md) s5, [04](04-competitors-datasets-models-buckets-blogs.md) s3b | **Resolved**: the Space README says 232 A100 arms in total; **144 is the paper-exact subset** (`run_masterkey_exact_paper_gpu.py`). Not needed now that the paper is dropped. | None. |
| 5 | Master Key base models: repo README says Qwen2.5-Math, card says Qwen1.5 | [06](06-paper-targets-and-opportunities.md) s3.2 | Moot (paper dropped). Note: mevlanayalcin uses Qwen1.5-14B to Qwen1.5-7B. | None. |
| 6 | Doc 07 says Master Key has "0 org / 0 Hub" and zero competition | [07](07-llm-two-paper-selection.md) s2.2 | **Superseded**: two outside-org audits exist ([04](04-competitors-datasets-models-buckets-blogs.md) s3b). | Already acted on. |
| 7 | mevlanayalcin's six-paper collection vs the 5-paper limit | [03](03-competitors-spaces.md) s8 | Observation only. The collection title says "portfolio 5 papers" but lists 6 Spaces. | Ask on Discord whether the limit counts Spaces, or check the submission form's validation. Do not rely on it. |
| 8 | Lor credit validity: "1 month" (card) vs "potentially revising" (office hours) | [01](01-overview-rules-timeline-prizes.md) s12 | Open. | Plan as 1 month. Ask in the Mirendil Discord channel. |
| 9 | Can Lor-run experiments count for Best Reproduction on Modal? [02](02-tooling-ml-intern-sponsors-compute.md) s9 says no ("runs executed on Lor cloud GPUs cannot tick 'The experiments ran on Modal'"). The card says only "The experiments ran on Modal". | [02](02-tooling-ml-intern-sponsors-compute.md) s9 gotchas | Not in the official text; treat as "no". | Only run the Modal-award experiments on Modal. |
| 10 | Submission form is "Opens Dec 5" and not linked at snapshot | org card | Open until Dec 5. | Check on Dec 5. Dry-run the form with a dummy Space before Dec 12. |
| 11 | Judging criteria "TBD"; community-choice mechanism undefined (likes? which metric?) | org card; [01](01-overview-rules-timeline-prizes.md) s9 | Open. | Discord question. Plan on likes plus a clean Space. |
| 12 | Trace datasets default to **private** in ML Intern export; must be public at submission. Pushing to an existing public dataset needs confirmation (409 gotcha). | [02](02-tooling-ml-intern-sponsors-compute.md) s1 gotchas | Verified only in the source the doc cites. `[UNVERIFIED]` live behaviour. | Create the trace dataset on Dec 6, check its visibility from a logged-out browser. |
| 13 | Whether a trace from a non-ML-Intern agent (Claude Code, Lor) is acceptable. Discussion #10 asks about a summary for ChatGPT-style tools; no reply. | [01](01-overview-rules-timeline-prizes.md) s6 | Open. | Use the raw JSONL export of the agent we use. Note the agent in the form. |
| 14 | Trackio `space_id` creates a **public** Space by default (doc 01); privacy not confirmed for our workspace. | [01](01-overview-rules-timeline-prizes.md) s6 | `[UNVERIFIED]`. | Set visibility explicitly. |
| 15 | License: LYNX repo has **no LICENSE file** (GitHub API shows `license: null`). AMS-KV is Apache-2.0. C-GRPO is MIT per [06](06-paper-targets-and-opportunities.md) (not re-checked). | GitHub API (this review) | Open. | Do not copy LYNX code into a public Space as-is. Re-implement the probe and conformal steps (short), cite the commit, or ask the authors. Check C-GRPO LICENSE. |
| 16 | Modal H100 "auto-upgrades free to H200 unless H100" | [02](02-tooling-ml-intern-sponsors-compute.md) s7 | `[UNVERIFIED]` (from the doc, not re-checked on Modal's docs). | Request `H100` explicitly and check the billed SKU in the first run. |
| 17 | Modal and HF prices in [02](02-tooling-ml-intern-sponsors-compute.md) and [07](07-llm-two-paper-selection.md) (e.g. H100 $4.29/hr, A100-80GB $2.69/hr) | docs 02 and 07 | Arithmetic checked (per-second x 3600 matches). Source pages not re-fetched here. | Re-check modal.com/pricing before budgeting. |
| 18 | C-GRPO plan internal inconsistencies: (a) calibration size n-cal 200 for C-GRPO vs 40 for G=32; (b) "multi-seed" step 3 mixes 100-step seed 1 with 300-step seed 0; (c) eval on n-eval 400 instead of the full 1,319-item test; (d) token cap 256 (untrained greedy 52.2%) vs 512 (89.5%) changes the regime. | [07](07-llm-two-paper-selection.md) s4 | Open. | Write one pre-registered protocol (section 5.6, Dec 5) with equal calibration handling for both arms, the same step count for all seeds, and the full test set for the final number. Report the 512 setting as a sensitivity check. |
| 19 | Paper 2 pair text in doc 07 (LYNX + AMS-KV as "backup pair 1") | [07](07-llm-two-paper-selection.md) s5 | Consistent with this review. | None. |
| 20 | LYNX "+1.09pp" in doc 07 is a relative change; the paper's "Δ vs base" column is relative percent | [07](07-llm-two-paper-selection.md), paper HTML | **Corrected here**: 76.80 vs 75.97 is +0.83 points absolute (+1.09% relative). | Use absolute points in our write-up. |
| 21 | Compute estimates for C-GRPO (3.8 and 11.7 H100-h) are author-reported, not measured | claim card, [07](07-llm-two-paper-selection.md) | Open. | Smoke-test first and measure $ per run. |
| 22 | Team count and "active teams" cannot be measured from the listing (owner identity is hidden for org repos). | [03](03-competitors-spaces.md) s0, [04](04-competitors-datasets-models-buckets-blogs.md) | Open. | Do not quote a team count. |
| 23 | Doc 04 counts "Modal in 38 org repos" | [02](02-tooling-ml-intern-sponsors-compute.md) s7 | `[UNVERIFIED]` count. | Not needed for decisions. |

---

## 4. Competitive landscape (as of 2026-12-05)

### 4.1 Size and shape

- Org: **110 Spaces** (55 static, 49 gradio, 6 docker per [01](01-overview-rules-timeline-prizes.md) s7), **80 datasets**, **14 models**, **20 buckets** (all public, [04](04-competitors-datasets-models-buckets-blogs.md) s8). Organizers say more than 2,500 members (Dec 2 office hours).
- Verdicts exist for about 64 Spaces; about 14 are stubs (README under 300 characters, mostly Trackio stubs). Source: [03](03-competitors-spaces.md) summary table.
- Papers covered: 78 claim-list papers have at least one org repo (local list, [06](06-paper-targets-and-opportunities.md) s2). Only about 12 of these are LLM papers.
- Hub-wide, outside the org: at least 5 Spaces with personal namespaces have taken claim-list papers ([03](03-competitors-spaces.md) s6, [06](06-paper-targets-and-opportunities.md) s4).

### 4.2 Strongest competitors to watch

| Owner (outside or inside the org) | What | Why it matters to us |
|---|---|---|
| `mevlanayalcin` (outside org; 6 Spaces in one collection) | DD-CAM, Leela, MindAlign, Fisher-R1 / P-Bench Harbor env, Master Key audit, EFLA; large Modal and Lor audits | Strongest falsification and audit style in the set. Their six-paper collection is an observation about the 5-paper limit. Not targeting our LLM papers so far. |
| `henesduran` (outside org) | Master Key "Hackathon Submission" (VERIFIED on Qwen1.5, FALSIFIED on Qwen2.5) | Shows that the falsification route on Master Key is already used. Confirms dropping it. |
| `duke01` (outside org, created 2026-12-03) | `thinking-tokens-safety-table1-repro`: VERIFIED recomputation of 2606.25013 Table 1 | Takes 2606.25013 (the "Do Thinking Tokens Help with Safety?" paper). **Not used by us.** |
| `repro-2605.07119` cluster (org) | Reproduction + RL env + falsification from one paper | Sets the bar for "one paper, several entries". |
| `repro-2604.13081` cluster (org; Modal) | Full Table 1 match to 0.11 pp; Modal reproduction; workflow | Competes with us for "Best Reproduction on Modal". |
| `ArnavM10` (org) | Most active member (about 14 feed items) | High volume, mostly non-LLM. |
| `JohnnyGeorge` (org) | GRPO-family comparison (GFPO) on LHC data; Modal runs | Closest existing GRPO-family reproduction; different domain. |
| `tgpo-*` suite (org) | 4 Spaces and 2 datasets on TGPO (GRPO-family policy optimization) | Adds GRPO-family competition on the explainer and workflow categories. |

### 4.3 Saturated vs open for LLM papers

- **Saturated (taken):** LLM papers already reproduced by someone (examples from [06](06-paper-targets-and-opportunities.md) s2): 2601.20251 (RL-env FAQ), 2602.04998 (LoRA LR), 2608.07437 (Fisher-R1), 2610.08026 (hallucination labels), 2605.12456 (TextSeal), 2605.12978 (memory collapse), 2605.12922 (attention closes), 2605.10442 (StereoTales), 2605.10664 (activation steering), 2601.23163 (reasoning traces), 2603.11749 (truth compression), 2604.16923 (LAPD), 2605.22007 (hallucination commitment), 2604.06377 (Master Key; two outside audits), 2606.25013 (duke01 VERIFIED Space), 2602.16994 (delayed tree expansion), 2605.11936 (random soft prompts).
- **Personal-namespace duplicates (avoid):** 2609.09054 (TFTV), 2605.31494 (CoRP), 2602.15200 (COMPOT), 2605.08083 (AutoTTS) ([06](06-paper-targets-and-opportunities.md) s4, [03](03-competitors-spaces.md)).
- **Open in this snapshot (our picks):**
  - 2611.05591 C-GRPO: no org repo, no Hub hit for the ID or title (this review and [03](03-competitors-spaces.md) s5, [04](04-competitors-datasets-models-buckets-blogs.md) s1).
  - 2512.05325 LYNX: no org repo, no Hub hit for the ID; the only title match is an unrelated `PatronusAI/lynx` model (name collision). Checked in this review.
  - 2605.23200 AMS-KV, 2610.28393 CopyGen: no Hub hit for the ID or title (this review).
- **Crowded:** falsification in non-LLM papers (EFLA, DD-CAM, classification fields, robust flow matching). The ICML 2026 predecessor found 23% of papers had at least one falsified or contested claim ([05](05-past-hackathons-winners-judging-patterns.md) s2.4). Falsification of an LLM claim with a clear script is still rare in this org.
- **RL environments:** 6 org Spaces and about 8 RL-env datasets, mostly classic RL or OpenEnv-style tasks. **No conformal or adaptive-rollout environment** ([03](03-competitors-spaces.md) s4). The FAQ GRPO card ([04](04-competitors-datasets-models-buckets-blogs.md) s6) is the reward-hacking template judges will compare against.
- **Explainers:** 10 by name. The best LLM explainer is `neurips26-explainer-reasoning-traces-2601.23163` ([03](03-competitors-spaces.md) s2 rank 8).
- **Workflow apps:** 8 by name; the best is the video dubber (two `gr.Workflow` lanes with measurements, [01](01-overview-rules-timeline-prizes.md) s6).

**Read-out:** the field is open for C-GRPO (rollout savings, conformal GRPO) and for LYNX (conformal early exit). Nobody in the org measures compute saved by a method ([03](03-competitors-spaces.md) s4).

---

## 5. Winning plan

### 5.1 Why this pair (C-GRPO + LYNX)

| Criterion | C-GRPO (2611.05591) | LYNX (2512.05325) |
|---|---|---|
| Claim | Conformal calibration cuts GRPO training rollouts by 68% (10.4 vs 32) and reaches 57.2 vs 54.8 pass@1 on GSM8K, Qwen2.5-7B-Instruct, LoRA, 300 steps (Table 7; [claim card](sources/claimlist-llm-candidates.jsonl)) | Conformal probe at cue tokens stops reasoning early: GSM8K T=0, DeepSeek-R1-Distill-Qwen-1.5B, 78.70% at 792 tokens vs 75.97% at 1,751 full CoT (verified in the arXiv HTML table: 0.7870, 792.24 tokens, -54.8%) |
| Shared theme | **Training-time** compute budget | **Inference-time** compute budget; same split conformal machinery |
| Falsification test in the card | Rollouts not well below 32 (above 16), or pass@1 more than about 3 pp below G=32 | LYNX not clearly more accurate than DEER at similar savings (gap under about 3 points), or clearly below full CoT |
| Hardware | 1x H100 (author): 3.8 GPU-h for C-GRPO, 11.7 for G=32 | Paper: 4x RTX A6000. Our plan: 1x A100-80GB; the 1.5B model is small `[INFERRED]` 8-20 GPU-h total |
| Hub competition | None (checked) | None (checked) |
| Code | Public, MIT (per [06](06-paper-targets-and-opportunities.md)), pinned commit in card | Public, **no LICENSE file**, pinned commit in card. Re-implement or ask. |
| Build fit | RL env (GRPO), workflow (C-GRPO vs static GRPO), explainer (conformal stop), Modal repro | Explainer (cue-token exit), workflow (LYNX vs CoT), falsification (grading and gap), open artifact (probe + calibration set) |
| Biggest risk | Statistics: 2.4-point gap on one seed; budget for 3 seeds | Falsification may fail to falsify (the result may hold); license; HF-only eval may be slow |

Why the pair works as a story: both papers attack "how many tokens or rollouts does the model need", with split conformal calibration as the guarantee in each. A judge sees one coherent theme with two complementary entry types, and the Modal award's "compute efficiency" criterion fits both.

### 5.2 Choosing the replacement Paper 2

I checked the four best candidates on the whole Hub (`HfApi().list_spaces / list_datasets / list_models` by arXiv ID and by short title; results in this review's scratch run) and checked code availability via GitHub and arXiv. I also screened the 65 "additional series" cards and the doc 06 and 07 backups.

| Candidate | Claim (card) | Compute (1 GPU, 3 days?) | Code | Hub competition | Verdict |
|---|---|---|---|---|---|
| **2512.05325 LYNX** | Conformal probe early exit; 78.70% at 792 tok vs 75.97% at 1,751 (GSM8K) | Feasible: 1.5B model, probe training and conformal calibration; the slowest step is HF-only eval | `farukakgul/LYNX`, pinned, **no LICENSE**, `lynx/` pipeline present (9 modules) | None (ID and title checked) | **Chosen** |
| 2605.23200 AMS-KV | KV eviction: MATH500 48.6% vs 37.2% best baseline, single seed | Feasible but heavier: 7B model, long CoT; paper uses 2x A800 for eval | `EIT-NLP/AdaptiveMassSegment`, **Apache-2.0**, active (pushed 2026-05) | None | **Backup 1**: best falsification potential (large single-seed gap) |
| 2610.28393 CopyGen | Copy-constrained decoding: large EM gains on Contract, Literature, Random Seq. | Feasible on 1 GPU; deterministic greedy; trains a light head | `mbzuai-nlp/CopyGen`, **MIT** | None | **Backup 2**: cleanest license, weaker link to C-GRPO |
| 2601.23143 ThinkSafe | Offline safety alignment vs online GRPO walltime (Qwen3-0.6B) | Hard: the GRPO baseline is 21.3 h on 2 H100 and the launcher needs at least 3 GPUs (card) | `seanie12/ThinkSafe`, no license; authors released many artifacts on the Hub | Author artifacts plus a few third-party uploads (e.g. `Sangsang/*`); no reproduction Space found | Rejected: compute mismatch |
| 2509.02534 DARLING | Diversity + quality GRPO on Qwen3-4B | Infeasible: 8 nodes x 8 GPUs (card); classifier identities unknown | `facebookresearch/darling`, pinned | None | Rejected: compute |
| 2512.02807 SR-GRPO | Stable-rank reward ranks RewardBench pairs | Cheap (inference only), but the card says "no ready or reproduced result" and the listed "code" is only model and data links | No official repo | None | Rejected: no official code; weaker link |
| 2606.25013 Do Thinking Tokens Help with Safety | Probe AUROC 0.948 vs 0.492 | Cheap | Author repo exists | **`duke01/thinking-tokens-safety-table1-repro`** (static, created 2026-12-03, VERIFIED) | Rejected: already reproduced |
| 2605.06642 StraTA | WebShop, 3 seeds | 8-16 GPU-h `[UNVERIFIED]`; rLLM and WebShop setup friction | Author repo | None | Rejected: setup risk |
| 2509.23410 PATCH, 2605.18817 MRP, 2605.17877 PAIR, 2606.10944 Thinformer | Various | Mostly cheap | Author repos | None in the Hub searches | Not picked: weaker complement to C-GRPO, or not an LLM paper (PATCH is up to 1B; MRP is a diffusion LM) |
| 2510.01070 Secret knowledge | Taboo auditing (gemma-2-9b) | Moderate | Author repo | Authors' own models on the Hub (`ElicitingSecretKnowledge/*`); no reproduction | Not picked: off-theme |
| 2605.18549 Monitoring internal monologue | Probes on WildGuard | Heavy (study about 3,000 GPU-h per [06](06-paper-targets-and-opportunities.md) s4) | Author repo | None | Rejected: compute |

Decision: **LYNX**. Reasons, in order:
1. It completes a conformal theme with C-GRPO (training budget plus inference budget), which is a coherent story for judges.
2. It has a clean falsifiable test in its own card (gap vs DEER; fall below full CoT), and a simple second test we can run without DEER: is the gain beyond grading noise? The reported gain is 2.73 points absolute on 1,319 items.
3. It fits one GPU: 1.5B model, HF-only pipeline (per the repo), and an explainer that is easy to draw (cue tokens and a probe score).
4. Clean Hub: no competing reproduction and no name collision with our ID.

Its weakness: no LICENSE in the GitHub repo. (Lead check, Dec 5: the authors' Hugging Face model card [farukakgul/LYNX](https://huggingface.co/farukakgul/LYNX), which links the GitHub code, declares `license: apache-2.0`. That is a good sign but not a license on the code itself, so ask the authors to confirm. The same check found no reproduction of LYNX or C-GRPO in any Hub repo tagged `arxiv:<id>` or `neurips-2026-repro`.) Mitigation: write our own minimal probe and split-conformal code from the paper's description (the pipeline is short), cite the pinned upstream commit, and ask the authors on Discord or GitHub.

**Backup:** AMS-KV (2605.23200). It has the largest single-seed gap in the set (+11.4 points on MATH500), so it has the best falsification potential, and it is Apache-2.0. It is heavier (7B, long CoT). Switch to it only if LYNX's pipeline fails in the first 24 hours (for example, an unusable probe-data build).

### 5.3 Award targeting matrix

| Entry | Paper | Target award(s) | Requirement | Status goal by Dec 12 | Confidence |
|---|---|---|---|---|---|
| E1 Reproduction + Modal run | C-GRPO | Best Reproduction on Modal ($5k) | Modal runs, one-command re-run, Space complete, at least one build entry | Public, verdict stated, 3 seeds if budget allows | Medium |
| E2 Workflow app | C-GRPO | Best workflow app ($1k Modal) | `gr.Workflow`: base vs static GRPO (G=32) vs C-GRPO side by side on a user GSM8K prompt; pinned; human "why" section | Live Space, pinned requirements | Medium-high |
| E3 Open artifact | C-GRPO | Open artifact ($1k Modal) | LoRA adapter and per-step rollout and calibration dataset, with cards | Public model and dataset | High |
| E4 RL environment (stretch) | C-GRPO | Best RL environment ($1k Maritime) | Harbor or OpenEnv dataset (adaptive-rollout task with verifier and anti-hacking baselines) + post-trained model (base vs trained on held-out tasks + reward-hack audit) | Only if E1 is done by Dec 9 and credits remain | Low-medium |
| E5 Explainer | LYNX | Best explainer ($1k Modal) | One-screen interactive Space: a cue-token probe score and a conformal threshold, with an easy and a hard GSM8K prompt | Live single-page Space + human README section | High |
| E6 Falsification | LYNX | Best falsification ($1k Lor) | Only if the pre-registered test falsifies. Script + defect classification (grading artifact, data leakage, paper error) | Decide on Dec 9 | Low-medium |
| E7 Open artifact | LYNX | Open artifact ($1k Modal) | Probe weights + calibration set + card | Public | High |
| E8 Workflow (optional) | LYNX | Best workflow app | LYNX vs full CoT vs DEER (if DEER rollouts are available) | Only if time | Low |
| E9 Community choice | Both | Community choice ($1k Modal) | Automatic with any build entry | Promotion | Depends on likes |

Stacking: 5 likely entries (E1, E2, E3, E5, E7) give 4 to 5 award shots (Modal repro, workflow, open artifact, explainer, community) plus E6 if the falsification holds. E4 is the stretch.

### 5.4 Wow factors (what makes our entries stand out)

1. **The 2.4-point gap gets a verdict.** Most entries are single-seed. The C-GRPO card's own rule says a single seed is "inconclusive". Three seeds per arm, with a bootstrap CI, turns the question into verified or falsified. Judges reward a careful verdict ([05](05-past-hackathons-winners-judging-patterns.md) s3.8).
2. **Compute per verdict, in dollars.** The Modal judges want "most science per fixed budget". Report total Modal $ and H100-h per verified claim, and the rollout savings in wall-clock and dollars.
3. **Measured rollout savings.** Nobody in the org measures compute saved ([03](03-competitors-spaces.md) s4). C-GRPO's headline is a savings number; we measure it at matched hardware.
4. **One conformal story across two papers.** Training-time budget (C-GRPO) and inference-time budget (LYNX) with the same calibration logic.
5. **A one-screen explainer people can play with.** C-GRPO: rollout count for an easy prompt (stops at k=2) vs a hard one (expands to 32). LYNX: the probe score at each "wait" token and the conformal threshold.
6. **A reward-hacking audit that is visible.** The RL-env judges compare against the FAQ card's analysis ([04](04-competitors-datasets-models-buckets-blogs.md) s6). If we build E4, our audit should be as explicit: format exploits (`\boxed{}`), the 256 vs 512 token cap, held-out MATH-500 transfer.
7. **Honest scale statement up front.** Say which steps and seeds we ran, and show the 512-token sensitivity (untrained greedy 52.2% at 256 tokens vs 89.5% at 512, per the REPRODUCTION.md note in [07](07-llm-two-paper-selection.md)). Honesty is a stated criterion.

### 5.5 Budget plan

Assumptions: Modal H100 $4.29/hr; A100-80GB $2.69/hr (per-second rates; arithmetic re-checked, source not re-fetched). Each eligible member has $100 Modal.

| Item | GPU-h | Cost | Notes |
|---|---:|---:|---|
| C-GRPO smoke (20 steps) and pilot | about 1 H100 | about $5 | Authors' `REPRODUCTION.md` smoke settings |
| C-GRPO 300 steps, seed 0 (C-GRPO 3.8 h + G=32 11.7 h, run in parallel) | 15.5 H100-h | about $67 | Author-reported (Table 7); measure |
| Each extra seed at 300 steps | 15.5 H100-h | about $67 | Needed for 3-seed verdict |
| C-GRPO 100-step protocol (per seed, author) | about 5.2 H100-h | about $22 | Different setting: disclose |
| LYNX (dataset build, probes, calibration, GSM8K and MATH eval) | 8-20 A100-h `[INFERRED]` | $22-54 | Slowest step is HF-only eval |
| Modal container CPU and RAM | - | $3-6 | Per [07](07-llm-two-paper-selection.md) |

Plan:
- **Minimum credible plan** (1 seed each of C-GRPO and G=32, plus LYNX): about $95-130 `[INFERRED]`. Exceeds one member's $100, so **pool credits from at least two members** (each member runs Modal jobs under their own account; coordinate who runs which job).
- **Verdict plan** (3 seeds of C-GRPO at 300 steps, about $200 for that arm alone, of which about $133 is seeds 1 and 2): needs pooled credits from three or more members, or the 100-step protocol disclosed as a different setting.
- Lor credits ($200 or $100) can run LYNX's falsification controls and any extra GPU work if the Mirendil channel confirms they are allowed. They do not count for the Modal award ([section 3 row 9](#3-contradictions-and-open-questions-with-a-resolution-path)).
- HF Jobs ($20 HF credit) is an alternative for LYNX's HF-only evaluation; it is not needed if Modal works.

### 5.6 Day-by-day plan, Dec 5 to Dec 13

Roles (no names): **Lead** (decisions, pre-registration, final say), **C-GRPO engineer**, **LYNX engineer**, **Compute owner** (Modal account, budget caps, job launch), **Build owner** (Gradio workflow and explainer), **Hub and trace owner** (traces, scrub, visibility), **Writer and QA** (takeaways, README sections, form). A solo team takes all roles and drops E4 and E8 first.

| Day | Work | Owner roles | Exit check |
|---|---|---|---|
| **Sat Dec 5** | Confirm form status. Each member joins the org and checks credits. Modal account with card; Modal CLI auth; budget caps set in Modal and ML Intern. Pin both upstream commits (C-GRPO `dd4af76`, LYNX `e62c6c2`). Private staging bucket. **Pre-register both read-out rules** (section 5.7) and freeze the C-GRPO protocol (fix item 18 of section 3). | Lead, Compute, Hub | Rules committed in the Space README draft; Modal smoke job runs |
| **Sun Dec 6** | C-GRPO 20-step smoke (checks HF download, verifier, calibration). LYNX tiny dataset build (100 MATH items) and probe training smoke. Start the raw agent-trace capture. Check LYNX license question (write re-implementation plan). | C-GRPO, LYNX, Hub | Smoke logs saved (including failures); trace dataset created as **public** and checked from a logged-out browser |
| **Mon Dec 7** | Launch C-GRPO 300-step seed 0 and G=32 seed 0 on Modal (H100 named explicitly). Full LYNX MATH train build (vLLM builder if HF is too slow; validate on 50 items). | C-GRPO, LYNX, Compute | Both runs progressing; cost per hour logged |
| **Tue Dec 8** | C-GRPO seed 0 done. Launch seeds 1 and 2 if budget allows (else 100-step disclosed). LYNX probe training and conformal calibration. Start LYNX baseline eval (full CoT) on GSM8K (1,319). | C-GRPO, LYNX | Seed 0 verdict computed; LYNX calibration JSON written |
| **Wed Dec 9** | Analyse C-GRPO against the pre-registered rule. LYNX falsification tests F1 (paired CI vs full CoT), F3 (grader sensitivity), F4 (MATH-500 transfer). **Decide E6 (falsification) and E4 (RL env) go or no-go.** Start the workflow app and explainer. | Lead, C-GRPO, LYNX, Build | Two verdicts written with evidence files; go or no-go recorded |
| **Thu Dec 10** | Build E2 workflow (C-GRPO) and E5 explainer (LYNX). Upload E3 LoRA and E7 probe with cards. If E4 is go, start the Harbor or OpenEnv env. | Build, Hub | Both Spaces run locally; artifacts public |
| **Fri Dec 11** | **Freeze experiments.** Scrub logs and traces (PII, tokens, home paths, IDs). Publish trace datasets as public. Write the human "why" sections and the human takeaways. Dry-run the submission form on a test Space. Modal `--smoke` re-run without owner secrets. | Writer, Hub, Compute | Scrub scanner clean; takeaways written by humans |
| **Sat Dec 12** | Submit both Papers' Spaces through the form. Log out and verify every link (Space, traces, models, datasets) loads. Optional: social post and Discord post for Community choice. | Lead, Writer | Submission receipts saved; links checked logged-out |
| **Sun Dec 13** | Buffer only. Fix broken links. No new runs. Resubmit only if a real bug is found. | All | Last edit by **23:59 AoE Dec 13 = 17:29 IST Dec 14** |

### 5.7 Pre-registered read-out rules (write these before the main runs)

**C-GRPO (Paper 1).** Using the card's numbers, we report:
- *Verified* if k-bar at step 300 is at most 16 (at least 50% savings vs 32) **and** pass@1 is no more than 3 points below G=32 (one binomial SE), averaged over 3 seeds with a 95% bootstrap CI.
- *Falsified* if either card clause holds: rollouts not well below 32, or pass@1 clearly below G=32 by more than about 3 points.
- *Inconclusive* otherwise, with the reason.

**LYNX (Paper 2).** Using the card and the paper:
- F1: paired bootstrap on GSM8K (n=1,319): LYNX at c=0.90 vs full CoT. Claim "LYNX beats full CoT at this operating point" is *falsified* if the 95% CI includes zero or is negative.
- F2 (only if DEER rollouts are reproducible): LYNX vs DEER at matched savings (about 50-60%). *Falsified* if the gap is under about 3 points (card criterion).
- F3: grader sensitivity: strict vs lenient answer matching. *Falsified* as a grading artifact if the gain disappears under the stricter grader.
- F4: transfer: probe trained on MATH, evaluated on MATH-500 and GSM8K at the same c.
- Verdict and defect class (`grading artifact`, `paper error`, `code bug`) recorded before the final run.

### 5.8 Build-entry specifics

- **E1 Modal reproduction.** One command: `modal run` entrypoint with a `--smoke` cost estimator and no required secrets (optional `USE_HF_SECRET`). Tick "The experiments ran on Modal." Avoid the H100-to-H200 auto-upgrade surprise by naming `H100`. Log `$` per run.
- **E2 Workflow (C-GRPO).** `gr.Workflow` with: base Qwen2.5-7B-Instruct, static GRPO (G=32), and C-GRPO on the same user prompt; show the rollout agreement histogram, the conformal stop k, and answer correctness. Pinned requirements. A human "why I built this" section.
- **E3 Open artifact (C-GRPO).** LoRA adapter, per-step rollout and calibration dataset, a card with the exact protocol and seeds.
- **E4 RL env (stretch).** Harbor or OpenEnv format; tags `rl-environment` plus `harbor` or `openenv`; Dockerfile; verifier that computes reward; oracle reward 1.0 and no-op reward 0.0 tests; a post-trained small model (GRPO) with base vs trained reward on held-out tasks; reward-hack checks written up.
- **E5 Explainer (LYNX).** One screen: a sample GSM8K trace with cue tokens highlighted; the probe score as a bar; the conformal threshold at c; "stop here" vs "keep going". Human section: what confused us (why a probe can predict correctness before the answer), and how the page explains it.
- **E6 Falsification (LYNX).** Script `falsify_lynx.py` that re-runs F1 and F3 and writes the defect classification. Only submit as falsified if the test really falsifies.
- **E7 Open artifact (LYNX).** Probe weights (small MLP), calibration set and conformal thresholds, card with the exact c-levels and grader.
- **Reproduction Space (both).** Name: `repro-2611.05591-cgrpo` and `repro-2512.05325-lynx`. Include: `README.md` (verdict first), `requirements.txt` (pinned), `run_all.py` or a Modal entrypoint, `logs/` (all runs including failed), `results/` (paper vs ours, seeds and CIs), `REPORT.md` (scale statement, deviations), agent-trace link, human takeaway.

### 5.9 Pre-submission QA checklist

- [ ] Both arXiv IDs confirmed on the live `papers` Space (2,075 list).
- [ ] Pre-registered read-out rules are in the Space and dated before the main runs.
- [ ] Scale statement: steps, seeds, eval size (full 1,319 vs subset), token cap; the 512 sensitivity is shown.
- [ ] Pinned environment and one re-runnable script (Modal `--smoke` works without owner secrets).
- [ ] Logs include failed and smoke runs.
- [ ] Trace datasets are **public** and scrubbed (regex for `hf_`, `mk_`, `mllm_`, `sk-`, emails, home paths such as `C:\Users\<name>`, pod or job IDs). Check a second copy after scrubbing.
- [ ] Every Space, model and dataset is **public** and loads when logged out.
- [ ] Human-written takeaway in the form; human "why" section in workflow and explainer READMEs. No pasted agent prose.
- [ ] Teammates' HF usernames listed in the README and in the form.
- [ ] "The experiments ran on Modal" ticked only if the reproduction ran on Modal.
- [ ] License: LYNX code not copied verbatim without a decision; C-GRPO LICENSE checked.
- [ ] Form checklist passes; the form's own flags (keys, emails, home folders) are clear.
- [ ] Submitted before Dec 13 23:59 AoE; receipt saved.

### 5.10 Cut lines if we fall behind

1. Drop E8 (LYNX workflow) first.
2. Drop E4 (RL env) if C-GRPO seed 0 is not done by Dec 9.
3. Drop E6 (falsification) if F1 and F3 are not complete by Dec 10. Submit LYNX as verified and keep the explainer.
4. Use the 100-step C-GRPO protocol (disclosed) if credits do not cover 300-step seeds.
5. Switch Paper 2 to AMS-KV only if LYNX's pipeline is blocked on Dec 6 or 7.

---

## 6. Unverified claims to double-check before relying on them

Ordered by how much a wrong value would hurt us.

1. C-GRPO author numbers: 57.2 vs 54.8 pass@1; 10.4 vs 32 rollouts; 3.8 and 11.7 H100-h (Table 7). Read the paper table ourselves.
2. C-GRPO LICENSE file (doc 06 says MIT per the repo page).
3. C-GRPO `REPRODUCTION.md` numbers: 52.2% (256 tokens) vs 89.5% (512 tokens) untrained greedy; 100-step times.
4. C-GRPO repro plan inconsistencies (section 3 row 18).
5. LYNX: the repo has no LICENSE; the paper's 78.70 and 75.97 are verified in the HTML table (0.7870 and 0.7597), but the DEER (0.6914) rollouts and the source of DEER trajectories for `eval_on_deer_rollouts.py` are not checked.
6. LYNX: hardware in the paper ("4x RTX A6000, Blackwell, 96GB") is unusual; our 1x A100-80GB timing is `[INFERRED]`.
7. LYNX: the "+1.09pp" in doc 07 is relative; absolute is +0.83 points.
8. AMS-KV: "seed 42 in evaluate_config.yaml" (doc 07) not checked; the kvpress CLI claim not checked.
9. CopyGen: compute estimate and "1 RTX PRO 6000" not checked beyond the card.
10. Modal prices and the H100 to H200 auto-upgrade ([02](02-tooling-ml-intern-sponsors-compute.md) s7); Modal Starter $30/mo credit.
11. HF Jobs prices ([02](02-tooling-ml-intern-sponsors-compute.md) s3).
12. Trace dataset privacy default (private) and the 409 public-dataset gotcha ([02](02-tooling-ml-intern-sponsors-compute.md) s1).
13. Trackio Space default visibility ([01](01-overview-rules-timeline-prizes.md) s6).
14. Lor credit validity (1 month vs under revision) and whether Lor-run experiments qualify for the Modal award.
15. Community choice mechanism (likes only? which Space metric?).
16. Whether an off-list paper is allowed (card vs office hours).
17. The submission form's exact fields and validation (we only know the card's list).
18. Live claim-list size (2,075) and our two IDs on it.
19. The mevlanayalcin six-Space collection and whether it breaks the 5-paper limit ([03](03-competitors-spaces.md) s8).
20. Org numbers: 110 Spaces, 80 datasets, 14 models, 20 buckets (fetched by the Hub API, but the counts change daily).
21. ICML 2026 predecessor numbers ([05](05-past-hackathons-winners-judging-patterns.md) s2.4): from the blog, not re-checked.
22. "No competing reproduction" for C-GRPO and LYNX: checked by ID and title only; a reproduction under a different title or a personal namespace would not show up. Re-check on Dec 11.
23. Doc 03 "quality" scores are subjective (the doc says so); do not use them to predict winners.

---

## Key takeaways for winning

- **Freeze the pair now.** C-GRPO (2611.05591) and LYNX (2512.05325) have no reproduction on the Hub. Master Key is out; it is already reproduced twice outside the org.
- **Write the read-out rules before the first main run** (section 5.7). Judges reward pre-registered falsification criteria, and it protects us from our own bias.
- **Budget for 3 seeds or disclose the 100-step setting.** One seed on C-GRPO's 2.4-point gap is "inconclusive" by the card's own rule. Pool Modal credits across at least two members; one $100 credit is unlikely to cover the minimum plan.
- **Stack entries, but cut early.** E1 + E2 + E3 + E5 + E7 is the realistic core. E4 (RL env) and E6 (falsification) are the stretch goals; decide on Dec 9.
- **Be honest about scale and grading.** Show the 512-token sensitivity, the full test set, and the grader check. The honesty requirement is explicit in the card.
- **Human writing only.** The takeaway, the workflow "why" and the explainer "why" are written by a person. Agent prose there is disqualified.
- **Keep everything public and scrubbed.** Trace datasets default to private in ML Intern exports; flip them, and check from a logged-out browser. Scrub local home paths, which on this Windows machine include the user folder name.
- **Submit on Dec 12, not Dec 13.** The real deadline is Dec 13 23:59 AoE, which is Dec 14 17:29 IST. Keep a day of buffer and do not start new runs after Dec 11.
