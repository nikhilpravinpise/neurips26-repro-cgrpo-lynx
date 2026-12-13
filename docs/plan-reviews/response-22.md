# Response 22: to `review-22-haiku.md` (plan v22)

**Plan file:** `docs/PLAN.md`, revision v22, 40,894 bytes (cap 40,960). Scratch checks: `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan`.

Arithmetic was recomputed, not copied. Rates: H100 `0.001192 $/s x 3600 = $4.29/h`; A100 `0.000747 x 3600 = $2.69/h`.

## Must-fix

**MF-1 (size cap). Addressed.** The plan is now 40,894 bytes. Changes: repeated prose merged; table cells shortened; the "Human hours" line and the Modal "cap check" sub-bullet removed (content loss, not a gate or cap); the verdict and LYNX scope bullets tightened. Reviewer cut candidates (i) to (iv) applied in substance. Checks run: `wc -c`, non-ASCII grep (0), em-dash grep (0).

**MF-2 (Seed 0 cap). Addressed.** The reviewer's arithmetic is correct: the timeout-only mechanism could spend about $103 on arm timeouts alone. New per-arm dollar caps, with timeout = cap / $4.29:
- C-GRPO arm: cap `$20.00`, timeout `16,700 s` (4.64 h, about $19.91). The reviewer's `16,800 s` gives $20.02, above the cap, so it was rounded down (evidence: `16,800 / 3600 x 4.2912 = 20.02`).
- G=32 arm: cap `$60.00`, timeout `50,300 s` (13.97 h, about $59.97). The reviewer's `50,400 s` gives $60.06, above the cap, so it was rounded down.
- Eval shards: `$7.50` per arm (1.75 H100-h; expected about $5.36).
- Seed 0 row: `$95.00`. Consequence stated in s3.1, s6.3 and s9: a crash after a failed T4 makes the arm `INCONCLUSIVE`; no full rerun is funded.

Extra gap from the advisor, now fixed: nothing measured G=32 step time before launch. New gate T1b (5-step G=32 probe, cap `$1.00`, expected $0.84) sets the G=32 timeout at G1.

**MF-3 (residual rows not scheduled). Addressed.** The residual rows now have start times in the s6.1 table: Seed 1 full (row A/B) and C-GRPO-only seeds (row D) on W3 at 09:15; LYNX full (row A/C) at T2 green on W2 or W3, with its build shards on the same 10-GPU ceiling check. The full LYNX upgrade is launched only if funded at G0 and T2 is green by Sun 12:00.
- Funding is decided at G0 from measured balances by a first-match rule (s7): A `R >= $155`, B `>= $95`, C `>= $60`, D `>= $50`, else none. `R` = Modal balance - `$153.71` - `$5` reserve.
- Advisor check: $152.51 + $95 + ~$60 + $50 = about $358, above the ~$350 total, so the priority order is required.
- Critical path recomputed: done ~Sun 21:25 = ~13.4 h. Serial core work = ~35.6 h, so speedup ~2.7x. Residual rows fit inside that window on other workspaces. W3 existence is unverified until G0.

## Should-fix

**SF-1 (G=32 waits for G2). Addressed (accepted).** Both arms launch at G1 (~09:15), gated on T1 and T1b, not G2. G2 gates claims only. Saving: done 22:20 -> 21:25, about 55 min. The reviewer's estimate was 45-75 min. The saving is bounded by T1's 1.5 h cap. Gates also refer to the T4 fail branch (s6.3).

