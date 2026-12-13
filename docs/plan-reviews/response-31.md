# Response to Review 31 (Opus, independent reviewer) - PLAN.md v31

`docs/PLAN.md` was revised in place from v30 to v31. Size: 45,285 bytes on disk (`wc -c`, CRLF); about 44,970 bytes as LF, which is the committed form if `core.autocrlf=true` (the reviewer's measure). The LF figure is under 45,000 by about 30 bytes. Still about 5 KB over the ~40 KB project guidance. Checks: 0 em dashes, 0 en dashes, 0 control bytes, 0 non-ASCII bytes. Nothing committed. No compute, Modal, Lor, Hugging Face or Maritime action was taken.

Score: review 31 gave v30 **5/10** (4 must-fix, 7 should-fix, 13 nits).

## Verified before editing

- **DEER vllm-deer.py** (`c9dd19fb`): `--temperature` default is `0.0`; the sampling call at line 434 has the `temperature=args.temperature` line commented out, so DEER samples at vLLM's default. The plan's patch is "uncomment line 434"; the flag is not the change. Corrected in v31.
- **Forced exit and template** (same file): `last_token_strs = ["</think>"]`; the answer prompt is `"\n**Final Answer**\n\\boxed"`; forced exit appends `"\n</think>\n\n"`; `tokenizer.apply_chat_template(..., add_generation_prompt=True)`; sys prompt is `Please reason step by step, and put your final answer within \boxed{}.`. These are now pinned in s3.2.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | Which DEER arm decides the verdict; CoT `too_long` undefined | **Accepted** | s3.2: primary DEER arm = cap-matched (`--think_ratio 1.0`, cap 13,000, the paper's matched cap); the repo-setting 7,800 run is secondary and reported. `g_deer`, `L_deer`, `U_deer` and parity use the primary arm. `too_long` defined for all three systems; if the primary arm's rate exceeds CoT's by more than 5 pp, INCONCLUSIVE. The two "cap-limited" sentences are gone. |
| M2 | LYNX probe-label pins open (forced exit, decoding, cue match, extraction, dtype, template, separator) | **Accepted** | s3.2 now pins: the question, one space, the instruction; chat template with `add_generation_prompt=True` (suffix kept); DEER's forced-exit string and answer prompt; greedy decoding and the 13,000 cap; cue match = first whole-word occurrence in decoded text (ours); features cast to fp32 (ours). The bfloat16 dtype (DEER's default) is not separately pinned; it is an open item for T2. |
| M3 | Tue 12:00 and Wed 12:00 backstops have no trigger | **Accepted** | Backstops never cancel a running minimal build. The `300+300` backstop starts at Tue Dec 8 12:00 only if minimal has no shards written, and runs alongside it. At Wed Dec 9 12:00, with no minimal verdict, `P2` is INCONCLUSIVE. |
| M4 | Size, zero headroom | **Accepted (partly)** | Section 9 (risk table) replaced by a one-line pointer to s3.1, s6.4, s7 and s8. The duplicate S_C/G1-C/S_L/G1-L definitions in s6.1 are removed (the bold line below them keeps the rule). CRLF file is 45,285 bytes; LF is about 44,970. |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | `c*` grid could miss the 50-60% band | **Not changed** | Open decision (see below). |
| S2 | Grader patch underspecified (`parse_expr` before `latex2sympy`; vendored files and MIT notice) | **Not changed** | Open for T2; the current pin (`latex2sympy2` only, fail-closed fixtures) stands. |
| S3 | DEER temperature patch mis-described | **Accepted** | Now "DEER's argparse default; patch: uncomment line 434, else vLLM samples at T=1.0". |
| S4 | s10 disclosure list omits v30 deviations | **Not changed** | Open; to add in the next pass with the other disclosure items. |
| S5 | Modal budget below core caps unhandled | **Accepted** | s6.2 step 1: core caps above the allowed maximum go to the s7 overrun menu first. (Response 30 had said this was already done; it was not.) |
| S6 | T3 exit-rule test covers only `k > m0` | **Accepted** | T3 now covers the order statistic, ties, and `k > m0`. |
| S7 | Cap-matched DEER arm has no budget row or T2 coverage | **Accepted** | W2 core now includes cap-matched DEER `$5.00`; the W2 gates line and the s6.1 table row name it. |

Budget effect, recomputed: T4-A cap `$1.50` to `$1.51` (the reviewer's one-cent overrun: `$1.5015` vs `$1.50`). W1 gates `$14.51`, W1 total `$109.51`. W2 `$50.51` (with cap-matched DEER). Core `$160.02`. The `>= $110.51` threshold for LYNX full-rest on W2 is updated.

## Decisions requested

1. **Size.** On disk 45,285 bytes; LF about 44,970. The project guidance (~40 KB) is still about 5 KB over. Name sections to shorten if you want that gap closed.
2. **`c*` grid (S1).** Keep the paper's grid `{0.95, 0.90, 0.80}` (current), or add a savings-only fallback grid pre-registered now.
3. **Open pins for T2 (S2, S4, bfloat16).** I suggest these land at the G1-L pre-reg push, as all are `$0` text edits.
