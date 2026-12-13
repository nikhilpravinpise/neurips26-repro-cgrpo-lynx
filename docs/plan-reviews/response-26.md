# Response to Review 26 (Opus, independent validator) - PLAN.md v26

`docs/PLAN.md` was revised in place from v25 to v26. Size: 42,501 bytes (`wc -c`). The project guidance says about 40 KB; the task limit is 45 KB, so v26 is under the task limit and about 1.5 KB over the project guidance (see "Size" below). Checks: 0 em dashes, 0 en dashes. Nothing committed.

Verified before editing: `modal` on PyPI has `requires_python >=3.11` for 1.7.0 (released 2026-12-01); 1.5.5 and 1.6.x are `>=3.10`. `torch==2.5.1` has a `cp311` manylinux wheel. The review's DEER values, Lor and Modal facts were taken from its own checks; I did not re-fetch the DEER repo.

## Must-fix

| # | Item | Status | What changed in PLAN.md |
|---|---|---|---|
| M1 | Modal 1.7.0 drops Py 3.10 Function images; `modal>=1.5.5,<2.0` pulls it in | **Accepted, modified** | s4.3: local pin `modal>=1.5.5,<1.7`, with the Py 3.11 C-GRPO image named as the fallback. I did not take the review's preferred Py 3.11 switch: it changes upstream's Python version and would need an untested image rebuild. The lock pins the exact version; T5a (fresh venv) gates G2. |
| M2 | LYNX pre-registration leaves DEER settings, prompt, token rule, cue set, feature layers and `zst` open | **Accepted** | s3.2 protocol pins now fix: DEER threshold 0.95, `think_ratio 0.6` (repo run script; argparse default 0.9 recorded), `max_generated_tokens 13000` (repo default 16384, disclosed), the system prompt replaced by `zst` through a published diff; one token rule for all three systems; cue set `hmm`, `wait`, `alternatively`; layers `(9, 16, 28)`; `zst` defined behaviourally (last `\boxed{}`, numeric equivalence from DEER's MIT grader). |
| M3 | MVP LYNX scale (35% of probe data, no MATH-500) missing from disclosure | **Accepted** | s3.2 states 35% (`1,470` of `4,200`, docs/09 line 48) as reduced scale; s10 disclosure list and the P2 badge name it; a minimal-only verdict is labelled "at reduced probe scale". |

## Should-fix

| # | Item | Status | What changed |
|---|---|---|---|
| S1 | Gate names (G3 used for Lane M and phase; G4/G5 undefined) | **Accepted, modified** | Lane M gate renamed `G-LM` (s1.2, s3.3, s6.3 step 5, s7). Added the definitions under s6: G3 = builds done (Thu Dec 10), G4 = freeze (Fri Dec 11 EOD), G5 = submit (Sat Dec 12). |
| S2 | `300+300` calib undefined | **Accepted, modified** | Defined as 300 train + 300 calib items in total, drawn from minimal's built shards, labelled reduced scale (s6.3 Go/No-Go). The review left the reading open; this is my choice. |
| S3 | Residual rule tests aggregate R, not per-workspace fit | **Accepted** | s7: a row also needs each arm plus its eval cap to fit one workspace's measured balance after T1-W; only shards may split. |
| S4 | No Volume hand-off for full-rest on W3 | **Accepted** | s7 placement and s6.3 step 4: a moved LYNX row copies minimal's outputs from W2's Volume (`modal volume get`/`put`, hash-checked). |
| S5 | Workspace budgets as outer cap | **Accepted** | s6.2 step 1: each workspace budget set to its planned total, recorded as allowed; s7 hard stop 1. Lane M gets its own Modal Environment with a `$10` budget, its own `huggingface` secret and Volume (s3.3). The review's Modal docs point was used as given; I did not re-fetch guide/budgets. |
| S6 | vLLM multi-LoRA narrowed; E3 holds both adapters | **Accepted** | s3.3: the unverified part is narrowed to cold start; s4.2: E3 holds `cgrpo/` and `grpo-g32/` folders, each with a card. Lane M's workspace is named (W1, own Environment). |
| S7 | `Publish Trace` still tagged UNVERIFIED | **Accepted** | Tag removed (s5); the org card names the button. |
| S8 | LYNX runner ~9 h (s1.3) vs 13 h slot (s6.1) | **Accepted** | Both now say ~9 h of work in the 13 h slot, with 4 h buffer. |

## Implementation notes

- **T4-kill cap:** `0.47 x $4.29 = $2.02` exceeded the `$2.00` cap. Set to `<= 0.46` H100-h (`$1.97`) in s6.1. Accepted.
- **T4-kill restart mechanism** (`modal.exception.simulate_preemption`, `modal.Retries`): not changed. The `[INFERRED]` tag stays in s8 T4 and T4-kill passes or fails at G2, which is where the review's concern is tested.
- **`trackio export`:** the review found it in the 0.46.0 wheel; s4.2 keeps the G0 (f) check and fallback. Not re-tagged as settled.
- **E-ML budget sizing against ML Intern's guard:** not changed. Still gated by G0 (e).
- **`modal billing summary --profile --json`:** not adopted; G0 (a) keeps `modal billing report` (full intervals), as in v25.
- **Review cadence:** noted. S_C is defined by the runner commit, so each further review round before that commit moves Seed 0 later.

## Size

v26 is 42,501 bytes, up 1,658 bytes from v25 (40,843). Additions for M1-M3 and S1-S8 total about 3.1 KB. I cut about 1.4 KB of prose to offset them (rule 2 wording, the preemption paragraph, the human-hours line, the Lor and E-ML wording, the risk table, the open questions). The rest is kept, because each cut would remove a pin or gate that the review or the fixed decisions need.

The project guidance says about 40 KB. The task limit is 45 KB. Getting to 40,960 would mean removing pins or gates; I have not done that. Decision for the user: accept 42.5 KB, or name a section to cut.
