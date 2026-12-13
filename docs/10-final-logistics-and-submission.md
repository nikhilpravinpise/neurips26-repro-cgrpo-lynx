# 10 - Final logistics and submission (as of Dec 5, 2026)

Scope: the nine open logistics questions, checked against live sources on Dec 5, 2026. Every fact has a URL. Inferences are marked [INFERRED]. Scratch files live under `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch10`.

## Status table

| # | Question | Status | Short answer | Source(s) |
|---|---|---|---|---|
| 0 | Live org card vs saved copy | RESOLVED | Live card is byte-identical to `docs/sources/org-card-verbatim.md` (v20, 4 Dec). No changes. Plaintext copy matches it too. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README ; local `docs/sources/org-card-plaintext.md` |
| 1 | Submission form Space (fields, checks, MCP endpoint, naming) | STILL OPEN | No form Space exists yet. Card says "Opens Dec 5" with no link. Org has 110 Spaces, none named submit/form. Keyword search and name probes across the org found nothing. Fields and checklist behaviour are described in the card (see details). MCP endpoint unknown. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README ; https://huggingface.co/Neurips-2026-MLIntern-Repro |
| 2 | Leaderboard Space and how verdicts/numbers show | STILL OPEN | Card lists "Leaderboard: a live leaderboard will show submissions as they come in - TBD" with no link. No leaderboard Space found in the org. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README |
| 3 | Community choice mechanism | PARTIAL | Card: "The entry the community likes most." Local notes cite the Modal office hours for "community likes on Spaces" [INFERRED that this means Space likes]. No vote repo or tally found. All org Spaces currently show 0 likes. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README ; local `docs/01-overview-rules-timeline-prizes.md` (Modal office hours) |
| 4 | ML Intern trace: default visibility and "Publish Trace" | PARTIAL (push path RESOLVED) | ML Intern's GitHub repo is archived and points to HuggingChat. The push-to-dataset path in chat-ui creates a missing dataset as private; pushing to an existing public dataset needs an explicit opt-in. The in-app "Publish Trace" button is not documented in the code I could find. | https://github.com/huggingface/ml-intern ; https://github.com/huggingface/chat-ui/blob/main/src/lib/components/ShareConversationModal.svelte ; https://github.com/huggingface/chat-ui/blob/main/src/lib/server/api/__tests__/conversations-export-dataset.spec.ts |
| 5 | Trackio Space/dataset default visibility | PARTIAL | All 110 org Spaces are public (`private=False`), including the `*-trackio` Spaces. Trackio docs: static Trackio Spaces are always public; private dashboards need the default Gradio Space with `private=True`. Dataset/bucket default not documented. | https://github.com/gradio-app/trackio ; org listing via `HfApi().list_spaces` (scratch `vis.py`) |
| 6 | Modal GPU prices; H100 to H200 auto-upgrade; HF Jobs prices | PARTIAL | Modal per-second prices resolved (table below). A10G not listed on the page (A10 is). No auto-upgrade behaviour documented. HF Jobs prices resolved. | https://modal.com/pricing ; https://huggingface.co/docs/hub/en/jobs-pricing |
| 7 | Lor credit validity; do Lor runs count for Best Reproduction on Modal | PARTIAL | Card says Lor credits are valid 1 month, no card needed. The Mirendil page says nothing about credit terms. Office-hours note (ASR transcript) says the 1-month validity on the $1,000 prize credits is "under potential revision". Lor runs do not count for the Modal award under the card's own wording [INFERRED]. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README ; https://mirendil.com/news/meet-lor/ ; local `docs/01` (Mirendil office hours) |
| 8 | 3-member team rules (who submits, 5-paper limit, multiple entries per paper, separate submissions) | PARTIAL | Resolved: teams of up to 5, one person submits each Space and lists teammates, 5-paper limit applies per member, each member registers separately and joins the org, and team HF usernames go in each submission README. Still open: whether several members can each submit a build entry for the same paper, and whether members can submit separately. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README ; https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/5 |
| 9 | New announcements since Dec 4 | PARTIAL | Card v20 (4 Dec) is the newest change. New discussion #10 (Dec 5) asks whether a summary can replace a raw trace. Credit complaints in discussions #7-#9. Winners "Late December". @Gradio on X and Discord are not reachable from here. | https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions ; https://huggingface.co/Neurips-2026-MLIntern-Repro |

