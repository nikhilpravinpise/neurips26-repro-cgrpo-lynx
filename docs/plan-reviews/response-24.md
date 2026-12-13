# Response to Review 24 (Opus) - PLAN.md v24

PLAN.md v24 is 40,926 bytes and has 0 em dashes. Sections were edited in place, not patched on at the end. To stay under the cap, s4.4 (CLI table), s4.3 (pins), the verdict-power table and s9 (risk rows) were compressed.

## Must-fix

| # | Item | Status | Where / how |
|---|---|---|---|
| 1 | Preemption breaks "timeout = cap" | **Fixed** | Verified with context7 `/websites/modal` (guide/preemption, guide/timeouts): GPU Functions are preemptible, `nonpreemptible` is not supported for GPU, the restart runs on the same input, and the timeout is per attempt. Spend limits were verified in guide/budgets. **s3.1:** a per-run GPU-seconds ledger on the Volume, read at startup and flushed each step, plus an attempt marker (resume if T4 passed, else exit `INCONCLUSIVE`). **s6.2 step 1:** workspace spend limits so out-of-pocket spend is `$0`. **s6.3 G2 / s8 T4:** T4-kill re-invokes the same input with the same run ID and checks the ledger is continuous across attempts. **s7:** hard stop (2) is updated. **s9:** R-CMP-03/04 is updated. Added: T4 resume is now reliability-critical for the MVP. A $5 reserve covers a preemption contingency. |
| 2 | LYNX full row costs more than its cap; minimal is regenerated | **Fixed** | **s3.2:** both builds use 25 events (the paper does not state a count, docs/09 line 224). Minimal is a strict, per-category-stratified subset (140+70 x 7). Full generates only the remaining `1,820+910` items: ~14.9 + 3.8 = ~18.7 A100-h, ~$50 incremental. At G1 the cap becomes `min($60, T2 projection x 1.1)`, and full is cut if the projection exceeds $54.50. Rule A ($155), Rule C ($60) and the W2 threshold ($105.51) stay valid because the row is now incremental. |
| 3 | Rule D caps don't add up | **Fixed** | **s7:** each seed is $27.50 (arm $20 + eval $7.50), $55 per row, and Rule D now reads `$55 <= R < $60`. The ledger row is corrected to $55. |
| 4 | Stale absolute gates | **Fixed** | `verdict.py` is written first, and G0 (h) (pre-reg push) closes at S. **s6.1:** every pre-freeze time is now S- or G1-relative, with a realistic target of G1 ~Sun 17:00 and Seed 0 done ~Mon 05:00. G0 (a) writes the actual G1 and the re-based table to `logs/g0.txt`. The LYNX full gate is T2 green by G1 + 3 h; minimal checks are at G1 + 9 h and G1 + 33 h; E-ML and L7 are relative. **Kept absolute, with reasons:** freeze, submit and deadline; the Tue Dec 8 / Wed Dec 9 12:00 LYNX backstops, because they exist to protect the Dec 11 freeze; and E4 GO Wed 18:00 for the same reason. |
| 5 | LT1 does not test the 8-seed packing; L7 margin | **Fixed, partly modified** | **s6.3 step 6:** LT1(b) runs all 8 packed seeds for 20 steps. The node stops at 30 min (sized from T1 load and step times), with an $18 cap. L7 launches only if `1.1 x` the LT1-projected node-h is `<= 5.37` node-h ($172 compute). The node hard-stops at 5.37 node-h, and each seed evaluates and uploads as soon as its training ends. **Rejected: "otherwise reduce the seed count".** An 8x node bills all 8 GPUs whatever the seed count (docs/02 lines 609, 639). Packed seeds run concurrently, so fewer seeds lower neither node-h nor cost. The real levers are a cheaper eval (L7 now uses greedy only, which reduces node-h) or cutting L7. Account A is reserved at exactly $200 (LT1 $18 + L7 $172 + tokens $10). L7 is cut on the $100 tier. |
| 6 | No gate on residual workspaces | **Fixed** | **s6.3 step 4 + s8:** a new T1-W preflight sets an explicit profile, then runs `--stage none` and `--stage prefetch`, checks the secret, runs a 1-step smoke and a canary. It costs up to $1.50 and comes from the reserve, and it runs before any residual or moved job. Profiles are set per command via `MODAL_PROFILE`, verified locally: `MODAL_PROFILE=<W2-profile> modal profile current` prints `<W2-profile>`, and the same holds for `<W1>`. The workspace is recorded in every results JSON (s4.1). R-WSP-01 is added. |
| 7 | Reward not pre-registered | **Fixed** | **s3.1:** binary {1, 0, -1}, pre-registered at G0 step 7. A one-line patch is published as a diff, guarded by a startup assert and a T7 check. docs/08 line 339 already recommends binary as primary. |
| 8 | Pre-reg not publicly verifiable | **Fixed** | **s6.2 step 7:** README pre-reg, `verdict.py` and `test_verdict.py` are pushed to both public Spaces before G1, and the Hub commit URLs are cited in REPORT.md. G0 (h) checks this. It is a repo commit, not a promotion post, so it does not conflict with docs/12 D7. |

