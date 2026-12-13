# Response to Review 30 (Opus, independent reviewer) - PLAN.md v30

`docs/PLAN.md` was revised in place from v29 to v30. Size: 45,234 bytes (`wc -c`, CRLF). That is about 234 bytes over 45,000 and about 5 KB over the ~40 KB project guidance. Checks: 0 em dashes, 0 en dashes, 0 control bytes. Nothing committed. No compute, Modal, Lor, Hugging Face or Maritime action was taken.

Score: review 30 gave v29 **5/10** (3 must-fix, 7 should-fix, 22 nits).

## Verified before editing

- **Control byte:** the pinned prompt contained a backspace (0x08) where `\b` of `\boxed{}` belongs. Fixed by index; the file now has 0 control bytes.
- **Grader:** `sympy` `parse_latex` raises ImportError under `antlr4-python3-runtime==4.7.2` (tested in a scratch venv with sympy 1.14). `latex2sympy2` 1.9.1 imports under 4.7.2. The plan now uses `latex2sympy2` only, with a fail-closed fixture test.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | "threshold population = correct cues only" contradicts the incorrect-cue exit rule; quantile not pinned exactly | **Accepted** | s3.2: population = incorrect cues. Exact rule: `k = ceil((m0+1)c)`; exit iff the probe logit exceeds the `k`-th smallest incorrect-cue logit (strict; `+inf` if `k > m0`). T3 gets a synthetic-logit test (`k > m0` never exits). |
| M2 | Corrupted prompt pin (backspace byte); separator and chat-template use unpinned | **Accepted (byte fixed)** | Prompt pin restored to `\boxed{}`. The separator is pinned by the plan's own wording (question, then the instruction string). Chat template: the plan's `zst` is a user-only message; the template's `<think>` suffix handling is left as a T2 check (not yet pinned). |
| M3 | Size (CRLF 45,127 in v29; plan needs about 2.5 KB of net cuts) | **Not resolved** | Cut about 0.9 KB in v30 (risk row, power phrase, landing links, greedy ladder text, a kill-switch clause, some Modal and budget prose). The plan is still 234 bytes over 45,000. Further cuts would remove pins or gates; **decision for you** (below). |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | Exit-rule guarantee conditions | **Accepted** | Stated: per cue, under exchangeability; not per trace; nominal on GSM8K after the MATH-to-GSM8K shift; not the paper's `Pr[y=1 given exit] >= 1-delta`; partial provenance from the upstream set rule (disclosed). |
| S2 | DEER cap 7,800 vs CoT 13,000 biases toward VERIFIED | **Accepted (pre-registered fairness arm)** | The DEER verdict arm is also run cap-matched (`--think_ratio 1.0`, thinking cap 13,000) inside the `deer-eval` budget; if the T2 projection does not fit, VERIFIED is labelled cap-limited and not asserted. |
| S3 | Grader: sympy `parse_latex` raises under antlr 4.7.2; DEER bare excepts fall back to string equality | **Accepted** | One grader: `latex2sympy2` 1.9.1 + `antlr4-python3-runtime==4.7.2`; `parse_latex` not used; T2 fixture set must parse through `latex2sympy2` with no string fallback, else fail closed. |
| S4 | Missing pins: validation split grouping; subset order | **Partly accepted** | Split grouped by problem; subset order by item id (both ours, disclosed). Forced-exit suffix and decoding, and the hidden-state extraction path beyond the layer index: **not pinned yet**; to add at the next round or at G0 (they need the LYNX code diff). |
| S5 | `c*` grid assumes the paper's meaning of `c` | **Not changed** | The grid is the paper's own; a finer fallback grid chosen on savings only would be a new pre-registered rule. Left for a decision. |
| S6 | Modal maximum budget below core caps | **Already in v29 (s6.2 step 1)** | Re-stated only; no new rule. |
| S7 | Backstop deadlines lack trigger conditions | **Not changed** | The backstops fire at the stated cutoffs; a trigger wording pass is left for the next round. |

## Nits

- Critical path corrected to 13.6 h (was 13.4 h in s6.1); the ~2.7x speedup still holds.
- Other nits (E-ML before adapter upload, `$5` reserve wording, T9/T10 wording, and similar): not changed in v30.

## Recommendation from the reviewer, and my response

- The reviewer recommended starting the C-GRPO runner and G0 now. I have not: you asked for rounds only, not for execution. Nothing in this review touches C-GRPO.
- The reviewer noted the review loop has become the schedule risk. I agree; the LYNX fixes are `$0` text edits and can be finished before the G1-L push.

## Decision requested

1. **Size.** The plan is 45,234 bytes. To get under 45,000 I need to remove about 250 bytes more; to reach the ~40 KB guidance I need roughly 5 KB. Name the sections you are willing to shorten (for example the section 9 risk table, the Lor subtotal table, or the human-hours detail), or accept about 45.2 KB.
2. **S5 (c grid):** keep the paper's grid, or add a savings-only fallback grid.
