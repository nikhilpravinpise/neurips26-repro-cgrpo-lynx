# LYNX (arXiv 2512.05325) reproduction: report

**Verdict: INCONCLUSIVE, at reduced probe scale, against the pre-registered rule.** Rule 1: no c with savings in 50-60%.

Headline run `lynx-minimal-seed0`. The takeaway is written by the authors on the Space page, not here. Pre-registration: [`43ad5eba`](https://huggingface.co/spaces/T0X1N/repro-2512.05325-lynx/commit/43ad5eba85f212f8d2ff902a211d5d14c43bbbb6), uploaded 2026-12-09 00:10:13 UTC. The landing page with figures and the post-hoc section is [README.md](README.md).

## Claim and rule

> Claim under test, as pre-registered: at a matched operating point `c*`, LYNX is at least 3.0 percentage points (pp) more accurate than DEER, and not worse than vanilla CoT, at comparable token savings.

The verdict comes from `verdict.py` only. It was recomputed from the saved per-item results and equals the one in the run's `results.json` (match: yes); the `verdict.py`, `exit_rule.py` and `protocol.py` used here are byte-identical to the pre-registration Space copies (identical: yes). The run's protocol record equals the pinned values (match: yes). Savings against our CoT by c, probe seed 0: 0.97: 65.10%, 0.95: 70.04%, 0.90: 78.27%, 0.80: 86.80%, 0.70: 90.64% (band 50 to 60%); savings nonincreasing in c: yes; `c*`: none.

## Results

| Quantity (GSM8K, c = 0.90) | Paper (Table 2, from the pre-registration) | Ours |
|---|---|---|
| LYNX accuracy (%), probe seed 0 | 78.70 | 77.94 |
| LYNX mean tokens | 792.24 | 817.95 |
| LYNX token savings vs the CoT of the same column (%) | 54.8 | 78.27 |
| CoT accuracy (%) | 75.97 | 75.89 |
| CoT mean tokens | 1,751.23 | 3,764.82 |
| CoT traces with no `\boxed{}` by the total cap (%) | not in the pre-registration | 11.4 |
| DEER accuracy (%), cap-matched arm (primary) | 69.14 | 76.80 |
| DEER mean tokens, cap-matched arm | not in the pre-registration | 1,258.21 |
| DEER accuracy (%), repo-setting arm (secondary) | not in the pre-registration | 76.57 |
| LYNX minus DEER (pp); ours with 95% interval, descriptive | +9.56 | +1.14 [-1.21, +3.41] |
| LYNX minus CoT (pp); ours with 95% interval, descriptive | +2.73 | +2.05 [+0.15, +3.94] |

Descriptive checks at c = 0.90, which are not the pre-registered checks because no `c*` exists: the savings gap between LYNX and the cap-matched DEER arm is 11.7 pp (the pre-registered parity limit is 10 pp; over the limit: yes), and the DEER `too_long` rate minus the CoT's is -0.8 pp (limit 5 pp).

| Probe seed | c | Accuracy (%) | Mean tokens | Savings vs our CoT (%) | Exit rate (%) | Savings in the band |
|---|---|---|---|---|---|---|
| 0 (decides) | 0.97 | 81.35 | 1,314.11 | 65.10 | 88.2 | no |
| 0 (decides) | 0.95 | 80.97 | 1,128.04 | 70.04 | 91.5 | no |
| 0 (decides) | 0.90 | 77.94 | 817.95 | 78.27 | 95.2 | no |
| 0 (decides) | 0.80 | 68.01 | 496.98 | 86.80 | 98.2 | no |
| 0 (decides) | 0.70 | 52.24 | 352.35 | 90.64 | 98.9 | no |
| 1 (reported only) | 0.97 | 81.73 | 1,608.58 | 57.27 | 83.3 | yes |
| 1 (reported only) | 0.95 | 81.27 | 1,285.70 | 65.85 | 89.9 | no |
| 1 (reported only) | 0.90 | 75.59 | 914.01 | 75.72 | 94.2 | no |
| 1 (reported only) | 0.80 | 56.33 | 526.29 | 86.02 | 97.6 | no |
| 1 (reported only) | 0.70 | 34.87 | 274.03 | 92.72 | 99.3 | no |
| 2 (reported only) | 0.97 | 81.80 | 1,121.82 | 70.20 | 80.0 | no |
| 2 (reported only) | 0.95 | 81.35 | 827.45 | 78.02 | 89.8 | no |
| 2 (reported only) | 0.90 | 78.47 | 594.50 | 84.21 | 96.5 | no |
| 2 (reported only) | 0.80 | 64.29 | 490.75 | 86.96 | 98.0 | no |
| 2 (reported only) | 0.70 | 48.67 | 368.45 | 90.21 | 98.9 | no |

| DEER arm | Thinking cap | Accuracy (%) | Mean tokens | Savings vs our CoT (%) | Mean trial-answer tokens | Items at the cap |
|---|---|---|---|---|---|---|
| Cap-matched (primary) | 12,740 | 76.80 | 1,258.21 | 66.58 | 24.0 | 52 |
| Repo setting (secondary) | 7,800 | 76.57 | 1,062.22 | 71.79 | 23.9 | 52 |

## Cost

| Stage | Role | A100-h | Ledger ($) |
|---|---|---|---|
| `build-math`: Build the MATH probe and calibration data (rollouts, forced exits, features) | verdict input | 1.29 | 4.04 |
| `cot-eval`: CoT baseline on GSM8K, with a forced exit at every cue | verdict input | 0.33 | 1.04 |
| `deer-eval-cm`: DEER, cap-matched arm (primary) | verdict input | 0.22 | 0.70 |
| `deer-eval-repo`: DEER, repo-setting arm (secondary) | secondary, not a verdict input | 0.13 | 0.40 |
| `train-calib-eval`: Train probes (three seeds), calibrate, replay LYNX, grade, verdict | verdict input | 0.07 | 0.23 |
| **Per verdict (verdict-input stages)** |  | **1.92** | **6.01** |
| **Whole run ledger** |  | **2.04** | **6.41** |

## Run record (protocol values actually used)

| Item | Value |
|---|---|
| Run id | `lynx-minimal-seed0` |
| Workspace label | W2 |
| Attempts | 1 |
| GSM8K items | 1,319 |
| Run code commit | `b662d28f103a9bcf74de84133cac2a6994a2cd45` |
| Seconds from the pre-registration upload to the first stage | 70 |
| Wall-clock hours of the run | 2.12 |
| Probe epochs, seeds in order | 7 / 6 / 7 |
| Incorrect calibration cues (m0), seeds in order | 4,057 / 4,057 / 4,057 |
| lynx lockfile sha256 | `c71fd01d9074aa3a1fad59e861331f9daf43cc37d9bb52ac4a684893d3fd88da` |
| deer lockfile sha256 | `dfacb356eb484c67222f3ea66b8ee9b07f523b13bdf098a862e1655338dbff9c` |

The full protocol record, every pin, is in `data/results.json` (`protocol`).

## Deviations

Everything below is disclosed, with the pre-registered list reproduced unchanged first.

<details class="prereg" open>
<summary>Pre-registered deviation list, published unchanged</summary>

<!-- PREREG:BEGIN 9 -->
## 9. Disclosed deviations and our choices (known now)

1. Reduced probe scale and no MATH-500 (section 7).
2. 25 cue events per rollout, for builds and for replay (not in the paper).
3. The exit rule is ours (section 5); part of its form follows the upstream code's set rule.
4. Paper-side pins and our additions listed in section 6: probe split, patience, batch, epochs, z-scoring, forced-answer budget (32 tokens) and stop, bf16 features, whole-word cue matching, bootstrap `B` and seed, the 10 pp savings-parity check and the 5 pp `too_long` check.
5. DEER: primary arm is cap-matched (12,740 + 260); the repo-setting arm (7,800) is secondary; DEER's trial-answer call is made greedy by our patch; trial answers are counted explicitly; DEER's `--max_generated_tokens` is 13,000 (its repo script uses 16,000 and its argparse default is 16,384).
6. DEER is run with its recommended MATH settings because no GSM8K script exists upstream.
7. Probe and thresholds are trained at `T = 0.6` on MATH and applied at `T = 0.0` on GSM8K, as in the paper; the runner reports the empirical GSM8K exit rate on incorrect cues for diagnosis.
8. **Online-versus-replay gate (T4).** The gate is **teacher-forced on the saved token ids**: the streaming, KV-cache online decisions are computed over the saved vLLM token ids and must match the replay's exit event and consumed-token count on at least 19 of 20 deterministically chosen items. A **free decode** (the model generating its own continuation in HF) is run as a disclosed *secondary*, on every third checked item and bounded to the saved length plus 256 tokens, and it never gates. History: a first design that gated on free decode failed (14 items checked, 6 agreed) because HF greedy decoding diverged from the saved vLLM ids at tokens 73 to 154, so free decode cannot equal replay by construction. The gate was redesigned before any main run.
9. Single probe seed decides (seed 0); seeds 1 and 2 are reported only.
<!-- PREREG:END 9 -->

</details>

As run, in the same order:

| Pre-registered deviation (same order as the pre-registered list) | As run |
|---|---|
| Reduced probe scale, no MATH-500 | As pre-registered: 140 train and 70 calibration problems per category over 7 categories = 1,470 problems, 35% of the paper's 4,200. 7,667 calibration cues, 47.1% with a correct forced answer. |
| Events per rollout | As pre-registered: first 25 cues. 13,017 GSM8K cue events over 1,318 items; 1 item had no cue and never exits. |
| Exit rule is ours | As pre-registered; thresholds re-derived on this page from the saved calibration logits with the pre-registered `exit_rule.py` and equal to the run's (re-derived thresholds equal the run's: yes). |
| Paper-side pins and our additions | As pre-registered; the run's protocol record equals `protocol.py` for every pin (pins match: yes). Run code commit b662d28, working tree dirty at run time: no. |
| DEER arms | As pre-registered: cap-matched thinking cap 12,740, repo setting 7,800; distinct row files: yes, identical rows: no, check legitimate: yes. Trial-answer tokens are counted (mean 24.0 per item). Items at the cap: 52 (cap-matched) and 52 (repo setting). |
| DEER recommended MATH settings | As pre-registered (recorded in the run's protocol record). |
| Probe trained at T = 0.6 on MATH, applied at T = 0 on GSM8K | As pre-registered. The pre-registration said the runner reports the GSM8K exit rate on incorrect cues. `results.json` does not contain it; this page computes it afterwards from the saved events (post-hoc section): 22.2% at c = 0.90 against a nominal 10.0%. |
| Online-versus-replay gate (T4) | Not part of this run's record: `results.json` has no gate entry and the ledger has no `verify-replay` stage (present: no). The pre-registered check therefore has no result on this page. |
| Single probe seed decides | As pre-registered: seed 0 decides, seeds 1 and 2 are reported only (seed table). The verdict above uses seed 0 alone. |

Further differences and discrepancies found while building this page (none is a change to the pre-registered protocol):

- The CoT baseline is not the paper's: 3,764.82 mean tokens against 1,751.23 (2.15 times), with 11.4% of traces without a `\boxed{}` answer by the total cap and 22.0% hitting the thinking cap. This is why our savings percentages are not comparable with the paper's; see the post-hoc section of the landing page.
- `code/` holds the files of commit b662d28 except one string literal in `tests/test_cli.py`, which the build replaces with a neutral literal because the original text is on the project's publication denylist. `tools/p2_bundle.py` byte-checks every other file against that commit and declares the one substitution. It changes no behaviour of the runner, the verdict or the tests.
- Our DEER arms score 76.80% (cap-matched) and 76.57% (repo setting) against the paper's 69.14%.
- The pre-registration said the runner would report the GSM8K exit rate on incorrect cues. It did not. The landing page computes it afterwards from the saved events (post-hoc section).
- The run's ledger has 5 stages and no gate stage. The online-versus-replay check of the pre-registered deviation list has no result in these files; the authors may add a note here.

<!-- HUMAN: gate_note -->
The first attempt failed, so we had to redesign the check. The redesigned check then passed on all 20 of 20 items and cost $0.90. The main run did not repeat it. The logs of both attempts are on this page under logs/.
<!-- /HUMAN: gate_note -->

- All post-hoc analyses on the landing page were computed after the verdict from the saved run files; they are exploratory and do not enter the verdict.
- Preemptions and restarts: 1 attempt. Workspace label W2. A rerun is a valid new run, not a bit-identical replay; no determinism claim is made.
- Provenance: paper-first after prior code exposure, not clean-room (stated in the pre-registration). Runner code, tests and this page's pipeline were written with Claude Code; the takeaway and any "why" text are written by the authors.

## What this does not promise

- It tests one model, one benchmark (GSM8K), one probe per seed, at reduced probe scale. It is not a statement about LYNX in general.
- INCONCLUSIVE means the pre-registered partition did not reach a verified or falsified outcome. It does not mean the paper's numbers were or were not reproduced; the paper-vs-ours table says how close the accuracies and token counts are.
- The exit rule is ours; its guarantee is a per-cue rate under exchangeability, nominal after the MATH to GSM8K shift, and not the paper's guarantee.
- The bootstrap intervals cover item sampling on GSM8K only.

## Reproduce

```
python code/lynx-repro/repro_lynx.py --stage none
python code/lynx-repro/verdict.py data/per_item.json
python tools/build_p2.py --out spaces/P2-final
python tools/check_p2.py --dir spaces/P2-final --denylist <path to the local denylist>
```

The last two commands are in the project repository (`tools/`), not in the `code/` bundle. Dry-run cost: $0. Run ledger: $6.41.