Overall: the one thing that blocks a submission today is the form, which has not opened. Everything else needed to build and submit is public and documented.

## Details

### 0. Live card vs saved copy (diff)

- Fetched with `huggingface_hub.hf_hub_download('Neurips-2026-MLIntern-Repro/README', 'README.md', repo_type='space', force_download=True)`. `cmp` against `docs/sources/org-card-verbatim.md` reports identical bytes (45,701 bytes).
- So there are no changes to report for the submission form link, judging criteria, leaderboard, or terms.
- Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- The card's own changelog says v20 (4 Dec 2026) added the "What each entry needs" table and the team rule, and changed the form line to "Opens Dec 5".

### 1. Submission form

What the card says the form does (quoted paraphrase, card "Submit" section and "Credits & tools" section):
- "It is a Gradio app that checks your Space and records your submission."
- "AI agents can submit through the same form, because it is also an MCP server."
- Fields it asks for: the Space and the paper's arXiv ID, the verdict, "the main takeaway in your own words", the agent you used, whether your experiments ran on Modal, the link to your agent trace, your award categories (at least one) with links to your entries, and your teammates if you work in a team.
- Checklist: "The form shows a checklist of what looks complete and what looks missing... it reads your files automatically, so it can miss things. Judges look at your Space itself."
- Validation of personal data: "The submission form flags keys, tokens, email addresses and home folders it finds in your Space."
- Verdict values: verified, falsified, inconclusive.
- Naming/tag rules stated in the card: RL environment must be a public Hub dataset tagged `rl-environment` plus `harbor` or `openenv`. Workflow app must be a public `gr.Workflow` Space with pinned requirements and a README section written by you. Explainer must be a public single-page Space (Gradio or static HTML) with a README section written by you. Open artifact must be a public Hub repo with a card. Falsification must include the script in your Space and a description of the problem type.
- Source for all of the above: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- The form's Space URL, its app.py, its MCP endpoint and its exact field names are NOT available. Searched: `list_spaces(author='Neurips-2026-MLIntern-Repro')` (110 Spaces, none a form), keyword search for submit/submission/form/leaderboard/neurips26/mlintern, probes for `submit`, `submission`, `submission-form`, `leaderboard`, `verdicts` and similar under the org, and the ysharma and abidlabs namespaces (no form). Web search also found no link.
- How to resolve: re-run the org listing and the card check after the form opens (card says Dec 5). The card's "Submission form" tile is the link to follow.

### 2. Leaderboard

- Card: "Leaderboard: a live leaderboard will show submissions as they come in TBD". No URL.
- Card also says: "We will publish the claim list, all submissions, award entries, agent traces and verdicts as open datasets on the Hub."
- Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- Nothing else found. How to resolve: check the card and the org for a new Space after Dec 5.

### 3. Community choice

- Card: "The entry the community likes most. Every participant with a reproduction and at least one build entry is in the running." Prize: $1,000 Modal credits.
- Local notes (from the Modal office-hours transcript, ASR captions, so treat as approximate) say community choice is "based on community likes".
- [INFERRED] the "likes" are Hub Space likes on the submitted Space, since that is the only like mechanism the card implies. Not confirmed.
- Current state: all 110 org Spaces show 0 likes at the time of checking.
- Sources: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README ; local `docs/01-overview-rules-timeline-prizes.md`

### 4. ML Intern traces: visibility and publish flow

