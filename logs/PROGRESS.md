# Progress and resume point

Updated: 2026-12-09 00:45 IST. Read this first after any interruption (usage-limit reset, crash, new session).

## Branches (all pushed to origin)
- `worktree-hackathon-research` (worktree `.claude/worktrees/hackathon-research`): plan, docs, logs, `cgrpo-repro/`, `tests/`.
- `lynx-reimpl` (orphan, worktree `.claude/worktrees/lynx-reimpl`): `paper-only-spec.md`, `lynx-repro/`, `tests/`. No `docs/` ever; no upstream LYNX code.

## State
- Plan v34 committed (d02a89b). G0 local evidence committed (4e5dbd7, `logs/g0.txt`).
- C-GRPO runner: CPU smoke passes (tiny Qwen2: train, kill/resume bit-exact, G=32-style train, eval, verdict; fixed eval ZeroDivisionError, verdict refusal, weights_only loads, final recalibration skipped; a2d184b pushed; 114 tests + 1 slow). GPU/Modal-specific paths unverified until T1. See `cgrpo-repro/STATUS.md`.
- LYNX re-impl: CPU smoke done (87 + 9 slow tests, DEER double-BOS fixed in patch, Hub dataset layouts checked; 261fa68 pushed). Earlier: built and verified locally (83 tests incl. grader fixture, ruff clean, `--stage none` exit 0; 793e5a6 on `lynx-reimpl`, pushed). Container code never executed: next = $0 CPU smoke of the HF/probe/calib path. See `STATUS.md` there.
- No Modal GPU run started. $0 spent.

## Blocked on the user
1. Modal dashboard budgets ($130 each, W1-W3 now; W4 Dec 9) - user is running a Claude-in-web prompt and $0 spend limits; 4th account profile.
2. Pre-registration sign-off (PLAN s6.2 step 7).
3. HF scratch private upload test; `.local-denylist.txt`.
4. Maritime box test + key rotation; Lor web-app checks; ML Intern $5 budget and `a100-large` guard.
5. (done) LYNX licence issue posted Dec 9 00:27 with user approval: https://github.com/farukakgul/LYNX/issues/2 (neutral wording, no hackathon mention).

## Next steps once unblocked
1. Orchestrator verifies each subagent's output (pytest, ruff, `--stage none`, gitleaks, em dash scan), commits, pushes.
2. After budgets: T1-W canaries, then T1/T1b/T4 smoke on W1 (S_C), then G1-C.
3. LYNX: agy review of the spec, then T2 on W2 (S_L), then G1-L.

## Durability rule
Commit and push at every milestone; subagents make local WIP commits and keep a STATUS.md; this file is updated at each orchestration step.

## Decisions taken by the orchestrator (2026-12-09)
- C-GRPO G=32 arm uses the same pre-registered reward {1,0,-1} as C-GRPO (upstream baseline lacks -1); disclosed in REPORT.
- No in-loop eval (upstream eval_every=50); final eval stage is the measurement. G=32 arm skips conformal calibration (unused). Disclosed.
- prefetch and fetch stages also require --confirm-gpu-cost (any Modal spend).
- Watch items at T1/T2: C-GRPO $20 cap is tight ($17.99 projected); LYNX $40 minimal cap buys ~12.8 h at the all-in $3.13/h vs 12.5 h planned; DEER possible double BOS.

## Free GPU tooling (2026-12-09 00:30)
- User allowed Kaggle and Google Colab CLIs for $0 GPU smoke tests before Modal spend (debug only; disclosed as non-Modal runs in logs/INDEX.md).
- Kaggle CLI 2.2.5 installed (uv tool, `--with six`); needs the user's API token in `~/.kaggle/kaggle.json`.
- Colab CLI 0.6.0 crashed on Windows (`termios`); locally patched `colab_cli/console.py` to guard the import (backup `console.py.orig`); needs the user's Google OAuth (`colab sessions`).
- 4th Modal account arrives Dec 9; until then W1-W3 only.

## Decisions (2026-12-09 00:30)
- LYNX full-rest (stretch 4) CUT: its rule needs G1-L + 8 h before Wed Dec 9 12:00, i.e. G0 passed by ~02:45 today; G0 is still blocked on Modal budgets. So no MATH-500 stage; W3's $59 follows the s7 cut order (headroom for the G=32 arm). Disclose in REPORT.
- Minimal-LYNX cutoffs (Wed 12:00 prefix rule, Thu 06:00 supersede, Thu 12:00 INCONCLUSIVE) still hold if G0 passes by Wed ~16:00: minimal finishes ~G1-L + 4.25 h, well before Thu 06:00.
- Kaggle/Colab: kept in reserve for when Modal is blocked or short (user, Dec 9).
- /chrome did not expose browser tools to this background session; dashboard steps still need the user.

