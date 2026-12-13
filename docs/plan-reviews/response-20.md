# Response to Review 20 (`review-20-haiku.md`)

**Plan updated:** `docs/PLAN.md` v18 -> v19. Size **40,955 bytes** (`wc -c`; cap 40,960). 0 em dashes, 0 en dashes.

**Checks run in this revision (not assumed):** `gitleaks version` -> `8.30.1` (scoop shim present); `modal billing rates` -> `Nvidia H100: $3.95 / hour`, `Nvidia A100 (80 GB): $2.50 / hour`; `git show HEAD:docs/PLAN.md | head -3` -> header says v18; fixed-grep slug scan over `~/.claude/projects/*`; docs/02 lines 29-38, 34, 96, 197, 452, 537, 609, 632, 659; docs/08 s3.7 and docs/09 s3.6 read in full; Context7 (`/gradio-app/gradio`, gr.Workflow); Modal budgets page via search excerpt of modal.com/docs/guide/budgets (not re-fetched in full).

## 1. Must-fix items

| ID | Status | Reasoning and evidence | How addressed in `docs/PLAN.md` v19 |
|---|---|---|---|
| **MF1** | Fixed | Agreed. Size was 39,992 after the prior partial pass, below the cap, but the new fixed-decision content (ledger, schedule, Lor) pushed it over before the cuts. | Cut repeated prose and table columns (schedule "runs concurrently" column, Hub contents, risk cells, phase bullets). Final size 40,955 bytes. |
| **MF2** | Fixed, with a change | Agreed. Modal's budget page: the workspace budget is gross usage before credits; the default spend limit is usage limit minus credits ([modal.com/docs/guide/budgets](https://modal.com/docs/guide/budgets), search excerpt). So a budget at or below the measured balance gives `$0` out-of-pocket even if Starter hides the spend-limit control. | G0 sets `workspace budget = min(planned cap, measured balance)`; sets an explicit `$0` spend limit if exposed; screenshots to `logs/`. Removed the "split arms across billing windows" fallback (the billing cycle is monthly and does nothing within 8 days). Refused budget means no launch on that workspace. |
| **MF3** | Fixed | Agreed. The 26 h gap was not a dependency. The old "2.3x" compared GPU-h with wall-h. | Critical path restated in wall-clock: T1 (08:00-10:00) -> gate 0.25 h -> G=32 training 11.7 h (10:15-21:57) -> G=32 eval shards ~0.4 h -> **~14.4 h (Sun 08:00 to ~22:20)**. Serial sum of the listed jobs is `~34.8 h`; speedup **~2.4x**. Build-math per-shard `2.0 h` is stated. The "~37.2 h full" term is removed. |
| **MF4** | Partly rejected (framing) | The reviewer says `L_k > 16` is a plan addition. docs/08 s3.7 defines FALSIFIED as "the 95% CI of k-bar lower bound > 16" (card clause a). So `L_k > 16` is docs/08's rule and is not labelled as an addition. The real additions are (i) the steps 251-300 window and (ii) `U_k <= 12.4` as "VERIFIED-strong". The window is needed because at `batch_size = 4` one step covers 4 prompts, so a CI needs a window. | s3.1 now states the primary verdict explicitly, per docs/08 s3.7: VERIFIED = step-300 mean `<= 16` AND `L_D > -3.0`; FALSIFIED = `L_k > 16` OR `U_D < -3.0`. Window and 12.4 are labelled secondary additions. The card's point-estimate reading is reported in `REPORT.md`. |
| **MF5** | Fixed | Agreed. docs/09 s3.6 falsifies on "gap under 3 points" (point estimate); the plan's `U_deer < 3.0` is a stricter CI version, which the s9 row contradicted. | R-MIS-07 now says "apply s3.2 rule (2): `U_deer < 3.0 pp`; point estimate is not sufficient". s3.2 states that CI tightening can move a docs/09 point FALSIFIED to INCONCLUSIVE, and `REPORT.md` shows both readings. The garbled `|g_deer - 9.56|` phrase is removed. |
| **MF6** | Fixed | Agreed. The command is verified: docs/02 line 632 `lor session inspect --session-id <id> > raw_lor_trace.jsonl`, with the scrub note at line 633. ML Intern's "Publish Trace" is `[UNVERIFIED label]` (docs/02 line 96: new trace datasets are created private). | s5 Lor row gives the command, `scrub.py`, `MANIFEST.csv`, scan and Data Studio. Lor is listed on the form only if its scrubbed trace is public. ML Intern label is a G0 screenshot. |
| **MF7** | Fixed | Agreed. docs/08 s5 row 12 marks resume logic `[UNVERIFIED]` and uses 100-step checkpoints; the plan's 5-step interval is our wrapper change, disclosed here. | T4 tests `--detach` survival and kill-at-step-5 resume. **Fail branch added** (s6.3): no resume claim; rely on the 18 h timeout headroom over 11.7 h; a crash means a full re-run within the cap, disclosed. Checkpoints every 5 steps are set in our wrapper, not upstream. |
| **MF8** | Fixed | Agreed. Cited instead of docs/11 s3.1: docs/02 line 34 says the Modal account needs a credit card on file. | G0 requires a card per workspace used (screenshot to `logs/`) before any GPU launch. |
| **MF9** | Fixed | Agreed. | MVS per paper in s1.2: C-GRPO = `E1` + `E3` (`E2` additive); LYNX = `P2` + `E5` (or `E7`). One ordered cut ladder (s1.2, 8 steps) replaces the two separate lists. Human hours `~8-11h` kept. |
| **MF10** | Fixed | Agreed. docs/02 line 197: `a100-large` `$2.50/hr` on HF Jobs. | E4 3B GRPO runs on HF Jobs (cap `$15`). Modal is kept for C-GRPO and LYNX only. Maritime covers judges, data, hosting. |
| **MF11** | Fixed (with a finding) | The Gradio docs (Context7, `/gradio-app/gradio`) say the file is written on first save and autosaved from the canvas, so it is canvas output, not hand-edited. The same docs say multi-output or media ports must be defined in the JSON, which would force a hand edit. | Bound functions for E2 are single-output text or number. The build log records that `workflow.json` was not edited. s2.2 and s4.2 state the canvas origin. |
| **MF12** | Fixed (reframed) | Agreed the hand-picked list is the bug class. The reviewer's own proposal (add `C--Dev-NeuripsXMLIntern`) is covered by the rule. Verified: `C--Dev-NeuripsXMLIntern` has 0 fixed-grep hits; `C--Users-<user>--claude-jobs-4893aafc-tmp` has 0 hits; only the worktree slug has hits (34 files). | s5 slug rule: every `~/.claude/projects/*` slug with a fixed-grep hit. Current result recorded. Planned `lynx-reimpl` slug written out in full. T8 scope follows the same rule. |