- ML Intern GitHub repo is archived: "ML Intern is no longer maintained. Continue with HuggingChat." Its README says ML Intern moved to the chat-ui repo. Source: https://github.com/huggingface/ml-intern
- Card: "The log of your AI agent session, saved to a Hub dataset. ML Intern has a 'Publish Trace' button for this." Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- chat-ui share modal (HuggingChat) has two actions: "Download trace" ("Nothing is made public") and "Push trace to a dataset": "Saves the agent traces in a Hugging Face dataset with the name below. A dataset that does not exist yet is created private." Source: https://github.com/huggingface/chat-ui/blob/main/src/lib/components/ShareConversationModal.svelte
- Server behaviour, from the chat-ui spec: a missing dataset is created with `private: true`. Pushing to an existing public dataset is refused unless `allowPublic` is sent (error code `public-dataset`). The file is named `<last 8 chars of conversation id>.jsonl`. Source: https://github.com/huggingface/chat-ui/blob/main/src/lib/server/api/__tests__/conversations-export-dataset.spec.ts
- Trace format: JSONL in the Hub Session Trace format. Source: https://huggingface.co/docs/hub/en/session-traces-format
- So the default is private for a new dataset. To make it public, change the dataset's visibility on the Hub (dataset settings) [INFERRED: standard Hub setting; not verified on a live page]. The org's own `hf-chat-traces` dataset is public, and so are all 80 org datasets (`private=False`).
- Open question in discussion #10: whether a labelled summary can replace a raw trace when the platform cannot export one. No answer yet. Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/10

### 5. Trackio

- Trackio docs: "Static Trackio Spaces (`sdk="static"`) are read-only browser-only snapshots, so their snapshot data must be public." And: "Use the default Gradio Space for private dashboards; `sdk="static"` does not support `private=True`." The page does not say how to set private on the default Gradio Space and says nothing about dataset visibility. Source: https://github.com/gradio-app/trackio
- All org Spaces are public at the time of checking, including the `*-trackio` Spaces. Source: `HfApi().list_spaces(author='Neurips-2026-MLIntern-Repro')`.
- Card requires public Spaces for submissions: "Put your work in a public Space". Source: card "Submit" section.
- Practical: any Trackio dashboard you want judged must be public, so use the default Gradio Space with `private=False` (default) or a static snapshot.

### 6. Compute prices

