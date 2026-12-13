# Review 23 (haiku): independent audit of docs/PLAN.md (v22)

**Reviewed:** `docs/PLAN.md` at v22, 40,894 bytes (under the 40,960-byte cap; checked with `wc -c`).
**Method:** read PLAN.md in full; checked it against `docs/sources/org-card-plaintext.md` (ground truth), docs/00 s0, docs/02, docs/08, docs/09, docs/10, docs/12, docs/13, and `%USERPROFILE%\Agents.md`; spot-checked primary sources (PyPI JSON, GitHub API, HF API, `hf` and `modal` CLI help, `modal billing rates`, Gradio and trackio docs via Context7, Modal and Claude Code docs via a web-fetch subagent). Earlier reviews were not used for conclusions. Scratch files: `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan\`.
**Fixed decisions** (all credits usable now, Modal as primary compute, maximum parallelism, the 40 KB cap) are not scored. Where a fixed decision conflicts with a checked fact, the conflict is reported as a fact issue, not as a re-opened decision.

---

## 1. Criterion scores

| # | Criterion | Score | Justification |
|---|---|---:|---|
| (a) | Rule compliance and eligibility | 5 | Published traces and REPORT could carry verbatim code from `farukakgul/LYNX`, which has no licence (M1). The Lor agent-token spend is not budgeted (M5). The org card's public and scrub rules are otherwise respected. |
| (b) | Factual correctness | 6 | Core numbers, prices, pins, CLI flags and dossier numbers check out. Errors: the Lor L4 rate is cited to the HF `l4x1` price (S2); the Maritime VM mechanism contradicts docs/02 (S1); gitleaks and harbor sources (S2, S3 in the should list); misquoted and mis-located citations (S14). |
| (c) | Completeness, setup to submission to promotion | 6 | Phases 0-5, gates G0-G5, the form and promotion are covered. Missing: the third Modal profile check (M2), ML Intern budget and sandbox steps (S3), the Lor CLI check (S10), and how each Space repo is cut from the monorepo (I-5). |
| (d) | Feasibility for one person in time and budget | 5 | Runners by Sun 08:00 after a Sat-night start, 4 parallel subagents, 7 concurrent Lor sessions, and a third Modal workspace not yet confirmed. The core Modal budget ($153.71) is arithmetically sound, but the residual rows and Lor spend are not coherent (M2, M3, M5). |
| (e) | Edge cases and exception handling | 5 | The R-table covers the main GPU, budget and licence risks. Missing: no third workspace (M2), a Lor node failure before L7 (M4), ML Intern refusing jobs (S3), Lor token exhaustion (M5), and 429s on anonymous Hub checks (S13). |
| (f) | E2E tests that exercise real paths and gate each phase | 6 | T1-T10 are real and run on Modal, with caps and pass criteria. Gaps: no smoke gate for the Lor L7 node before $163 is spent (M4); T9 treats an anonymous 429 as a flake, not a result (S13); T6 does not test Lane L's visitor quota (S4). |
| (g) | Agent, tool, MCP and skill orchestration; trace publication | 5 | The agent matrix (s5) is clear and each agent has a capture route. Gaps: trace content is not checked for copied upstream code (M1); ML Intern's $0 default budget and sandbox guard (S3); the Lor fan-out is not approved (S11); the `lor` CLI is not in the tool inventory (S10). |
| (h) | Compliance with the user's Agents.md | 6 | Em dash count is 0 (checked). Co-author hooks, `attribution.commit`, no CHANGELOG edits, E2E-first bug fixes and the 4-subagent approval gate are present. Rule 5 (approval before agent swarms) is not applied to the 7 Lor sessions (S11). |
| (i) | Win potential per targeted award, incl. demo and community choice | 6 | Both papers run on Modal, which fits "Best Reproduction on Modal". E5, E2, E3, E7 and the Community entry are covered. Risks: Lane R is a replay, not "runs the paper's method" (S9); E4 hosting may not work (S1); E6 only if FALSIFIED. |
| (j) | Clarity and actionability (commands, names, dates) | 7 | Commands, flags, dates, caps and pass criteria are concrete. Checked: all CLI flags exist; dates match the weekdays; the verdict-power table recomputes within rounding (S14). Minus points for citation errors (S14) and a few ambiguous rows (M3). |

**Overall = minimum of the ten scores = 5.** The plan has 5 must-fix items, so it cannot reach 10.

---

## 2. MUST-FIX (plan defects; no named gate catches them before spend)

**M1. Upstream code could leak into published traces and REPORT (criteria a, g).**
- Location: s5 "Runners" row (trace capture); s6.3 step 3 (read-only audit of `farukakgul/LYNX`); s6.6 step 1 (T8); s9 R-LIC-01.
- Problem: T8 checks upstream names and paths only (`farukakgul/LYNX`, `e62c6c2`, `C:\Users\`, email). The read-only audit and the Claude Code, `agy` and Lor transcripts that quote upstream files would be published in `*-traces` and REPORT. The upstream repo has no licence (checked: the GitHub licence endpoint for `farukakgul/LYNX` returns 404; docs/09 s2.4 says the same), and the org card requires everything public.
- Fix: add a content-overlap check to T8. Compare every published file and every trace line against the files of the pinned upstream tree (`e62c6c2`, from a clean clone of that commit). Fail on any shared line of 40 or more non-whitespace characters, or any shared run of 12 or more consecutive tokens. Exclude the audit-stage transcripts from publication, or redact them and rerun the check. Record the result in `MANIFEST.csv`.

**M2. The third Modal workspace is assumed, not checked; no fallback (criteria c, d, e).**
- Location: s6.1 (W3 is "the residual workspace"); s6.4 step 1 (Rows A/B on W3); s7 (each funded row on a workspace "with at least its cap").
- Problem: only two Modal profiles are configured, `<W1>` and `<W2-profile>`; the third "may be added" (project context). The residual rows, the W3 peak and the speedup all assume W3. G0 does not check it and the plan has no fallback.
- Fix: (1) add a G0 step: `modal profile list` must show three profiles with recorded balances, or the plan records the two-workspace case. (2) Add the two-workspace fallback: residual rows run on the workspace with room, after the core work. As a rough check, Seed 1 full has the same shape as Seed 0: both arms run concurrently, about 11.7 h for the G=32 arm plus about 0.4 h of eval. Started after the Seed 0 G=32 eval (about Sun 21:25 IST), it ends about Mon 10:00 IST, still before the Fri Dec 11 freeze [INFERRED]. Rewrite the s6.1 peaks for both cases.

**M3. Residual Row D is shown as running, but the ledger rule does not fund it in most cases (criteria d, f).**
- Location: s6.1 table, row "Row D: C-GRPO-only seeds 1 and 2"; s6.4 step 1 ("Row D ... labelled single-baseline"); s7 rules A-D.
- Problem: s7 uses first-match rules: A (R >= $155), then B (R >= $95), then C (R >= $60), then D (R >= $50). So D runs only when R is between $50 and $60. The schedule lists D as unconditional, and the W3 peak and done-time figures assume it. Row A/B and Row D also both sit on W3 in the table.
- Fix: mark each residual row in s6.1 and s6.4 with its trigger and say the rows are exclusive. Recompute the W3 peak for the rule that will fire at G0, using the actual balances.

**M4. The Lor L7 node has no environment or runtime smoke gate before about $163 is committed (criteria d, f).**
- Location: s6.1 row "Lor L7: 8 packed C-GRPO seeds, one 8x H100 node, 5.1 node-h"; s6.4 step 3 ("L7 launches at G1 if its G0 gate passed"); s7 (L7 $165 cap).
- Problem: s6.4 step 3 gates L7 on a G0 balance check, which covers funding, not function. Every T-gate (T1-T10) runs on Modal, so nothing proves that the pinned C-GRPO environment, the checkpoint writes and the eval run on Lor's node. A node-hour is $32 (docs/02 line 609), so a failed launch costs real money; docs/02 lines 639-641 warn about whole-node billing. The plan also does not say how the pinned image or lockfile reaches Lor.
- Fix: add gate LT1, which runs before L7 launches. (a) On `1x L4`, run `repro_cgrpo.py --stage none` and the import smoke, with the same lockfile hash as T1. (b) On the 8x H100 node, run one seed for 20 steps with a $5 hard stop (stop the node at 10 minutes). Record the image or lock digest. L7 launches only after LT1 passes. Name the image transfer method in s4.1.

**M5. Lor agent-token spend is not in the ledger (criteria a, d).**
- Location: s7 Lor subtotal ($255) and rows L1, L2, L5, L4, L3; s6.4 step 3.
- Problem: docs/10 line 100 says the Lor credits cover model tokens and GPU or TPU compute, and discussion #8 reports credits spent on agents rather than GPUs. The Lor ledger counts only compute, but L1, L4 and L5 are agent sessions, and their token spend is unbounded. A multi-day session could exhaust the balance before L7.
- Fix: add a token line per Lor session (L1, L2, L4, L5, L7 agent tokens) with its own cap. Add a stop rule: no new Lor session starts once 50% of the Lor balance is spent, and L7 is reserved first.

---

## 3. SHOULD-FIX

**S1. Maritime credits may not buy the E4 hosting line (criteria b, i).** s7 Maritime row "E4 hosting, rubric, judges, $30.00"; s6.5 step 3 (E4 "Maritime judges and data"). docs/02 line 582 says the $50 grant is LLM credits only; VMs and Swarms need a paid tier or a 7-day trial with a card (docs/02 lines 533-535). The plan's cited basis, docs/02 line 537, is the grant line and does not show that hosting is covered. The fixed decision names hosting as a permitted use; this is a mechanism check, not a challenge to that decision. Fix: add a G0 test that creates one Maritime box on the credit balance and records pass or fail. If it is refused, drop the $30.00 hosting line and host E4 as a public HF Space or run it locally under Harbor. E4 is already first on the cut ladder and gated on "E4 GO".

**S2. The Lor L4 rate is cited to the wrong source (criterion b).** s7 Lor row "L2 ... ($0.80/h, docs/02 line 194)" and hard stop 6. docs/02 line 194 is the HF `l4x1` Jobs price, not a Lor rate. The only Lor L4 data in docs/02 is a competitor run of about $0.85 for a 42-minute VM (docs/02 s9, lines about 601-612), roughly $1.2/h. Fix: remove the $0.80/h citation and add a G0 step that records Lor's L4 hourly price from Lor's billing or session output in `logs/credits.txt`. The $15.00 cap still covers the competitor figure, so the budget is not broken.

**S3. ML Intern has a $0 default budget and a sandbox-first guard (criteria c, g).** docs/02 line 71: every ML Intern conversation starts at a $0.00 compute budget, and each HF Job reserves budget. docs/02 line 66: the first GPU Job is blocked until a sandbox on that flavour exists. s5 has a fallback (E-ML is dropped if Jobs cannot dispatch), and E-ML is outside the MVS, so this is not a must-fix. It is still a predictable failure. Fix: add to G0: (1) set the ML Intern compute budget through its budget prompt (`$5` for E-ML, `$1` for triage); (2) create an `hf_sandbox` on `a100-large`, or record that the guard lifted; (3) run a `cpu-basic` smoke Job first and log it.

**S4. The DEER image breaks the fixed "one shared image per paper" decision (criteria g, h).** s4.3 pins `deer_image` (vLLM 0.6.1), and s6.3 step 3 runs T2 with it. State explicitly that LYNX uses two images under one runner pattern, and say why. Alternatively, test whether DEER's eval runs under the vLLM 0.34 image in T2 and drop the second image if it does.

**S5. gitleaks is not a PyPI package (criterion b).** s6.2 step 6 lists `gitleaks` in the `.venv-qa` install list. PyPI returns 404 for `gitleaks==8.30.1`. The release `v8.30.1` exists on GitHub. Install the binary from the GitHub release with its checksum, outside the venv.

**S6. Harbor 0.28.0 requires Python 3.12 (criterion b).** PyPI lists `harbor` 0.28.0 with `requires_python >=3.12`. s4.3 says "Local (Py 3.11+)" and does not pin harbor. Pin `harbor==0.28.0` (or the version actually used) and run the E4 environment under Python 3.12. T3 would catch this, so it is also in Implementation notes.

**S7. Lane L leaks visitor quota (criteria f, i).** s3.4 and s6.5 step 1 do not say whose token pays for Inference Providers. The Gradio workflow docs say a node uses its own token first, and otherwise the visitor's OAuth token. Visitors who are not signed in use an anonymous shared quota that runs out quickly. Fix: store an owner token as an HF secret for the Lane L nodes, set `hf_oauth: true`, and add to T6 a logged-out Lane L run that must succeed on the owner's token.

**S8. Lane L's model is not named (criteria b, i).** s3.4 says Lane L runs "the same stopping rule ... with the Seed 0 calibrated threshold" on Inference Providers. The threshold was calibrated on the Qwen2.5-7B-Instruct plus LoRA rollouts. Name the served model and confirm the threshold applies to it. Otherwise Lane L is a different method, and G3 only partly catches this.

**S9. Lane R is a replay, not "runs the paper's method" (criterion i).** The org card asks for a workflow app that "runs the paper's method side by side". Lane R, the default if G3 fails, shows precomputed outputs. Say so in the form and README, and state the judging risk in s9. Consider requiring Lane L for the Best workflow app entry.

**S10. The `lor` CLI is not in the tool inventory (criteria c, g).** `%USERPROFILE%\.claude\jobs\4893aafc\tmp\inventory.txt` does not list `lor`. docs/02 line 632 gives `lor session inspect --session-id <id>` as the only Lor trace path. Add to G0: `lor --help` and `lor session inspect --help`, logged. If either fails, Lor traces are dropped and Lor is not listed on the form.

**S11. Agents.md rule 5 is not applied to the Lor fan-out (criteria g, h).** s6.4 step 2 asks approval for up to 4 Claude subagents. s6.4 step 3 starts 7 Lor sessions (L1-L7), plus Maritime and ML Intern sessions. Add "user approval of the Lor fan-out (L1-L7, concurrent)" to s6.4 step 3, and cite Agents.md rule 5 in s2.2.

**S12. T8 denylist is missing items listed in docs/13 R-RUL-03 (criterion a).** docs/13 R-RUL-03 lists Modal workspace and pod IDs, `hf_`, `mk_`, `mllm_`, `sk-`, and `%USERPROFILE%`. s8 T8 lists `gitleaks`, the denylist, `farukakgul/LYNX`, `C:\Users\` and email. Add the Modal workspace names (`<W1>`, `<W2-profile>`), Modal app IDs (`ap-`), and the token prefixes to the seeded `.local-denylist.txt`.

**S13. T9 treats a 429 as a flake (criterion f; flakiness rule).** s8 T9 uses `HfApi(token=False)`. docs/02 line 277 records an HTTP 429 on an unauthenticated check. Retry with exponential backoff on 429, and report a 429 that persists as "not checked", never as a pass. Run once at G4 and again on Dec 13.

**S14. Citation and table errors (criterion b; s3.1 numbers).**
- s2.1 cites "docs/10 s7" for the public-artifact rule. docs/10 s7 is "Lor credits". The public rule is in the org card "Rules" section.
- s1.1 (not s3.1) cites "docs/05 s3.3, s3.8". docs/05 section 3 has no subsections.
- The s6.3 bullet "T4 resume fail branch" says "docs/08 s5 row 12 gives 100 steps, the repo default". The row actually says "checkpoint every 100 steps; resume logic [UNVERIFIED]" (docs/08 line 342). The repo default steps value is 300 (docs/08 config table, lines 140-200). Quote the row exactly.
- s3.1 verdict-power table: the n=400 D=0 cells read 13% (unpaired) and 19% (paired). Recomputed with `verdict_power.py` in scratch: 13.5% and 19.6%, which round to 14% and 20%. The other six cells match. Correct the two cells.

**S15. Per-account balances may not fit W1 (criteria d, e).** The org card gives $100 per eligible participant (line 282). If no account holds $108.20, the plan splits the C-GRPO arms across workspaces. docs/00 s0 line 22 advises one workspace per paper, and the split is disclosed only in s10.2. Add a G0 decision table: any workspace with at least $108.20 hosts W1; otherwise the split and its disclosure text are fixed in advance, and the critical path is recomputed.

**S16. Judge re-run runtime (criterion c).** docs/13 R-JDG-01 flags runs over 10 hours without `--smoke` as a judge re-run failure. The G=32 arm is 11.7 GPU-h. State that `--smoke` is the documented judge path in both READMEs, and check it in T7.

**S17. Lor credit expiry (criterion c).** The org card says Lor credits are valid for 1 month (docs/02 line 33; docs/10 s7 notes the expiry may be revised). Record the claim date and expiry in `logs/credits.txt`, and make sure L7 and L2 finish inside the window.

---

## 4. Implementation notes (not must-fix; a named gate catches each)

- **I-1 (T3):** `harbor` needs Python 3.12 (see S6). T3 runs `harbor run` before any GPU spend.
- **I-2 (T1 smoke):** the `torch==2.5.1` pin needs its CUDA 12.1 index URL named in `requirements`. T1's import smoke catches it.
- **I-3 (T3):** the Harbor agent names `oracle` and `nop` should be checked with `harbor run --help` (not verified here).
- **I-4 (G0):** `trackio export --format lean` (s4.2) was not verified; `trackio list metrics --json` and `trackio get metric --json` were verified. Check `trackio export --help` at G0.
- **I-5 (T5a, T9):** the monorepo holds several projects (s4.1), but each Space is its own git repo. The plan does not say how each Space is cut from the monorepo (subtree or a folder upload). Name the method. T5a and T9 catch a wrong push.
- **I-6 (timeouts):** `cap / $4.29 per h` gives 16,783 s and 50,350 s; the plan uses 16,700 s and 50,300 s. Both are about $0.10 under cap; keep the plan's values and say they round down.
- **I-7 (E2 gradio):** `gr.Workflow` media ports must be declared in `workflow.json` (verified below). T6 catches a missing declaration.
- **I-8 (Modal ceiling):** W2 peaks at exactly 10 A100 (s6.1). The 10-GPU ceiling is unverified (docs/02 line 452; a second fetch of the Modal page did not confirm it). G0 records it, and the queue fallback is already in s6.1.
- **I-9 (ML Intern button):** the "Publish Trace" label is in the org card (line 211); the UI label itself was not checked in a browser. The plan's `[UNVERIFIED label]` tag is correct.

---

## 5. Verified facts (checked against primary or repo sources)

**Org card (ground truth):**
- Deadline "Dec 13, 23:59 Anywhere on Earth" (org card, key dates). Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST: arithmetic correct.
- Weekdays: Dec 5 2026 is Saturday; Dec 6 Sunday; Dec 9 Wednesday; Dec 11 Friday; Dec 12 Saturday; Dec 13 Sunday; Dec 14 Monday (`date`).
- Best Reproduction on Modal requires "The experiments ran on Modal" tick plus at least one build entry (org card, Award categories and FAQ).
- Build categories: RL environment (Harbor or OpenEnv, dataset plus model), workflow app (public `gr.Workflow` Space, pinned requirements), explainer (single-page Space), falsification (script plus problem type), open artifact (model, dataset or tool with card). "No build entry, no award" (org card).
- One public Space per paper; the form records verdict, takeaway, agent, Modal tick, trace link, categories (org card, What to submit).
- The judges re-run code (org card, How entries are judged).
- Credits: Modal $100 per eligible participant; Lor $200 then $100; Maritime $50 (1 year); HF $20 then $10 (org card, Credits).
- "Everything must be public on the Hub" (org card header and Rules).

**Pricing and CLI:**
- Modal H100 $0.001192/s = $4.29/h; A100-80GB $0.000747/s = $2.69/h (docs/02 s7 table, from Modal pricing). Live `modal billing rates` shows H100 $3.95/h, A100-80GB $2.50/h, L4 $0.80/h (checked 2026-12-05). The plan's note matches.
- Modal `gpu=H100!` avoids the H200 upgrade (Modal GPU docs, quoted: "pass `gpu=H100!` to avoid it").
- Modal CLI flags exist: `modal billing report --for ... -r h --show-resources`; `modal app logs --timestamps -f`; `modal run --detach`; `modal profile list`; `modal environment create NAME`.
- `hf repos create --type --sdk --private/--no-private` exists (`hf` 2.2.0 help). `hf auth whoami --format json` returns `{"user": "T0X1N"}` (checked).
- Claude Code: `attribution.commit` exists ("Change or hide the trailer Claude Code adds to commits"); `includeCoAuthoredBy` is deprecated (Claude Code settings reference, via web-fetch).
- HF Jobs prices: `a100-large` $2.50/h, `l4x1` $0.80/h (docs/02 lines 194-197).

**Pins (PyPI JSON, checked 2026-12-05):**
- `vllm==0.34.0` requires `torch==2.14.0`, `transformers>=5.16.1,<5.23.0`, and Python >=3.11. The plan's pins match.
- `transformers==5.22.2` (Py >=3.11), `torch==2.14.0`, `gradio==6.33.0` (latest), `trackio==0.46.0` (extras `gpu` and `mcp` exist), `modal==1.5.5` (latest is 1.7.0; `modal>=1.5.5,<2.0` is fine), `peft==0.18.1`, `datasets==5.2.0`, `datasets==4.5.0`, `scikit-learn==1.9.1`, `accelerate==1.16.0`, `accelerate==1.12.0`, `numpy==2.3.5`, `sympy==1.14.0`, `tqdm==4.70.1`, `pandas==3.1.2`, `plotly==7.2.0`, `ruff==0.9.3`: all exist.
- `transformers==5.1.0` (Py >=3.10) and `torch==2.5.1` (Py >=3.8): exist.
- `vllm==0.6.1` requires `torch==2.4.0` and `transformers>=4.43.2` (`[INFERRED]` consistent with the DEER image's `vllm<=0.6.1` pin; not installed-tested).
- `latex2sympy2==1.9.1`, `antlr4-python3-runtime==4.11.1`: exist.
- `gitleaks==8.30.1` on PyPI: 404 (not a PyPI package). GitHub release `v8.30.1` exists.
- `harbor` latest 0.28.0, `requires_python >=3.12`.

**Upstream commits and licences (GitHub API, checked):**
- `AryaFayyazi/CGRPO` commit `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` exists; licence MIT.
- `farukakgul/LYNX` commit `e62c6c2f1b9b07bceb86d44cc6c58a416ffb116f` exists; the licence endpoint returns 404 (no LICENSE).
- `iie-ycx/DEER` commit `c9dd19fbffa27f841cfe47502d015b63811b4d1b` exists; licence MIT.
- `Qwen/Qwen2.5-7B-Instruct` sha `a09a35458c702b33eeacc393d103063234e8bc28` (HF API, checked).

**Library docs (Context7 and web-fetch):**
- trackio CLI: `trackio list metrics --project --run --json`, `trackio get metric --project --run --metric --json` (trackio docs `cli_commands.md`).
- gr.Workflow: bound functions get text, number or boolean ports and one output by default; media ports and multiple outputs must be declared in `workflow.json` (gradio guide `workflows`). `hf_oauth: true` in the Space README is required for owner editing and for visitors' OAuth tokens (gradio guide, "Whose quota pays"). `gradio deploy` deploys a workflow app.

**Dossier numbers (checked against docs/08, docs/09):**
- docs/08 claim card: 10.4 rollouts vs 32 (68% reduction); pass@1 57.2% vs 54.8%; falsification "above 16" and "more than about 3 pp" below G=32 (docs/08 lines 30-36).
- docs/08 table: G=32 11.7 H100-h; C-GRPO 3.8 H100-h; 10.4 rollouts (lines 40-50).
- docs/08 config table: `config.py` defaults `qwen2.5-3b`, `n_train 4000`, `n_cal 400`, `n_eval 400`, `steps 300`, K default `2,4,8,16`, `K_MAX 64` (lines 140-200).
- docs/09 Table 2 (c=0.90): LYNX 0.7870 (792.24 tokens, -54.8%), DEER 0.6914 (716.45), CoT 0.7597 (1751.23). Gains: 9.56 pp and 2.73 pp (docs/09 lines 19-20, 64-72). Plan numbers match.
- docs/09 falsification rule (s1.3, line 91): "gap under ~3 points" and "accuracy falls clearly below the full-CoT baseline". The plan's CI version matches.
- docs/09 line 44: T=0.0 main, 13,000-token cap (App. B), 2,800+1,400 MATH problems (line 48), ReLU in code vs GELU in App. B (lines 50, 169). The plan matches.
- Verdict-power table (s3.1): recomputed with `verdict_power.py` (scratch) using p=0.57 and the plan's SEs. Six cells match; the two n=400 D=0 cells are 13.5% and 19.6% (see S14). The INCONCLUSIVE figure at D=0 (paired, n=1,319, about 48%) also matches.
- Budget arithmetic (s7): W1 $108.20 (13.20 + 95.00), W2 $45.51 (5.51 + 40.00), core $153.71; Lor $255.00; HF $25.00; Maritime $45.00; L7 5.1 x $32 = $163.20; G=32 arm 11.7 x $4.29 = $50.19; C-GRPO arm 3.8 x $4.29 = $16.30; $20 = 4.66 h; $60 = 13.98 h.
- Speedup: serial 35.55 h / critical path 13.4 h = 2.65; the plan says ~2.7x, which is consistent.

**Compliance checks:**
- PLAN.md contains 0 em dashes and 0 en dashes (checked with Python, UTF-8 counts).
- Size: 40,894 bytes, under the 40,960-byte cap.
- `agy` quota 55% weekly, resets 2026-12-09T15:47:27Z (inventory.txt, `agy usage`): matches the plan.

---

SCORE: 5/10