## 2. Should-fix items

| ID | Status | Reasoning and evidence | How addressed |
|---|---|---|---|
| **SF1** | Fixed | Agreed. The reviewer's point is correct: Lor re-runs were listed but not scheduled. | Lor work is scheduled and capped in s6.4 and s7: L1 CPU audit of Seed 0 logs; L2 LYNX c=0.90 replay on `1x L4`; L3 `E6` probes only if FALSIFIED; L4 `E4` anti-hack audit; L5 `E5` draft agent. "If neither is falsified" is covered by L1, L2 and L4. Lor runs no C-GRPO arm: docs/02 line 609 bills `$4/GPU-hr` per whole 8x node (`$32/h`), so an 11.7 h arm would cost ~`$374` `[INFERRED]`. |
| **SF2** | Fixed | Agreed. | Decided in Phase 0 step 5: default replay; live lane only if the HF Inference test passes within `$5`. |
| **SF3** | Fixed | Agreed that the two sections disagreed. The reviewer's "Tue" is from an older schedule. | One timeline: E5 starts Sun after G1/G2; E2 and T6 start Mon ~00:30, after the Seed 0 eval shards and a result check. s6.4 and s6.5 agree. |
| **SF4** | Fixed | Agreed. | `--no-private` everywhere; no private option remains (grep: 0 `--private`). |
| **SF5** | Fixed | Agreed that the terminal branch was missing. | s3.1 now has an ordered ladder (a)-(d), ending in "halt and report INCONCLUSIVE with cost reason". The rung is fixed before Seed 0 from the T1 extrapolation. |
| **SF6** | Fixed | Agreed. docs/08 s3.7 fixes `-3.0 pp`. | `M = -3.0 pp` is primary; `-5.0 pp` is labelled sensitivity-only. |
| **SF7** | Fixed | Agreed. | T1 base numbers marked `[UNVERIFIED source: docs/07 via docs/08]`. |
| **SF8** | Fixed | Agreed, and re-verified in this session: `modal billing rates` prints `Nvidia H100: $3.95 / hour`, `Nvidia A100 (80 GB): $2.50 / hour`. | s7 uses those exact labels; caps stay on the pricing-page `$4.29/h` and `$2.69/h`. |
| **SF9** | Fixed | Agreed. | T3 includes `harbor run -p <task> -a oracle\|nop -e docker` (`1.0` / `0.0`). |
| **SF10** | Fixed | Verified: `gitleaks version` -> `8.30.1`. | s6.2 step 4 records the version, the scoop path, and the winget fallback. |
| **SF11** | Partly rejected | Flags are not kept for documentation: each CLI flag is now mapped to the gate that exercises it (s4.4). T7 is reduced to `pytest` plus an `rg` numeric check, with no Playwright text scrape. The reviewer's suggested cut of flags would remove stage and gate flags that run T1, T2, T4 and T5a. | s4.4 gate column; T7 simplified; T8 shortened. |
| **SF12** | Partly rejected | The org card text reads: "The entry the community likes most" (org card, Community Choice). So "likes" is the card's mechanic, not an assumption. What is unverified is how likes are counted (Space or entry). | s1.1 quotes the card and labels only the vote unit `[UNVERIFIED]`; both Spaces public before the Dec 9-10 post. |
| **SF13** | Fixed | Agreed. | Sun 08:00 labelled `(target)`; slip ladder is the default; runners must exist by Sun 08:00 (s6.2 item 6). |
| **SF14** | Fixed | Agreed. | E3 and E7 rows in s4.2 require a card: purpose, data, licence, how to use. |
| **SF15** | Fixed | Agreed. | R-CMP-01 recovery: "Requires explicit user approval; not a default." |

