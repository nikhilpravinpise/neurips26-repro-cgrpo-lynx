# Response to Review 32 (Opus, independent reviewer) - PLAN.md v32

`docs/PLAN.md` was revised in place from v31 to v32. Size: 45,716 bytes on disk (CRLF); 45,417 bytes as LF (the committed form if `core.autocrlf=true`). The LF figure is **417 bytes over the 45,000 task limit** and about 5.4 KB over the ~40 KB project guidance. Checks: 0 em dashes, 0 en dashes, 0 control bytes. Nothing committed. No compute, Modal, Lor, Hugging Face or Maritime action was taken.

Score: review 32 gave v31 **5/10** (4 must-fix, 5 should-fix, 18 nits).

## Verified before editing

- **Forced exit (DEER `vllm-deer.py`, `c9dd19fb`):** lines 445 and 449 append only `\n</think>\n\n`; the answer prompt (`\n**Final Answer**\n\boxed`) is commented out at 449. It is used only by the trial-answer check and `--af 1`. So v31's forced-exit pin was wrong for the DEER code it cited. Corrected in v32: all three systems append `\n</think>\n\n` and decode freely.
- **DEER answer budget:** at `--think_ratio 1.0` DEER leaves 0-50 answer tokens, so the cap-matched arm can end with no answer. Corrected: primary arm `--think_ratio 0.98` (12,740 thinking + 260 answer tokens = 13,000 total, the same total as CoT and LYNX).

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | Forced exit does not match DEER's code; cue-level exit pins open | **Accepted (forced exit); partly open (cue pins)** | s3.2: forced exit = `\n</think>\n\n`, free decode to EOS or cap, for all systems (DEER's code). Cue = whole-word, case-sensitive match in decoded text; feature = hidden state at the cue token, cue included (ours); fp32 cast (ours). **Not verified:** the paper's own answer-string (`</think> Final Answer: \boxed{`) that the reviewer cited; I did not confirm it in the paper, so it is not pinned. To check at T2. |
| M2 | Cap-matched DEER arm gets almost no answer budget | **Accepted** | Primary arm `--think_ratio 0.98` (12,740 + 260 = 13,000 total); `too_long` = no boxed answer by the 13,000 total, from saved text, for all three systems; `error` rows count as wrong. |
| M3 | Two verdict rules outside the partition; `g_deer`, `g_cot` undefined | **Accepted** | Defined: `g_x = acc(LYNX) - acc(x)` at `c*`, paired CI `[L_x, U_x]`. Partition is now ordered, first match wins; the `too_long` rule and the cap-matched-not-run case are inside rule (1), so they take precedence over FALSIFIED and VERIFIED. |
| M4 | Backstop can never fire (no shards written, yet reads minimal's shards; no cap or split) | **Accepted** | The `300+300` backstop starts at Tue Dec 8 12:00 if minimal is incomplete, reads the completed prefix of minimal's shards in shard order, and never cancels the build. Labelled reduced scale. |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | Cap-matched arm missing time and GPU-h; T2 covers only "20 DEER"; W2 `$34-38` and core `~$121-141` stale | **Accepted** | LYNX minimal done G1-L + 5.25 h (with the cap-matched arm); T2 covers 20 DEER per arm; W2 expected `$36-42`; core expected `~$125-145`. |
| S2 | `c*` grid can miss the 50-60% band | **Open** | Decision requested (response-31 item 2). |
| S3 | Grader patch underspecified (`parse_expr` before `latex2sympy2`) | **Open** | For T2; pin stands as `latex2sympy2` only with fail-closed fixtures. |
| S4 | s10 disclosure list omits v30-v32 deviations | **Accepted** | Now lists: DEER settings, primary cap-matched arm and answer reserve, prompt and forced-exit patch, exit rule (ours), LYNX reduced probe scale. |
| S5 | LF size about 14 B under 45,000 (reviewer) | **Not resolved** | My measure is 45,417 LF (417 over). The reviewer's figure was measured before the v32 additions. See decision below. |

## Nits

- T4-B and T1-W caps moved from `$1.50` to `$1.51` (measured `$1.5015`). W1 gates now `$14.52`, W1 `$109.52`, core `$160.03`.
- Most review-31 nits remain (E-ML before adapter upload, `$5` reserve wording, and others). Not changed in v32.

## Decision requested

1. **Size.** The plan is 417 bytes over 45,000 (LF) and about 5.4 KB over the ~40 KB guidance. Name sections to shorten (for example the Lor subtotal table, the human-hours detail, or the landing-page bullet), or accept 45.4 KB.
2. **`c*` grid (S2).** Keep the paper's `{0.95, 0.90, 0.80}` or add a savings-only fallback grid.
3. **Paper answer string (M1).** Accept "to verify at T2", or have it checked now against the paper text.

## Status of the review loop

Reviews 28-32 scored v27-v31 at 5, 4, 5, 5, 5. Each round finds new must-fix items, and several were caused by my own edits (the sign of the exit rule, the forced-exit text, the cap budget). The plan has not converged on paper review alone; the remaining open items need execution facts (the paper's answer string, the grader environment, the DEER lock) that only a run or a G0 check can settle.
