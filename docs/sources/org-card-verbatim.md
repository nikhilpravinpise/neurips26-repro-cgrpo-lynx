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
<!--
Org card v20 (4 Dec 2026): submission rules. Everyone enters at least one of the five build categories after reproducing (Best Reproduction on Modal and Community choice come on top); new "What each entry needs" table with Abubakar's per-category rules and example entries; takeaway must be written by the participant; teams: one person submits and lists teammates; deadline Dec 13, 23:59 AoE; submission form opens Dec 5 (step 4, credits card, timeline row) with what it asks; "No build entry, no award" callout, rule and FAQ; TBDs removed: PII-tool promise (form flags keys/emails/home folders), category criteria (point to the table), NeurIPS-plans line, "more sponsors"; terms point to HF Terms of Service (hackathon T&Cs work in progress); winners late December and that its checklist is a guide; stale "folder layout / starter template" callout and the old form questions removed; FAQ on Modal and awards reworded. Previous: v19 (2 Dec 2026): credits are out (all four sent to eligible participants) - status box, step 1, credit cards, timeline, FAQ reworded; status box highlights that eligible submissions must be fully public on the HF Hub with PII scrubbed; Modal award no longer a full-width "Top prize" card - same-size tile placed just before Community choice, with its original text ("Details TBD" removed from it and from Best RL environment) (Abubakar); "top prize" removed from the Prizes fact; Modal row moved to the bottom of the prize table; Modal FAQ reworded (Yuvi); timeline: Modal office hours Dec 2 9am PT with YouTube link, Mirendil office hours Dec 3 10am PT with YouTube link. Previous: v18 (2 Dec 2026): dark-mode contrast fix (Abubakar). HF styles its own .prose .note class (grey text in dark mode, sky-blue in light, with !important), so our .note boxes are renamed .callout with explicit ink text; the hero .lead also gets explicit ink (HF dark mode greyed it). Do not use the class name "note" in this card. Previous: v17 (30 Nov 2026): Dec 1 timeline row trimmed to "Modal office hours, live on YouTube" (session content not confirmed). Previous: v16 (30 Nov 2026): claim list live (Papers Space public, 2,075 papers, one claim each): status bar line + "Pick your papers" button, step one / step 2 / claim-list section rewritten in the present tense, the two "coming" tags on the claim list removed, stale example ID replaced by the arXiv ID. Previous: v15 (30 Nov 2026): registration closed (Nov 29), hackathon live, status bar on top saying credits are being sent to eligible* participants; Register button replaced by a closed badge; step 1, timeline and FAQ updated; new banner (credits: up to $370 to eligible participants, $10k+ prizes); "more sponsors" tile removed; credit cards say claim info comes by email (HF credits via coupon link); claim list "live very soon". Previous: v14 (26 Nov 2026): Mirendil added as sponsor (Lor credits: $200 for first 500 eligible participants, $100 for next 1,000; Best falsification prize $1000 in Lor credits, judged with Mirendil); prize total now $11,000+; Lor named among allowed agents. Previous: v13 (26 Nov 2026): Modal added as main sponsor ($100 Modal credits for first 1000 eligible participants; new award Best Reproduction on Modal, $5k Modal credits; $1000 Modal credits each for Best workflow app, Best explainer, Open artifact, Community choice; Dec 1 livestream with Modal). Teams line: solo or up to 5. Previous: v11 (19 Nov 2026): tracks replaced by award categories (reproduce first, then compete in any; Best reproduction and Best integration removed), event banner on top, sponsor tiles (more coming), "eligible*" credits with anti-bot footnote, Maritime as sponsor ($50 LLM credits for first 1000 eligible participants, $1000 LLM credits for the RL environment track winner). Previous: v10 (18 Nov 2026): dates moved to Nov 30 - Dec 13, registration closes Nov 29. Previous: v9 (14 Nov 2026): tracks final, multiple tracks allowed, teams of 2-5, FAQ on off-list papers removed. Previous: v8 (14 Nov 2026). Dates final, registration + papers Space links, real Discord invite, credits $20 for first 1000, research stack section from live. Previous: v7 (6 Nov), v6 (2 Nov 2026). Based on the live v5 + feedback from Abubakar (core task for all, optional tracks with their own awards, one central claim per paper). Everything marked TBD or TENTATIVE is not decided yet.
Theme: warm "sticker board" - cream paper, solid HF orange and blue, cards with a hard offset shadow.
No gradient text, no dark background, no graph paper. Scoped to .nrh; no media queries.
-->
<style>
.nrh {
  --cream: #fffaf0;
  --ink: #1f2430;
  --muted: #5b6170;
  --orange: #ff9d00;
  --orange-soft: #ffe7bf;
  --blue: #3d5afe;
  --blue-soft: #e3e8ff;
  --green: #1f9d55;
  --green-soft: #dcf5e6;
  --red: #d64545;
  --red-soft: #fde2e2;
  --yellow-soft: #fff3c4;
  --edge: #1f2430;
  max-width: 980px;
  margin: 0 auto;
  background: var(--cream);
  color: var(--ink);
  font-family: ui-rounded, "SF Pro Rounded", "Nunito", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  font-size: 16px;
  line-height: 1.6;
  border: 2px solid var(--edge);
  border-radius: 22px;
  overflow: hidden;
}
.nrh * { box-sizing: border-box; }
.nrh .pad { padding: 30px clamp(18px, 4.5vw, 44px); }
.nrh h1, .nrh h2, .nrh h3 { margin: 0; padding: 0; border: 0; color: var(--ink); font-weight: 900; letter-spacing: -0.01em; }
.nrh h1 { font-size: clamp(34px, 6vw, 60px); line-height: 1.02; text-transform: uppercase; }
.nrh h1 .o { color: var(--orange); }
.nrh h2 { font-size: clamp(22px, 3vw, 28px); margin: 8px 0 12px; }
.nrh h3 { font-size: 17px; }
.nrh p { margin: 8px 0; }
.nrh a { color: var(--blue); font-weight: 700; }
.nrh b { color: var(--ink); }
.nrh ul, .nrh ol { margin: 8px 0; padding-left: 22px; }
.nrh li { margin: 5px 0; }
.nrh code { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.88em; background: var(--blue-soft); color: var(--ink); padding: 1px 6px; border-radius: 6px; }
.nrh .muted { color: var(--muted); }
.nrh .section { border-top: 2px dashed rgba(31, 36, 48, 0.18); }