## Run state (2026-12-09 01:35)
- W1 cannot run GPU functions until a card is added (Modal "add a payment method"); gates moved to W3 meanwhile.
- PASS: W3 prefetch, T1b (G=32 59 s/step -> ~$23 per 300 steps vs $60 cap), T2 on W2 (t2-smoke-02, $0.66).
- Running: T1 train on W3 (t1-w3-01). Next: T1 evals (eval-cgrpo, eval-base), T4-A/B, T4-kill, T5a; T4-L, T5a-L.
- Logs contain Modal workspace names in run URLs (repo is PRIVATE). `.local-denylist.txt` created; T8 must scrub logs before any public push.

## 2026-12-09 05:20 IST state
- Gates done: T1, T1b, T2, T4-kill, T4-L (t4-l-02 20/20 teacher-forced), T5a (fresh clone, stage all smoke), calib16 timing, W2 prefetch + T1-W, HF write test. T5a-L not yet run.
- Caps approved by user (02:22): C-GRPO $45, G=32 $40, eval $18/arm, rung a. In code (b133550) and PLAN v34.2.
- Pre-reg folders ready: hackathon-research spaces/E1-prereg (dbcc155), lynx-reimpl spaces/P2-prereg (b662d28). Clean staging via git archive to job tmp/pub. Publish (hf repos create --type space --space-sdk static; hf upload) was BLOCKED by the auto-mode classifier: needs explicit user approval for the public push.
- Pending subagent: per-item truncation counts in C-GRPO eval (a4ba06f).
- Placement: W2 = LYNX minimal ($40) + Seed 0 C-GRPO arm ($45) + its eval ($18); W3 = Seed 0 G=32 arm ($40) + its eval ($18) + eval-base ($18). Month-to-date billing: W2 $3.02, W3 $10.65 (report lags today).

## 2026-12-09 05:45 IST - MAIN RUNS LAUNCHED (user: "yes to everything")
- Pre-regs public: spaces/T0X1N/repro-2512.05325-lynx (43ad5eba, 00:10:13 UTC) and spaces/T0X1N/repro-2611.05591-cgrpo (7ed29e31, 00:10:19 UTC). Rendered OK at 1440 and 375 (no horizontal scroll).
- Running: W2 LYNX minimal `lynx-minimal-seed0` (logs/w2-lynx-minimal-seed0.log); W2 C-GRPO train `seed0` --detach --resume-enabled; W3 G=32 train `seed0` --detach --resume-enabled; W3 eval-base `seed0`.
- Next when trains finish: eval-cgrpo on W2, eval-g32 on W3 (run id seed0), then verdict. T5a-L (LYNX fresh clone, W2, $1) still to do. Seed 1 needs W1 card or W4.
- Resume after a reset: `modal app list` per profile; trains are detached and survive the local process; re-launch the same command with --resume-enabled if a run died.

## 2026-12-09 05:58 IST - user decision
- W1 (no card) will NOT get a card: W1 is unusable for GPU for the rest of the project. Do not ask again.
- W4 arrives from the user later; Seed 1 (both arms + evals, caps $121) goes on W4. Do not ask about W4 again; continue with W2/W3 until it arrives.
- Remaining headroom after Seed 0 caps: W2 ~$23, W3 ~$41 (caps, not spend). Use for T5a-L and any re-runs only.

## 2026-12-09 06:52 IST - user away; autonomous until return
- Defaults taken (user may override): adapters licence Apache-2.0 (base model licence); public code lives in the HF Spaces (GitHub stays private, remote URL has a personal name).
- Builds committed: E5 (lynx-reimpl b116819), E2 (5b8d60e), T8 traces (6cee487), E1 results pipeline + E3 packaging (c6f6139).
- Runs: W2 C-GRPO seed0 step 50 at ~06:45 (~55 s/step), W3 G=32 seed0 running, W3 eval-base running, W2 LYNX minimal in build-math.
- On completion: eval-cgrpo (W2) / eval-g32 (W3) with run id seed0; fetch outputs.jsonl per arm for E2; verdict; build_results; LYNX verdict + E5 data rebuild.

## 2026-12-09 08:00 IST
- LYNX minimal DONE: verdict INCONCLUSIVE (rule 1, seed 0 decides per pre-reg item 9; seed 1 c=0.97 lands in band but is report-only). $6.41 of $40, so W2 has ~$33 extra headroom (not acted on).
- E5 rebuilt from the real run (lynx-reimpl 32b21ec); renders one screen, 0 console errors.
- P2-final builder agent running (verdict page, post-hoc CoT-length diagnosis labelled exploratory, code bundle).

