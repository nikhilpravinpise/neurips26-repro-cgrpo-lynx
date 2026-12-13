# Review 24 (Opus, independent external validator) of docs/PLAN.md v23

Reviewed: `docs/PLAN.md` v23 (40,944 bytes, 0 em dashes). Review time: 2026-12-06, about 00:30 IST (Sunday). Ground truth: `docs/sources/org-card-plaintext.md`. Also read: docs/00 s0, docs/02 (cited lines), docs/08 s1-s2, docs/09 s1-s3, docs/10 s1-s7, docs/13 R-RUL-03 and R-JDG-01. I re-derived the conclusions myself and did not rely on earlier reviews. Fixed user decisions (credits usable now, Modal primary, maximum parallelism, the ~40 KB cap) are not scored down.

## 1. Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| a | Rule compliance and eligibility | 8 | Covers every per-Space item, two submissions, human takeaways, public repos and build entries. Two gaps: logs of failed runs are not stated as published, and the pre-registration has no public timestamp. |
| b | Factual correctness | 6 | Most checks pass: prices, PyPI pins, CLI flags, `gr.Workflow` and the deadline. But the LYNX full row breaks its own cap. Rule D's caps don't add up. "Timeout = cap / rate is one rule" is false under Modal preemption. Two "pip" packages are not on PyPI. |
| c | Completeness end to end | 7 | Goes from setup through gates, runs, builds, traces, submission and promotion. It has no per-workspace preflight for residual rows and no step to re-baseline the clock. |
| d | Feasibility (one person, time, budget) | 5 | It is Sun 00:30 and the repo holds only `README.md` and `docs/`. Runners are due Sun 08:00 and G0 needs the user awake. Absolute-time gates (Sun 12:00, Sun 18:00) will auto-cut funded work. The LYNX full row costs more than its cap. |
| e | Edge cases and exception handling | 5 | Not covered: Modal GPU preemption (an automatic restart with a fresh timeout), a residual launch on a workspace that was never smoked, and an L7 node that hits its cap before eval. |
| f | E2E tests gate the real code paths | 6 | T1, T2, T4 and T5a are strong. But LT1 does not exercise the 8-seed packing that L7 pays $165 for. No gate runs on W3 before Seed 1 launches there. T4 does not test the automatic restart that Modal itself performs. |
| g | Agent, tool and trace orchestration | 7 | Each workstream has a clear owner and a defined scrub-and-publish path, and unknowns are marked UNVERIFIED until G0. Gaps: it does not check that the Hub trace viewer accepts Claude Code JSONL, and ML Intern (the "main focus") has a thin role. |
| h | Compliance with the user's Agents.md | 8 | No em dash. Co-author trailers are blocked by a hook and T8. One upfront swarm approval with bounds. E2E-first bug fixes, pixel-level T6, zero-tolerance lint. The extra machinery is mostly justified. |
| i | Win potential per award | 7 | Strong Modal and rigor story, and a good explainer. Weak points: one primary seed, the E2 default is a replay, a late Dec 12 launch for Community Choice, and no C-GRPO falsification route. |
| j | Clarity and actionability | 7 | Precise IDs, caps and gates. Problems: the timetable is stale, section 3.3 is missing, the first row of the s6.1 table is ambiguous ("W1 / W2"), and eval GPU-h figures are inconsistent. |

Overall = minimum = **5**.

## 2. MUST-FIX (plan defects)

