# Response to Review 25 (Opus) - PLAN.md v25

`docs/PLAN.md` was revised in place from v24 to v25. Size: 40,843 B (cap 40,960). Checks: 0 em dashes, 0 en dashes, 0 CR characters.

Status labels: **Accepted** = done as the review proposed; **Accepted, modified** = done, but differently, for the reason given; **Partly accepted** = some of it done; **Accepted (note)** = written into the plan as a note.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | The C-GRPO launch gate depended on LYNX | **Accepted** | See M1 details below. |
| M2 | C-GRPO protocol pins were missing | **Accepted** | See M2 details below. |
| M3 | The LYNX pre-registration left verdict-changing choices open | **Accepted** | See M3 details below. |
| M4 | Residual caps were fixed before any cost data; the overrun branch was undefined | **Accepted, modified** | See M4 details below. |
| M5 | The resume gate could not detect a wrong resume | **Accepted, modified** | See M5 details below. |

### M1 details
- **Split gates (s6.1):**
  - S_C / G1-C: C-GRPO runner committed and G0 passed; G1-C adds T1 and T1b green and the C-GRPO pre-reg pushed.
  - S_L / G1-L: LYNX runner committed and G0 passed (so W2's spend limit and canary are in place before T2); G1-L adds T2 green and the LYNX pre-reg pushed.
  - The pre-reg push moved out of the G0 checklist and became a G1-C / G1-L precondition, to avoid a circular G0. G0 (a) now logs planned S_C/S_L times.
  - The slip rule now lists three absolute LYNX cutoffs (Mon Dec 7 12:00 plus the two s6.3 backstops).
- **Re-based to the matching gate:** every s6.1 table row, the critical path, speedup and slip rule; s1.2 stretch items 3-4; s6.3 steps 2-3; Go/No-Go (G1-L + 9 h, + 33 h); s6.4; s7 hard stops (3) and (5); s8 gate columns (T1/T1b = G1-C, T2 = G1-L, T3 = both).
- **Runner order:**
  - Claude Code writes the C-GRPO runner first (~7 h, critical path).
  - One Claude subagent writes the LYNX runner in parallel (s1.3, s4.1).
  - Swarm approval (s2.2 rule 5) moved to runner start, so that subagent is covered.
- **Effect:** Seed 0 done ~Mon 02:00 (was ~Mon 05:00).
- **LYNX full-rest:** the old "G1 + 3 h" rule becomes "reserved at G1-C and G1-L reached by Mon Dec 7 12:00". G1-L already implies T2 green, so a T2-relative window no longer made sense.

### M2 details
- **New "Protocol pins" bullet in s3.1:**
  - `run_train_baseline.py --n-rollouts 32` (docs/08 line 163);
  - `--delta auto`, `epsilon 0.05` (docs/08 lines 158-159);
  - eval `Ave@32` at `T=1.0, top_p=1.0`, by flag or a published one-line patch (docs/08 line 165). `top_p=1.0` is our reading of "single rollout at T=1".
  - training `T=0.7, top_p=0.9`, disclosed.
- **Where the pins are enforced:** startup `assert`s; the results JSON (s4.1 now names the fields); the s6.2 step 7 public pre-reg; T1's pass criterion ("JSON pins = pre-reg", checked at G1-C before Seed 0 money is spent); and the T7 row at G4.
- **Disclosure:** the s10 list now includes them.

### M3 details
- **New "Protocol pins" bullet in s3.2, paper side primary:**
  - correct-cue population;
  - `1-p <= q` exit rule;
  - `GELU` probe (App. B);
  - `T=0.0`, `13,000` tokens;
  - prompt style `zst`. The README uses it (docs/09 line 293), so it is the documented choice.
  - grader `zst`.
- The same values apply to LYNX, DEER and CoT.
- **Ablations:** hidden-state features and per-cue `p` are saved. So the class-conditional, `{1}`-set and `ReLU` variants, and the `strict`/`deer` graders, are labelled `$0` CPU ablations (`falsify_lynx.py --from-saved`), never the verdict.
- **Enforcement:** the values are in the pre-reg (s6.2 step 7) and the s4.1 run records, and are checked in T2's pass criterion (at G1-L, before LYNX minimal launches) and again in T7.
- **Activation choice:** GELU is primary because App. B is the paper's explicit hyperparameter appendix (docs/09 lines 50, 169).

### M4 details
- **Trigger moved:** the residual rule now fires at G1-C, not G0. G0 only records balances (s6.2 step 3, G0 (a)).
- **R** = Modal balance measured at G1-C, minus unspent core caps (still-running gates; Seed 0 at `1.1 x` the T1/T1b projection, but not below `$95`; LYNX core less spend), minus the `$5` reserve.
- **Re-derived caps:**
  - S1 = `1.1 x` the projected cost of Seed 1; D1 = `1.1 x` the projected cost of one Rule D seed (C-GRPO arm only).
  - A row is struck if its re-derived cost exceeds its planned cap.
  - LYNX full-rest is reserved at `$60` and re-capped at G1-L.
- **Pre-registered overrun menu (s7):**
  1. The arm cap becomes its `1.1 x` projection, at most `1.25x`. This raise is already netted in R, so residual rows yield before Seed 0 does: with a smaller R, the rule fires a lower row or none. The arm stays on W1 if W1 can hold the raised total, else it moves to the largest balance after T1-W.
  2. Above `1.25x`, or if the balances cannot hold Seed 0, the user chooses fewer steps (labelled scale deviation) or INCONCLUSIVE.
- **Modification:** the review's three steps are merged into two. Netting the raise in R makes "drop residual rows first" automatic, and it avoids counting the raise twice (once in R, once as "funded from R").
- **Cut order:** the s7 cut order is scoped as "outside the overrun menu".

### M5 details
- **New T4 design (s8):**
  - T4-A, T4-B and T4-kill all run 10 steps, `recalibrate_every=4`, checkpoint every 5, so they compare like with like.
  - T4-kill stops at step 6 and resumes from step 5.
  - At step 10 it must match T4-A on: LoRA (`<= 1e-4`), loss, thresholds, cumulative rollout count (step 6 counted once), and a continuous ledger.
- **Modification:** for the non-deterministic case, the review asked that thresholds and counters match "exactly". That cannot hold: once sampling is not bit-reproducible, thresholds recomputed from new samples legitimately differ. v25 instead requires:
  - the restored LoRA, AdamW state, thresholds, k-bar counters and RNG to be bit-exact against the step-5 checkpoint;
  - loss to stay inside the T4-A/B spread.
- **Costs re-added:** T4-A `$1.50`, T4-B `$1.50`, T4-kill `$2.00`. This gives W1 gates `$14.50`, W1 `$109.50`, core `$155.01`, and expected gate cost `$10.5-12`. A grep finds no stale `$13.20`, `$108.20`, `$153.71` or `$203.20`.

## Should-fix

| # | Item | Status | Evidence / change |
|---|---|---|---|
| S1 | Wrong trackio citation | **Accepted** | docs/08 lines 122-134 contain no trackio. s4.3 now reads "added by us, not upstream; resolves with the upstream pins". |
| S2 | Power assumption mislabelled | **Accepted, modified** | Our recomputation is in "S2 recomputation" below. s3.1 now says "paired SE ~1.5 pp, within-item correlation ~0.4 assumed". |
| S3 | Lor rate, account-A margin, throwaways | **Accepted** | G0 (d) records the 8x H100 node rate. The `lor` throwaways run on account B or C, never A (s6.2 step 8; budgeted in the B/C L1 row). L7 cap = (A balance after LT1 - `$10`) / measured rate. The `$32/h` figure is labelled as a competitor report (s7 Rates). |
| S4 | No fallback if the form never opens | **Accepted** | s10 open question 1: on Sat Dec 12 18:00, if there is still no form, ask in the Discord where to submit (a logistics question). Keep T9 green, re-check every 6 h until Dec 14 17:00, and record the MCP-server route if it appears. |
| S5 | `E2` Lane L is not a true side-by-side | **Accepted** | See "S5 details" below. |
| S6 | No fail branch for `trackio export` | **Accepted** | s4.2: the runner metrics JSON is the source of truth and Trackio is the dashboard. G0 (f) fail -> export from the runner JSON. |
| S7 | `workflow.json` edit ban too strict | **Partly accepted** | The user's mandatory rule (Agents.md: never hand-edit files *marked* auto-generated) takes precedence. s2.2 rule 2 now says: agents may edit `workflow.json` only if it carries no auto-generated marker, then re-validate it in the canvas. Gradio is not installed locally, so the marker question is settled at E2 build time. |
| S8 | ML Intern's role too thin | **Accepted** | Each paper's ML Intern session also runs one `$0` `cpu-basic` analysis: C-GRPO `falsify_cgrpo.py --from-saved`, LYNX grader ablation (s5 matrix, s6.4 step 5). |

### S2 recomputation
- **Setup:** `p=0.57`, `n=1,319`. A single-sample SE is 1.36 pp, which gives ~60% / ~98%, not the plan's figures.
- **Better fit, SE ~1.50 pp:**
  - n=1,319: `1.96 x 1.50 = 2.94`. At D=0, `P(Z > -0.04) = 52%`; at D=+2.4, `P(Z > -1.64) = 95%`.
  - n=400: SE = 2.72. At D=0, 20%; at D=+2.4, 51%.
- **Implied correlation:** `2p(1-p)(1-rho)/n = 1.5^2` gives rho ~0.39.
- 1.50 matches all four published figures slightly better than the review's 1.53 (rho ~0.37).

### S5 details
- **Lane M replaces Lane L:** a scale-to-zero Modal endpoint serving both trained LoRAs from E3, called from a `gr.Workflow` bound function (s3.3).
- **Gate G3:** a 5-item smoke `<= $1`, both answers returned, cold start `< 3 min`.
- **Budget:** `$10` from R left after the fired residual row (s7 row).
- **Kill switch:** a Volume-persisted ledger plus a rate limit, which falls back to Lane R and holds through late-December judging (hard stop 7, T6).
- **Not checked:** vLLM multi-LoRA serving and Modal scale-to-zero are tagged `[UNVERIFIED until G3]`; Context7 was not queried for this revision.
- **HF pool:** the Lane L line is removed (HF subtotal `$27` -> `$22`); leftover HF credit is listed at the closing check.

## Implementation notes (section 4 of the review)

| Note | Status |
|---|---|
| `modal billing report` shows full intervals only | **Accepted:** the G0 canary is read after its hourly interval closes (s6.2 step 1). |
| `vol.commit()` after each ledger write | **Accepted:** s3.1 ledger is "`vol.commit()`ed every step"; T4-kill exercises it. |
| Timeout range 1 s-24 h | No change needed; consistent with the plan. |
| `--public` vs `--no-private` | **Accepted:** s4.2 now uses `--public`; T9 still checks `private==False`. |
| Different eval GPU-h for the two arms | No change (harmless; T1 fixes the rung). |
| E-ML padding and batch effects | **Accepted:** E-ML runs with a fixed batch size and left padding (s6.4 step 5). |

## Fixed user decisions (checked even where the review did not ask)

- **All credits usable now, each pool assigned (s7 ledger):**
  - Modal: both core reproductions, residual rows and Lane M.
  - HF: E-ML, ML Intern sessions, E4.
  - Lor: LT1/L7 on account A; audits, blind re-run and throwaways on B/C.
  - Maritime: judges and E4 hosting.
  - No eligibility gating anywhere.
- **Maximum parallelism:**
  - The two runners are now written in parallel.
  - The two papers' gates are independent.
  - The s6.1 table shows concurrent rows per workspace, the GPU peaks, the critical path (Seed 0 done ~Mon 02:00) and the ~2.7x speedup.
- **Concise plan:** 40,843 B. The space was recovered by condensing s1.3, s9, the Lor B/C rows and wording, without dropping gates.

## Remaining open items (manual, not plan defects)
- G0 checks: the third Modal profile, the Lor 8x H100 rate and CLI, the Maritime box test, `trackio export`, and the trace-viewer render.
- The real G1-C and G1-L clock times.
- The user's pre-reg approval.