## Should-fix

| # | Item | Status |
|---|---|---|
| 1 | Verdict wording, magnitude line | **Fixed** (s3.1, s10): "VERIFIED (against the card's falsification thresholds)", plus a magnitude line that is always reported (does the CI contain 10.4 / +2.4 pp). |
| 2 | Statistics disclosure | **Fixed** (s3.1): the seed-conditional CI, the conservative single-sample SE and the paper's 200-400 item eval set are disclosed. |
| 3 | Rung (c) semantics | **Fixed** (s3.1): the primary verdict is `INCONCLUSIVE`, and a labelled greedy-metric verdict is reported as secondary. |
| 4 | W2 peak / ceiling tag | **Fixed** (s6.1): the peak was recomputed after the subset restructure as minimal 4 + DEER 1 + full-rest 4 = 9. `cot-eval` is staggered after `deer-eval`. The ceiling is now marked "verified on modal.com/pricing; tier checked at G0". |
| 5 | Modal award honesty | **Fixed** (s1.1): L7 and E-ML are labelled "supplementary, not run on Modal" in both READMEs. |
| 6 | Early Community Choice launch | **Deferred to the user** (s10 open question 4). It is a deliberate exception to docs/12 Decision 7, so the plan does not change the launch date on its own. The default stays Dec 12. |
| 7 | C-GRPO falsification route | **Fixed** (s3.1, s4.2, s10): a conditional `E6-C` branch runs $0 CPU probes from saved outputs and submits under Sub 1 "Best falsification". Lor L3 can audit it. |
| 8 | Logs of failed runs | **Fixed** (s6.4 step 2, G2b): every gate, canary, aborted, preempted or failed run gets a `logs/` file and a `logs/INDEX.md` row. G2b checks the index. |
| 9 | Trace viewer check; ML Intern role | **Fixed** (G0 (i), s5): a scrubbed JSONL render test, with conversion as the fallback. A $1 LYNX ML Intern triage session is added, so both trace datasets hold an ML Intern trace. The HF ledger rises from $25 to $27. |
| 10 | L7 margin | **Fixed** via must-fix 5. |
| 11 | Nits | **Fixed:** G=32 eval is now `<= 1.67` GPU-h (the Seed 1 row is 18.4); "verified; not installed" is removed; s3.4 is renumbered s3.3; the s6.1 first row is split by workspace; the W1 >= $203.20 branch is labelled an unlikely else-branch. |

## Implementation notes

- `hf-mcp-server` and `context7` are removed from `.venv-qa`. They are MCP servers configured in the agent (s6.2 step 6).
- The canary changed from A10G to `L4`.
- Minimal is stratified per MATH category (s3.2).
- Ledger files are per container (`ledger/<run_id>/<container>.json`, summed), so concurrent eval shards cannot overwrite each other's spend.
- s1.2 stretch list is in priority order and cut from the bottom, so LYNX full is cut before Seed 1, consistent with s7.
- T8 boilerplate hits are expected and get justified in `REDACTIONS.md` (s6.6).
- No change needed for the pin compatibility or the live-rate notes; the plan already uses the higher rates.

## Project-context conformance (beyond the review)

- **All credit pools are in use.** The per-pool ledger (s7) covers Modal core, residual and reserve, HF ($27), Maritime ($45) and Lor (A $200, B/C $90).
- **Maximum parallelism.** The parallel schedule, peaks, critical path and speedup (~2.7x) are in s6.1.
- **Feasibility.** The MVP is E1+E3 and P2+E5, never cut. Each stretch entry has a named gate (s1.2). There is a user human-hours budget of ~13.75 h (s1.3), and the critical path is realistic, starting from the actual Sun 00:30 state.
