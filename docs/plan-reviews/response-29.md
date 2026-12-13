# Response to Review 29 (Opus, independent reviewer) - PLAN.md v29

`docs/PLAN.md` was revised in place from v28 to v29. Size: 45,127 bytes (`wc -c`). That is about 130 bytes over 45,000 and about 5 KB over the ~40 KB project guidance. Checks: 0 em dashes, 0 en dashes, 0 non-ASCII bytes. Nothing committed. No compute, Modal, Lor, Hugging Face or Maritime action was taken.

Score: review 29 gave v28 **4/10** (2 must-fix, 6 should-fix, 14 nits).

## Verified before editing

- **M1 (exit rule):** the paper's predictive set uses a class-0 threshold that Eq. 11-12 do not define. Its prose (Sec. 5.2, Figs. 4, 6, 7) says the exit fires when the set collapses to `{1}`. With one shared `q`, that reduces to literal Eq. 12, which I had labelled an ablation. So the v28 fix did not work, as the reviewer said.
- **Dataset and model SHAs:** fetched from the Hub API: DeepSeek-R1-Distill-Qwen-1.5B `ad9f0ae0`, `openai/gsm8k` `740312ad`, `EleutherAI/hendrycks_math` `21a56338`, `HuggingFaceH4/MATH-500` `6e4ed1a2`. Full SHAs are in s3.2.
- **DEER temperature line:** `vllm-deer.py` line 434 is the commented-out `temperature=args.temperature`. The v28 plan said 432; fixed to 434.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | Primary exit rule collapses to literal Eq. 12 under a shared threshold | **Accepted, modified** | s3.2: primary rule = exit iff `p` is above the finite-sample `c`-quantile of incorrect-cue scores, so `P(exit | incorrect cue) <= 1-c`. Monotone in `c` by construction, replays from saved per-cue `p` (no compute). It is our reading and is labelled as such. The set-collapse wording and literal Eq. 12 are `$0` ablations. |
| M2 | Missing numbers: probe split, patience, batch, epochs; subset seed; `zst` prompt; revision SHAs; event cap on eval | **Accepted** | s3.2: 20% stratified validation split, patience 5, batch 64, at most 50 epochs (ours, labelled); subset draw seed 0 (ours); `zst` instruction string pinned (`Please reason step by step, and put your final answer within \boxed{}.`); four repo SHAs pinned; 25-event cap applies to GSM8K eval replay too. |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | DEER cap-limited rule uses a crude 5% trigger | **Accepted** | Now: DEER `too_long` rate exceeding CoT's by more than 5 pp, so a loop that also hits CoT does not block VERIFIED. |
| S2 | Trial-answer token count differs from the paper's convention | **Accepted, disclosed** | Paper counts CoT plus final answer (Sec. 4.2, App. E.1); ours adds trial answers, disclosed as a deviation. |
| S3 | Hidden-state path and grader not implementable | **Accepted (partly)** | Layers read as 0-based `output_hidden_states` index, 28 = final layer. Grader was already pinned in v28 (one grader, saved text, fixture check). |
| S4 | T1 runs to S_C+1.5 but G1-C is at S_C+1.25 | **Accepted** | G1-C = S_C + 1.5 h everywhere. |
| S5 | Modal may cap the workspace budget below planned caps | **Accepted** | s6.2 step 1: record what Modal allowed; if below the planned caps, the residual rule re-runs on the allowed amount. |
| S6 | Stale "Sun" labels | **Accepted** | G0 and approval labels now "before S_C" or "at runner start"; Lor schedule "from G1-C". The historical "Sun 20:15 IST" clock note is kept and labelled void. |

## Nits

| Nit | Status |
|---|---|
| DEER temperature line 432 vs 434 | **Accepted** (now 434) |
| Others (E-ML before adapter upload, `$5` reserve wording, and similar) | Not changed in v29; listed for the next round |

## Size

v29 is 45,127 bytes (v28 was 44,933). The additions for M1, M2 and S1-S6 are about 2.2 KB. I cut about 2.0 KB of prose to offset them, mostly in the LYNX bullet, the revision line, and the Modal billing and preemption sentences. The plan is still about 130 bytes over 45,000 and about 5 KB over the ~40 KB guidance.

## Decision requested

1. Size: accept about 45 KB (the task limit may be 45,000 or 46,080 bytes; please confirm), or name sections to cut.
2. Confirm the new LYNX exit rule (our monotone reading as primary; the paper's set-collapse wording and literal Eq. 12 as `$0` ablations).
