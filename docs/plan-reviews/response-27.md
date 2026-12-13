# Response to Review 27 (Opus, independent validator) - PLAN.md v27

`docs/PLAN.md` was revised in place from v26 to v27. Size: 43,605 bytes (`wc -c`): under the 45 KB task limit, about 2.6 KB over the ~40 KB project guidance (see "Size"). Checks: 0 em dashes, 0 en dashes. Nothing committed.

Verified before editing:
- `bashes/bash-vllm-deer.sh` at `c9dd19fb` runs `--dataset "math"` on `DeepSeek-R1-Distill-Qwen-14B` with `--threshold 0.95 --max_generated_tokens 16000 --think_ratio 0.6 --policy avg1`. No GSM8K script exists. The review's finding is correct.
- `docs/09` item 2 says the token count covers "the reasoning trace plus any exit or trial text". Our token rule now says the same.
- Modal budgets page: "Environment budgets are available on the Team and Enterprise plans." Starter lacks them.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | DEER pins mislabelled; token rule leaves trial text open; trial temperature | **Accepted, modified** | s3.2: the values are relabelled as the repo's recommended MATH settings (not a GSM8K run script). Token rule now counts all generated reasoning tokens, including inserted cue and forced-answer text and DEER's trial answers. DEER trial answers are set to `--temperature 0.0`, patched to match DEER's own commented-out line 432, and disclosed. **Not changed:** the thinking asymmetry (`0.6 x 13000 = 7,800` for DEER vs 13,000 for LYNX and CoT). Raising `think_ratio` would change DEER's policy, so the plan discloses the cap and reports DEER's per-item `too_long` flag instead. |
| M2 | Absolute Sun/Mon clock times already past; full-rest cutoff strands the G1-C reservation | **Accepted** | Clock times in s6.1 are void as of Sun 20:15; the schedule is relative (`S_C = G0 end`, `G1-C = S_C + 1.25 h`, same for LYNX). The full-rest condition is now `G1-L + 8 h` ends before Tue Dec 8 12:00 (s1.2 item 4, s6.3 step 3, s7 hard stop 5). The 8 h is the 7.75 h of full-rest work in s6.1, rounded up. If full-rest is cut, its `$60` returns to `R` and the rules are tested once more, so rule D can fire. Critical-path clock labels (~Mon 02:00, ~Mon 14:00, ~Sun 19:45) are removed. |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | Ledger counts GPU only; Modal also bills CPU and memory | **Accepted** | s7: each gate compares `modal billing report` with the ledger and re-sets caps if the gap exceeds `$2`, the same threshold as the s6.4 G2b rule. |
| S2 | Environment budgets are Team/Enterprise only; Lane M cannot have its own `$10` budget | **Accepted (verified)** | s3.3: Lane M keeps its own Modal Environment for its secret and Volume; its `$10` is the ledger kill switch, not an Environment budget. This corrects review 26 S5, which I accepted and which recommended the budget. Workspace budgets still apply (they are on Starter). |
| S3 | Workspace budgets set at G0 include rows that fire at G1-C; a fresh account's maximum may be lower than its balance | **Accepted** | s6.2 step 1: set the budget to the G0 core total, raised at G1-C to core + fired rows + reserve; record what Modal allowed. |
| S4 | DEER image leaves `transformers` unpinned (fresh resolve picks 5.26.0) | **Accepted, gated** | s4.3: `transformers` is pinned in the DEER lock to the version the `vllm==0.6.1` + `torch==2.4.0` resolve gives, and a fresh resolve must not pick 5.x. I have not run that resolve, so the exact version is not written yet; T1 records it. |
| S5 | T1-W timing does not fit a LYNX-image smoke | **Accepted** | s6.1 table: the T1-W row is per residual row, uses the C-GRPO image or the LYNX image, and runs before each row (from S_C or G1-L). |

## Implementation notes

- Review 27 "Rule D" note (the `$5` reserve cannot fund a preempted arm's rerun): not changed. Preempted arms follow s3.1 (resume if T4-kill passed, else `INCONCLUSIVE`), and the reserve is for T1-W and preemption contingency, as stated in s7.

## Size

v27 is 43,605 bytes, up 1,104 bytes from v26 (42,501). The additions are the DEER relabel and trial-text rule, the relative schedule, the Lane M and budget corrections, and the CPU/RAM check. I did not cut further, to keep the pins the reviews require. The task limit is 45 KB, so v27 is inside it. It is about 2.6 KB over the ~40 KB project guidance.

Decision for the user: accept 43.6 KB, or name a section to cut.