1. **s7 "Rates"/"Hard stops (2)", s3.1 "Timeout = cap / $4.29", s6.3 "T4 resume fail branch" - the one-rule cap fails under preemption.**
   - **Problem.** Modal docs (context7 `/websites/modal`, guide/preemption and guide/timeouts) say three things. All Functions are preemptible by default. `nonpreemptible` "is not supported for GPU Functions". On preemption Modal "will ... restart it on the same input", and the timeout "is per execution attempt". So a 14 h G=32 arm that is preempted at hour 10 restarts with a fresh 50,300 s timeout, and it can spend up to about twice its $60 cap.
   - The "if T4 failed, a crash makes that arm INCONCLUSIVE" branch also cannot happen as written. Modal restarts the arm from step 0 on its own and keeps spending.
   - **Fix:**
     - Add a persisted per-arm GPU-seconds ledger on the Volume. The runner reads it at startup and at every step, and exits when the cumulative spend reaches the cap.
     - Add a startup "prior attempt" marker. A restarted input either resumes from the last checkpoint (if T4 passed) or exits at once and writes INCONCLUSIVE (if T4 failed).
     - Extend T4-kill to cover this restart-on-same-input path.
     - At G0, set each workspace's Modal spend limit so out-of-pocket charges are $0 (guide/budgets: "Spend limits").

2. **s6.1 row "Rule A or C: LYNX full" and the s7 ledger (residual A/C, `$60.00`) - the row costs more than its cap.**
   - **Problem.** The row's own timeline is 4 shards x ~5.6 h (09:30 to ~15:10), about 22.4 A100-h, plus `train-calib-eval` from 15:10 to ~19:00, about 3.8 A100-h. That totals about 26 A100-h: about $71 at $2.69/h (about $66 at the live `modal billing rates` $2.50/h). The row says "~22" and caps at $60.
   - The 5.6 h figure also scales the minimal 8 h by problem count only (4,200 / 1,500). It ignores 40 vs 25 events per rollout, and docs/09 s3.4 says forced exits "dominate".
   - Separately, the full and minimal builds start together at 09:30, so the "minimal rollouts are reused" clause can never fire. About 1,500 items are generated twice.
   - **Fix:**
     - Make minimal a strict subset of full: same seed, same item order, same event cap. Then the full shards include the minimal items, and minimal `train-calib-eval` starts when its subset shards finish.
     - Re-derive the full row's A100-h from T2's measured throughput at G1. Set the cap to that projection plus 10%.
     - Update Rule A (`$155`) and Rule C (`$60`) and the W2 placement threshold (`$105.51`) to match. Otherwise cut to 25 events and say so.

3. **s7 Rule D and the ledger row "C-GRPO-only seeds 1 and 2 ($25.00 each)" - the caps don't add up.**
   - **Problem.** The plan's own per-seed components are the C-GRPO arm cap $20.00 plus the eval rung cap $7.50, which is $27.50 per seed, or $55 for both. The $25 cap would cut each eval, or the arm's container caps would exceed the row cap.
   - **Fix.** Either set $27.50 each ($55 row) with Rule D as `$55 <= R < $60`, or pre-register a cheaper eval rung for these seeds (e.g. rung (b) at `<= $5.00`) and state it.

4. **s6.1 schedule, s6.3 Go/No-Go, s7 hard stop (5) - absolute clock gates are stale and auto-cut funded work.**
   - **Problem.** The plan assumes runners by Sun 08:00 and G1 at 09:15. At review time (Sun ~00:30 IST) no runner, test or log folder exists. G0 needs the user (approval, pre-reg confirmation, Maritime box test, the $0.01 canary).
   - The slip rule moves the done time, but these gates stay fixed: "LYNX full only if T2 is green by Sun 12:00", the minimal checks at Sun 18:00 and Mon 18:00, E-ML at 13:15 and the L7 window. Any slip of more than ~3 h silently cuts LYNX full even when it is funded.
   - **Fix.** Express every pre-freeze gate relative to G1, e.g. "LYNX full launches only if T2 is green within G1 + 3 h", "minimal checks at G1 + 9 h and G1 + 33 h". Keep absolute dates only for freeze (Fri Dec 11), submit (Sat Dec 12) and the deadline. Add a G0 step that writes the actual G1 time and the re-based schedule to `logs/g0.txt`.