## 3. Implementation notes

No change. The reviewer lists them as not must-fix. The `--detach` and Volume-tee point is covered by MF7. The MATH dataset pin is exercised by T2. The E2 layout is exercised by the build gate.

## 4. Changes made for the fixed decisions (not in the review)

1. **Eval is sharded.** The C-GRPO-arm eval (2 shards) starts when that arm ends (~14:03). The G=32-arm eval (4 shards) starts when it ends (~21:57). Critical path drops from 16.5 h to ~14.4 h, at the same GPU-h (plus load time `[INFERRED]`).
2. **Seeds run concurrently.** Seed 1 launches at the same G2 pass on the 3rd workspace, if it exists and its measured balance is `>= $95`. Otherwise it is dropped and disclosed. The "decide Mon, launch Tue" plan is removed. Seed 2 is not funded: no single workspace has the `~$95` left after Seed 0 and P2 `[INFERRED]` from ~`$116` per account.
3. **Per-pool ledger with G0 balances.** Floors are from docs/02 lines 29-38 (Modal `$100` + Starter `$30`; HF `$20`; Maritime `$50`; Lor `$200` first tier, 1 month). Real balances go to `logs/credits.txt`. Caps: Modal core `$163`, HF `$20`, Maritime `$50`, Lor `$90`.
4. **LYNX Modal cost corrected.** The schedule's 12.5 A100-h (build-math 8.0 + deer 1.0 + cot 1.5 + train-calib 2.0) costs `~$34` at `$2.69/h`. The previous `$16-22` did not match the schedule, so core expected cost is now `$118-148`, not `$104-148`.
5. **Credit-pool split is disclosed.** docs/00 line 22 asks each paper to run from one Modal workspace. The fixed decision to spread load overrides that, so the split (C-GRPO Seed 0 and Seed 1 on different workspaces) is listed for disclosure in `README.md` and `REPORT.md`.
6. **Revision number.** HEAD's `docs/PLAN.md` header says v18. The commit messages say "revision 19" for d046003. This revision is v19 by the header. The mismatch is in the history, not corrected here.

## 5. Open items (not closed by this revision)

- Modal Starter exposing an explicit spend-limit control: G0 check, not assumed.
- Per-workspace, HF, Maritime and Lor balances: G0 measurement; every planned figure is a floor until then.
- ML Intern "Publish Trace" button label: G0 screenshot.
- `agy` transcript path: unverified until G0.