/* pills and labels */
.nrh .pill { display: inline-block; background: var(--blue); color: #fff; font-weight: 900; font-size: clamp(18px, 2.6vw, 26px); padding: 4px 16px 6px; border-radius: 14px; }
.nrh .label { display: inline-block; background: var(--orange-soft); color: #8a4b00; border: 2px solid var(--edge); font-weight: 900; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; padding: 2px 10px; border-radius: 999px; }
.nrh .tbd { display: inline-block; font-size: 11px; font-weight: 900; letter-spacing: 0.06em; color: #7a5a00; background: var(--yellow-soft); border: 1.5px dashed #c99a00; border-radius: 999px; padding: 0 8px; vertical-align: 2px; text-transform: uppercase; }

/* banner + sponsor */
.nrh .banner { display: block; width: 100%; height: auto; margin: 0; border-bottom: 2px solid var(--edge); }
.nrh .by a { display: inline !important; }
.nrh img { margin: 0 !important; }
.nrh .by img.slogo { margin-left: 4px !important; }
.nrh .by img.slogo { height: 20px; width: auto; vertical-align: -3px; margin-left: 4px; display: inline; }
.nrh .sgrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); gap: 14px; margin-top: 14px; }
.nrh .stile { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 8px; min-height: 130px; background: #fff; border: 2px solid var(--edge); border-radius: 16px; padding: 16px; box-shadow: 4px 4px 0 var(--blue); }
.nrh .stile img { height: 34px; width: auto; display: block; }
.nrh .stile p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.45; }
.nrh .stile.soon { background: transparent; border-style: dashed; border-color: rgba(31, 36, 48, 0.4); box-shadow: none; color: var(--muted); font-weight: 800; }
.nrh .stile.soon .plus { font-size: 26px; line-height: 1; color: var(--orange); font-weight: 900; }
.nrh .fn { font-size: 13px; color: var(--muted); }
.nrh .stile.main { grid-column: 1 / -1; min-height: 150px; background: #fff; box-shadow: 6px 6px 0 var(--orange); }
.nrh .stile.main img { height: 46px; }
.nrh .stile.main p { font-size: 15px; color: var(--ink); max-width: 640px; }
.nrh .stile .tier { font-size: 11px; font-weight: 900; letter-spacing: 0.1em; text-transform: uppercase; color: #8a4b00; background: var(--orange-soft); border: 1.5px solid var(--edge); border-radius: 999px; padding: 0 10px; }
.nrh .card.feat { grid-column: 1 / -1; box-shadow: 6px 6px 0 var(--orange); background: #fff; }
.nrh .card.feat .tag { background: var(--orange); color: var(--ink); }
.nrh .card .by-sponsor { display: block; margin-top: 8px; font-size: 13px; font-weight: 800; color: var(--ink); }
.nrh .card .by-sponsor img { height: 15px; width: auto; vertical-align: -2px; display: inline; }

/* hero */
.nrh .hero { background: var(--cream); padding-top: 22px; }
.nrh .by { font-size: 15px; color: var(--muted); font-weight: 700; }
.nrh .with { font-size: clamp(22px, 3.4vw, 34px); font-weight: 900; color: var(--orange); margin-top: 4px; }
.nrh .lead { font-size: clamp(17px, 2.2vw, 19px); max-width: 720px; margin-top: 14px; }
.nrh .stickers { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; }
.nrh .sticker { display: inline-block; font-weight: 900; font-size: 13px; letter-spacing: 0.06em; padding: 5px 12px; border: 2px solid var(--edge); border-radius: 10px; box-shadow: 3px 3px 0 var(--edge); }
.nrh .sticker.v { background: var(--green-soft); color: var(--green); transform: rotate(-2deg); }
.nrh .sticker.f { background: var(--red-soft); color: var(--red); transform: rotate(1.5deg); }
.nrh .sticker.i { background: var(--yellow-soft); color: #8a6a00; transform: rotate(-1deg); }
.nrh .facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-top: 24px; }
.nrh .fact { background: #fff; border: 2px solid var(--edge); border-radius: 14px; padding: 10px 14px; box-shadow: 4px 4px 0 var(--orange); }
.nrh .fact .k { font-size: 12px; font-weight: 900; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.nrh .fact .v { font-size: 16px; font-weight: 900; margin-top: 2px; }
.nrh .btns { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 26px; }
.nrh .btn { display: inline-block; padding: 12px 22px; border: 2px solid var(--edge); border-radius: 14px; font-weight: 900; text-decoration: none; box-shadow: 4px 4px 0 var(--edge); }
.nrh .btn.main { background: var(--orange); color: var(--ink); }
.nrh .btn.alt { background: #fff; color: var(--ink); }

/* cards */
.nrh .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; margin-top: 10px; }
.nrh .card { background: #fff; border: 2px solid var(--edge); border-radius: 16px; padding: 16px 18px; box-shadow: 4px 4px 0 var(--edge); }
.nrh .card p { color: var(--muted); font-size: 15px; }
.nrh .card .tag { display: inline-block; font-size: 12px; font-weight: 900; letter-spacing: 0.08em; text-transform: uppercase; padding: 1px 10px; border-radius: 999px; margin-bottom: 6px; }
.nrh .t1 { box-shadow: 5px 5px 0 var(--blue); }
.nrh .t1 .tag { background: var(--blue-soft); color: var(--blue); }
.nrh .t2 { box-shadow: 5px 5px 0 var(--green); }
.nrh .t2 .tag { background: var(--green-soft); color: var(--green); }
.nrh .t3 { box-shadow: 5px 5px 0 var(--orange); }
.nrh .t3 .tag { background: var(--orange-soft); color: #8a4b00; }

/* steps */
.nrh .steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-top: 10px; }
.nrh .step { background: #fff; border: 2px solid var(--edge); border-radius: 16px; padding: 14px 16px; box-shadow: 4px 4px 0 var(--blue); }
.nrh .step .n { display: inline-block; width: 34px; height: 34px; line-height: 30px; text-align: center; border: 2px solid var(--edge); border-radius: 50%; background: var(--orange); font-weight: 900; }
.nrh .step h3 { margin-top: 8px; }
.nrh .step p { color: var(--muted); font-size: 15px; }

/* tables */
.nrh table { display: table; width: 100%; border-collapse: separate; border-spacing: 0; margin-top: 10px; font-size: 15px; background: #fff; border: 2px solid var(--edge); border-radius: 14px; overflow: hidden; }
.nrh th, .nrh td { padding: 9px 12px; text-align: left; vertical-align: top; border: 0; border-bottom: 1.5px solid rgba(31, 36, 48, 0.15); color: var(--ink); background: #fff; }
.nrh th { background: var(--orange-soft); font-weight: 900; }
.nrh tr:last-child td { border-bottom: 0; }
.nrh td:first-child { font-weight: 800; white-space: nowrap; }

/* status bar */
.nrh .status { margin: 0 0 16px; padding: 12px 16px; background: var(--green-soft); border: 2px solid var(--edge); border-radius: 14px; box-shadow: 4px 4px 0 var(--green); font-size: 16px; font-weight: 700; }
.nrh .status b { font-weight: 900; }
.nrh .pubreq { display: block; margin-top: 10px; padding: 8px 12px; background: var(--yellow-soft); border: 2px solid var(--edge); border-radius: 10px; box-shadow: 3px 3px 0 var(--orange); font-weight: 700; }
.nrh .btn.closed { background: #eceae4; color: var(--muted); cursor: default; box-shadow: 4px 4px 0 rgba(31, 36, 48, 0.35); }

/* callouts */
.nrh .callout { margin-top: 14px; padding: 12px 16px; background: var(--blue-soft); border: 2px solid var(--edge); border-radius: 14px; font-size: 15px; color: var(--ink); }
.nrh .lead { color: var(--ink); }

/* faq */
.nrh details { background: #fff; border: 2px solid var(--edge); border-radius: 14px; padding: 10px 14px; margin-top: 10px; }
.nrh summary { cursor: pointer; font-weight: 800; }
.nrh details p { color: var(--muted); }
.nrh .foot { font-size: 14px; background: var(--orange-soft); }
</style>

<div class="nrh">

<img class="banner" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/banner-v15.webp" alt="Reproduce with ML Intern: NeurIPS 2026 papers. Nov 30 to Dec 13, 2026. Register by Nov 29. Up to $370 credits to eligible participants. 5 papers per person. $10k+ prizes.">

<div class="pad hero">
  <div class="status">🟢 <b>The hackathon is live!</b> Registration closed on Nov 29. 📄 <b>The claim list is live:</b> <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">pick your papers</a>. 💸 <b>Credits are out:</b> we have emailed Hugging Face, Modal, Lor (Mirendil) and Maritime credits to our eligible* participants.<span class="pubreq">⚠️ <b>Everything must be public on the Hugging Face Hub for your submission to be eligible:</b> code, environment, results, logs and agent trace. Before you publish, scrub personal data (PII), tokens, API keys and any other private information.</span><div class="fn" style="margin-top:2px;font-weight:400;">* eligibility criteria at the bottom of the page</div></div>
  <div class="by">🤗 Hosted by Gradio and Hugging Face · Main sponsor: <a href="https://modal.com" target="_blank"><img class="slogo" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></a> · Sponsors: <a href="https://maritime.sh" target="_blank"><img class="slogo" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></a> <a href="https://mirendil.com" target="_blank"><img class="slogo" style="height:16px;vertical-align:-2px;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></a></div>
  <p class="lead">Pick a NeurIPS 2026 paper and reproduce its main result with ML Intern. Share your code, logs and verdict so anyone can check your work. Then enter at least one build category: you need one to compete for any award.</p>
  <div class="stickers">
    <span class="sticker v">✓ VERIFIED</span>
    <span class="sticker f">✗ FALSIFIED</span>
    <span class="sticker i">? INCONCLUSIVE</span>
  </div>
  <div class="facts">
    <div class="fact"><div class="k">Dates</div><div class="v">Nov 30 – Dec 13, 2026 · live now</div></div>
    <div class="fact"><div class="k">Registration</div><div class="v">Closed (Nov 29)</div></div>
    <div class="fact"><div class="k">Credits</div><div class="v">$100 Modal + up to $200 Lor + $50 Maritime LLM + $20 HF credits · eligible* participants</div><div class="fn" style="margin-top:2px;">* criteria at the bottom of the page</div></div>
    <div class="fact"><div class="k">Limit</div><div class="v">5 papers per person</div></div>
    <div class="fact"><div class="k">Awards</div><div class="v">7 categories · enter at least one</div></div>
    <div class="fact"><div class="k">Prizes</div><div class="v">$11,000+ in credits across 7 awards</div></div>
  </div>
  <div class="btns">
    <a class="btn main" href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">📄 Pick your papers</a>
    <span class="btn closed">🔒 Registration closed</span>
    <a class="btn alt" href="https://huggingface.co/chat/?mode=ml-intern" target="_blank">🤖 Meet ML Intern</a>
    <a class="btn alt" href="https://discord.gg/PPKUsJ9s9J" target="_blank">💬 Join our Discord</a>
  </div>
</div>

<div class="pad section">
  <span class="label">Sponsors</span>
  <h2>Thank you to our sponsors</h2>
    <div class="sgrid">
    <div class="stile main"><span class="tier">Main sponsor</span><a href="https://modal.com" target="_blank"><img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></a><p>Modal is the AI infrastructure platform for running inference, training and batch workloads at scale. $100 in Modal credits for each of the first 1000 eligible* participants, $5,000 in Modal credits for the Best Reproduction on Modal, and $1000 in Modal credits for each of four more award categories.</p></div>
    <div class="stile"><span class="tier">Sponsor</span><a href="https://maritime.sh" target="_blank"><img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></a><p>Managed cloud for AI agents. $50 in LLM credits for each of the first 1000 eligible* participants, and $1000 in LLM credits for the best RL environment.</p></div>
    <div class="stile"><span class="tier">Sponsor</span><a href="https://mirendil.com" target="_blank"><img style="height:26px;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></a><p>Mirendil is a frontier lab building systems to democratize AI R&amp;D. $200 in Lor credits for each of the first 500 eligible* participants, $100 for each of the next 1,000, and $1000 in Lor credits for the best falsification.</p></div>
  </div>
</div>

<div class="pad section">
  <span class="label">Step one: reproduce</span>
  <h2>Everyone does this: reproduce a paper's main result</h2>
  <p>For each paper, we pick its <b>central table or figure</b>. That is the paper's <b>claim</b>, for example “our model gets 94.1% accuracy (Table 2)”. Your job is to reproduce it. Every participant does this, and it is <b>required to qualify for any award</b>:</p>
  <ol>
    <li>Choose up to 5 papers from our <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">claim list</a>.</li>
    <li>Give the paper and its claim to ML Intern or another AI agent.</li>
    <li>Run the experiments and compare your result with the paper.</li>
    <li>Report your verdict and submit your work.</li>
  </ol>
  <p>Your verdict for each claim is one of: <b>verified</b> (you got the same result), <b>falsified</b> (the claim does not hold), or <b>inconclusive</b> (you could not tell).</p>
</div>

<div class="pad section">
  <span class="label">Step two: compete</span>
  <h2>Award categories</h2>
  <p>Once you have reproduced a paper, enter at least one of the five build categories: RL environment, workflow app, explainer, falsification or open artifact. Enter as many as you like. Each entry must build on a paper you reproduced.</p>
  <div class="callout">🚦 <b>No build entry, no award.</b> A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category.</div>
  <div class="grid">
    <div class="card t1"><span class="tag">Award category</span><h3>🏗️ Best RL environment</h3><p>Build an RL environment from a paper that lets AI agents practise reproducing its results, or be evaluated on it. Format: Harbor or OpenEnv.<span class="by-sponsor">🏆 $1000 in LLM credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></span></p></div>
    <div class="card t2"><span class="tag">Award category</span><h3>🧩 Best workflow app</h3><p>Build a Gradio workflow app that compares the paper with earlier work side by side, or connects it to another related model to make something new.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t3"><span class="tag">Award category</span><h3>📊 Best explainer</h3><p>Build a visualization or interactive Space that explains the paper to a general audience.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t1"><span class="tag">Award category</span><h3>🧨 Best falsification</h3><p>Show that a claim does not hold, with experiments that show the actual result and a clear explanation of the problem.<span class="by-sponsor">🏆 $1000 in Lor credits from <img style="height:13px;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></span></p></div>
    <div class="card t2"><span class="tag">Award category</span><h3>✨ Open artifact</h3><p>Anything else useful and open that comes out of your reproduction, for example a model, a dataset or a tool.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t1"><span class="tag">Award category</span><h3>⚡ Best Reproduction on Modal</h3><p>The best reproduction whose experiments run on Modal: clean, complete and easy to re-run. Any agent can drive it, and your code, logs, results and trace still go on the Hub like every other submission.<span class="by-sponsor">🏆 $5,000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
    <div class="card t3"><span class="tag">Everyone</span><h3>🗳️ Community choice</h3><p>The entry the community likes most. Every participant with a reproduction and at least one build entry is in the running.<span class="by-sponsor">🏆 $1000 in Modal credits from <img src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></p></div>
  </div>
  <h3 style="margin-top:22px;">What each entry needs</h3>
  <table>
    <tr><th>Award category</th><th>What to submit</th></tr>
    <tr><td>🏗️ RL environment</td><td>Turn a key skill from the paper (for example an algorithm, a kernel or an estimator) into a task where an agent's attempt is scored automatically. Submit <b>the environment as a public Hub dataset</b> in Harbor or OpenEnv format, tagged <code>rl-environment</code> plus <code>harbor</code> or <code>openenv</code>, with the task prompt, the environment (for example a Dockerfile) and the verifier that computes the reward. Also submit <b>a public Hub model</b> post-trained on the environment (GRPO or another RL or fine-tuning method). Its model card shows the base vs. trained reward on held-out tasks and how you checked for reward hacking. Example: <a href="https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251" target="_blank">environment</a> and <a href="https://huggingface.co/Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-rl-qwen3-8b" target="_blank">trained model</a>.</td></tr>
    <tr><td>🧩 Workflow app</td><td>A <b>public <code>gr.Workflow</code> Space</b> with pinned requirements that runs the paper's method side by side with earlier work on the same input, or connects it to another model to make something new. We look mostly at the creativity and design of the pipeline, less at the UI. The README has a <b>section written by you</b> on why you built this workflow and why it helps the ML community. <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-workflow-video-dubber" target="_blank">Example</a>.</td></tr>
    <tr><td>📊 Explainer</td><td>A <b>public, interactive, single-page Space</b> (Gradio or static HTML) that fits on about one screen and explains a concept from the paper that you found confusing, for a general technical audience (for example a computer science undergraduate). We look at the UX and at how well it explains. The README has a <b>section written by you</b> on why you chose this concept, what was confusing about it and how your Space explains it. <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-explainer-razer" target="_blank">Example</a>.</td></tr>
    <tr><td>🧨 Falsification</td><td>A reproduction with a <b>falsified</b> verdict, the script in your Space that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code).</td></tr>
    <tr><td>✨ Open artifact</td><td>A link to the model, dataset or tool that came out of your reproduction, public on the Hub, with a card that explains it.</td></tr>
    <tr><td>⚡ Reproduction on Modal</td><td>Tick "The experiments ran on Modal" in the submission form, and enter at least one of the five build categories above.</td></tr>
  </table>
</div>

<div class="pad section">
  <span class="label">How to take part</span>
  <h2>Four steps</h2>
  <div class="steps">
    <div class="step"><span class="n">1</span><h3>Register</h3><p>Registration closed on Nov 29. If you registered, you are in. Eligible* participants have received their credits by email. Join us on <a href="https://discord.gg/PPKUsJ9s9J" target="_blank">Discord</a>.</p></div>
    <div class="step"><span class="n">2</span><h3>Choose papers</h3><p>Pick up to 5 papers from our <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">claim list</a>: 2,075 NeurIPS 2026 papers, each with its claim. Open any paper in ML Intern with one click.</p></div>
    <div class="step"><span class="n">3</span><h3>Reproduce</h3><p>Run the experiments. Keep your code, outputs and logs. Then build entries for the award categories you want.</p></div>
    <div class="step"><span class="n">4</span><h3>Submit</h3><p>Put your work in a public Space and send it through the submission form <span class="tbd">Opens Dec 5</span>. You can edit and resubmit until the deadline: Dec 13, 23:59 Anywhere on Earth.</p></div>
  </div>
</div>

<div class="pad section">
  <span class="label">Your research stack</span>
  <h2>Do the research on Hugging Face</h2>
  <p>The goal of the hackathon is to do real AI research on Hugging Face infrastructure: your agent runs the experiments, keeps track of them, and publishes what it makes, all on the Hub.</p>
  <div class="callout">🧰 <b>First, give your agent the Hugging Face CLI.</b> Install the <code>hf</code> CLI and its agent Skill so your agent knows how to work with everything below. Run <code>hf skills add --global</code> to add the Skill for Claude Code, Codex, Cursor and other agents. <a href="https://huggingface.co/docs/hub/agents-cli" target="_blank">Set up the CLI for agents</a></div>
  <div class="grid" style="margin-top:16px;">
    <div class="card t1"><span class="tag">Compute</span><h3>⚙️ Jobs</h3><p>Run training and evaluation scripts on CPUs and GPUs in the cloud. <a href="https://huggingface.co/docs/hub/jobs-overview" target="_blank">Jobs docs</a></p></div>
    <div class="card t2"><span class="tag">Work in progress</span><h3>🪣 Buckets</h3><p>Keep checkpoints, logs and other intermediate files while you work. <a href="https://huggingface.co/docs/hub/en/storage-buckets" target="_blank">Buckets docs</a></p></div>
    <div class="card t3"><span class="tag">Final artifacts</span><h3>📦 Model &amp; dataset repos</h3><p>Publish the models you train and the datasets you build, each with a card that explains it. <a href="https://huggingface.co/docs/hub/repositories" target="_blank">Repositories docs</a></p></div>
    <div class="card t1"><span class="tag">Experiment tracking</span><h3>📈 Trackio</h3><p>Log the metrics of every run and compare runs in a dashboard. <a href="https://github.com/gradio-app/trackio" target="_blank">Trackio on GitHub</a></p></div>
    <div class="card t2"><span class="tag">Models</span><h3>🔌 Inference Providers</h3><p>Call open models through one API, for example as baselines, judges or to generate data. <a href="https://huggingface.co/docs/inference-providers/en/index" target="_blank">Inference Providers docs</a></p></div>
    <div class="card t3"><span class="tag">Demos</span><h3>🚀 Spaces</h3><p>Show your results in an app or a page that anyone can open. Your submission goes in a public Space too. <a href="https://huggingface.co/spaces" target="_blank">Browse Spaces</a></p></div>
  </div>
  <div class="callout">⚡ <b>Need more GPUs?</b> Use your $100 in Modal credits to run experiments on <a href="https://modal.com" target="_blank">Modal</a>. Whatever compute you use, publish your code, logs, results and agent trace on the Hub. <a href="https://modal.com/docs" target="_blank">Modal docs</a></div>
</div>

<div class="pad section">
  <span class="label">The claim list</span>
  <h2>One paper, one central claim</h2>
  <p>The <a href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">claim list</a> is live: <b>2,075 NeurIPS 2026 papers</b> with released code or model weights. For each paper we picked one central claim, a table or figure in the paper. Each card shows the paper's background and method, the claim, what would falsify it, and the table or figure itself (or where to find it in the PDF). Search by keyword, filter by research area, or hit <b>Random paper</b>. One click on <b>Open in ML Intern</b> starts a session with the task filled in. Each paper is listed by its arXiv ID (for example <code>2410.13735</code>).</p>
  <ul>
    <li><b>Why one list?</b> Everyone works on clear, checked claims, and we can compare your result with other people who reproduced the same paper.</li>
    <li><b>Papers without a central result</b>, such as pure theory papers, are not on the list.</li>
  </ul>
  <div class="btns"><a class="btn alt" href="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers" target="_blank">📄 Browse the claim list</a></div>
</div>

<div class="pad section">
  <span class="label">What to submit</span>
  <h2>One public Space per paper</h2>
  <p>For each paper, your Space must contain:</p>
  <table>
    <tr><th>Item</th><th>What it means</th></tr>
    <tr><td>Code</td><td>One script that runs the experiment from start to finish.</td></tr>
    <tr><td>Environment</td><td>The exact software versions you used (for example <code>requirements.txt</code>, <code>uv.lock</code> or a Dockerfile).</td></tr>
    <tr><td>Results</td><td>The number the paper reports and the number you got.</td></tr>
    <tr><td>Logs</td><td>The full output of each run, including runs that failed.</td></tr>
    <tr><td>Verdict</td><td>Verified, falsified or inconclusive, with a short reason.</td></tr>
    <tr><td>Agent trace</td><td>The log of your AI agent session, saved to a Hub dataset. ML Intern has a “Publish Trace” button for this.</td></tr>
  </table>
  <p>Then fill in the <b>submission form</b>. It is a Gradio app that checks your Space and records your submission. AI agents can submit through the same form, because it is also an MCP server. The form asks for your Space and the paper's arXiv ID, your verdict, <b>the main takeaway in your own words</b>, the agent you used, whether your experiments ran on Modal, the link to your agent trace, your award categories (at least one) with links to your entries, and your teammates if you work in a team.</p>
  <div class="callout">✅ The form shows a <b>checklist</b> of what looks complete and what looks missing. It is a guide to help you send a complete submission: it reads your files automatically, so it can miss things. Judges look at your Space itself.</div>
</div>

<div class="pad section">
  <span class="label">Rules</span>
  <h2>Keep it open and honest</h2>
  <ul>
    <li><b>Up to 5 papers per person,</b> all from the claim list.</li>
    <li><b>At least one build entry.</b> To compete for any award, enter at least one of the five build categories. The submission form does not accept a submission without one.</li>
    <li><b>Any AI agent is allowed.</b> ML Intern is the main focus of the hackathon. Claude Code, Codex, Cursor, Lor and others are welcome if you follow the same public upload rules.</li>
    <li><b>Everything is public:</b> code, environment, results, logs and agent trace.</li>
    <li><b>Be honest about scale.</b> If you trained for fewer steps or used less data than the paper, say so.</li>
    <li><b>Write the takeaway yourself.</b> The submission form asks for the main takeaway of your reproduction in your own words. Answers that are clearly written by an agent are disqualified.</li>
    <li><b>Falsified claims need proof:</b> a script that shows the problem, and what kind of problem it is (for example an error in the paper or a bug in the official code).</li>
    <li><b>Remove personal data</b> from your logs and trace before you publish them. You are responsible for what you publish. The submission form flags keys, tokens, email addresses and home folders it finds in your Space.</li>
    <li><b>Changes after the deadline do not count.</b> The deadline is Dec 13, 23:59 Anywhere on Earth. We judge your Space as it was at your last submission.</li>
    <li><b>Teams:</b> work solo or in a team of up to 5. One person submits each Space and lists the teammates in the form. The 5-paper limit applies to each team member. · Terms: the <a href="https://huggingface.co/terms-of-service" target="_blank">Hugging Face Terms of Service</a> apply; hackathon terms and conditions <span class="tbd">Work in progress</span></li>
  </ul>
</div>

<div class="pad section">
  <span class="label">Judging &amp; leaderboard</span>
  <h2>How entries are judged</h2>
  <ul>
    <li><b>Numbers:</b> we re-run your code and compare the result with the number in the paper.</li>
    <li><b>Figures and plots:</b> scored with a rubric, by AI judges and then by people. <span class="tbd">TBD</span></li>
    <li><b>Award categories:</b> each category is judged separately, against what the entry needs (see <b>What each entry needs</b> under Award categories).</li>
    <li><b>Leaderboard:</b> a live leaderboard will show submissions as they come in <span class="tbd">TBD</span></li>
  </ul>
  <p class="muted">Full judging criteria: <span class="tbd">TBD</span></p>
</div>

<div class="pad section">
  <span class="label">Prizes</span>
  <h2>Prizes for each award category</h2>
  <div class="callout">🎉 Over $11,000 in prizes.</div>
  <table>
    <tr><th>Award category</th><th>Prize</th></tr>
    <tr><td>🏗️ Best RL environment</td><td><b>$1000 in LLM credits on Maritime</b> (valid for 1 year), judged with the Maritime team <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/maritime-logo.png" alt="Maritime"></span></td></tr>
    <tr><td>🧩 Best workflow app</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>📊 Best explainer</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>🧨 Best falsification</td><td><b>$1000 in Lor credits from Mirendil</b>, judged with the Mirendil team <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:13px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/mirendil-logo.png" alt="Mirendil"></span></td></tr>
    <tr><td>✨ Open artifact</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>🗳️ Community choice</td><td><b>$1000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
    <tr><td>⚡ Best Reproduction on Modal</td><td><b>$5,000 in Modal credits</b> <span class="by-sponsor" style="display:inline;margin-left:6px;"><img style="height:15px;width:auto;vertical-align:-2px;display:inline;" src="https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README/resolve/main/assets/modal-logo.png" alt="Modal"></span></td></tr>
  </table>
</div>

<div class="pad section">
  <span class="label">Credits &amp; tools</span>
  <h2>What you get</h2>
  <div class="grid">
    <div class="card"><h3>⚡ GPU credits on Modal</h3><p>$100 in <a href="https://modal.com" target="_blank">Modal</a> credits for each of the first 1000 eligible* participants. You need a Modal account with a credit card on file (used for account verification). How to claim: see the email we sent to eligible* participants.</p></div>
    <div class="card"><h3>🌳 Lor credits from Mirendil</h3><p>$200 in credits for <a href="https://mirendil.com/news/meet-lor/" target="_blank">Lor</a>, Mirendil's agentic coding and research tool, for each of the first 500 eligible* participants, then $100 for each of the next 1,000. Lor agents get access to compute, run experiments and can iterate for days. Valid for 1 month, no credit card needed. How to claim: see the email we sent to eligible* participants.</p></div>
    <div class="card"><h3>🚢 LLM credits on Maritime</h3><p>$50 in LLM credits on <a href="https://maritime.sh" target="_blank">Maritime</a> for each of the first 1000 eligible* participants, valid for 1 year. How to claim: see the email we sent to eligible* participants.</p></div>
    <div class="card"><h3>💳 Hugging Face credits</h3><p>$20 for each of the first 1000 eligible* registered participants, then $10 for each eligible* participant who registers after that. We emailed eligible* participants a coupon link to claim them.</p></div>
    <div class="card"><h3>🤖 ML Intern</h3><p>Hugging Face's AI agent for ML work. It can read papers, write code, run jobs and save results to the Hub. <a href="https://huggingface.co/chat/?mode=ml-intern" target="_blank">Try ML Intern</a></p></div>
    <div class="card"><h3>📮 Submission form</h3><p>A Gradio app and MCP server that checks your Space and records your submission. Link: <span class="tbd">Opens Dec 5</span></p></div>
  </div>
</div>

<div class="pad section">
  <span class="label">Timeline</span>
  <h2>Key dates</h2>
  <table>
    <tr><th>Date</th><th>What happens</th></tr>
    <tr><td>Nov 13 (00:00 GMT)</td><td>Registration opens</td></tr>
    <tr><td>Nov 29</td><td>Registration closed</td></tr>
    <tr><td>Nov 30</td><td>Hackathon starts · <b>live now</b></td></tr>
    <tr><td>From Nov 30</td><td>Credits emailed to eligible* participants ✅ sent</td></tr>
    <tr><td>Dec 2, 9am PT</td><td>Modal office hours, live on YouTube: <a href="https://www.youtube.com/live/xIISDN1iFe8" target="_blank">watch the stream</a></td></tr>
    <tr><td>Dec 3, 10am PT</td><td>Mirendil office hours, live on YouTube: <a href="https://www.youtube.com/live/2Dn7iRX1S5U" target="_blank">watch the stream</a></td></tr>
    <tr><td>Dec 5</td><td>Submission form opens</td></tr>
    <tr><td>Dec 13</td><td>Submission deadline (23:59 Anywhere on Earth)</td></tr>
    <tr><td>Late December</td><td>Winners announced</td></tr>
  </table>
</div>

<div class="pad section">
  <span class="label">After the hackathon</span>
  <h2>Everything stays open</h2>
  <p>We will publish the claim list, all submissions, award entries, agent traces and verdicts as open datasets on the Hub. Anyone will be able to see which NeurIPS 2026 results were reproduced.</p>
</div>

<div class="pad section">
  <span class="label">FAQ</span>
  <h2>Questions</h2>
  <details><summary>Do I have to use ML Intern?</summary><p>No. You can use any agent, for example Claude Code, Codex, Cursor or Lor. Say what you used in the submission form. ML Intern is the main focus of the hackathon.</p></details>
  <details><summary>Do I have to use Modal?</summary><p>No. Modal credits are extra GPU compute for anyone who wants it. You only need to run your experiments on Modal to compete for the Best Reproduction on Modal award. Like everyone, you also enter at least one of the five build categories (RL environment, workflow app, explainer, falsification or open artifact), so you are in the running for more than one award.</p></details>
  <details><summary>What if I cannot reproduce the result?</summary><p>Submit it anyway. A careful “falsified” or “inconclusive” verdict is a useful result.</p></details>
  <details><summary>Which awards can I compete for?</summary><p>Any of them. Reproducing at least one paper is the required first step. Then enter at least one of the five build categories (RL environment, workflow app, explainer, falsification or open artifact), or as many as you like. Without a build entry you cannot win any award. With one, you are also in the running for Community choice, and for Best Reproduction on Modal if your experiments ran on Modal.</p></details>
  <details><summary>Why only 5 papers?</summary><p>We want careful work on a few papers, not quick work on many.</p></details>
  <details><summary>Can I change my submission?</summary><p>Yes, as many times as you like until the deadline.</p></details>
  <details><summary>Can I still register?</summary><p>No. Registration closed on Nov 29, the day before the start.</p></details>
  <details><summary>When do I get my credits?</summary><p>They have been sent, to eligible* participants only. We emailed you a coupon link for your HF credits and how to claim each sponsor's credits (Modal, Lor and Maritime). Can't find the email or can't claim a credit? Ask on <a href="https://discord.gg/PPKUsJ9s9J" target="_blank">Discord</a>.</p></details>
  <details><summary>Who can get the participant credits?</summary><p>Only eligible participants: real people who registered with their own Hugging Face account. Bot, spam, duplicate or throwaway accounts do not get credits from Hugging Face or from any sponsor. See the note at the bottom of this page.</p></details>
  <details><summary>What happens to my submission?</summary><p>All submissions are public and open-sourced, and may be used to build open datasets and benchmarks.</p></details>
</div>

<div class="pad section foot">
  <p>Questions: <a href="https://discord.gg/PPKUsJ9s9J" target="_blank">Discord</a> · <a href="https://x.com/Gradio" target="_blank">@Gradio</a> on X</p>
  <p>By taking part you agree to the <a href="https://huggingface.co/terms-of-service" target="_blank">Hugging Face Terms of Service</a>, the <a href="https://huggingface.co/code-of-conduct" target="_blank">Hugging Face Code of Conduct</a> and the <a href="https://huggingface.co/content-policy" target="_blank">Content Policy</a>. Hackathon terms and conditions <span class="tbd">Work in progress</span></p>
  <p class="fn">* <b>Eligible participants:</b> participant credits (from Hugging Face, Modal, Maritime and Mirendil) go only to real people who registered with their own, genuine Hugging Face account. Bot accounts, spam accounts, and duplicate or throwaway accounts created to collect credits are not eligible and will be removed from the count. The organisers decide eligibility and may review accounts before sending credits.</p>
</div>

</div>