5. **s6.3 step 6 (LT1) and s7 (Lor L7 $165 + $10) - the Lor gate does not test what L7 pays for.**
   - **Problem.** LT1(b) runs one seed for 20 steps. L7 packs 8 seeds on one node: 8 processes, device pinning, 8 concurrent model loads and disk/RAM pressure. That path is never tested before $165 is committed.
   - The L7 budget (5.1 node-h x $32 = $163.20 vs a $165 cap) also assumes the paper's 3.8 h per arm. That timing is unmeasured when L7 starts (~09:30, before the Modal C-GRPO arm finishes). If the arm runs ~10% long, the node hits its cap before eval, and all 8 seeds lose their evaluation.
   - **Fix:**
     - LT1(b) launches all 8 packed seeds for 20 steps. The node bills 8 GPUs anyway, so this costs the same.
     - L7 launches only if the node-h projected from LT1's measured step time (300 steps + eval) is at most the cap minus 10%. Otherwise reduce the seed count.
     - Each seed evaluates and uploads as soon as it finishes training, so a cap hit loses at most the unfinished seeds.

6. **s6.1 residual rows and s7 placement (Seed 1 on W3, Rule D on W2) - no gate runs on the target workspace.**
   - **Problem.** W3 is "not configured today", and C-GRPO has never run on W2. A residual row launches at G1 with no image build, Volume prefetch, `huggingface` secret, `--stage none`, or smoke on that workspace. No named gate (T1, T4, T5a) runs there, and these accounts have cards on file.
   - **Fix.** Add a per-workspace preflight gate (call it T1-W) before any residual launch: set the profile explicitly per command (e.g. `MODAL_PROFILE`), `--stage none`, `--stage prefetch`, secret present, a 1-step `--smoke`, and the canary. Record the workspace in every run's results JSON.

7. **s3.1 "binary reward (disclose the 0.1 partial-credit setting)" - the training reward is not pre-registered.**
   - **Problem.** docs/08 s2.4 and s2.6 item 7 say upstream adds a 0.1 partial credit for wrong answers containing "####", while the paper uses a binary reward. The plan's wording can be read either way (patch to binary, or keep upstream and disclose). This choice changes the trained policy and must be fixed before GPU spend.
   - **Fix.** Pre-register one option at G0 step 7. Recommended: binary as in the paper, via a one-line patch in our runner and a disclosed diff. Add a startup assert, and add a T7 check that the reward function returns {1, 0, -1} only.

8. **s6.2 step 7 (pre-registration) - the rigor claim is not publicly verifiable.**
   - **Problem.** "Commit `README.md`s; record SHAs" leaves only local git timestamps. Those can be forged, so judges cannot verify the "pre-registered rigor" pillar of the win thesis.
   - **Fix.** Before G1, push the pre-registration to the Hub: the verdict rules, `verdict.py` and the `M = -3.0 pp` / window / ladder choices, as a commit to `T0X1N/repro-2611.05591-cgrpo` and `T0X1N/repro-2512.05325-lynx` (they are created public anyway). Cite the Hub commit URLs in `REPORT.md`. This is not a "public post" under docs/12 Decision 7.

## 3. SHOULD-FIX

1. **s3.1 verdict wording.** "VERIFIED" is a non-inferiority test (k-bar `<= 16` and `L_D > -3 pp`) against a claim of a gain (57.2 vs 54.8) and k-bar 10.4. Label it "VERIFIED against the card's falsification thresholds". Also report a magnitude line: does the k-bar CI contain 10.4, and does the D CI contain +2.4 pp?
2. **s3.1 statistics disclosure.**
   - The item-level bootstrap is conditional on one training seed and excludes seed-to-seed RL variance. Say so in `REPORT.md`.
   - The power table uses single-sample binomial SE, which is conservative for Ave@32. Say that too.
   - Disclose that the paper's eval set is 200-400 items (docs/08 s2.4 "n_test 200-400"), while we use the full 1,319.
