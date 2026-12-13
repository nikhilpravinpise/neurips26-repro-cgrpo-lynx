# Review 12 (Haiku 5.5, external validator): audit of docs/PLAN.md (v11)

**Scope.** I audited [docs/PLAN.md](../PLAN.md) (v11, 607 lines) against the org card ([docs/sources/org-card-plaintext.md](../sources/org-card-plaintext.md), ground truth), the user's global rules (`%USERPROFILE%\Agents.md`), docs 00, 08 (s1.1, s3.7), 09 (s2.6, s3.6, cost table), 13 (risk IDs), the claim card lines 80 and 617 of `docs/sources/claimlist-llm-candidates.jsonl`, and the earlier response-11 (S13). I also ran read-only live checks (listed under Verified facts). I did not launch any paid GPU job or Modal/HF spend. I did not re-derive the earlier MF-1..MF-9 fixes from response-11 except where they bear on a finding below.

**Overall score = minimum of the ten criterion scores = 3.**

## Scores

| # | Criterion | Score | One-line justification |
|---|---|---:|---|
| (a) | Rule compliance and eligibility | 3 | The default trace plan excludes whole agent sessions (PLAN L95, L273, L346, L438), which conflicts with the unconditional org card rule "Everything is public: code, environment, results, logs and agent trace" (org card L15, L227). Multi-account credit use is correctly gated on Discord. |
| (b) | Factual correctness | 6 | Live Modal and HF rates, claim-card numbers, deadline and IST conversion, and budget sums all reconcile. Errors found: "remaining 33" risk IDs should be 28 (PLAN L541), a changed primary eval is cited to docs/08 s3.7 without saying it changed (L73), and the `$0` judge path is labelled $0 without checking that `modal run` needs no login. |
| (c) | Completeness end to end | 5 | Setup, phases, gates, submission and promotion are all present. Gaps: the verdict function has no defined module or test, the CoT output and its failure branch are not named, and the ML Intern trace path has no gate or fallback. |
| (d) | Feasibility in time and budget | 6 | Budget ledger reconciles ($92.27-111.27 core; LYNX HF caps sum to $20.00; timeouts sum to 8.00 h). Risk: LYNX train-calib-eval (180 min) must cover probe training, 5 calibrations, LYNX, DEER and CoT on 1,319 items at a 13k-token cap, with no timing evidence. |
| (e) | Edge cases and exception handling | 5 | 43/43 docs/13 IDs are mapped. Gaps: the token-parity branch is not in the decision partition (L102 vs L104-108), CoT failure is not in partition step 1, and single-seed "verified" has no visible flag in the form mapping. |
| (f) | E2E tests that exercise real paths and gate each phase | 4 | T1, T2, T4, T5, T6, T7, T9 and T10 are real. But T3 (L513) tests only reward-verifier behaviour (oracle, nop, `\boxed{}`), and the C-GRPO and LYNX verdict partitions are covered only by an unspecified fixture check (L417), with no boundary cases. The `$0` judge path needs a Modal token [INFERRED]. |
| (g) | Agent, tool, MCP, skill orchestration and trace publication | 3 | Agent assignments are clear, but trace publication is the weakest link: default session exclusion, an unverified ML Intern "Publish Trace" button with no fallback (L272), no G0 test for it (L332), and a "clean-room" LYNX re-implementation done by the same agent identity that read the upstream code. |
| (h) | Compliance with the user's Agents.md rules | 6 | No em dashes or en dashes in PLAN.md (verified). Co-author and swarm-approval rules are stated. Weak on rule 4 (simplest path): duplicate $0 judge runners, an extra G0 smoke script that repeats T2, and several wrapper-like files. |
| (i) | Win potential per targeted award (incl. demo, community choice) | 6 | Strong thesis, a clear Modal-reproduction angle, and build entries that map to categories. Risks: E2 is mostly a replay over stored rollouts, and ML Intern (the hackathon's main focus, org card L225, L335) is used only for triage. |
| (j) | Clarity and actionability (commands, names, dates) | 6 | Commands and dates are specific and mostly correct. Weak spots: ambiguous timeouts (L339 `21600`/`64800`), a 600-line file with cross-references that drift (L541), and a verdict rule whose tier wording can be read two ways (L80). |

**Minimum = 3.** I would not bet on this plan as written. Four must-fix items remain, and each one either breaks an eligibility rule or leaves a verdict undefined.

---

## MUST-FIX (numbered)

**MF-1. Default trace plan excludes agent sessions, which conflicts with the org card.**
- *Location:* PLAN L95 (step 3 "audit ... outside trace-captured sessions"); L273 (Claude Code trace row, "excluding pre-Phase-0 research sessions"); L286 (Phase 0 Discord Q2, currently the only mitigation for the exclusion default); L346 step (c); L438 (Phase 4 step 1); L536 (R-LIC-01); L573 (T8 checklist); L577 (single trace dataset per paper).
- *Problem:* The org card says "Everything must be public on the Hub for your submission to be eligible: code, environment, results, logs and agent trace" (L15), and "Everything is public: code, environment, results, logs and agent trace" (L227). Nothing in the card allows partial sessions. Response-11 S13 argued that L211 ("The log of your AI agent session") is ambiguous, but L211 does not say "partial" either. The plan's own Section 4.2 (L217) says each paper's trace dataset holds "all scrubbed agent sessions", and the default path contradicts that. "Outside trace-captured sessions" in L95 and L346 also hides the upstream-code audit from the public record, which the org card does not allow.
- *Fix:* Publish every agent session for each paper. Keep the licence protection by redacting only the code payloads of upstream-reading tool outputs, replacing each with a pointer to upstream commit `e62c6c2` and logging the redaction in `REDACTIONS.md` with counts and the SHA-256 of the unredacted file. Delete "outside trace-captured sessions" from L95 and L346. Delete the "excluding pre-Phase-0 research sessions" text at L273 and L438. Turn Discord Q2 (L286) into a confirmation request, not a gate. Add to the Phase 0 Go/No-Go (L333): "Q2 sent; default path already publishes all sessions with payload redaction."

**MF-2. The LYNX token-parity rule is not in the decision partition.**
- *Location:* PLAN L102 vs L104-108.
- *Problem:* L102 says that if LYNX saves more than 10 pp less than DEER, the team should "record it as an explicit token-parity caveat (or `INCONCLUSIVE` on the 'at a similar token budget' clause)". The partition at L104-108 never checks token parity, so the verdict is undefined when the rule fires. A pre-registered rule must be mechanical, and here the choice between "caveat only" and "INCONCLUSIVE" is left to the operator after the result is known.
- *Fix:* Add a one-sided clause to the VERIFIED rule (step 3, L107): "If LYNX's token savings are more than 10 pp below DEER's, VERIFIED is unavailable (the verdict is capped at INCONCLUSIVE). The FALSIFIED clauses (step 2) still apply first, unchanged." This only removes VERIFIED cases, so the bands stay disjoint and nothing needs renumbering. Record the rule in `lynx-repro/README.md` before any GPU run.

**MF-3. The verdict function has no module, and no test covers it.**
- *Location:* PLAN L417 (G2 criterion iii: "computed by the exact verdict function covered by T3 unit tests"); L445 (T7 "run the verdict function"); L513 (T3 contents); L517 (T7 row); §4.1 tree (L125-197), which has no verdict module.
- *Problem:* The verdict lives in no named module (the §4.1 tree has none). The T3 row (L513) lists only reward-verifier tests (verifier, degenerate `-1`, oracle `1.0`, nop `0.0`, `\boxed{}`), which belong to the E4 RL environment (default DROP, L424, L484). The plan does have a fixture check, `pytest -q tests/test_verifier_and_env.py -k fixture` (L417, L445, fixtures at L197 and L208), but it names no cases or boundaries. So G2(iii) and T7 do not show that the C-GRPO and LYNX partitions are exercised at their edges.
- *Fix:* Add `verdict.py` (one for C-GRPO, one for LYNX, or a shared module with two functions) to the §4.1 tree. Add `tests/test_verdict.py` with named boundary cases. For C-GRPO: `U_k = 16` (pass), `L_k = 16` (not falsified), `L_k` just above 16 (falsified), `U_D = -3.0` (boundary), `L_D = -3.0`, and `k_bar = 7` (VERIFIED). For LYNX: `g_deer = 6.56` and `12.56` (boundaries), `L_deer = 0`, `g_cot = 0`, `|g_cot - 2.73| = 3.0`, a failed run (INCONCLUSIVE), and the token-parity break from MF-2. Update T3 (L513) to name these tests, and point G2(iii) and T7 at `tests/test_verdict.py`. Run it 3 times for flakiness, as T3 already requires.

**MF-4. The ML Intern trace path is unverified, has no fallback, and has no gate.**
- *Location:* PLAN L272 (Trace row for ML Intern, "`[UNVERIFIED in live UI until Phase 0]`"), L332 (G0 gate list), L438 (Phase 4 step 1), R-HUB-02 (L537).
- *Problem:* The org card requires "the log of your AI agent session, saved to a Hub dataset" (L211), and names ML Intern's "Publish Trace" button for it. The plan's only ML Intern trace path depends on a button the plan has not confirmed exists. G0 (L332) tests the agy transcript and the native-JSONL viewer, but not the ML Intern publish path. If the button is missing, nothing in the plan says what to do.
- *Fix:* Add to G0 (L332): "run one ML Intern session per paper, click Publish Trace (or the live equivalent), and confirm the resulting dataset is readable by the Hub trace viewer." Define the fallback before G0: if the button is absent, use the "Download trace" output and convert it with a minimal converter, with the converter gated at G0. Fallback order if the button is absent or the viewer rejects the output: (1) convert the "Download trace" output with a minimal converter; (2) if that also fails, drop ML Intern from the form's "agent used" field and publish the Claude Code and agy traces, which already meet the trace requirement (any agent is allowed, org card L225).

---

## SHOULD-FIX (numbered)

**SF-1. Timeouts are ambiguous.** PLAN L339 says "explicit `timeout=21600`/`64800`" without saying which function gets which. Read literally, a 6 h limit kills the 11.7 h static arm (docs/08 s1.1). Fix: name the smoke function (21600) and the train-eval function (64800, or the Modal maximum if it is lower; check the Modal docs for the maximum function timeout, not verified here).

**SF-2. The full-CoT output is implicit, and its failure branch is missing.** docs/09 s2.6 (L229) describes one baseline rollout per GSM8K problem at T=0, with forced answers at each cue, from which every c is replayed. That baseline is the full-CoT run, so the CoT accuracy used by V2 (L103) and F1 probably comes from it. This is not a missing run, but the plan never names it. Fix: name the baseline rollout as the CoT output in `paper_vs_ours.json` (schema, L182), and add "INCONCLUSIVE if the CoT baseline fails" to partition step 1 (L105).

**SF-3. C-GRPO tier wording can be read two ways.** L80 says "`k_bar` within `10.4 +/- 2.0` (`<= 12.4`...)". Read literally as a band, `k_bar` below 8.4 would not be strong. The parenthetical says `<= 12.4`, which is what is meant, and L79 already requires `U_k <= 16` and `L_D > -3.0` for any VERIFIED. The fix is wording only: write "`k_bar <= 12.4`" in L80.

**SF-4. The pre-registration changed the primary eval but cites docs/08 s3.7 for it.** L73 cites docs/08 s3.7 for the verdict rule. docs/08 s3.7 (L277) sets the primary on the 200-400 item slice, and L73 moves the primary to n=1,319. The change may be sensible, but the plan should say it is a deliberate deviation, with the reason, in the pre-registration README (L328).

**SF-5. Training-seed variance is outside the verdict CI, and the form mapping does not show it.** L75 says the bootstrap covers evaluation sampling only. docs/08 s3.7 (L286) gives about 4 pp SE for D with one seed, once run-to-run variance is included. The form maps VERIFIED to "verified" (L577). Fix: add a visible single-seed flag to the form text and to `REPORT.md` for any VERIFIED C-GRPO verdict.

**SF-6. The paired SE of 1.5 pp is an assumption and should be labelled as one.** L77 gives 34% and 52% power using an assumed paired SE. The unpaired figure (34%) is computed from the binomial SE (1.36 pp per arm). Fix: state the paired power only as "conditional on a paired SE of 1.5 pp (assumed)", or drop it until Seed 0's measured paired SE exists.

**SF-7. The `$0` judge path probably needs a Modal token [INFERRED].** L17, L248, L428 and L553 describe `modal run repro_cgrpo.py` with `USE_HF_SECRET=0` as $0. A local entrypoint with no remote call may still need `modal` auth, which a judge may lack. I did not test this. Fix: add an `if __name__ == "__main__":` argparse path to `repro_cgrpo.py` that validates config and committed `results/` without calling any Modal function (the module-level `import modal` is allowed, per L124), and document `python cgrpo-repro/repro_cgrpo.py` as the judge path. Or test `modal run` on a machine without Modal credentials and record the result.

**SF-8. The G0 smoke script repeats T2.** `scripts/hf_a100_smoke.py` (L130, L291, L330-332) costs about $0.21 and duplicates the 5-min A100 path that T2 runs anyway. It is an extra file against Agents.md rule 4 (L58). Fix: delete the script and run T2 (or a 5-min version of it) as G0.

**SF-9. "Clean-room" is not achieved by a worktree.** The `lynx_clean/` protocol (L92-95) isolates files, but the same Claude Code identity read `farukakgul/LYNX` and wrote docs/09. Response-11 keeps the "not clean-room" label, which is honest. Fix: implement `lynx_clean/` in a fresh agent session with no access to docs/09 or earlier transcripts, or rename the folder (`lynx_clean/` implies a clean room) and drop "clean" from E7 (L112).

**SF-10. Risk-ID count is wrong.** L541 says "remaining 33 risk IDs". docs/13 has 43 unique IDs. L541 explicitly maps 15, leaving 28. Fix: change "33" to "28".

**SF-11. Budget omits agent-side spend.** The ledger (L472-484) covers only Modal and HF Jobs. Claude Code, agy, codex and ML Intern token use, and the Maritime $50 credit (unused), are not listed. Fix: add one row saying "agent token spend not budgeted; sources: user subscriptions and Maritime (unused)".

**SF-12. Win potential: E2 and ML Intern use.** The org card workflow criterion asks for a pipeline that runs the paper's method "side by side with earlier work on the same input" (org card L117), and says judges weigh "creativity and design of the pipeline". E2 (L86, L423) replays 200 stored items, so "live" means arithmetic over stored vectors. Say so in the entry text, and consider one live input path. ML Intern is the hackathon's main focus (org card L225, L335), but the plan uses it only for initial triage (L329). Consider one ML Intern run that does a real verification subtask, with its trace published (this also helps MF-4).

**SF-13. Scrubbing hygiene.** L438 publishes a SHA-256 of each unredacted transcript. Transcripts that contain low-entropy strings (a local username or a Modal workspace name) can be guessed from a hash. Fix: publish the count and reason in `REDACTIONS.md`, but not the hash, or keep the hash only in the private staging area.

**SF-14. Org-card citations have no version.** The plan cites plaintext org-card line numbers throughout (for example L211, L227, L253, L343). The extraction is labelled "v20, 4 Dec 2026" (org card file header). Line numbers break silently if the card changes. Fix: state the card version once in §2.1 and keep the quoted text next to each citation.

---

## Verified facts (what I checked, and how)

- **No em dashes or en dashes in PLAN.md.** `grep -c` for U+2014 and U+2013 returns 0 for both.
- **Claim card, C-GRPO (line 617 of `claimlist-llm-candidates.jsonl`).** 10.4 vs 32 rollouts (68% reduction), pass@1 57.2% vs 54.8%. Falsified if k_bar is above 16, or pass@1 is more than about 3 pp below G=32. This matches PLAN L79-83.
- **Claim card, LYNX (line 80).** c=0.90: 78.70% at 792 tokens (-54.8%); DEER 69.14% at 716 (-59.1%); CoT 75.97% at 1,751 tokens. Falsified if LYNX is not clearly more accurate than DEER (gap under about 3 points) at similar savings, or falls clearly below CoT. This matches PLAN L101-108.
- **C-GRPO compute (docs/08 s1.1 table).** C-GRPO 3.8 GPU-h, G=32 11.7, G=128 44.5. Matches PLAN L71 and the budget.
- **Live Modal rates** (`modal billing rates --profile <W1>`): H100 $3.95/h, H200 $4.54/h, A100 80GB $2.50/h, CPU $0.0473/core/h, memory $0.008/GiB/h. Matches PLAN L467. The plan's CPU figure (`cpu=2, memory=16384` at about $0.22/h) is consistent.
- **Live HF Jobs hardware** (`hf jobs hardware`): `a100-large`, 1x A100 80GB, $2.50. Matches PLAN L467.
- **docs/09 cost table (L243)** uses $2.69/h, which is stale. The plan's correction to $2.50/h is right.
- **Budget arithmetic.** C-GRPO Seed 0: 15.5 x 3.95 = $61.2 (PLAN L416). Modal ledger: 4.31 + 72-84 + 3.5-4.0 = 79.81-92.31 (L498). Core total: 0.22 + 6.05-6.55 + 81.50-99.25 + 4.50-5.25 = 92.27-111.27. LYNX HF caps: 0.25 + 2.88 + 8.12 + 7.50 + 1.25 = 20.00. LYNX timeouts: 0.10 + 0.75 + 0.40 + 3.25 + 3.00 + 0.50 = 8.00 h.
- **Power arithmetic.** Per-arm binomial SE at p=0.57: n=1,319 gives 1.36 pp; n=400 gives 2.5 pp; n=200 gives 3.5 pp. Unpaired SE(D) 1.93 pp. Power at D=0 for L_D > -3: 34% unpaired (needs D_hat above about 0.78), and about 52% at paired SE 1.5 pp (needs D_hat above about -0.06). Required M for 80% power: 5.4 pp unpaired, 4.2 pp paired. Consistent with PLAN L77. This also shows the -3 pp rule is effectively a near-zero point estimate requirement, so it is not loose (advisor check).
- **Deadline and calendar.** Dec 13 23:59 AoE = Dec 14 11:59 UTC = Dec 14 17:29 IST. Dec 5 2026 is a Saturday, Dec 6 Sunday, Dec 7 Monday, Dec 9 Wednesday, Dec 11 Friday, Dec 12 Saturday, Dec 13 Sunday (computed by hand).
- **docs/13 risk IDs.** 43 unique IDs. The plan explicitly maps 15 (L525-540) and lists 28 more (L541), so the plan's "33" is wrong.
- **Competitor tags** (`HfApi.list_models/list_spaces/list_datasets` with `filter=arxiv:<id>`). 2611.05591: none. 2512.05325: model `farukakgul/LYNX` and two `BoldingBuilds/Qwen3.8-*-GGUF` models; no Spaces or datasets. Matches PLAN L16 and L326.
- **CLI flags.** `agy --help`: `--mode` accepts `accept-edits, auto, plan`; `--dangerously-skip-permissions` exists; `agy mcp add` exists. `modal app logs`: `-n/--tail INTEGER` and `--timestamps` exist. `modal secret create`: `--from-dotenv PATH` and `--force` exist. `hf repos create`: `--private/--no-private` and `--sdk` exist. `hf buckets create ... --private` exists. `hf jobs`: `logs`, `inspect`, `hardware`, `uv`, `wait` exist.
- **Installed tools.** `gitleaks` 8.30.1 is installed (scoop shim). Playwright is on PATH. `uv` 0.11.29 is installed. `trackio` and `gradio` are MISSING per the inventory, so the plan's install step (L323) is needed. `ruff` is not on PATH; the plan's `uv run --with ruff` form works without it.
- **docs/09 s2.6 (L229-231).** One baseline rollout per GSM8K problem, with forced exits at every cue. Replay gives every c from that run (SF-2).
- **docs/08 s3.7 (L277, L286).** Primary eval on the 200-400 slice, and about 4 pp SE for D with one seed (SF-4, SF-5).
- **Response-11 S13 (line 66).** It argues ambiguity between org card L211 and L227. The card text contains no "partial" qualifier (MF-1).

**Not verified in this pass** (relied on earlier verification, or open): the `gpu="H100!"` syntax and Modal's maximum function timeout (SF-1); gradio 6.33.0 `gr.Workflow` and the `vllm==0.34.0` / `torch==2.14.0` pins (verified in an earlier pass per docs notes); the ML Intern "Publish Trace" button (MF-4); whether `modal run` needs auth for a local entrypoint (SF-7); the `trackio sync` flags and `TRACKIO_DIR` (trackio not installed); whether HF Jobs credits are a hard cap (plan marks this UNVERIFIED, correctly).

SCORE: 3/10