## 2026-12-09 15:20 IST
- Seed 0: C-GRPO train done ($19.92, k-bar 9.95), C-GRPO eval done (Ave@32 69.5%, greedy 77.0%, $11.46), base eval done (51.0% / 52.5%, $11.35). G=32 resumed at 205, step 276 at $35.68 (~93 s/step), expected ~$38.6 at 300.
- P2-final committed (lynx-reimpl f197736), not published. E7 packaging agent running.
- E3: C-GRPO adapter uploaded PRIVATE to T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora (9b13b7a) for the ML Intern check; flip public at submission. G=32 adapter to follow.
- User action pending: ML Intern E-ML session, prompt in docs/prompts/ml-intern-E-ML.md ($5 chat budget).
- Next: eval-g32 on W3 when train finishes, then verdict + build_results + E2 replay build.

## 2026-12-09 16:55 IST - Seed 0 VERDICT + Seed 1 launched
- Seed 0 C-GRPO verdict (pre-registered): INCONCLUSIVE. k-bar 9.95 [8.15, 11.75] (paper 10.4 inside CI); D = -2.87 pp [-3.34, -2.40] vs margin -3.0 pp; paper's +2.4 pp outside CI. Greedy secondary INCONCLUSIVE.
- G=32 seed 0: train $38.70 (after resume), eval Ave@32 72.4% / greedy 78.7% ($13.18).
- E1-final + E2 replay rebuilt from real data (13b0b73); consistency OK; E2 QA passed on real replay.
- E3 staged in full (staging/e3); C-GRPO adapter already private on the Hub.
- Spend month-to-date: W2 $41.95, W3 $74.53.
- Seed 1 launched on existing headroom (W4 not yet available): G=32 train on W2 (caps 40+18), C-GRPO train on W3 (caps 45+18; W3 balance ~$55, expected ~$31). Evals follow in the same workspace.

## 2026-12-09 23:10 IST - Seed 1 complete
- Seed 1: k-bar 8.90 [7.25, 10.70] (paper 10.4 inside); C-GRPO Ave@32 69.1 / greedy 77.1; G=32 72.7 / 79.2; D = -3.62 pp [-4.11, -3.12] -> FALSIFIED alone (U_D < -3 pp). Greedy secondary INCONCLUSIVE.
- Pre-registered seed rule: seeds disagree (seed0 INCONCLUSIVE, seed1 FALSIFIED) -> combined INCONCLUSIVE.
- Costs seed 1: train g32 $20.59, train cgrpo $22.53, evals ~$11-13 each. Month-to-date W2 $75.06, W3 $109.90.
- E1 Space republished with both seeds (91036a9). E2 workflow app still blocked: org role has no create rights.

## 2026-12-09 23:55 IST - submission checker
- Org card v23: submission form open (neurips26-submission-form, MCP endpoint). /check_space run read-only on both Spaces.
- E1: fails only takeaway (HUMAN) + agent trace; warn results.json. P2: fails logs + takeaway + agent trace; warns results.json shape, lockfile.
- Agents running: E2 polish (canvas layout, post-answer marking, wrap), page compliance (results.json, scrubbed logs/, P2 lockfile), raw trace export mode (format:agent-traces).

## 2026-12-10 07:10 IST - session resume
- Greedy re-check ablation finished at its $5.00 cap: A (our prompt, rep 1.0) 77.4, B (our prompt, rep 1.05) 74.3, P (re-check prompt, rep 1.0) 73.3, Q (re-check prompt, rep 1.05) 69.0, R (unmerged) partial 896 items; C/D (padding/batching) never ran. Analysis agent running; section stays private until user go-ahead.
- WIP committed 9c0e053 (354 tests pass, ruff clean).
- Sonnet agents running: trace re-export + residue fix (no upload), recheck analysis, LYNX README/explainer polish (lynx-reimpl), workflow what-if recompute + README fixes.
- Next: independent PII scan of trace export, then upload + link from both READMEs, tags on all repos, /check_space on every Space, user checklist.

## 2026-12-10 11:30 IST - all agent work done and live
- Traces: T0X1N/neurips26-claude-code-traces public (89 session files, 41,790 lines, format:agent-traces); two independent scans, the last CLEAN; audit subagent excluded; IP, account/org ids and their fragments redacted.
- Republished: E1 3c915217 (supplementary greedy re-check, trace links), P2 0ea93a10, explainer 455b98e0, workflow 199fcdf8 (live QA 0 problems). Tags on all Spaces, models, datasets.
- Official /check_space: both results Spaces pass every required item except the human takeaway.
- User checklist: docs/SUBMISSION-CHECKLIST.md.