3. **s3.1 eval ladder rung (c).** Rung (c) is greedy only, but the pre-registered primary metric is `Ave@32 T=1`. State whether rung (c) issues a labelled greedy-metric verdict or forces INCONCLUSIVE.
4. **s6.1 peaks.** W2 peaks at exactly 10 GPUs against a ceiling of 10. Any gate container that outlives 09:30 queues a shard. Stagger `cot-eval` after `deer-eval`. The ceiling is now verified on modal.com/pricing ("250 containers + 10 GPU concurrency" for Starter), so the UNVERIFIED tag can become "verified on the page, tier checked at G0".
5. **s3.1 / s10 Modal award honesty.** L7 (Lor) and E-ML (HF Jobs) are not Modal runs. Label them "supplementary, not run on Modal" in both READMEs, so the "experiments ran on Modal" tick stays exact (docs/10 s7).
6. **s10 Community Choice.** Launching only on Sat Dec 12 leaves about 1.5 days for likes before the deadline. Consider launching `E5` (it needs no verdict) on Dec 10, as soon as its T6 passes. This is a deliberate trade-off against docs/12 Decision 7, so the user decides.
7. **s3.1 / s1.1 falsification coverage.** E6 exists only for LYNX, yet docs/00 s0 lists C-GRPO mismatches (partial-credit reward, greedy vs Ave@32) as falsification material. Add a conditional "C-GRPO FALSIFIED -> E6-C" branch, or say why not.
8. **s6.4 / G2b logs.** The org card requires "the full output of each run, including runs that failed". State that every gate, aborted and failed run (T1-T5a, canaries, LT1) is logged in `logs/` with an index, and that G2b checks this.
9. **s5 traces.** Add a G0 check that a scrubbed Claude Code JSONL uploaded to a test dataset renders in the Hub trace viewer (Hub session-traces format, docs/10 s4); otherwise convert it. ML Intern is the stated "main focus", but here it only does triage and the E-ML rerun. If the budget allows, also run an ML Intern triage session for LYNX, so each paper's trace dataset holds an ML Intern trace.
10. **s7 L7 cap margin.** $163.20 expected vs $165 cap is about 1% headroom; see must-fix 5.
11. **Consistency nits.**
    - The G=32 eval is "4 shards, 21:00 to 21:25", which is about 1.67 GPU-h, but the row says `<= 1.25`.
    - "trackio ... (verified; `trackio` not installed locally)" contradicts itself.
    - Section 3.3 is missing.
    - The first row of the s6.1 table ("W1 / W2" for T1 and T1b) is ambiguous.
    - The "W1 >= $203.20" branch is almost certainly unreachable with roughly $100-130 per account; keep it only as an explicit else-branch.

## 4. Implementation notes (caught by a named gate before GPU spend, or $0 to fix)

- s6.2 step 6: `hf-mcp-server` and `context7` are **not on PyPI** (both returned HTTP 404). They are MCP servers (hosted, or npm), not venv packages. Venv setup fails at Phase 0 at $0, so this is not a must-fix, but it is a factual error.
- s6.2 step 1: the "A10G" canary - modal.com/pricing lists "A10", not "A10G" (docs/10 s6). Use any listed GPU (e.g. L4, $0.000206/s) or a CPU function.
- s3.2: minimal `1,000 + 500` should be stratified over the 7 MATH categories, as the paper samples per category (docs/09 s1.2). T2 cannot catch this, so write it into the spec.
- s8 T8: the 40-character shared-line rule will flag boilerplate (`from_pretrained(...)` lines). Expect justified hits in `REDACTIONS.md`.
- s4.3: `transformers==5.1.0` with `torch==2.5.1` matches upstream `requirements.txt` (docs/08 s2.4), and `huggingface-hub` ranges are compatible with `trackio==0.46.0` (`>=1.31,<3`) and `transformers==5.1.0` (`>=1.3,<2.0`). T1's import smoke gates it.
- Modal live `modal billing rates`: H100 $3.95/h and A100-80GB $2.50/h vs the page's $0.001192/s and $0.000747/s. Using the higher rates is conservative and correct.

## 5. Facts I verified

