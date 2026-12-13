# 12 - Build Entries, Demo, and Storytelling Debate

Date: 2026-12-05 (~18:30 IST). Deadline: 2026-12-13 23:59 AoE (= 2026-12-14 17:29 IST; about 8.9 days left, planning to freeze by Dec 11-12).
Scope: Structured debate selecting our build entries, interactive demos, falsification fallback, promotion plan, and differentiating "wow factor" for our solo two-paper campaign:
- **Paper 1:** `2611.05591` **C-GRPO** (Conformal GRPO; [AryaFayyazi/CGRPO](https://github.com/AryaFayyazi/CGRPO), MIT, commit `dd4af76`).
- **Paper 2:** `2512.05325` **LYNX** (Confidence-Controlled Early Exit; [farukakgul/LYNX](https://github.com/farukakgul/LYNX), no GitHub LICENSE so re-implemented from paper, commit `e62c6c2`).

Ground truth for rules and criteria: `docs/sources/org-card-plaintext.md` (Org Card v20, 4 Dec 2026) and `docs/05-past-hackathons-winners-judging-patterns.md` (Gradio/HF/Modal/Mirendil judging patterns). Every inference is marked `[INFERRED]`.

---

## 0. Constraints and Judging Baseline

Before debating each decision, we lock the hard constraints:
- **Solo builder, ~8.9 days:** One person executes, with agents (Claude Code, `agy` CLI, `codex` CLI, HF ML Intern, Lor) assisting on code, runs, and traces. Human-written prose is mandatory for the submission form takeaway and the "why I built this" README sections for Workflow App and Explainer (`docs/sources/org-card-plaintext.md` "Rules" and "What each entry needs").
- **Budget:** ~$350 Modal credits across Modal workspaces (`<W1>`, `<W2-profile>`, plus a possible third), plus Lor, Maritime LLM ($50), and HF credits ($20). Core reproductions cost ~$100-115 (C-GRPO seed 0 both arms ~$67 on `gpu="H100!"`; LYNX ~$32-48 on 1x `A100-80GB`), leaving ~$235 for extra C-GRPO seeds or stretch builds (`docs/00-README-winning-strategy.md` s0).
- **Mandatory gate:** "No build entry, no award." A reproduction alone cannot win Best Reproduction on Modal or Community Choice (`docs/sources/org-card-plaintext.md` "Step two: compete").
- **What these organizers reward (`docs/05` s3):**
  1. Explicit UI polish and UX (even where "less at the UI" is stated, clean UX separates winners).
  2. "Would you show a friend?" and real dogfooding / human-in-the-loop judgment.
  3. Honest fit to constraints and honest scale reporting (no cherry-picked metrics).
  4. Required gates and tags (pinned requirements, public traces, scrubbed secrets, human-written "why").
  5. Sponsor-aligned metrics: Modal rewards "most science per fixed GPU budget" (`docs/01` s12 / `docs/00` s1.1); Maritime rewards verifiable RL learnability + anti-reward-hacking audits (`docs/04` s6); Mirendil rewards meaningful falsifications that change the scientific takeaway (`docs/10` "Key takeaways").

Scoring scale used in all tables below: **1 (weak) to 5 (strong)** per official criterion.

---

## Decision 1: Which Build Categories to Enter for C-GRPO and LYNX

The five build categories are: **RL environment** ($1k Maritime), **Workflow app** ($1k Modal), **Explainer** ($1k Modal), **Falsification** ($1k Lor), and **Open artifact** ($1k Modal), alongside **Best Reproduction on Modal** ($5k Modal) and **Community choice** ($1k Modal) (`docs/sources/org-card-plaintext.md`).

### Options
- **Option 1A - Minimalist Core (5 entries, no RL env, no falsification):**
  - C-GRPO: Modal Repro (E1) + `gr.Workflow` (E2) + Open Artifact (E3).
  - LYNX: Explainer (E5) + Open Artifact (E7).
- **Option 1B - Balanced Core + Conditional Stretch (5 core + up to 2 gated entries):**
  - Core (guaranteed by Dec 11): E1 (C-GRPO Modal Repro), E2 (C-GRPO `gr.Workflow`), E3 (C-GRPO Open Artifact), E5 (LYNX Explainer), E7 (LYNX Open Artifact).
  - Gated Dec 9: E6 (LYNX Falsification) *only* if pre-registered tests F1/F2/F3 trigger; E4 (C-GRPO RL Environment) *only* if E1 seed 0 finishes by Dec 9 and Modal/Maritime budget remains.
- **Option 1C - Maximum Surface Area (All 7+ entries from Day 1):**
  - Enter every category across both papers immediately (E1-E8: add RL Env + LYNX Workflow + Falsification unconditionally).
- **Option 1D - High-Prize Specialist (Modal + RL Env + Falsification only):**
  - Skip Workflow App and Explainer; spend all ~$235 remaining Modal budget on 3-seed C-GRPO + 7B RL Env post-training + aggressive LYNX falsification.

### Debate
- **Advocate FOR 1B / AGAINST 1A, 1C, 1D:**
  Option 1B concentrates 100% of Days 1-4 on nailing the two reproductions and the five highest-ROI, deterministic build entries (Workflow, Explainer, Open Artifacts). C-GRPO and LYNX have zero Hub competition (`docs/00` s0), so a clean Modal reproduction paired with a polished `gr.Workflow` and one-screen Explainer already gives us 5 distinct award shots ($5k Modal + $1k Workflow + $1k Explainer + $1k Open Artifact + $1k Community). Unlike 1A, 1B preserves upside for Falsification ($1k Lor) and RL Env ($1k Maritime) without letting them jeopardize the core Dec 11 freeze. Option 1C is a classic solo-hackathon trap: building a Dockerized Harbor/OpenEnv RL environment *plus* post-training a model *plus* two `gr.Workflow` apps in 8 days guarantees half-finished Spaces, which `docs/05` shows are penalized on polish and completeness. Option 1D ignores the two categories where solo UI/storytelling polish shines brightest (Explainer and Workflow) and leaves us exposed if LYNX's claim actually holds (no falsification entry = no build entry on Paper 2 if we skipped E5!).
- **Advocate AGAINST 1B / FOR 1C or 1D:**
  Option 1B treats the RL Environment ($1k Maritime) and extra seeds as secondary, even though `docs/01` and `docs/04` s6 show only ~6 org Spaces and ~8 datasets exist for RL environments (high win probability per entry), and C-GRPO's 2.4-point accuracy gap is statistically inconclusive at 1 seed (`docs/08` s3.7). If we wait until Dec 9 to start E4, we may run out of time to debug Harbor/OpenEnv and run GRPO post-training. Why not commit to 1D (3 seeds + RL env) or 1C?
- **Rebuttal:**
  If C-GRPO seed 0 fails or burns budget, starting E4 on Day 1 sinks both E1 ($5k prize) and E4 ($1k prize). Gating E4 at Dec 9 with a lightweight pre-scoped 3B Harbor template (`docs/08` s4.1) takes ~1.5 days to execute if E1 is green, and costs $0 if E1 needs the budget for seeds 1-2.

### Judge-Perspective Score
| Criterion (`org-card` + `docs/05`) | 1A Minimal | 1B Balanced+Gated | 1C Max All | 1D Specialist |
|---|---|---|---|---|
| Award surface area (shots at $11k pool) | 3 | 5 | 5 | 3 |
| Execution completeness & polish by Dec 12 | 5 | 5 | 2 | 4 |
| Gate compliance (at least 1 build/paper) | 5 | 5 | 4 | 2 (risks Paper 2 if no falsify) |
| Budget safety ($350 Modal pool) | 5 | 5 | 2 | 3 |
| **Total (max 20)** | **18** | **20** | **13** | **12** |

### DECISION 1
**Select Option 1B (Balanced Core + Dec 9 Gated Stretch).**
- **Paper 1 (C-GRPO):** E1 Modal Reproduction ($5k target) + E2 `gr.Workflow` ($1k) + E3 Open Artifact ($1k) + *conditional* E4 RL Environment ($1k Maritime, Dec 9 go/no-go).
- **Paper 2 (LYNX):** E5 One-Screen Explainer ($1k) + E7 Open Artifact ($1k) + *conditional* E6 Falsification ($1k Lor, Dec 9 go/no-go based on F1/F2/F3).
- **Drop E8 (LYNX Workflow)** permanently unless everything else is frozen early.

---

## Decision 2: The RL Environment Design (If E4 Triggers)

Requirements (`docs/sources/org-card-plaintext.md`): public Hub dataset in **Harbor** or **OpenEnv** format, tagged `rl-environment` + `harbor` or `openenv`, with task prompt, environment (e.g. Dockerfile), and automated verifier; **plus** a public Hub model post-trained on it showing base vs trained reward on held-out tasks and a reward-hacking audit (modeled on `neurips26-rl-env-faq-2601.20251`, `docs/04` s6).

### Options
- **Option 2A - Harbor "Adaptive-Budget Math Solver" Env:**
  - **Format:** Harbor (Dockerfile + `task.toml`/prompt + isolated Python verifier).
  - **Task:** Solve GSM8K-style math problems under a strict 256-token cap using exact `#### <number>` formatting.
  - **Verifier & Anti-Hacking:** Isolated subprocess (`network_mode: none`), exact numeric match after `####`, `-1.0` degenerate penalty (`<5` tokens or `<8` unique chars, matching C-GRPO paper Sec. 4.4.2), explicit rejection of `\boxed{}`-only answers lacking `####`, plus 4 automated anti-hack checks: (1) oracle=1.0 / no-op=0.0 unit tests, (2) partial-credit `0.1` removal delta check (exposing `docs/08` code mismatch), (3) length-gaming check at 256 vs 512 tokens, (4) held-out MATH-500 transfer.
  - **Post-trained model:** `Qwen2.5-3B-Instruct` + LoRA GRPO (G=8, 100 steps, ~$10-15 on Modal) on 200 held-out GSM8K tasks.
- **Option 2B - OpenEnv "Conformal Stopping Controller" Env:**
  - **Format:** OpenEnv (Gym-style `reset()`/`step()` API).
  - **Task:** Model acts as the stopping controller: at step `k in {2,4,8,16,32}`, it sees `k` candidate answers and chooses `STOP` or `EXPAND` to maximize `correctness - lambda * (k/32)`.
  - **Post-trained model:** `Qwen2.5-3B-Instruct` trained via GRPO on trajectory text.
- **Option 2C - Harbor "Paper-Repro Verifier" Meta-Env:**
  - **Format:** Harbor.
  - **Task:** Coding agent edits a broken C-GRPO script inside Docker to match Table 7 rollout savings.
  - **Post-trained model:** Fine-tune/GRPO a 3B coder model on the meta-env.

### Debate
- **Advocate FOR 2A / AGAINST 2B, 2C:**
  Option 2A directly operationalizes C-GRPO's core task and reward structure while directly testing the exact reward-hacking traps we uncovered in `docs/08` (the hidden `0.1` partial-credit term and the 256 vs 512 token regime). Harbor is proven in the org (`neurips26-rl-env-icrl-2605.05755` has 186 downloads, `pbench-2608-07437-harbor-rl`, `docs/04` s5). Most importantly, `Qwen2.5-3B-Instruct` GRPO on GSM8K is guaranteed to show clean, measurable base-vs-trained reward gain in 100 steps (~$10-15), avoiding the risk of zero learning. Option 2C (meta-env) is memorable as a concept, but post-training a 3B model via GRPO to debug multi-file ML repos inside Docker within 2 days will produce ~0% reward and fail the "base vs trained reward" requirement. Option 2B is cute, but a 1-parameter stopping rule is trivially solved by majority-vote heuristics, making GRPO overkill and hard to defend as a rich RL skill.
- **Advocate AGAINST 2A / FOR 2B or 2C:**
  Option 2A looks like "just another GSM8K GRPO env" to Maritime judges unless the anti-hacking audit is genuinely novel. Option 2B is uniquely tied to conformal adaptive rollouts, and Option 2C is the boldest interpretation of the org card ("lets AI agents practise reproducing its results").
- **Rebuttal:**
  We can make 2A unmistakably C-GRPO-specific by including **two** evaluation modes in the verifier: standard accuracy *and* conformal rollout efficiency (`k_used` vs `32`), and by making the reward-hacking audit explicitly test the paper-vs-code discrepancies (`0.1` partial credit exploit and `\boxed{}` formatting exploit). That gives Maritime judges the exact rigor of `neurips26-rl-env-faq-2601.20251` with a real paper-specific twist.

### Judge-Perspective Score
| Criterion (`org-card` RL Env + Maritime) | 2A Harbor Math+Audit | 2B OpenEnv Stopper | 2C Harbor Meta-Repro |
|---|---|---|---|
| Format & verifier automation (Harbor/OpenEnv) | 5 | 4 | 4 |
| Provable base vs trained reward gain (GRPO) | 5 | 3 | 1 (3B fails repo debug) |
| Anti-reward-hacking depth | 5 | 3 | 3 |
| Feasibility in <=2 days solo & <$20 | 5 | 4 | 1 |
| **Total (max 20)** | **20** | **14** | **9** |

### DECISION 2
**Select Option 2A (Harbor "Adaptive-Budget Math Solver" Env + `Qwen2.5-3B-Instruct` GRPO), gated on Dec 9.**
Copy the exact tag/card structure of `Neurips-2026-MLIntern-Repro/neurips26-rl-env-faq-2601.20251` (`rl-environment`, `harbor`), run the 4 anti-hack checks, and publish both dataset and trained model cards.

---

## Decision 3: The `gr.Workflow` App Design

Requirements (`docs/sources/org-card-plaintext.md`): public `gr.Workflow` Space with pinned `requirements.txt` that runs the paper's method side by side with earlier work on the same input (or chains models). Judges look "mostly at the creativity and design of the pipeline, less at the UI", plus a human-written "why I built this" README section. Reference: `neurips26-workflow-video-dubber` (two parallel `gr.Workflow` lanes on the same input with quantitative measurements, `docs/01`).

### Options
- **Option 3A - C-GRPO "Three-Lane Budget Dial" (`gr.Workflow` Replay + Optional Modal Live):**
  - **Input:** User selects a GSM8K problem from a 200-item held-out bank (or enters custom text if Modal live endpoint is enabled; clear fallback message otherwise).
  - **Parallel `gr.Workflow` Lanes:**
    1. *Base `Qwen2.5-7B-Instruct`* (1 rollout)
    2. *Static GRPO (`G=32`)* (32 rollouts, majority vote)
    3. *C-GRPO (`K={2,4,8,16,32}`)* (conformal probe + adaptive stop)
  - **Metrics Node:** Computes answer correctness, rollouts used (`k` vs `32`), token savings, agreement histogram, and estimated Modal `H100!` cost (`$`).
- **Option 3B - Cross-Paper Chained Pipeline (C-GRPO + LYNX):**
  - Chain C-GRPO LoRA generation into LYNX's hidden-state early-exit probe in one `gr.Workflow`.
- **Option 3C - Pure Live-GPU `gr.Workflow` (No Cache):**
  - Every click triggers live 32-sample generation on a paid Modal/HF GPU endpoint.

### Debate
- **Advocate FOR 3A / AGAINST 3B, 3C:**
  Option 3A directly fulfills the org card's primary pattern ("runs the paper's method side by side with earlier work on the same input") with zero technical dishonesty. Note why 3B breaks technically: C-GRPO trains `Qwen2.5-7B-Instruct` while LYNX's probe reads hidden states from layers `(9, 16, 28)` of `DeepSeek-R1-Distill-Qwen-1.5B` (`docs/09` s1.2) - you cannot pass 7B outputs into a 1.5B hidden-state probe without re-running a second model! Meanwhile, 3C is fragile: sampling 32 rollouts x 256 tokens live on every Space visit burns Modal credits after the deadline and risks timeouts when judges evaluate the Space. Option 3A's pre-computed 200-problem dataset (from our real Modal seed-0 runs) loads in <100ms, never breaks for judges, and can still show a clean `gr.Workflow` DAG (`Input -> [Base Node | Static G=32 Node | C-GRPO Conformal Node] -> Cost & Correctness Comparator`).
- **Advocate AGAINST 3A / FOR 3B or 3C:**
  Judges might view a cached-only `gr.Workflow` as less "live" than 3C, and 3B's cross-paper chaining is more creative ("connects it to another model to make something new").
- **Rebuttal:**
  `docs/09` s4.2 already established that free HF Spaces lack GPUs for 32-rollout live inference; judges expect deterministic, fast Spaces that don't crash. We can still include a small "Live Custom Prompt (HF Inference / Modal)" node as a secondary tab or optional hook if budget remains, while keeping the 200-problem real-run replay as the rock-solid primary `gr.Workflow` pipeline. Pin `gradio` version explicitly (`requirements.txt`, checking `gr.Workflow` API against installed version; fallback to `gr.Blocks` only if `gr.Workflow` has breaking bugs, though `gr.Workflow` is required for the category).

### Judge-Perspective Score
| Criterion (`org-card` Workflow + `docs/05`) | 3A 3-Lane Replay+DAG | 3B Cross-Paper Chain | 3C Live GPU Only |
|---|---|---|---|
| Pipeline creativity & design | 4 | 5 (if valid) / 2 (mismatched models) | 4 |
| Side-by-side comparison on same input | 5 | 3 | 5 |
| Reliability for judges (zero timeout/crash) | 5 | 4 | 2 |
| Feasibility & cost control | 5 | 3 | 2 |
| **Total (max 20)** | **19** | **13** | **13** |

### DECISION 3
**Select Option 3A (C-GRPO "Three-Lane Budget Dial" `gr.Workflow` Space using real precomputed Modal run outputs over 200 held-out GSM8K items).**
Pin `gradio` and all dependencies in `requirements.txt`, test E2E in a headless browser before freeze, and write the "why I built this" section personally.

---

## Decision 4: The Explainer Concept and Interaction Design

Requirements (`docs/sources/org-card-plaintext.md`): public, interactive, **single-page Space (Gradio or static HTML) that fits on about one screen**, explaining a confusing concept from the paper to a CS undergraduate. Judged on **UX and how well it explains**, plus human-written README section. Reference: `neurips26-explainer-razer` (zero-scroll visual scene, `docs/01`).

### Options
- **Option 4A - LYNX "When Should an AI Stop Thinking?" (Static HTML/JS One-Screen Interactive):**
  - **Confusing concept:** How a conformal probe decides to *stop* a reasoning model mid-thought, and why the conformal guarantee is **per exit decision**, *not* a guarantee of final accuracy or token savings (`docs/09` s4.1).
  - **One-screen layout (zero vertical scroll at 1440x900):**
    - *Top bar:* Prompt selector (3 real GSM8K traces from our `DeepSeek-R1-Distill-Qwen-1.5B` run: "Easy/Early Exit", "Self-Correction/Wait", "Trap/Premature Exit") + single confidence slider `c in {0.70, 0.80, 0.90, 0.95, 0.97}`.
    - *Left pane:* Reasoning trace with `"hmm"`, `"wait"`, `"alternatively"` cue tokens highlighted as clickable pills. Clicking any cue reveals the **forced exit** (`</think> Final Answer: \boxed{...}`) and whether it matches gold.
    - *Right pane:* Live bar/sparkline of probe score `g(z)` at each cue vs the conformal threshold `1 - q_delta` (moves smoothly with `c`), live token savings meter (`792 vs 1,751 tokens`), and a compact red callout: **"What this does NOT promise"** (accuracy vs full CoT, domain-shift calibration, per-problem guarantee).
- **Option 4B - C-GRPO "Prediction-Set Collapse" Interactive (Static HTML/JS):**
  - One-screen visualization of APS nonconformity scores shrinking `|C_k(x)|` from `k=2` to `k=32` on GSM8K.
- **Option 4C - Gradio `gr.Blocks` Dual-Paper Explainer:**
  - Two-tab Gradio app explaining both C-GRPO and LYNX.

### Debate
- **Advocate FOR 4A / AGAINST 4B, 4C:**
  Option 4A is tailor-made for a CS undergrad: everyone has seen an LLM ramble with `"Wait... Hmm... Alternatively..."`, so clicking a `"wait"` token to see what the model *already knew* at token 312 vs token 1,400 creates an instant "aha!" moment. Static HTML/JS (`sdk: static` on HF Spaces) loads in <200ms with zero Gradio cold-start, lets us control pixel-perfect zero-scroll layout (`100vh` CSS grid), and runs directly off a tiny JSON of our real LYNX evaluation traces. Option 4C fails the "single-page... fits on about one screen" rule and adds unnecessary Gradio overhead. Option 4B is good, but C-GRPO already has our `gr.Workflow` Space, whereas LYNX needs a flagship build entry.
- **Advocate AGAINST 4A / FOR 4B:**
  Static HTML requires custom JS/CSS polish, whereas Gradio components are faster to assemble. Also, if LYNX's probe doesn't clearly separate easy vs hard cues, the visual might look flat.
- **Rebuttal:**
  We only need ~150 lines of clean vanilla HTML/CSS/JS (no build step, zero dependency drift) and we can pick 4-5 curated real traces from our 1,319 GSM8K runs that genuinely illustrate early exit, late exit, and a false-positive premature exit (showing honesty!). We will inspect the rendered UI pixel-by-pixel via browser screenshot before freeze.

### Judge-Perspective Score
| Criterion (`org-card` Explainer + `docs/05`) | 4A LYNX Static 1-Screen | 4B C-GRPO Static | 4C Dual Gradio |
|---|---|---|---|
| Fits on ~1 screen (zero-scroll UX) | 5 | 5 | 2 |
| Clarity for CS undergrad ("aha!" factor) | 5 | 4 | 3 |
| "Would you show a friend?" / polish | 5 | 4 | 3 |
| Instant load & zero runtime breakage | 5 | 5 | 3 |
| **Total (max 20)** | **20** | **18** | **11** |

### DECISION 4
**Select Option 4A (LYNX "When Should an AI Stop Thinking?" single-screen static HTML/JS Space powered by real precomputed GSM8K traces and probe scores).**
Write the human "why I chose this concept" README section explaining the per-exit-decision vs per-answer confusion.

---

## Decision 5: Falsification Strategy for LYNX (and Honest Fallback)

Requirements (`docs/sources/org-card-plaintext.md`, `docs/05` s2.4, `docs/10`): Falsified verdict + script in Space showing the problem + defect type (`paper error`, `code bug`, `grading artifact`, `operating-point mismatch`). Mirendil judges reward findings "that change the reader's scientific takeaway", not nitpicks.

### Options
- **Option 5A - Pre-Registered 4-Test Audit (`falsify_lynx.py`) + Honest Fallback:**
  - Pre-register thresholds in README *before* running GSM8K (`docs/09` s3.6):
    - **F1 (vs Full CoT):** Paired bootstrap 95% CI (`n=1,319`) of LYNX at matched savings (`50-60%`, target `c=0.90`) minus Full CoT. Falsified if point estimate < CoT and 95% CI excludes zero.
    - **F2 (DEER Baseline Fairness, strongest route per `docs/00` s0):** Re-run official MIT-licensed `iie-ycx/DEER` with default settings on the same 1,319 GSM8K problems and unified token counter. LYNX's Table 2 claims DEER drops `-8.99%` (`69.14%` vs `75.97%`), whereas DEER's own paper claims accuracy gains (`docs/09` s1.4). Falsified if `LYNX - DEER < 3.0 pp` at matched `50-60%` savings (the claim card's exact falsification clause).
    - **F3 (Grader Artifact Check):** Score identical predictions under all 3 graders (`zst`, `strict`, `deer`). Falsified as `grading artifact` if the gap disappears under `strict`.
    - **F4 (MATH-500 Transfer):** Check if probe calibrated on MATH train holds calibration on MATH-500 (`75.80%` at `c=0.90` per Table 2).
  - **Honest Fallback if claim holds:** Report Verdict = **VERIFIED** (or **INCONCLUSIVE** if savings miss `50-60%`), do *not* submit E6 Falsification, publish `falsify_lynx.py` and the DEER/grader audit table in the main LYNX Space as proof of rigorous verification, and rely on E5 Explainer + E7 Open Artifact.
- **Option 5B - Code-Mismatch Falsification:**
  - Declare LYNX falsified purely because `farukakgul/LYNX` uses ReLU instead of GELU, class-conditional calibration instead of correct-only, and `{1}` set exit instead of `1-p <= q` (`docs/09` s2.5).
- **Option 5C - No Falsification Testing (Run `c=0.90` Only):**
  - Skip DEER and grader checks to save ~$5-8 and 2 hours.

### Debate
- **Advocate FOR 5A / AGAINST 5B, 5C:**
  Option 5A targets the *scientific* claim on the claim card (`~9.6 pp` over DEER at `50-60%` savings, and beating/matching Full CoT). Running official MIT-licensed DEER (`0.5-1h` on A100, ~$1-3, `docs/09` s3.4) plus F1/F3 costs under $5 and tests whether LYNX's headline gain is real or an artifact of an under-tuned DEER baseline or `zst` grading. If it falsifies, we have an airtight, pre-registered script for the $1k Mirendil prize. If it holds, our honest fallback turns the exact same work into the strongest possible `VERIFIED` reproduction. Option 5B is a nitpick that Mirendil judges explicitly reject (`docs/10`), and Option 5C wastes the best falsification opportunity in our two-paper pair for ~$5.
- **Advocate AGAINST 5A / FOR 5B:**
  What if DEER's official defaults require tuning to match LYNX's 13k max length, making F2 ambiguous?
- **Rebuttal:**
  We document DEER's exact commit and default config, match the prompt/max-length where documented, and report both DEER's default run and any length-matched run transparently. If DEER's behavior is ambiguous, we label it `inconclusive` rather than forcing a `falsified` verdict (`docs/05` s3.8).

### Judge-Perspective Score
| Criterion (`org-card` Falsification + Mirendil) | 5A Pre-Reg 4-Test+Fallback | 5B Code-Mismatch Nitpick | 5C Skip Audits |
|---|---|---|---|
| Changes scientific takeaway if triggered | 5 | 1 | 0 |
| Survives adversarial re-verification (`docs/05`) | 5 | 2 | 4 |
| Honesty if claim holds | 5 | 1 | 4 |
| Cost & time efficiency (~$4-6) | 5 | 5 | 5 |
| **Total (max 20)** | **20** | **9** | **13** |

### DECISION 5
**Select Option 5A (Pre-registered 4-Test Audit `falsify_lynx.py` with DEER re-run + grader sweep, and honest `VERIFIED`/`INCONCLUSIVE` fallback on Dec 9).**

---

## Decision 6: The Demo (Video, Space Landing Pages, README, Screenshots/GIFs)

Context: Past Gradio/HF hackathons (`docs/05` s3.4) rewarded 1-5 min demo videos and real-use demos. Locally we have `ffmpeg`, Python, and browser capture tools.

### Options
- **Option 6A - 90-Second "Two-Paper Story" Video + 15s Looping GIFs + Verdict-First READMEs:**
  - **Video (90s, 1080p MP4 via screen capture + `ffmpeg` trim/encode):**
    - `0:00-0:15` Hook: "LLMs waste tokens at training time (32 rollouts) and inference time (1,751 CoT tokens). Both papers use split conformal prediction to stop early."
    - `0:15-0:40` C-GRPO: Show Modal `H100!` run logs/costs + click through the `gr.Workflow` 3-lane Budget Dial on a live GSM8K prompt.
    - `0:40-0:65` LYNX: Click cue tokens in the one-screen Explainer, slide `c` from `0.97` to `0.80`, reveal the "What this does NOT promise" box.
    - `0:65-0:80` Verdict & Honesty: Show pre-registered verdict table, `$/verdict`, and scale/grader notes.
    - `0:80-0:90` Links to public Spaces, datasets, and agent traces.
  - **Space Landing Pages & READMEs:** Verdict badge (`VERIFIED` / `FALSIFIED` / `INCONCLUSIVE`) in line 1, 15s looping GIF at top, Paper-vs-Ours table, exact `modal run` / local repro command, human-written "Why I built this" & "Takeaway" sections, scrubbed trace & teammate/account notes.
- **Option 6B - Two Separate 4-Minute Technical Walkthrough Videos:**
  - Deep code-and-terminal tours, one per paper.
- **Option 6C - Static READMEs + Matplotlib PNGs Only (No Video/GIFs):**
  - Text, tables, and static plots.

### Debate
- **Advocate FOR 6A / AGAINST 6B, 6C:**
  Judges review dozens of Spaces. A 90-second video and a 15-second looping GIF at the top of the README communicate the entire value proposition in the first 5 seconds on a Space page or X feed. `ffmpeg` makes trimming and converting screen recordings to crisp, low-MB MP4/GIFs trivial. Option 6B loses viewers after 45 seconds of terminal scrolling; Option 6C looks dry next to polished Gradio winners (`docs/05` s3.1).
- **Advocate AGAINST 6A / FOR 6C:**
  Video editing takes time away from experiments. Why not skip video and spend those 2 hours on extra ablations?
- **Rebuttal:**
  Record in one clean 2-take screen capture on Dec 11 after experiments freeze, using `ffmpeg` to trim and generate GIFs in <90 minutes total. No fancy motion graphics needed - just clean 1080p UI + real numbers.

### Judge-Perspective Score
| Criterion (`org-card` + `docs/05` Polish/Docs) | 6A 90s Video + GIFs + Verdict README | 6B Two 4-min Videos | 6C Static Only |
|---|---|---|---|
| First-5-second judge comprehension | 5 | 3 | 2 |
| UI/UX polish & shareability | 5 | 3 | 2 |
| Time cost (<2 hours post-freeze) | 4 | 2 | 5 |
| **Total (max 15)** | **14** | **8** | **9** |

### DECISION 6
**Select Option 6A (90-second unified demo video + two 15s `ffmpeg` GIFs + verdict-first Space READMEs).**

---

## Decision 7: Promotion for Community Choice Without Spam

Context: Community Choice ($1k Modal) rewards "The entry the community likes most" (`org-card-plaintext.md`; likely Hub Space likes per `docs/10`). Note `docs/05` s3.6: likes weakly predict main-track winners, so promotion happens *after* technical freeze on Dec 12.

### Options
- **Option 7A - Post-Freeze Value-First Launch (Dec 12):**
  - 1 concise X thread (4-5 tweets: the conformal compute-budget insight, the 15s LYNX cue-token GIF, our `$/verdict` table, and links to the interactive Spaces; zero "pls like" begging).
  - 1 HF Hub post / Space discussion note + 1 short HF Community Blog post (if time) summarizing our reproduction findings.
  - 1 clean showcase post in the official `#neurips2026-ml-intern-repro-hackathon` Discord channel.
- **Option 7B - Daily Progress Threading (Dec 6-13):**
  - Post daily updates and ask for likes throughout the week.
- **Option 7C - Zero Promotion:**
  - Publish silently and hope judges/users browse the 110+ org Spaces.

### Debate
- **Advocate FOR 7A / AGAINST 7B, 7C:**
  Option 7A shares genuine, verified findings (people actually bookmark and like interactive explainers when they teach something crisp). Waiting until Dec 12 guarantees we never share unverified or retracted numbers. Option 7B feels spammy in a small Discord and wastes focus during crunch days; Option 7C leaves the $1k Community Choice prize untouched.
- **Advocate AGAINST 7A / FOR 7B:**
  Early posting builds momentum over 7 days instead of 2 days.
- **Rebuttal:**
  In a 2-week hackathon, most community browsing happens in the final 48 hours around submission (`docs/05`). One high-signal launch on Dec 12 beats 7 noisy posts.

### Judge-Perspective Score
| Criterion (`org-card` + `docs/05`) | 7A Post-Freeze Value Launch | 7B Daily Blitz | 7C Zero Promo |
|---|---|---|---|
| Authentic community engagement (likes/shares) | 5 | 3 | 1 |
| Non-spam / scientific credibility | 5 | 2 | 5 |
| Focus preserved for Dec 6-11 build | 5 | 2 | 5 |
| **Total (max 15)** | **15** | **7** | **11** |

### DECISION 7
**Select Option 7A (Single post-freeze, value-first launch on Dec 12 across X, HF Blog/Posts, and Hackathon Discord).**

---

## Decision 8: The "Wow Factor" That Makes Judges Remember Us

### Options
- **Option 8A - Unified "Conformal Compute Budget" Story + Pre-Registered `$/Verdict` Ledger:**
  - Frame C-GRPO (training-time rollout budget) and LYNX (inference-time CoT token budget) as two halves of one theme: **split conformal prediction as a compute-budget controller**.
  - Include a live/interactive **Compute-per-Verdict Ledger** in both READMEs and the demo video: exact Modal `H100!` / `A100-80GB` GPU-hours, exact `$` spent per claim, and **pre-registered verdict rules** committed on Dec 5-6 *before* any main run.
- **Option 8B - Paper-Reproduction Meta-RL Environment:**
  - An RL environment that grades coding agents on reproducing NeurIPS papers.
- **Option 8C - Interactive Multi-Agent Trace Theatre:**
  - A custom Space visualizing our Claude Code / `agy` / ML Intern execution logs as a playable timeline.

### Debate
- **Advocate FOR 8A / AGAINST 8B, 8C:**
  Option 8A hits *every* judge's primary motivation simultaneously: Modal judges explicitly want "most science per fixed GPU budget" (`docs/00` s1.1); ICML/NeurIPS organizers explicitly reward pre-registered honesty and scale disclosure (`docs/05` s3.3, `docs/00` s5.4); and nobody in the org currently measures compute saved by a method (`docs/03` s4, `docs/00` s4.3). Better yet, 8A costs **$0 extra GPU** - it is pure synthesis and discipline on top of our core runs. Option 8B is infeasible to post-train in 8 days (Decision 2), and 8C is a distraction from the papers' science.
- **Advocate AGAINST 8A / FOR 8C:**
  Since ML Intern is the hackathon's "main focus" (`org-card-plaintext.md`), a trace theatre highlights the agentic workflow.
- **Rebuttal:**
  Publishing clean, scrubbed JSONL agent traces (from ML Intern + our CLI agents) already satisfies the trace requirement; judges care far more about the scientific and compute-efficiency insights in 8A than a trace viewer.

### Judge-Perspective Score
| Criterion (Modal + Organizers + Mirendil) | 8A Conformal Budget + $/Verdict | 8B Meta-RL Env | 8C Trace Theatre |
|---|---|---|---|
| Memorable scientific narrative | 5 | 4 | 3 |
| Direct fit to Modal "$/science" criterion | 5 | 2 | 1 |
| Zero extra execution risk | 5 | 1 | 3 |
| **Total (max 15)** | **15** | **7** | **7** |

### DECISION 8
**Select Option 8A (Unified "Conformal Compute Budget" narrative + pre-registered `$/Verdict` ledger committed before main runs).**

---

## Final Selected Package

| ID | Paper | Entry / Category | Format & Key Artifacts | Target Award(s) | Est. Modal Cost | Status |
|---|---|---|---|---|---|---|
| **E1** | C-GRPO | Modal Reproduction | Public Space `repro-2611.05591-cgrpo`, one-command `modal run` (`gpu="H100!"`, `--smoke`), Trackio logs, scrubbed trace | Best Repro on Modal ($5k) | ~$67 (seed 0); +$134 if seeds 1-2 needed | **Core** |
| **E2** | C-GRPO | Workflow App | Public `gr.Workflow` Space: 3-lane Budget Dial (Base vs G=32 vs C-GRPO on 200 GSM8K items), pinned `requirements.txt`, human "why" | Best Workflow App ($1k) | $0 (replay) | **Core** |
| **E3** | C-GRPO | Open Artifact | Public LoRA adapter + per-step rollout/calibration dataset with full cards | Open Artifact ($1k) | $0 | **Core** |
| **E5** | LYNX | Explainer | Public static HTML/JS 1-screen Space: cue-token forced-exit + probe score vs threshold `c`, human "why" | Best Explainer ($1k) | $0 | **Core** |
| **E7** | LYNX | Open Artifact | Re-implemented probe weights (`.npz`/safetensors) + calibration NPZ + eval traces (`DeepSeek-R1-Distill-Qwen-1.5B`) | Open Artifact ($1k) | ~$32-48 (shared with repro) | **Core** |
| **E6** | LYNX | Falsification | `falsify_lynx.py` (F1 paired CI vs CoT, F2 official MIT DEER fairness, F3 grader sweep, F4 MATH-500) | Best Falsification ($1k Lor) | ~$4-6 (included in LYNX) | **Gated Dec 9** |
| **E4** | C-GRPO | RL Environment | Harbor dataset (`rl-environment`, `harbor`) + `Qwen2.5-3B-Instruct` GRPO model + 4 anti-hack audits | Best RL Env ($1k Maritime) | ~$10-15 | **Stretch Dec 9** |
| **Demo & Promo** | Both | Media & Community | 90s MP4 demo + two 15s `ffmpeg` GIFs + Dec 12 value-first X/HF/Discord launch | Community Choice ($1k) | $0 | **Core (Dec 11-12)** |

**Agent vs Human Split:**
- **Agents (Claude Code, `agy` CLI, `codex` CLI, HF ML Intern, Lor):** Run Modal/repro scripts, pre-compute replay JSONs, build static HTML/Gradio scaffolding, run `ffmpeg` media prep, scrub PII/tokens/home paths, export & verify public Hub traces.
- **Human (Lead, solo):** Pre-registers verdict rules, reviews E2/E5 UI pixel-by-pixel, records/narrates 90s demo, **personally writes** the submission form takeaways and the "why I built this" README sections, and submits the form.

---

## Cut List (What to Drop First If Behind)

1. **Cut 1 (Immediate / already cut):** **E8 (LYNX Workflow App)** - never start unless all core entries are frozen before Dec 11.
2. **Cut 2 (Dec 9 Gate):** **E4 (C-GRPO RL Environment)** - drop immediately if C-GRPO seed 0 is not complete by Dec 9 or if remaining Modal budget is needed for C-GRPO seeds 1-2.
3. **Cut 3 (Dec 9-10 Gate):** **E6 (LYNX Falsification)** - drop if F1/F2/F3 do not clearly falsify by Dec 9-10; submit LYNX honestly as `VERIFIED` (or `INCONCLUSIVE`) and keep E5 + E7.
4. **Cut 4 (Budget/Time Gate):** **C-GRPO 300-step Seeds 1-2** - if budget or time tightens, drop extra 300-step seeds or run the disclosed 100-step protocol (~$22/seed) with an explicit honest-scale statement.
5. **Cut 5 (Dec 11 Media Gate):** **90-second Demo Video** - if behind on Dec 11, drop the full video and keep only the two 15-second `ffmpeg` GIFs + crisp screenshots so submission QA and secret-scrubbing are never rushed.

---

## Key Takeaways

- **Stack core first, gate stretch work:** E1 + E2 + E3 + E5 + E7 gives 5 clean award shots on ~$100-115 Modal spend, leaving ~$235 buffer for extra C-GRPO seeds or the Dec 9-gated RL environment.
- **Let data decide falsification:** Running official MIT DEER + all 3 graders (`zst`, `strict`, `deer`) on LYNX gives us either a high-impact $1k Lor falsification or an ironclad `VERIFIED` reproduction.
- **Reliability beats live GPU fragility:** Precomputed 200-item `gr.Workflow` replay and static HTML/JS one-screen Explainer load instantly for judges and never crash after the deadline.
- **Unify both papers under one memorable story:** "Conformal Compute Budget" (training rollouts + inference tokens) backed by pre-registered verdicts and real `$/verdict` accounting directly targets Modal's $5k criterion.
- **Protect eligibility gates:** Keep all traces, Spaces, and datasets public (verify logged-out), scrub all tokens/home paths, and write every takeaway and "why" section personally.
