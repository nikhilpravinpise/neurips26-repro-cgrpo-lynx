# Org card (plain text extraction of README Space, v20 4 Dec 2026)

Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README
---
title: README
emoji: 🔬
colorFrom: yellow
colorTo: blue
sdk: static
pinned: false
thumbnail: >-
 https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/thumbnail.png
---

 🟢 The hackathon is live! Registration closed on Nov 29. 📄 The claim list is live: pick your papers (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers). 💸 Credits are out: we have emailed Hugging Face, Modal, Lor (Mirendil) and Maritime credits to our eligible* participants.⚠️ Everything must be public on the Hugging Face Hub for your submission to be eligible: code, environment, results, logs and agent trace. Before you publish, scrub personal data (PII), tokens, API keys and any other private information.* eligibility criteria at the bottom of the page

 🤗 Hosted by Gradio and Hugging Face · Main sponsor: (https://modal.com) · Sponsors: (https://maritime.sh) (https://mirendil.com)

 Pick a NeurIPS 2026 paper and reproduce its main result with ML Intern. Share your code, logs and verdict so anyone can check your work. Then enter at least one build category: you need one to compete for any award.

 ✓ VERIFIED
 ✗ FALSIFIED
 ? INCONCLUSIVE

 Dates
Nov 30 – Dec 13, 2026 · live now

 Registration
Closed (Nov 29)

 Credits
$100 Modal + up to $200 Lor + $50 Maritime LLM + $20 HF credits · eligible* participants
* criteria at the bottom of the page

 Limit
5 papers per person

 Awards
7 categories · enter at least one

 Prizes
$11,000+ in credits across 7 awards

 📄 Pick your papers (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers)
 🔒 Registration closed
 🤖 Meet ML Intern (https://huggingface.co/chat/?mode=ml-intern)
 💬 Join our Discord (https://discord.gg/PPKUsJ9s9J)

 Sponsors

## Thank you to our sponsors

 Main sponsor (https://modal.com)Modal is the AI infrastructure platform for running inference, training and batch workloads at scale. $100 in Modal credits for each of the first 1000 eligible* participants, $5,000 in Modal credits for the Best Reproduction on Modal, and $1000 in Modal credits for each of four more award categories.

 Sponsor (https://maritime.sh)Managed cloud for AI agents. $50 in LLM credits for each of the first 1000 eligible* participants, and $1000 in LLM credits for the best RL environment.

 Sponsor (https://mirendil.com)Mirendil is a frontier lab building systems to democratize AI R&D. $200 in Lor credits for each of the first 500 eligible* participants, $100 for each of the next 1,000, and $1000 in Lor credits for the best falsification.

 Step one: reproduce

## Everyone does this: reproduce a paper's main result

 For each paper, we pick its central table or figure. That is the paper's claim, for example “our model gets 94.1% accuracy (Table 2)”. Your job is to reproduce it. Every participant does this, and it is required to qualify for any award:

- Choose up to 5 papers from our claim list (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers).

- Give the paper and its claim to ML Intern or another AI agent.

- Run the experiments and compare your result with the paper.

- Report your verdict and submit your work.

 Your verdict for each claim is one of: verified (you got the same result), falsified (the claim does not hold), or inconclusive (you could not tell).

 Step two: compete

## Award categories

 Once you have reproduced a paper, enter at least one of the five build categories: RL environment, workflow app, explainer, falsification or open artifact. Enter as many as you like. Each entry must build on a paper you reproduced.

 🚦 No build entry, no award. A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category.

 Award category
## 🏗️ Best RL environment
Build an RL environment from a paper that lets AI agents practise reproducing its results, or be evaluated on it. Format: Harbor or OpenEnv.🏆 $1000 in LLM credits from 

 Award category
## 🧩 Best workflow app
Build a Gradio workflow app that compares the paper with earlier work side by side, or connects it to another related model to make something new.🏆 $1000 in Modal credits from 

 Award category
## 📊 Best explainer
Build a visualization or interactive Space that explains the paper to a general audience.🏆 $1000 in Modal credits from 

 Award category
## 🧨 Best falsification
Show that a claim does not hold, with experiments that show the actual result and a clear explanation of the problem.🏆 $1000 in Lor credits from 

 Award category
## ✨ Open artifact
Anything else useful and open that comes out of your reproduction, for example a model, a dataset or a tool.🏆 $1000 in Modal credits from 

 Award category
## ⚡ Best Reproduction on Modal
The best reproduction whose experiments run on Modal: clean, complete and easy to re-run. Any agent can drive it, and your code, logs, results and trace still go on the Hub like every other submission.🏆 $5,000 in Modal credits from 

 Everyone
## 🗳️ Community choice
The entry the community likes most. Every participant with a reproduction and at least one build entry is in the running.🏆 $1000 in Modal credits from 

## What each entry needs

 | Award category | What to submit

 | 🏗️ RL environment | Turn a key skill from the paper (for example an algorithm, a kernel or an estimator) into a task where an agent's attempt is scored automatically. Submit the environment as a public Hub dataset in Harbor or OpenEnv format, tagged rl-environment plus harbor or openenv, with the task prompt, the environment (for example a Dockerfile) and the verifier that computes the reward. Also submit a public Hub model post-trained on the environment (GRPO or another RL or fine-tuning method). Its model card shows the base vs. trained reward on held-out tasks and how you checked for reward hacking. Example: environment (https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251) and trained model (https://huggingface.co/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-rl-qwen3-8b).

 | 🧩 Workflow app | A public gr.Workflow Space with pinned requirements that runs the paper's method side by side with earlier work on the same input, or connects it to another model to make something new. We look mostly at the creativity and design of the pipeline, less at the UI. The README has a section written by you on why you built this workflow and why it helps the ML community. Example (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber).

 | 📊 Explainer | A public, interactive, single-page Space (Gradio or static HTML) that fits on about one screen and explains a concept from the paper that you found confusing, for a general technical audience (for example a computer science undergraduate). We look at the UX and at how well it explains. The README has a section written by you on why you chose this concept, what was confusing about it and how your Space explains it. Example (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-razer).

 | 🧨 Falsification | A reproduction with a falsified verdict, the script in your Space that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code).

 | ✨ Open artifact | A link to the model, dataset or tool that came out of your reproduction, public on the Hub, with a card that explains it.

 | ⚡ Reproduction on Modal | Tick "The experiments ran on Modal" in the submission form, and enter at least one of the five build categories above.

 How to take part

## Four steps

 1
## Register
Registration closed on Nov 29. If you registered, you are in. Eligible* participants have received their credits by email. Join us on Discord (https://discord.gg/PPKUsJ9s9J).

 2
## Choose papers
Pick up to 5 papers from our claim list (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers): 2,075 NeurIPS 2026 papers, each with its claim. Open any paper in ML Intern with one click.

 3
## Reproduce
Run the experiments. Keep your code, outputs and logs. Then build entries for the award categories you want.

 4
## Submit
Put your work in a public Space and send it through the submission form Opens Dec 5. You can edit and resubmit until the deadline: Dec 13, 23:59 Anywhere on Earth.

 Your research stack

## Do the research on Hugging Face

 The goal of the hackathon is to do real AI research on Hugging Face infrastructure: your agent runs the experiments, keeps track of them, and publishes what it makes, all on the Hub.

 🧰 First, give your agent the Hugging Face CLI. Install the hf CLI and its agent Skill so your agent knows how to work with everything below. Run hf skills add --global to add the Skill for Claude Code, Codex, Cursor and other agents. Set up the CLI for agents (https://huggingface.co/docs/hub/agents-cli)

 Compute
## ⚙️ Jobs
Run training and evaluation scripts on CPUs and GPUs in the cloud. Jobs docs (https://huggingface.co/docs/hub/jobs-overview)

 Work in progress
## 🪣 Buckets
Keep checkpoints, logs and other intermediate files while you work. Buckets docs (https://huggingface.co/docs/hub/en/storage-buckets)

 Final artifacts
## 📦 Model & dataset repos
Publish the models you train and the datasets you build, each with a card that explains it. Repositories docs (https://huggingface.co/docs/hub/repositories)

 Experiment tracking
## 📈 Trackio
Log the metrics of every run and compare runs in a dashboard. Trackio on GitHub (https://github.com/gradio-app/trackio)

 Models
## 🔌 Inference Providers
Call open models through one API, for example as baselines, judges or to generate data. Inference Providers docs (https://huggingface.co/docs/inference-providers/en/index)

 Demos
## 🚀 Spaces
Show your results in an app or a page that anyone can open. Your submission goes in a public Space too. Browse Spaces (https://huggingface.co/spaces)

 ⚡ Need more GPUs? Use your $100 in Modal credits to run experiments on Modal (https://modal.com). Whatever compute you use, publish your code, logs, results and agent trace on the Hub. Modal docs (https://modal.com/docs)

 The claim list

## One paper, one central claim

 The claim list (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers) is live: 2,075 NeurIPS 2026 papers with released code or model weights. For each paper we picked one central claim, a table or figure in the paper. Each card shows the paper's background and method, the claim, what would falsify it, and the table or figure itself (or where to find it in the PDF). Search by keyword, filter by research area, or hit Random paper. One click on Open in ML Intern starts a session with the task filled in. Each paper is listed by its arXiv ID (for example 2410.13735).

- Why one list? Everyone works on clear, checked claims, and we can compare your result with other people who reproduced the same paper.

- Papers without a central result, such as pure theory papers, are not on the list.

 📄 Browse the claim list (https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers)

 What to submit

## One public Space per paper

 For each paper, your Space must contain:

 | Item | What it means

 | Code | One script that runs the experiment from start to finish.

 | Environment | The exact software versions you used (for example requirements.txt, uv.lock or a Dockerfile).

 | Results | The number the paper reports and the number you got.

 | Logs | The full output of each run, including runs that failed.

 | Verdict | Verified, falsified or inconclusive, with a short reason.

 | Agent trace | The log of your AI agent session, saved to a Hub dataset. ML Intern has a “Publish Trace” button for this.

 Then fill in the submission form. It is a Gradio app that checks your Space and records your submission. AI agents can submit through the same form, because it is also an MCP server. The form asks for your Space and the paper's arXiv ID, your verdict, the main takeaway in your own words, the agent you used, whether your experiments ran on Modal, the link to your agent trace, your award categories (at least one) with links to your entries, and your teammates if you work in a team.

 ✅ The form shows a checklist of what looks complete and what looks missing. It is a guide to help you send a complete submission: it reads your files automatically, so it can miss things. Judges look at your Space itself.

 Rules

## Keep it open and honest

- Up to 5 papers per person, all from the claim list.

- At least one build entry. To compete for any award, enter at least one of the five build categories. The submission form does not accept a submission without one.

- Any AI agent is allowed. ML Intern is the main focus of the hackathon. Claude Code, Codex, Cursor, Lor and others are welcome if you follow the same public upload rules.

- Everything is public: code, environment, results, logs and agent trace.

- Be honest about scale. If you trained for fewer steps or used less data than the paper, say so.

- Write the takeaway yourself. The submission form asks for the main takeaway of your reproduction in your own words. Answers that are clearly written by an agent are disqualified.

- Falsified claims need proof: a script that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code).

- Remove personal data from your logs and trace before you publish them. You are responsible for what you publish. The submission form flags keys, tokens, email addresses and home folders it finds in your Space.

- Changes after the deadline do not count. The deadline is Dec 13, 23:59 Anywhere on Earth. We judge your Space as it was at your last submission.

- Teams: work solo or in a team of up to 5. One person submits each Space and lists the teammates in the form. The 5-paper limit applies to each team member. · Terms: the Hugging Face Terms of Service (https://huggingface.co/terms-of-service) apply; hackathon terms and conditions Work in progress

 Judging & leaderboard

## How entries are judged

- Numbers: we re-run your code and compare the result with the number in the paper.

- Figures and plots: scored with a rubric, by AI judges and then by people. TBD

- Award categories: each category is judged separately, against what the entry needs (see What each entry needs under Award categories).

- Leaderboard: a live leaderboard will show submissions as they come in TBD

 Full judging criteria: TBD

 Prizes

## Prizes for each award category

 🎉 Over $11,000 in prizes.

 | Award category | Prize

 | 🏗️ Best RL environment | $1000 in LLM credits on Maritime (valid for 1 year), judged with the Maritime team 

 | 🧩 Best workflow app | $1000 in Modal credits 

 | 📊 Best explainer | $1000 in Modal credits 

 | 🧨 Best falsification | $1000 in Lor credits from Mirendil, judged with the Mirendil team 

 | ✨ Open artifact | $1000 in Modal credits 

 | 🗳️ Community choice | $1000 in Modal credits 

 | ⚡ Best Reproduction on Modal | $5,000 in Modal credits 

 Credits & tools

## What you get

## ⚡ GPU credits on Modal
$100 in Modal (https://modal.com) credits for each of the first 1000 eligible* participants. You need a Modal account with a credit card on file (used for account verification). How to claim: see the email we sent to eligible* participants.

## 🌳 Lor credits from Mirendil
$200 in credits for Lor (https://mirendil.com/news/meet-lor/), Mirendil's agentic coding and research tool, for each of the first 500 eligible* participants, then $100 for each of the next 1,000. Lor agents get access to compute, run experiments and can iterate for days. Valid for 1 month, no credit card needed. How to claim: see the email we sent to eligible* participants.

## 🚢 LLM credits on Maritime
$50 in LLM credits on Maritime (https://maritime.sh) for each of the first 1000 eligible* participants, valid for 1 year. How to claim: see the email we sent to eligible* participants.

## 💳 Hugging Face credits
$20 for each of the first 1000 eligible* registered participants, then $10 for each eligible* participant who registers after that. We emailed eligible* participants a coupon link to claim them.

## 🤖 ML Intern
Hugging Face's AI agent for ML work. It can read papers, write code, run jobs and save results to the Hub. Try ML Intern (https://huggingface.co/chat/?mode=ml-intern)

## 📮 Submission form
A Gradio app and MCP server that checks your Space and records your submission. Link: Opens Dec 5

 Timeline

## Key dates

 | Date | What happens

 | Nov 13 (00:00 GMT) | Registration opens

 | Nov 29 | Registration closed

 | Nov 30 | Hackathon starts · live now

 | From Nov 30 | Credits emailed to eligible* participants ✅ sent

 | Dec 2, 9am PT | Modal office hours, live on YouTube: watch the stream (https://www.youtube.com/live/xIISDN1iFe8)

 | Dec 3, 10am PT | Mirendil office hours, live on YouTube: watch the stream (https://www.youtube.com/live/2Dn7iRX1S5U)

 | Dec 5 | Submission form opens

 | Dec 13 | Submission deadline (23:59 Anywhere on Earth)

 | Late December | Winners announced

 After the hackathon

## Everything stays open

 We will publish the claim list, all submissions, award entries, agent traces and verdicts as open datasets on the Hub. Anyone will be able to see which NeurIPS 2026 results were reproduced.

 FAQ

## Questions

 Do I have to use ML Intern?No. You can use any agent, for example Claude Code, Codex, Cursor or Lor. Say what you used in the submission form. ML Intern is the main focus of the hackathon.

 Do I have to use Modal?No. Modal credits are extra GPU compute for anyone who wants it. You only need to run your experiments on Modal to compete for the Best Reproduction on Modal award. Like everyone, you also enter at least one of the five build categories (RL environment, workflow app, explainer, falsification or open artifact), so you are in the running for more than one award.

 What if I cannot reproduce the result?Submit it anyway. A careful “falsified” or “inconclusive” verdict is a useful result.

 Which awards can I compete for?Any of them. Reproducing at least one paper is the required first step. Then enter at least one of the five build categories (RL environment, workflow app, explainer, falsification or open artifact), or as many as you like. Without a build entry you cannot win any award. With one, you are also in the running for Community choice, and for Best Reproduction on Modal if your experiments ran on Modal.

 Why only 5 papers?We want careful work on a few papers, not quick work on many.

 Can I change my submission?Yes, as many times as you like until the deadline.

 Can I still register?No. Registration closed on Nov 29, the day before the start.

 When do I get my credits?They have been sent, to eligible* participants only. We emailed you a coupon link for your HF credits and how to claim each sponsor's credits (Modal, Lor and Maritime). Can't find the email or can't claim a credit? Ask on Discord (https://discord.gg/PPKUsJ9s9J).

 Who can get the participant credits?Only eligible participants: real people who registered with their own Hugging Face account. Bot, spam, duplicate or throwaway accounts do not get credits from Hugging Face or from any sponsor. See the note at the bottom of this page.

 What happens to my submission?All submissions are public and open-sourced, and may be used to build open datasets and benchmarks.

 Questions: Discord (https://discord.gg/PPKUsJ9s9J) · @Gradio (https://x.com/Gradio) on X

 By taking part you agree to the Hugging Face Terms of Service (https://huggingface.co/terms-of-service), the Hugging Face Code of Conduct (https://huggingface.co/code-of-conduct) and the Content Policy (https://huggingface.co/content-policy). Hackathon terms and conditions Work in progress

 * Eligible participants: participant credits (from Hugging Face, Modal, Maritime and Mirendil) go only to real people who registered with their own, genuine Hugging Face account. Bot accounts, spam accounts, and duplicate or throwaway accounts created to collect credits are not eligible and will be removed from the count. The organisers decide eligibility and may review accounts before sending credits.