| Claim in PLAN.md | Check | Result |
|---|---|---|
| Deadline Dec 13 23:59 AoE = Dec 14 17:29 IST | Org card + arithmetic (UTC-12 -> 11:59 UTC -> +5:30) | Correct. Dec 6, 2026 is a Sunday; Dec 11 a Friday; Dec 14 a Monday. |
| Two submissions, one Space per paper; per-Space items; human takeaway; at least one build entry | Org card "What to submit", "Rules" | Correct. |
| Modal Starter 10-GPU ceiling | modal.com/pricing: "250 containers + 10 GPU concurrency"; "$30 / month free credits" | Correct (the plan still marks it UNVERIFIED). |
| H100 $0.001192/s, A100-80GB $0.000747/s | modal.com/pricing ("Nvidia H100 SXM5 $0.001192 / sec"; "Nvidia A100, 80 GB $0.000747 / sec") | Correct. Live `modal billing rates`: $3.95/h and $2.50/h. |
| Timeout bounds spend per arm | Modal docs (context7): GPU functions preemptible, restart on same input, timeout "per execution attempt" | **False as written** (must-fix 1). |
| Modal budgets guide | Modal docs: "Spend limits" on the Usage & Billing page | Exists; the plan should use it. |
| `modal profile list` shows two profiles | Ran locally | Correct (`<W1>`, `<W2-profile>`). |
| `modal app logs --timestamps -f`, `modal billing report/rates`, `modal environment create` | `--help` with modal 1.5.5 | All exist. |
| `hf repos create ... --type ... --sdk ... --no-private`; `hf upload <id> <folder> . --type space` | `--help` with hf 2.2.0 | Flags exist (`--private/--no-private`, `--type`, `--sdk`). |
| `vllm==0.34.0` needs `torch==2.14.0`, `transformers>=5.16.1,<5.23`, Py `>=3.11,<3.15` | PyPI JSON | Correct. |
| `vllm==0.6.1` needs `torch==2.4.0` | PyPI JSON | Correct. |
| `gradio==6.33.0`, `trackio==0.46.0`, `ruff==0.9.3`, `peft 0.18.1`, `transformers 5.1.0` exist | PyPI JSON | Correct. |
| `harbor==0.28.0` requires Py `>=3.12` | PyPI JSON | Correct. |
| `hf-mcp-server`, `context7` installable into `.venv-qa` | PyPI JSON | **404, not pip packages.** |
| `gr.Workflow`: top level, not in `gr.Blocks`; `workflow.json` from the canvas; one output per bound fn, multi or media ports declared in JSON; `hf_oauth: true` for owner editing | gradio.app/guides/workflows | Correct. |
| C-GRPO claim, Table 7 (G=32 11.7 GPU-h, C-GRPO 3.8 GPU-h, 54.8 / 57.2), config mismatches, `--k-max` 64 default | docs/08 s1.1, s2.4 | Consistent. |
| LYNX Table 2 (78.70 / 69.14 / 75.97; c=0.90, -54.8% tokens), 2,800 + 1,400, 13,000 cap, GELU vs ReLU | docs/09 s1.2-1.3 | Consistent. |
| Verdict power table (34/52/14/20% at D=0; 80/95/34/51% at D=+2.4) | Recomputed, normal approximation, p=0.57 | Arithmetic correct (single-sample SE, so conservative for Ave@32). |
| Budget sums (W1 $108.20, W2 $45.51, core $153.71, Seed 1 18.0 GPU-h, gate GPU-h 5.05) | Recomputed | Correct. **Rule D ($25 vs $27.50) and LYNX full (~26 A100-h vs $60) are not.** |
| Speedup 35.6 / 13.4 = 2.7x | Recomputed (gates 3.01 + 2.04 = 5.05; Seed 0 18.0; LYNX minimal 12.5) | Correct, no double count. |
| Lor $4/GPU-h per whole 8x node; 1-month expiry; Lor runs don't count for the Modal award | docs/02 lines 609, 639; docs/10 s7 | Consistent. |
| Maritime VMs need a paid tier or card trial; OpenAI format only | docs/02 lines 533, 536, 582 | Consistent. |
| Em dash count in PLAN.md | `grep -c` | 0. |
| Repo state | `ls` of the worktree | Only `README.md` and `docs/`; no runner, tests or logs yet (must-fix 4). |

SCORE: 5/10