**SF-2 (verdict power at D=0). Addressed.** I recomputed every figure with `p=0.57`: SE unpaired = `sqrt(2 x 0.57 x 0.43 / 1319) = 1.93 pp`; threshold for VERIFIED on D = `-3 + 1.96 x 1.93 = 0.78 pp`; P(D_hat > 0.78) = 34% at D=0 and 80% at D=+2.4. Paired SE 1.50 gives 52% and 95%. All four reviewer figures are correct. The plan now shows the table with D=0 and D=+2.4 (the paper's point gap, docs/08 line 33), and states these are upper bounds on `P(VERIFIED)` because the k-bar clause is excluded. The text no longer calls D=0 the default faithful run; it says INCONCLUSIVE at D=0 is about 48% (paired, n=1,319).

**SF-3 (config.py defaults). Addressed, with a correction beyond the reviewer.** docs/08 line 195 gives the `config.py` K default as `{2,4,8,16}`. The plan's old `K={2..16}` was wrong, and the reviewer had not verified it. The corrected list is from docs/08 lines 143-150 and 195: `qwen2.5-3b`, `n_train 4000`, `n_cal 400`, `n_eval 400`, `steps 300`, K `{2,4,8,16}`. The REPRODUCTION.md example (100 steps, 16 rollouts) is labelled as such. T7 still gates the CLI.

**SF-4 (T4 caps). Addressed.** The reviewer's `0.25 x $4.29 = $1.07 > $1.00` is correct. T4-A and T4-B are now `$1.10` each. I also checked the other gates: T1 `1.5 x 4.29 = 6.44` (cap 6.50); T4-kill `0.35 x 4.29 = 1.50`; T5a `0.46 x 4.29 = 1.97` (cap 1.99); T2 `1.3 x 2.69 = 3.50`; T4-L and T5a-L `0.37 x 2.69 = 0.995` (cap 1.00). The W1 gate total is now `$13.20` (includes T1b), and rule 1 is `$108.20`.

**SF-5 (E2 replay vs live). Addressed, with a decision for the user.** The org card's build-category sentence is quoted verbatim in s3.4: "runs the paper's method side by side with earlier work on the same input, or connects it to another model to make something new." The card's wording allows the second route, so replay alone is a judgement call. The plan now has two lanes. Lane L (live, HF Inference, `$5` cap, G3 gate) is the default if its G3 smoke passes; otherwise Lane R (replay) is the default and the Space and form say so. **This is a decision for the user**: it is their submission and prose, and the replay-only risk is real.

**SF-6 (eval rung changes the verdict). Addressed.** Power at n=400, same SE method: unpaired SE 3.50 pp gives 13% (D=0) and 34% (D=+2.4); paired SE 2.72 pp gives 19% and 51%. s3.1 now states that rung (b) changes the verdict's primary n, is fixed at G1, is labelled in `REPORT.md`, and is used only if rung (a) does not fit `$7.50` per arm.

**SF-7 (stale header). Addressed.** The header now reads "v22" and no longer says "HEAD is v19". The commit subject `97e6198` says "Plan revision 21", but the file had said v20, so the label was off by one. v22 follows the review-number convention the advisor suggested.

**SF-8 (ML Intern role). Addressed.** A real reproduction stage is added: E-ML, an ML Intern greedy `T=0`, `n=1,319` rerun of the E3 LoRA on `a100-large` (`$5` cap, about 1.25 h), compared against Modal's greedy number, with its own trace. The HF Jobs dispatch from ML Intern is marked `[INFERRED, docs/02 line 78]`, with a G0 check; if it fails, E-ML is dropped. The reviewer suggested a LYNX baseline or a C-GRPO eval rerun; the C-GRPO eval rerun was chosen because it verifies the headline greedy number on a second platform.

## Implementation notes

**N-1 (`K_MAX` 64). Addressed.** Verified: docs/08 line 161 says `eval_pareto.py` `K_MAX` defaults to 64. The plan now passes `--k-max 32` in the s4.4 CLI table, the s3.1 eval line, T1 and T7, and the R-MIS row. This is load-bearing: without it, the "4 x 32" batch claim and the eval cap are both wrong.

**N-2 (trackio CLI). Accepted, no change.** The plan keeps `trackio list metrics ... --json` and `trackio get metric ... --json`. I did not re-run them; G0 does.

**N-3 (Modal CLI names). Partly addressed.** Checked locally with `--help` for modal 1.5.5: `modal profile list`, `modal environment create NAME`, and `modal billing rates` exist. Only help text was checked, not runtime behaviour; the plan says "verified, modal 1.5.5 help".

**N-4 (`agy` path). No change.** Still `[UNVERIFIED until G0]`, as the reviewer said is fine.

**N-5 (LYNX ReLU vs GELU). No change.** Disclosed (docs/09 line 169), as the reviewer said is acceptable.

**N-6 (Modal pricing vs CLI). No change.** Both rates are recorded; the caps keep the higher figure.

**N-7 (Starter concurrency). No change.** Still `[UNVERIFIED until G0]`.

**N-8 (Harbor) and N-9 (Gradio `gr.Workflow`). No change.** The reviewer said both match the docs.

## Fixed-decision changes (not in the review)

- **All credits usable:** the s7 ledger has per-pool subtotals and per-account rules. Modal: core `$153.71` (W1 `$108.20`, W2 `$45.51`) plus residual rows A-D. HF: `$25` in priority order (E-ML, E2 Lane L, E4). Maritime: `$45` (M-audit, E4 hosting, E4 anti-hack). Lor: `$255` in order (L1, L2, L5, L7 if affordable, L4, L3).
- **Lor:** the old rationale ("a 11.7 h arm costs ~$374") did not consider packing. The corrected rationale: one 8x node bills all 8 GPUs, so a single 3.8 h arm costs ~$122 (Modal: $16.30). Lor L7 packs 8 C-GRPO seeds on one node (~5.1 node-h, cap `$165`) as an independent cluster and seed-variance check, not the Modal headline. Lor still runs no G=32 arm.
- **Maritime:** M-audit, an LLM judge on 300 Seed 0 greedy answers (`$5`), does not depend on E4, which is cut first.
- **Parallel schedule:** s6.1 gives start and end times for every row, the workspace, the GPU count and the peak against the 10-GPU ceiling. Critical path and speedup are recomputed.
- **Advisor points adopted:** T1b timing probe; continuation-or-INCONCLUSIVE crash rule; W2 peak at the ceiling; residual priority order; `--k-max 32`; verdict-power table; E2 two lanes; M-audit and E-ML sinks.

## Not verified here

- Modal balances per workspace, the Starter concurrency ceiling, and whether a third workspace exists (all G0 items).
- Whether ML Intern can dispatch HF Jobs, and the Lor node packing behaviour (both G0 checks).
- The HF Inference Providers behaviour for Lane L (G3 check).
- The ML Intern "Publish Trace" label and the `agy` transcript path (unchanged, G0 items).
