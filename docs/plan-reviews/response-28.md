# Response to Review 28 (Opus, independent reviewer) - PLAN.md v28

`docs/PLAN.md` was revised in place from v27 to v28. Size: 44,933 bytes (`wc -c`), under the 45 KB task limit and about 4.9 KB over the ~40 KB project guidance. Checks: 0 em dashes, 0 en dashes. Nothing committed. No compute, Modal, Lor or Maritime action was taken.

Score: review 28 gave v27 **5/10** (2 must-fix, 8 should-fix, 7 nits).

## Verified before editing

- **M1 (exit-rule direction):** read arXiv 2512.05325 HTML. Eq. 11 is `q_delta = Quantile({s_j : y_j=1}, 1-delta)`, Eq. 12 is `exit iff 1-p(x,e) <= q_delta`, and `delta = 1-c`. Read literally, a higher `c` gives a higher `q`, so exits come earlier. The paper's own text says higher `c` is "more conservative" and monotone. Its prose (Sec. 3.4 area) says "the exit is triggered only when the conformal predictive set collapses to {1}". The plan now pins that prose reading as primary.
- **M2 (probe optimiser):** the paper gives Adam `lr=1e-3`, `weight_decay=1e-4`, class-weighted BCE, early stopping on a held-out split. The plan now pins these. The split size and patience are not in the paper and are marked as ours.
- **Not re-run:** the DEER `transformers` and `antlr` resolve (review 28 ran `uv pip compile`; I did not repeat it). The DEER temperature line number (432 vs the reviewer's 434) was not re-verified; the plan keeps 432 until it is checked.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | Literal Eq. 12 runs `c` backwards vs the paper's Table 2 and text | **Accepted, modified** | s3.2: primary exit rule = paper prose (set collapses to `{1}`). Literal Eq. 12 is a `$0` ablation. Partition (1): INCONCLUSIVE if savings are not nonincreasing in `c` across `{0.95, 0.90, 0.80}`. |
| M2 | Probe seed, optimiser, MATH source and revisions unpinned | **Accepted** | s3.2: Adam `1e-3`, `wd 1e-4`, class-weighted BCE, early stopping (paper); split and patience marked ours; probe seed 0 decides, seeds 1-2 reported. Data and revisions line: GSM8K, `EleutherAI/hendrycks_math` (MIT mirror; canonical repo disabled), MATH-500 from `HuggingFaceH4/MATH-500`; model and dataset SHAs recorded at G0 and asserted by `T7`. |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | DEER lock cannot resolve (antlr 4.11.1 vs latex2sympy2 1.9.1); `transformers` unpinned | **Accepted** | s4.3: DEER lock overrides `antlr4-python3-runtime==4.7.2`, pins `transformers==4.45.2`; checked at T2. Resolve result not re-run by me. |
| S2 | Grader parser set changes silently with environment | **Accepted** | s3.2: one grader, saved text, locked LYNX venv; `T2` asserts a 20-item fixture set parses (no bare-except fallback). |
| S3 | DEER trial tokens counted but not saved | **Accepted** | s3.2: logged by the published patch; without it the DEER count is a lower bound. |
| S4 | DEER 7,800-token cap has no sensitivity rule | **Accepted (pre-registered rule, not a rerun)** | s3.2: if over 5% of DEER items hit `too_long`, DEER is labelled cap-limited and `VERIFIED` is not asserted. A cap-sensitivity rerun would cost compute, so it is not funded. |
| S5 | Rule D after full-rest cut duplicates seed 1; D's verdict role unstated | **Accepted** | s7: the same exclusive order is re-run once; Rule D seeds never enter the verdict; D fires only if A-C do not. |
| S6 | Stale day labels ("Mon 12:00", "M-audit (Mon)") | **Accepted** | Slip rule uses the `G1-L + 8 h` cutoff before Tue Dec 8 12:00; M-audit is after Seed 0 eval. |
| S7 | Lane M on W1 with no budget raised | **Accepted** | s3.3 and s7: Lane M's `$10` is added to W1's budget at G1-C. |
| S8 | Workspace budget equal to ledger caps, no CPU/RAM headroom; "core total" ambiguous | **Accepted** | s6.2 step 1: 1.10 x that workspace's G0 core caps, raised at G1-C to 1.10 x (core + fired rows + reserve). |

## Nits

| Nit | Status |
|---|---|
| docs/08 citation 163 vs 162 | **Accepted** (now 162) |
| T1 1.5 h cap in a 1 h slot | **Accepted** (slot now S_C -> S_C+1.5) |
| `g_deer` used for both paper gap and our gap | **Accepted** (paper gap now named as such) |
| E-ML scheduled before its adapter is uploaded | Not changed; to check at G0 |
| Hidden-state extraction path and layer index convention | Not changed |
| DEER temperature line 432 vs 434 | Not changed; to verify |
| `$5` reserve wording implies a `$60` rerun | Not changed |

## Size

v28 is 44,933 bytes (v27 was 43,605). The additions for M1, M2 and S1-S8 are about 1.3 KB. The plan is under the 45 KB task limit and about 4.9 KB over the ~40 KB project guidance. I did not cut sections to reach 40 KB, because the cuts would remove pins the review says are needed. **Decision for you:** accept about 45 KB, or name sections to cut.

## Decision requested

1. Accept the v28 size (44.9 KB), or name sections to cut.
2. Confirm the LYNX exit rule choice (paper prose reading as primary, literal Eq. 12 as a `$0` ablation).
3. Round 29 is next if you want another loop. Nothing has been started on Modal, Lor, Maritime or Hugging Face.