Modal (per-second prices from https://modal.com/pricing; hourly = per-second x 3600, computed by me):

| GPU | Per second | Approx per hour |
|---|---|---|
| H100 SXM5 | $0.001192 | ~$4.29 |
| H200 SXM | $0.001386 | ~$4.99 |
| A100 80 GB | $0.000747 | ~$2.69 |
| A10 | $0.000275 | ~$0.99 |
| L40S | $0.000553 | ~$1.99 |
| A10G | not listed on the page | n/a |

- The page shows no pricing date or version beyond "© Modal 2026".
- Modal credits: Starter has "$30 of compute", Team "$100/month in free credits", academics can apply for grants. Source: https://modal.com/pricing
- Auto-upgrade H100 to H200: not documented on the page. STILL OPEN; ask Modal support or check Modal GPU docs with Context7 before relying on it.
- HF Jobs hourly prices (https://huggingface.co/docs/hub/en/jobs-pricing), relevant GPUs: L40S $1.80 (1x), A10G-small $1.00, A10G-large $1.50, A100-large $2.50, H200 $5.00 (1x). Billing is per minute; default timeout is 30 minutes; jobs bill to the user namespace by default. Source: https://huggingface.co/docs/hub/en/jobs-pricing
- Note for the team: the card's Modal credit is $100 per participant, so a single H100 hour is about $4.29 on Modal. This is arithmetic from the listed prices, not a quote.

### 7. Lor credits

- Card: "$200 in credits ... Valid for 1 month, no credit card needed." Lor "agents get access to compute, run experiments and can iterate for days." Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- Mirendil page: Lor is "in private beta by invite only"; the pricing section says "Free during the private beta." No credit terms on the page; it points to a waitlist. Source: https://mirendil.com/news/meet-lor/
- Office-hours note (Dec 3 livestream, ASR captions): Ayush said the 1-month expiration on the $1,000 Lor prize credits is "under potential revision". Local notes say credits cover both model tokens and GPU/TPU compute, with preemptible compute at half price. Source: local `docs/01-overview-rules-timeline-prizes.md` (Mirendil office hours, YouTube https://www.youtube.com/live/2Dn7iRX1S5U).
- Discussion #8 has complaints that Lor tokens were spent on agents rather than GPUs. Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/8
- Best Reproduction on Modal: the card says "The best reproduction whose experiments run on Modal" and the form asks "Tick 'The experiments ran on Modal'". So Lor-run experiments do not qualify for that award [INFERRED from the wording]. Lor runs can still count for the build categories and for Best falsification ($1,000 Lor credits, judged with Mirendil).

### 8. Team rules

- Card: "Teams: work solo or in a team of up to 5. One person submits each Space and lists the teammates in the form. The 5-paper limit applies to each team member." Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- ysharma (org staff), discussion #5: "you can participate as an individual or as a team of upto 5 members." To team up: "all the team members are separately registered for the event and have joined the hackathon org" and "mention all the team member's HF usernames in the readme file of your submissions (Space, Dataset, RL env, etc.)." Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/5
- Card: "Once you have reproduced a paper, enter at least one of the five build categories... Enter as many as you like. Each entry must build on a paper you reproduced." And "Everyone enters at least one of the five build categories" (card v20 changelog).
- Not found anywhere: whether two members can each submit a separate build entry on the same paper; whether members can submit separately rather than through one submitter. STILL OPEN; ask on Discord.
- Registration closed Nov 29, so team members must already be registered and in the org. Source: card "Register" step.

### 9. Announcements since Dec 4

- Card v20 (4 Dec): submission rules, "What each entry needs" table, "takeaway must be written by the participant", "teams: one person submits and lists teammates", deadline Dec 13 23:59 AoE, form opens Dec 5. Source: card header comment.
- Discussion #10 (opened Dec 5): ChatGPT Dot trace export question. Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions/10
- Discussions #7-#9 (Dec 1-3): HF credit coupon redemption errors and a missing coupon. Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions
- Org page: winners "Late December" (card timeline also says this). Source: https://huggingface.co/Neurips-2026-MLIntern-Repro and card timeline.
- Not checked (no access from here): X @Gradio, Discord announcements.

## How we submit (3 people, 2 papers)

Deadline: Dec 13, 2026 23:59 Anywhere on Earth. Form opens Dec 5 (today). Recommended internal target: submit each paper by Dec 11 so there is time to fix checklist items. Edits are allowed until the deadline.

1. Confirm all three of us are registered and in the org. Registration closed Nov 29. Source: card, discussion #5.
2. Pick one submitter for each Space. [INFERRED] Use one submitter for both papers, to keep the form simple, and list the other two as teammates in the form. The card says one person submits each Space.
3. Claim the two papers from the claim list (up to 5 per member; the limit is per person, so the team can use 2 of our 15). Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers
4. Split the work: each paper has one owner who runs the reproduction. Owners run experiments on their own credits: Modal ($100 each), Lor ($200 each), Maritime ($50), HF ($20). Note the Lor credits do not qualify for the Modal award.
5. For each paper, reproduce the central claim with an agent. ML Intern is the main focus, but Claude Code, Codex, Cursor, Lor are allowed if the same public rules apply. Say which agent in the form. Source: card "Do I have to use ML Intern?"
6. Log everything. Use Trackio for metrics (its Space must be public). Keep full logs including failed runs.
7. Build at least one build entry per paper (the card requires at least one build entry to win anything). Options from the card:
   - Workflow app (public `gr.Workflow` Space, pinned requirements, README section by you).
   - Explainer (public single-page Space, README section by you).
   - Falsification (only if the verdict is falsified; include the script and the problem type).
   - RL environment (public Hub dataset tagged `rl-environment` + `harbor` or `openenv`, plus a trained model card).
   - Open artifact (public model/dataset/tool with a card).
   For two papers, a reasonable spread is one explainer or workflow app, plus one falsification if a claim fails. [INFERRED]
8. Make one public Space per paper containing: the code (one script that runs the experiment end to end), the environment (requirements.txt, uv.lock or Dockerfile), results (paper's number vs ours), logs, verdict with a short reason, and the agent trace link.
9. Publish the agent trace. Use the share menu in HuggingChat (ML Intern), "Push trace to a dataset", pick `<owner>/<name>`. A new dataset is created private, so change it to public on the Hub before you submit. Verify it is public. Source: chat-ui share modal and spec (see section 4).
10. Scrub personal data from logs and traces (keys, tokens, email addresses, home folder paths). The form flags these, but you are responsible. Source: card "Remove personal data".
11. Write the takeaway by hand, in your own words. The card disqualifies agent-written takeaways.
12. Put the team HF usernames in each Space README and list the teammates in the form.
13. Open the submission form once it appears (card says Dec 5). Enter: Space URL, arXiv ID, verdict, takeaway, agent used, Modal tick (only if the experiments ran on Modal), trace link, award categories with links, teammates.
14. Read the checklist. Fix anything it lists as missing. Judges look at the Space itself, not the checklist.
15. Re-submit after any change. Only the last submission before the deadline is judged. Confirm the Space is public and the dataset is public.

## Key takeaways for winning

- The form has not opened and no URL is published. Re-check the card and the org on Dec 5 and after; the card's "Submission form" tile is the link.
- Nothing wins without a build entry. A reproduction alone is not eligible for any award, including Best Reproduction on Modal and Community choice. Source: card "No build entry, no award."
- Most of the money is per-category and separate. Each category is judged against its own criteria. Source: card "What each entry needs" table. Pick build categories that match our strengths. Workflow app judging: "mostly at the creativity and design of the pipeline, less at the UI." Explainer judging: "the UX and at how well it explains." RL env: a verifier that scores attempts automatically plus a trained model with reward on held-out tasks and a reward-hacking check. Source: card table.
- Best falsification (Lor credits, judged with Mirendil): a meaningful, informative falsification counts, and nitpicks or tiny numeric misses do not. Source: local office-hours notes (Mirendil, Dec 3 livestream, ASR transcript, so treat as paraphrase).
- Best Reproduction on Modal ($5,000 Modal, the largest single prize): run the experiments on Modal, make them clean, complete and easy to re-run. Modal judges emphasise compute efficiency on a fixed budget (Modal office hours, Dec 2, local notes). Our Modal credit is $100 each, so one or two runs on an H100 at about $4.29/hour are affordable, but plan for it. Source: card and local notes.
- Community choice ($1,000 Modal) is open to every participant with a reproduction and a build entry. It likely runs on Space likes [INFERRED], so a polished, shareable explainer or workflow app is the best lever.
- Keep both papers fully public and clean. Everything is public, and the form checks for keys and home paths.
- Use public Spaces and public datasets everywhere. All org Spaces are public today; keep it that way.

## Sources

- Live org card (identical to saved copy): https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
- Org page: https://huggingface.co/Neurips-2026-MLIntern-Repro
- Discussions: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/discussions (#5 teams, #7-#10)
- Claim list: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers
- Modal pricing: https://modal.com/pricing
- HF Jobs pricing: https://huggingface.co/docs/hub/en/jobs-pricing ; overview https://huggingface.co/docs/hub/jobs-overview
- Lor: https://mirendil.com/news/meet-lor/
- Session trace format: https://huggingface.co/docs/hub/en/session-traces-format
- chat-ui share modal: https://github.com/huggingface/chat-ui/blob/main/src/lib/components/ShareConversationModal.svelte
- chat-ui trace push spec: https://github.com/huggingface/chat-ui/blob/main/src/lib/server/api/__tests__/conversations-export-dataset.spec.ts
- ML Intern (archived): https://github.com/huggingface/ml-intern
- Trackio: https://github.com/gradio-app/trackio
- Predecessor ICML 2026 challenge (for pattern only, no NeurIPS rules): https://huggingface.co/ICML-2026-agent-repro/challenge
- Local notes: `docs/01-overview-rules-timeline-prizes.md` (office-hours transcripts, ASR captions, unofficial), `docs/sources/org-card-plaintext.md` (ground truth)
