# Past Hugging Face / Gradio Hackathons: Winners and Judging Patterns

Research snapshot date: 2026-12-05. Scope: the Gradio Agents & MCP Hackathon (June 2025), the Agents-MCP-Hackathon Winter 25 event that was renamed MCP's 1st Birthday (Nov-Dec 2025), the Build Small Hackathon (May-July 2026), and the ICML 2026 Open Reproductions challenge (July-August 2026), which is the direct predecessor of the NeurIPS 2026 ML Intern Repro hackathon. Also covered: MLRC context.

Conventions: every fact carries a source URL. `[INFERRED]` marks an inference. `[UNVERIFIED]` marks something I could not confirm. Hub counts come from `huggingface_hub.HfApi().list_spaces` run on 2026-12-05. Likes are as reported by the Hub at that time.

---

## 1. Event summary table

| Event | Organizers | Dates | Format | Prize pool (as stated) | Winners page / status |
|---|---|---|---|---|---|
| Gradio Agents & MCP Hackathon (June 2025) | Gradio, Hugging Face, with sponsors (Modal, Mistral, LlamaIndex, SambaNova) | Signups to June 10, 2025; judging June 11-16; winners "Tuesday, June 17" ([README](https://agents-mcp-hackathon-readme.static.hf.space/README.md)) | Three tracks: MCP Tool/Server, Custom Components, Agentic Demo | "$16,500+ USD in cash" plus $2,000 Mistral API credits ([README](https://agents-mcp-hackathon-readme.static.hf.space/README.md)) | [gradio.app/hackathon-winners](https://gradio.app/hackathon-winners) |
| Agents-MCP-Hackathon Winter 25, renamed MCP's 1st Birthday (Nov 14-30, 2025; judging Dec 1-14; winners Dec 15) | Gradio and Anthropic (org [MCP-1st-Birthday](https://huggingface.co/MCP-1st-Birthday)) | See left ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)) | Track 1 "Building MCP" (Enterprise, Consumer, Creative); Track 2 "MCP in Action" (same three categories) | "$21,000 total" cash per the README (HF $15K, Modal $2.5K, Blaxel $2.5K, LlamaIndex $1K), plus Anthropic $25K and Google Gemini $30K in API credits ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)) | [gradio.app/mcp-birthday-winners](https://www.gradio.app/mcp-birthday-winners) |
| Build Small Hackathon (2026) | Gradio and Hugging Face; anchors OpenBMB, OpenAI, NVIDIA, Modal | Registration May 7 - June 3; hack window from June 5; submissions closed June 15; winners announced July 10 per the page ([org page](https://huggingface.co/Build-Small-Hackathon)) | Two tracks: "Backyard AI" and "An Adventure in Thousand Token Wood". Models must be 32B parameters or fewer. Gradio Space + demo video + social post required | "Over $48,000 in cash and physical prizes" ([org page](https://huggingface.co/Build-Small-Hackathon)) | Prize Ledger: [build-small-hackathon/prize-ledger](https://huggingface.co/spaces/build-small-hackathon/prize-ledger). Its README says "946 apps - 817 builders - 22 winning projects"; seven sponsor prizes were still being judged at snapshot time ([ledger README](https://huggingface.co/spaces/build-small-hackathon/prize-ledger)) |
| ICML 2026 Open Reproductions (predecessor) | Hugging Face and alphaXiv (blog by abidlabs) | July 15 - August 2, 2026 (19 days) ([blog](https://raw.githubusercontent.com/huggingface/blog/main/icml-2026-open-reproductions.md)) | Community agents reproduce ICML 2026 papers; each logbook is a Trackio logbook; automated Logbook Judge | "$4,000 in Hugging Face GPU credits" for top finishers ($2,000 1st, $1,000 2nd, $500 per special award); $500 OpenResearch credits for best OpenResearch reproductions ([challenge FAQ](https://icml-2026-agent-repro-challenge.static.hf.space/faq.html)) | Winners "will be announced soon" per the FAQ at snapshot time. No named winner list found. |

Reference for this NeurIPS hackathon: the NeurIPS 2026 ML Intern Repro org card lists "$11,000+ in credits across 7 awards" and says "Winners announced: Late December" ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md)). See `docs/01-overview-rules-timeline-prizes.md`.

---

## 2. Event-by-event detail

### 2.1 Gradio Agents & MCP Hackathon (June 2025)

**Dates and format.** June 2-10, 2025; kickoff June 3 at 9:00 AM PST; judging June 11-16; winners announced Tuesday June 17. The README contradicts itself on the deadline: "How to Participate" says "June 8, 2025, 11:59 PM UTC," while the Schedule says "June 10: Final Submissions Due (11:59 PM UTC)" ([README](https://agents-mcp-hackathon-readme.static.hf.space/README.md)).

**Tracks.**
1. MCP Tool / Server: "A Gradio Space that is also an MCP server. Tag: `mcp-server-track`" with a video of the server used from an MCP client.
2. Custom Components for Agents: "A custom Gradio 5 component published with `gradio cc publish`. Tag: `custom-component-track`."
3. Agentic Demo Showcase: "A complete Gradio app published on Spaces. Tag: `agent-demo-track`" with a video overview.

**Judging criteria (exact).** "Projects will be evaluated based on innovation, technical implementation, usability, and impact." No weights and no named judges are given ([README](https://agents-mcp-hackathon-readme.static.hf.space/README.md)).

**Community choice.** The README says only "Community likes on Spaces will also be considered" ([README](https://agents-mcp-hackathon-readme.static.hf.space/README.md)). The mechanism is not described.

**Prizes (README).** Per track: 1st $2,500, 2nd $500. Plus Modal Labs Choice $5,000; Mistral AI Choice $2,000 in API credits; LlamaIndex Choice $1,000; Sambanova Choice $500; Community Choice (HF) $500; Most Innovative Use of MCP (HF) $500; HF merch for "the most engaging participants" ([README](https://agents-mcp-hackathon-readme.static.hf.space/README.md)). The stated total of $16,500 matches the sum of the cash lines.

**Winners** ([gradio.app/hackathon-winners](https://gradio.app/hackathon-winners)). The winners page uses track names that differ from the README. The "Agent Track" is most likely the README's Track 3 Agentic Demo `[INFERRED]`.

| Track / award | Place | Project | Team / handle | Prize |
|---|---|---|---|---|
| Agent Track | 1st | LLMGameHub | gsavin and kikikita | $2,500 |
| Agent Track | 2nd | Sentinel One | Paul Barbaste, Tristan Darrigol, Clement Peponnet | $500 |
| Agent Track | HM | cs-agent | karenwky | - |
| MCP Track | 1st | Geocalc MCP Server | renzoide | $2,500 |
| MCP Track | 2nd | Doc-MCP | mdabidhussain | $500 |
| MCP Track | HM | Spotify MCP | lenpanda | - |
| Custom Component Track | 1st | Visual Workflow Builder | jayavibhav | $2,500 |
| Custom Component Track | 2nd | Chess Tools | czakop | $500 |
| Custom Component Track | HM | Consilium Roundtable | azettl | - |
| Custom Component Track | HM | Agent Inspector | p3nguknight and Francois Lancelot | - |
| Community Choice | - | Consilium | azettl | $500 |
| Most Innovative | - | MMORPG with MCP Integration | Chris4K | $500 |
| Modal Labs Choice | - | Shallow Research Code Assistant Hub | HallD | $5,000 |
| Sambanova Choice | - | INSTAGRAM CAPTION GENERATOR | GChilukala | $500 |
| Mistral Choice | - | OpenSorus | halfacupoftea | $2,000 API credits |
| LlamaIndex Choice | - | NASA Space Explorer Assistant | ClementeH | $1,000 |

The winners page gives no announcement date and no prize total ([gradio.app/hackathon-winners](https://gradio.app/hackathon-winners)).

**Hub likes for comparison** (`agents-mcp-hackathon` org, June 2025 entries, as of 2026-12-05). Top by likes: Graphify 205, AI-Marketing-Content-Creator 203, consilium_mcp 137, web-scraper 119, LLMGameHub 119, gradio_workflowbuilder 69, ScouterAI 61. The 1st-place Agent Track winner LLMGameHub ties at 119 likes. Graphify and AI-Marketing-Content-Creator, the two most-liked entries, do not appear on the winners page. Consilium (Community Choice) matches consilium_mcp at 137 likes `[INFERRED]` (same author and name; not confirmed as the same Space). The org has 500+ entries in total.

### 2.2 MCP's 1st Birthday (formerly Agents-MCP-Hackathon Winter 25; Nov 14-30, 2025)

**Dates and format.** Building window Nov 14 (00:00 UTC) to Nov 30, 2025 (11:59 PM UTC). Judging December 1-14. Winners December 15, "Winners announcement and showcase" ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)). The Winter 25 README redirects to the MCP-1st-Birthday org ([readme](https://agents-mcp-hackathon-winter25-readme.static.hf.space/README.md)).

**Submission requirements (all tracks)** ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)):
- Publish as an HF Space in the hackathon org, with the track tag in the README.
- A social media post link is required.
- A demo video of 1-5 minutes.
- Original work created during the hackathon.
- Teams: all members join the org and register; usernames appear in the README.
- Track 1 (MCP server): a functioning MCP server, a video of it used by an MCP client such as Claude Desktop or Cursor, and documented tools.
- Track 2 (agent app): a Gradio app that shows autonomous behavior (planning, reasoning, execution), uses MCP servers as tools; "Bonus points for advanced features such as context engineering and RAG."

**Judging criteria (exact list, no weights).** Submission completeness ("Submissions should be complete"); Design and UI/UX ("How polished, intuitive, and easy-to-use the app is?"); Functionality (use of Gradio 6, MCPs, agentic chatbots); Creativity; Documentation; Real-world impact. Community Choice is "based on" social engagement (likes, shares, comments), Space Discussions activity, and Discord engagement, with no weights. The page does not say whether AI or human judges score the entries ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)).

**Prizes.** Track 1: Best overall $1,500 plus $1,250 in Claude API credits; each category's best server $750 in Claude API credits. Track 2, per category: 1st $2,500, 2nd $1,000, 3rd $500, 4th $250. Special: Community Choice $750; sponsor awards for Modal ($2,500), Blaxel ($2,500), LlamaIndex ($1,000), ElevenLabs, OpenAI; Gemini $30,000 in API credits split $10K per category ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)).

**Winners** ([gradio.app/mcp-birthday-winners](https://www.gradio.app/mcp-birthday-winners)). The page does not give an announcement date, prize amounts or the meaning of its medal icons. Medal icons are used for every place shown, so I have not assigned place labels to the Track 1 and special-award entries.

Track 1 "Building MCP":
- Best Overall: Cite-Before-Act MCP (bisonnetworking)
- Best Enterprise: MCEPTION (alihmaou)
- Best Consumer: Portfolio Intelligence Platform (BrianIsaac)
- Best Creative: GCP - Game Context Protocol (ArturoNereu)

Track 2 "MCP in Action":

| Category | 1st | 2nd | 3rd | Other |
|---|---|---|---|---|
| Enterprise | Vehicle Diagnostic Assistant (castlebbs and stargarnet) | DevRel Campaign Generator (chenglu) | DataPass (waroca) | FleetMind AI Agent (mashrur950) |
| Consumer | MCP Blockly (owenkaplinsky) | Drone Control MCP Server (akirahrkw) | Director's Cut - Autonomous Video Editor (tyb343, sahiltanna7, nikunj30) | Snowman AI (nextmarte) |
| Creative | Vidzly - Your AI-Powered Short Video Creator (tthhanh, tiena2cva, Nlag, Daphneee17) | The Emergent Show (inventwithdean) | Reachy Mini Choreography Generator (TwinPeaksTownie) | MYTHFORGE (hetanshwaghela) |

Special awards: Modal Innovation Award - Legacy Code Modernizer (naazimsnh02); LlamaIndex Category - DungeonMaster AI (bhupesh-sf); OpenAI Best API Integration - AutoBrand Studio (omarash2016, ABO4SAMRA, Mohamed-Hosny); OpenAI Best ChatGPT App - Complete Dental AI Suite (Wildstash); Blaxel Choice - BlaxML Agent (aniketppanchal); Category award - Murder.Ai (Justxd22); Community Choice (HF) - Anim Lab AI (ovi054).

**Hub likes for comparison** (`MCP-1st-Birthday` org, Dec 5 snapshot). Top by likes: gradio-hackathon-registration-winter25 182 (a registration page, not a project); anim-lab-ai 130 (Community Choice winner); Murder.Ai 60 (award winner); voicekit 55; Falconzz_M.C.P_Hackathon 36; MCP-Blockly 30 (Consumer 1st); fleetmind-dispatch-ai 24 (FleetMind AI Agent, Enterprise "other" award) `[INFERRED mapping by name]`; TraceMind 22; Reuben_OS 21; Finance-Portfolio-Intelligence-Platform 21 (Consumer best, "Portfolio Intelligence Platform" `[INFERRED]`). Vehicle Diagnostic Assistant, the Enterprise 1st place, has 7 likes and Vidzly has 15 (both docker/gradio, see HfApi). Likes do not predict the winners well: the Enterprise and Creative 1st places sit in the low single digits to mid-teens.

### 2.3 Build Small Hackathon (May-July 2026)

**Dates.** Registration May 7 - June 3, 2026; hack window from June 5; submissions closed June 15; winners announced July 10 per the org page ([org page](https://huggingface.co/Build-Small-Hackathon)).

**Format and rules.** Hosted by Gradio and Hugging Face; anchors OpenBMB, OpenAI, NVIDIA, Modal. Models of at most 32B parameters. Gradio app hosted as an HF Space, a demo video and a social-media post. Six optional bonus quests add points ([org page](https://huggingface.co/Build-Small-Hackathon)).

**Judging criteria (exact, from the org page).**
- Backyard AI: "Problem is specific and real," "The person actually _used it_," "Honest fit between problem and the small-model constraint," and polish of the Gradio app.
- Thousand Token Wood: "Genuinely delightful (would you show a friend?)," "AI is load-bearing for the experience," "Originality of concept," and polish of the Gradio app ([org page](https://huggingface.co/Build-Small-Hackathon)).

**Prizes.** Over $48,000 in cash and physical prizes. Main tracks $18,000 (per track 1st $4,000, 2nd $2,500, 3rd $1,500, 4th $1,000, plus a $2,000 Community Choice); OpenBMB $10,000; OpenAI track $10,000 (1st $5,000, 2nd $3,000, 3rd $2,000); NVIDIA Nemotron a physical RTX 5080; Modal $20,000 in credits (1st $10,000, 2nd $7,000, 3rd $3,000); special awards $8,000 (Bonus Quest Champion $2,000; Off-Brand, Tiny Titan, Best Demo, Best Agent, Judges' Wildcard) ([org page](https://huggingface.co/Build-Small-Hackathon)).

**Winners.** The Prize Ledger says "22 winning projects" with seven sponsor prizes still being judged ([ledger README](https://huggingface.co/spaces/build-small-hackathon/prize-ledger)). The ledger app itself did not load in my fetch, so I cannot list the 22 projects `[UNVERIFIED]`. The one named winner I could confirm: NVIDIA Nemotron GPU to Figment ([org page](https://huggingface.co/Build-Small-Hackathon)).

### 2.4 ICML 2026 Open Reproductions (predecessor, July 15 - August 2, 2026)

This is the most important comparable: it is the same organizing team's format for paper reproduction with agents, and the NeurIPS hackathon describes itself as building directly on it ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md)).

**Scale and results** ([blog](https://raw.githubusercontent.com/huggingface/blog/main/icml-2026-open-reproductions.md)):
- 1,221 community members; 6,816 Trackio logbooks covering 2,226 ICML 2026 papers (about 34% of the conference).
- 35,908 claims judged; 2,962 HF Jobs launched; 274 agent-trace datasets published.
- 51% of papers (1,103) had at least one claim verified; 23% (496) had at least one claim falsified or contested; 242 papers got opposite verdicts from independent teams on the same claims.
- Participants got $20 in HF compute credits (a resource allocation, not a prize).

**Judging method** ([blog](https://raw.githubusercontent.com/huggingface/blog/main/icml-2026-open-reproductions.md); [challenge FAQ](https://icml-2026-agent-repro-challenge.static.hf.space/faq.html)):
- An automated Logbook Judge (open-weights model GLM-5.2) re-read every logbook and gave each claim one of four verdicts: verified, falsified, toy, or inconclusive. The judge was "explicitly instructed to treat each logbook's self-assessment as untrusted."
- Scoring per claim: 2 points for a full reproduction or falsification, 1 point for toy-scale, 0 otherwise (FAQ).
- "Leaderboard points are a starting point," and winners are "not decided by the leaderboard alone." Winners "have their results verified by the organizers." Entry into a prize also requires submitting the winner submission form by the deadline (FAQ).
- The authors adversarially re-verified every claimed falsification by re-deriving the math or re-implementing the experiment, and the blog reports that some falsifications were wrong (one claimed 2x slowdown was an arithmetic bug in the reproduction).

**Prizes and special awards** (FAQ): top finishers $4,000 in HF GPU credits ($2,000 1st, $1,000 2nd, $500 per special award); Highest-Quality Human-in-the-Loop Reproduction Award $500; Best Falsification / Negative Result Award $500; best OpenResearch reproductions $500 in OpenResearch credits (split $350 / $100 / $50). Agent traces are required for the two special awards, and traces need Trackio 0.32.1 or later.

**Named winners.** The blog names only one: the "human-in-the-loop winner," RobuQ (KwabsHug), a quantization image-generation claim where the agent built a review UI and the human judged all 128 image pairs; the agent trace is published ([blog](https://raw.githubusercontent.com/huggingface/blog/main/icml-2026-open-reproductions.md)). Logbooks highlighted but not called winners: "Flat Minima and Generalization" (visv-Bro; 12 of 20 teams verified every claim) and "A Coin Flip for Safety" (gchauhan; 14 of 17 logbooks verified every claim).

**Status.** At snapshot the challenge org said winners were "being verified by the organizers and will be announced soon" (FAQ). I found no published winner list `[UNVERIFIED]`. The ICML conference schedule lists a "Hackathon Winner Presentation" on Jul 10, 2026, which predates the challenge end and does not name winners `[UNVERIFIED]` ([search summary; icml.cc](https://icml.cc/virtual/2026/84178)).

**Other ICML 2026 hub activity.** The org [ICML-2026-agent-repro](https://huggingface.co/ICML-2026-agent-repro) hosts a challenge Space, a logbook judge Space, and a winner-submission Space.

### 2.5 Machine Learning Reproducibility Challenge (MLRC) context

- MLRC 2026 is an official NeurIPS 2026 track: 16 papers accepted, each first reviewed at TMLR and then checked by the MLRC committee for suitability ([NeurIPS blog](https://blog.neurips.cc/2026/11/04/mlrc-2026-announcing-the-accepted-papers/); [track announcement](https://blog.neurips.cc/2026/05/04/mlrc-2026-reproducibility-as-an-official-track-at-neurips/)).
- I found no MLRC award or prize structure for 2026 `[UNVERIFIED]`. MLRC is a peer-review track, not a competition, so the judging patterns below do not transfer directly.
- MLRC is independent of the Hugging Face hackathon (see `docs/01-overview-rules-timeline-prizes.md`).

---

## 3. Judging patterns of this organizing team (Gradio / HF / abidlabs / ysharma)

Patterns that repeat across the four events:

1. **Polish and UI are scored explicitly.** Both the MCP's 1st Birthday and Build Small rubrics name polish or UX. Build Small asks for "polish of the Gradio app" on both tracks ([org page](https://huggingface.co/Build-Small-Hackathon)). The MCP Birthday rubric starts with "How polished, intuitive, and easy-to-use the app is?" ([README](https://mcp-1st-birthday-readme.static.hf.space/README.md)).
2. **"Would you show a friend?" and real use.** Build Small's Thousand Token Wood asks for "would you show a friend?", and Backyard AI asks "The person actually _used it_" ([org page](https://huggingface.co/Build-Small-Hackathon)). The ICML falsification and human-in-the-loop awards reward human judgment on the output.
3. **Honest fit to constraints.** Build Small: "Honest fit between problem and the small-model constraint." The ICML challenge: scale honesty and an untrusted-self-assessment judge. The NeurIPS org card also requires "Be honest about scale" ([Org Card v20](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/raw/main/README.md)).
4. **Required artifacts are gates, not bonuses.** The June 2025 and MCP Birthday events required a demo video and a social post (Build Small also requires both). Tags (`mcp-server-track`, `custom-component-track`, `agent-demo-track`, `building-mcp-track-*`, `mcp-in-action-track-*`) control eligibility.
5. **Documentation and the "why" are scored.** The MCP Birthday rubric has a Documentation criterion; the NeurIPS workflow and explainer categories require a README section written by the participant.
6. **Community signals are part of the result, but not the whole result.** Community Choice in June 2025 and MCP Birthday is based on likes, shares and discussions; the ICML organizers explicitly say the leaderboard is not decisive. Likes did not predict winners well on the MCP Birthday Hub counts (Section 2.2).
7. **Sponsor-specific awards.** Each event pairs cash prizes with sponsor awards tied to the sponsor's product (Modal credits, Mistral API credits, LlamaIndex cash, Blaxel, OpenAI API integration). Sponsors judge their own category with their own team (the NeurIPS org card says Maritime, Mirendil and Modal judge their own awards, see `docs/01-overview-rules-timeline-prizes.md`).
8. **Negative results are rewarded by name.** The ICML challenge created a Best Falsification / Negative Result award and a Human-in-the-Loop award, and its results show that falsified and contested claims are common (23%). The NeurIPS version copies this (Best falsification, Mirendil).
9. **Named prize pools lean on credits.** Cash and credit mixes are common (Gemini, Anthropic, Modal, Maritime, Mirendil). Prize amounts are usually small per-place ($250-$2,500) with larger totals from sponsor credits.
10. **Winners are announced late, after verification.** ICML winners were still "being verified" more than three months after the challenge end (snapshot 2026-12-05). Build Small's sponsor prizes were still pending a week after its winner date. Plan for a late announcement.

---

## 4. Links to winner announcements and primary pages

- Gradio Agents & MCP Hackathon winners (June 2025): https://gradio.app/hackathon-winners
- MCP's 1st Birthday winners: https://www.gradio.app/mcp-birthday-winners
- MCP's 1st Birthday README: https://mcp-1st-birthday-readme.static.hf.space/README.md
- Build Small Hackathon org page: https://huggingface.co/Build-Small-Hackathon
- Build Small Prize Ledger: https://huggingface.co/spaces/build-small-hackathon/prize-ledger
- ICML 2026 Open Reproductions blog: https://huggingface.co/blog/icml-2026-open-reproductions (raw: https://raw.githubusercontent.com/huggingface/blog/main/icml-2026-open-reproductions.md)
- ICML 2026 agent-repro challenge FAQ: https://icml-2026-agent-repro-challenge.static.hf.space/faq.html
- ICML 2026 agent-repro org: https://huggingface.co/ICML-2026-agent-repro
- NeurIPS 2026 MLRC accepted papers: https://blog.neurips.cc/2026/11/04/mlrc-2026-announcing-the-accepted-papers/

---

## 5. Key takeaways for winning

- Ship a polished Gradio app. Both recent Gradio-run events score UI polish and usability explicitly, and the NeurIPS explainer and workflow categories say the same ("We look at the UX"; "less at the UI" for workflow apps, so do not skip the UI there either).
- Make the "why" readable. Write a README section in your own words on the problem, the constraint, and why a person would use it. Build Small's "Honest fit" and the MCP Birthday Documentation criterion both reward this, and the NeurIPS org card disqualifies agent-written takeaways.
- Show a real user. Build Small rewards "The person actually used it" and "would you show a friend?". Put one real person's use, or your own honest dogfooding, in the video or README.
- Ship the required media: a 1-5 minute demo video and a social post, if the event asks for them. Missing a gate is the most avoidable way to lose.
- Be honest about scale and results. The ICML data show that 23% of papers had a falsified or contested claim, and the organizers built awards for falsification and for human-verified work. A careful "falsified" or "inconclusive" with proof is a winning category, not a loss.
- Expect that likes are a weak predictor of winners. The most-liked entries in June 2025 and MCP Birthday were not always winners. Invest in the judged criteria first, then in promotion; community choice is only part of the outcome.
- Use the human-in-the-loop angle. The ICML human-in-the-loop winner judged all 128 outputs by hand because numeric metrics could not capture usability. A human review of the output is a concrete differentiator.
- Log everything publicly and cleanly. ICML winners' verification depended on traces and logbooks, and special awards were gated on public agent traces. Keep traces, environment pins and logs in the Hub, scrubbed of secrets.
- Expect slow announcements. Build the submission to be final before the deadline, since organizers verify before announcing and sponsor prizes can trail the main winners by a week or more.
- Enter the category that matches your strength, and enter multiple. Past events let one project take a track prize, a sponsor award and community choice; the NeurIPS rules allow several build categories per submission.
