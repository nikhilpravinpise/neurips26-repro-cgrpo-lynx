# Plan Review 28 (Opus, independent reviewer)

**Target:** `docs/PLAN.md` v27 (43,605 B by `wc -c`; 0 em dashes, 0 en dashes, 0 non-ASCII bytes). **Date:** Mon 2026-12-07, 00:24 IST. The repo still has no runner code (`git log --all` finds no `repro_cgrpo*` or `repro_lynx*` path; the worktree holds only `README.md` and `docs/`).
Primary sources were checked directly (section 5); earlier reviewers' claims were re-checked, not reused.

v27 lands most review-27 fixes (DEER relabel, trial temperature, token rule wording, relative schedule, `G1-L + 8 h` condition, Lane M without an Environment budget, G1-C budget raise, CPU/RAM check). The budget arithmetic and the power figures recompute correctly. Two new blocking problems remain, both in the LYNX pre-registration, which goes public before G1-L and cannot be revised after:
- the pinned "paper-side" exit rule, implemented as the paper writes it, runs `c` in the opposite direction to the paper's Table 2;
- the probe and data pins leave verdict-relevant choices open.

---

## 1. Scores

| # | Criterion | Score | Justification |
|---|---|---:|---|
| a | Science protocol and verdict rules | 5 | C-GRPO rules are sound and the partitions do not overlap. As pinned, the LYNX primary exit rule inverts the `c` ordering (M1). The DEER 7,800-token cap has no pre-registered sensitivity (S4). |
| b | Pre-registration completeness | 5 | Probe seed (E7 trains 3), probe optimiser and early stopping, MATH source, split and revision are unpinned (M2). The verdict role of the Rule D seeds is unstated (S5). |
| c | Compute and budget realism | 7 | Every cap and sum recomputes. The workspace budget equals the ledger caps, with no headroom for CPU/RAM (S8). |
| d | Schedule and critical path vs gates | 6 | Gates are relative now, but stale absolute labels remain, one of which contradicts hard stop 5 (S6). T1's 1.5 h cap does not fit its 1 h slot (nit). |
| e | Reproducibility and pins | 5 | The DEER lock is self-contradictory and DEER's own requirements cannot be resolved (S1). The grader environment is unspecified, and the parser set it uses changes silently with the environment (S2). Model and data revisions are missing (M2). |
| f | Licensing and data handling | 7 | LYNX no-licence handling is good. The MATH source is unnamed; the canonical Hub repo is disabled, and the MIT mirror must be named (M2). |
| g | Disclosure of deviations and scale | 8 | The s10 list is thorough. Missing: the grader's parser set (S2) and the exit-rule interpretation (M1). |
| h | Internal consistency | 6 | The slip rule still names a "Mon 12:00" cutoff (S6). E-ML is scheduled before the adapter it uses is uploaded (nit). `g_deer` is used for both the paper value and our measured value (nit). |
| i | Feasibility vs the deadline | 6 | At Mon 00:24 IST no code exists and G0 needs the user. The MVP still fits: Seed 0 lands about G1-C + 12.1 h, and the backstops are sound. The LYNX re-implementation plus the DEER image in about 9 agent-h is tight, given S1 and S2. |
| j | Clarity for an implementer | 7 | IDs, caps and gates are concrete. Unclear: the DEER patch vs flag wording, where hidden states come from, and the layer index convention (nits). |

**Overall = min = 5.**

---

## 2. MUST-FIX

### M1. s3.2 "threshold population = correct cues only; exit rule `1-p <= q`" inverts `c` relative to Table 2

- **Claim (s3.2 Protocol pins):** "threshold population = correct cues only; exit rule `1-p <= q`" is pre-registered as the primary rule. The code-side variant (class-conditional thresholds, exit on set `{1}`) is a `$0` ablation.
- **Evidence:** arXiv HTML 2512.05325 Sec. 3.4 (read from the raw HTML LaTeX alt-text) gives:
  - Eq. 10: `s_j = 1 - g(z_j)` for `y_j = 1`;
  - Eq. 11: `q_delta = Quantile({s_j : y_j=1}, 1-delta)`, with `delta = 1-c`;
  - Eq. 12: "Exit at cue e iff `1-p(x,e) <= q_delta`".

  Taken literally, a higher `c` means a smaller `delta`, a higher quantile and a larger `q`, so exits are easier. A higher `c` then saves more tokens and loses more accuracy. Example: correct-cue `p` mostly 0.8-0.99. At `c = 0.97`, `q` is about 0.2, so exit when `p >= 0.8`. At `c = 0.70`, `q` is about 0.08, so exit when `p >= 0.92`.

  The paper's Table 2 and text say the opposite: higher `c` is more conservative, and accuracy is 78.5-78.8% at `c` 0.97-0.90 vs 73.2% at 0.70 (docs/09 s1.1 item 6 and s3.7 item 4). The paper's guarantee (a bound on the fraction of incorrect exits) also does not follow from calibrating on correct cues alone. The code-side rule is consistent with Table 2: a higher `c` admits label 0 into the set more often, so it exits less.
- **Why it blocks:** the `c*` rule searches `{0.95, 0.90, 0.80}` for 50-60% savings and labels `c=0.90` "the paper's card point". Under a literal Eq. 12, "c=0.90" is a different operating point, and the E5 "what the guarantee promises" text would be wrong. T2 and T3 do not test the direction.
- **Minimal fix (about 300 B in s3.2 plus the pre-reg):** before G1-L, pick one option and pre-register it.
  - (a) Make the code-side rule primary, because it is the one consistent with Table 2. Keep the literal Eq. 10-12 rule as a `$0` ablation, labelled "as written in the paper".
  - (b) Keep the paper side, but pre-register the reading that restores the paper's direction (for example `Quantile(s, delta)`), disclose it as an interpretation, and keep the literal Eq. 12 as an ablation.

  Either way, add a T3 assertion: on saved features, savings fall as `c` rises across `{0.97 ... 0.70}`. List the chosen reading in s10.

### M2. s3.2 / E7: probe training and data choices are not pinned in the pre-registration

- **Claims:**
  - s3.2 pins only "probe MLP `[256, 64]` `GELU` (App. B)" and "`140` train + `70` calib per MATH category".
  - s3.2 Artifacts lists "`E7` (3-seed probe ...)".
  - s3.1 pins `openai/gsm8k` (`main`).
  - s3.2 names `DeepSeek-R1-Distill-Qwen-1.5B (MIT)` without a revision.
- **What is open:**
  1. Which of the 3 probe seeds decides the verdict (or whether they are averaged). As written, a seed could be picked after seeing results.
  2. The probe optimiser and stopping rule. Paper App. B, per docs/09 s1.2: Adam lr 1e-3, weight decay 1e-4, early stopping on a validation split. Batch size and epochs are not stated in the paper and need plan values.
  3. The MATH source and split. `grep` finds no dataset ID in PLAN.md. The canonical `hendrycks/competition_math` is disabled on the Hub (`disabled: true`). Upstream LYNX uses `EleutherAI/hendrycks_math` (docs/09 line 117; MIT; 7 configs; `train`/`test` splits; sha `21a5633873b6a120296cce3e2df9d5550074f4a3`). MATH-500 rows are `test/...` items (`unique_id` `test/precalculus/807.json`, ...). A draw from the `test` split would contaminate the full tier's MATH-500 transfer.
  4. The subset-draw seed and revisions: `openai/gsm8k` sha `740312add88f781978c0658806c59bc2815b9866`, R1-Distill-1.5B sha `ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562`, `HuggingFaceH4/MATH-500` sha `6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be`.
- **Minimal fix (about 350 B in s3.2, pushed with the s6.2 step 7 pre-reg):**
  - "Probe seed 0 decides the verdict; seeds 1-2 are reported as spread only."
  - "Adam lr 1e-3, wd 1e-4, batch `<B>`, max `<E>` epochs, early stopping on a 20% validation split of the probe-train cues" (docs/09 s3.3 step 6).
  - "MATH = `EleutherAI/hendrycks_math@21a5633`, `train` split, per-config draw with seed `<s>`."
  - Add the three revision SHAs to s3.1/s3.2 and to the s4.1 run record, and have T7 assert them.

---

## 3. SHOULD-FIX

### S1. s4.3 DEER image: the lock sentence contradicts itself, and DEER's requirements cannot be resolved

- **Claim:** "`transformers` pinned in its lock to the version that resolve gives; a fresh resolve must not pick 5.x". Response-27 adds "T1 records it", but T1 is the C-GRPO smoke. The DEER image first runs in T2.
- **Evidence:**
  - `uv pip compile` of `vllm==0.6.1` (Py 3.11, linux) gives `transformers==5.26.0`, `tokenizers==0.23.3`. "The version that resolve gives" is therefore exactly the 5.x the sentence forbids.
  - DEER's `requirements.txt` pins `antlr4-python3-runtime==4.11.1` and `latex2sympy2==1.9.1`, but latex2sympy2 1.9.1 requires `antlr4-python3-runtime==4.7.2`. uv reports "No solution found".
  - The DEER image's Python version is still unstated (review-27 S4).
- **Minimal fix:** "DEER image: Py 3.11; `vllm==0.6.1`, `transformers==4.45.2` (resolves with `torch==2.4.0`, `tokenizers==0.20.3`; checked), no `flash_attn`; T2 confirms." The DEER image does not need the grader (see S2).

### S2. s3.2 "grader ... from DEER's MIT `utils/grader.py`; identical for LYNX, DEER and CoT": the environment it runs in is unspecified

- **Evidence:**
  - DEER `utils/grader.py` imports `latex2sympy2` at module level (line 19) and tries `parse_latex`, `parse_expr` and `latex2sympy` inside bare `except` blocks (lines 359-365).
  - Local tests in a scratch venv:
    - with DEER's pins (sympy 1.12, antlr 4.11.1), `import latex2sympy2` fails ("Could not deserialize ATN ... (expected 4)"), so the grader cannot import;
    - with antlr 4.7.2 (the natural resolve in the LYNX image; sympy 1.14.0), `latex2sympy` works, and `parse_latex` raises ImportError, which the bare `except` swallows.
  - Which parsers are active therefore depends on the environment, and it fails silently.
- **Minimal fix:**
  - "All GSM8K and MATH outputs of LYNX, DEER and CoT are graded from saved text in one locked environment (the LYNX image); the grader lock hash goes in the run record."
  - Add a T3 fixture: about 20 known answer pairs, including fractions, `\sqrt`, decimals and commas.
  - Disclose in s10 that `parse_latex` is inactive.

### S3. s3.2 token rule: no mechanism to measure DEER's trial tokens

- **Claim:** "every generated token ... including inserted cue and forced-answer text and DEER's trial answers".
- **Evidence:** DEER's saved `generated_responses` holds only `generated_thinking_history + generated_answer_history` (lines 661, 670). Prob-check generations (up to 20 tokens x up to 10 trials) and the per-trial insert `\n**Final Answer**\n\boxed` (line 252) are not saved. The plan's DEER diff is described only as a prompt replacement.
- **Minimal fix:**
  - "The published DEER diff also logs, per item, the prob-check generated tokens and the per-trial inserted prompt tokens."
  - Define the count as "all tokens appended after the prompt, generated or inserted, to the end of the final answer".
  - T2 asserts that the fields exist.

### S4. s3.2: the DEER 7,800-token thinking cap is disclosed, but no sensitivity is pre-registered

- **Evidence:** `think_limit_tokens = int(max_len * think_ratio)` (DEER line 275) gives 7,800 for DEER vs 13,000 for LYNX and CoT. Truncation lowers DEER's accuracy, which raises `g_deer`, the direction that favours VERIFIED. docs/09 s3.7 item 1 ranks DEER fairness as the most likely place for falsification.
- **Minimal fix:** a pre-registered `$0` secondary that recomputes V1 without the items where DEER `too_long = 1`. If the verdict class changes, the badge reads "sensitive to DEER's thinking cap".

### S5. s7 residual re-test and Rule D seeds

- **Problem:**
  - "If full-rest is cut, its `$60` returns to `R` and the rules are tested once more". After Rule A has fired (Seed 1 full is running), this re-test can fire Rule D, whose "seeds 1 and 2" duplicate Seed 1's C-GRPO arm.
  - s3.1 says Seed 1 "uses the same rule, disagreement = `INCONCLUSIVE`" but does not say whether Rule D seeds (single-baseline) can change the Seed 0 verdict.
- **Minimal fix:**
  - "The re-test considers only Rule D, and only if neither A nor B fired."
  - "Rule D seeds are reported (k-bar spread, single-baseline D) and do not change the Seed 0 verdict." Pre-register this sentence.

### S6. Stale absolute day labels (internal consistency)

- **Contradictions:**
  - s6.1 slip rule: "three LYNX cutoffs (Mon 12:00, s6.3 backstops)". The Mon 12:00 cutoff no longer exists; hard stop 5 and s6.3 use `G1-L + 8 h` before Tue Dec 8 12:00.
  - s6.4 step 6: "M-audit (Mon)" grades Seed 0 greedy answers, which exist only after G1-C + 4.4 h (C-GRPO) or + 12.1 h.
- **Stale labels:**
  - s1.3: "Sun AM", "(Sun)", "(Sun-Mon)";
  - s2.2 rule 5: "runner start (Sun)";
  - s6.2 header: "(Sun Dec 6, before S_C)";
  - s6.4 step 4: "Sun-Thu".
- **Minimal fix:** replace each with gate-relative wording. The slip rule should read "(Tue Dec 8 12:00 full-rest and `300+300`, Wed Dec 9 12:00)".

### S7. s3.3 Lane M placement and budget (review-27 S2 only half addressed)

- **Problem:**
  - Lane M is still "on W1", which holds `$109.50` of core caps on an account of about `$100-130`.
  - s6.2 step 1's G1-C budget raise covers "core + fired rows + reserve" but not Lane M's `$10`.
  - Budgets are monthly, and Lane M runs through late-December judging.
- **Minimal fix:**
  - "Lane M runs on the workspace with the largest measured leftover after Seed 0. That workspace's budget is raised by `$10` at G-LM and re-checked at the billing-cycle boundary."

### S8. s6.2 step 1: budget = ledger caps, with no CPU/RAM headroom

- **Evidence:**
  - The modal.com/pricing page lists CPU at `$0.0000131/core/s` and memory at `$0.00000222/GiB/s`, which the GPU ledger leaves out.
  - Modal's budgets guide says a workspace budget "cap[s] total usage". So if the budget equals the sum of ledger caps, the platform can stop a run before its ledger exits cleanly, and no `INCONCLUSIVE` marker is written.
  - "Set the workspace budget to the G0 core total" is also ambiguous per workspace: `$155.01` is the W1 + W2 total.
- **Minimal fix:** "Per workspace, budget = 1.1 x that workspace's ledger caps + its reserve share (W1 about `$121`, W2 about `$51` at G0)."

---

## 4. Nits

- **s3.2 DEER temperature.**
  - "`--temperature 0.0` (patched to match DEER's commented-out line 432)": the commented line is **434**. Review 27 had the same off-by-two.
  - The flag already defaults to 0.0 (line 175) and already drives the think and answer `SamplingParams`. The patch un-comments `temperature` in the prob-check `SamplingParams`. Name the patch, not the flag.
- **s3.1 citation:** "REPRODUCTION.md uses 16, docs/08 line 163" should be line 162; line 163 is `max_new_tokens`. This is still unfixed from review 27.
- **s6.1 T1 timing:** T1 is capped at 1.5 H100-h on one GPU but scheduled for `S_C -> S_C+1`, with `G1-C = S_C + 1.25 h`. Either cap T1 at about 1.1 h or state that G1-C slides with T1.
- **s6.1 E-ML ordering:** E-ML starts "after Seed 0 C-GRPO eval (G1-C+4.4)", but `E3` uploads "at Seed 0 end" (+12.1). Upload the `cgrpo/` adapter at +4.4.
- **s3.2 hidden states:**
  - The plan does not say how hidden states are taken; vLLM 0.34 does not return per-layer states by default. Say "HF re-forward, `output_hidden_states=True`, bf16".
  - State the index convention: `hidden_states[0]` = embeddings, so `(9, 16, 28)` index tuple positions, and 28 is the post-norm final output.
- **s3.2 `g_deer` symbol:** `g_deer` names both the paper's `+9.56 pp` and our measured gap. Rename the paper value (for example `g_deer^paper`).
- **s3.1 reserve wording:** "reruns only from the reserve or an unused residual row": the `$5` reserve cannot fund a `$60` arm, so it is in practice "an unused residual row".

---

## 5. Verified claims

| Claim (PLAN v27) | Source checked | Result |
|---|---|---|
| DEER `bash-vllm-deer.sh`: MATH, `--threshold 0.95 --think_ratio 0.6 --policy avg1`, 16000 tokens; no GSM8K script | GitHub API at `c9dd19fb` (bashes/: check-correct, vanilla-deer, vllm-deer, vllm-deer-qwen3) | Correct (R1-Distill-14B) |
| DEER argparse: points 1, judge steps 10, prob-check 20, max 16384, temperature 0.0, top_p 1.0 | `vllm-deer.py` lines 150-179 | Correct |
| DEER prob-check temperature commented out at "line 432" | `vllm-deer.py` raw at `c9dd19fb` | Line **434** (nit) |
| DEER grader `utils/grader.py`, MIT | GitHub API; LICENSE | Exists, MIT; imports `latex2sympy2`; bare-except parser loop (S2) |
| DEER GSM8K data | `data/gsm8k/test.jsonl` | 1,319 rows |
| DEER lock, `vllm==0.6.1` resolve, grader parsers | `uv pip compile`; scratch venvs | See S1, S2 |
| LYNX exit rule | raw arXiv HTML alt-text, Eq. 11-12 | As quoted in M1; direction conflicts with Table 2 |
| `vllm 0.34.0`: Py `>=3.11`, `torch==2.14.0`, `transformers>=5.16.1,<5.23` | PyPI JSON | Correct |
| `modal 1.7.0` needs Py >= 3.11; `gradio 6.33.0`, `trackio 0.46.0`, `harbor 0.28.0` (Py >= 3.12), `transformers 5.1.0` | PyPI JSON | Correct |
| Upstream C-GRPO pins (`torch==2.5.1`, `transformers==5.1.0`, Py 3.10) and MIT at `dd4af76` | GitHub API `requirements.txt`, LICENSE | Correct |
| `--n-rollouts` (default 4), `--delta auto`, `k_values` default `(2,4,8,16)`, `n_train` 4000, `n_cal` 400, T 0.7 / top_p 0.9, partial credit 0.1 | `run_train_baseline.py` 44, `run_train.py` 84-92, `config.py`, `train.py` 875-876 | Correct (asserts needed, as planned) |
| `epsilon 0.05` | `conformal.py` line 52 (`safety_margin=0.05`) | Correct (a default, not a flag) |
| LYNX repo has no LICENSE at `e62c6c2` | GitHub API (root listing; `/license` 404) | Correct |
| Qwen2.5-7B revision `a09a354...`; R1-Distill-1.5B MIT | HF API | Correct; R1 revision unpinned (M2) |
| MATH source | HF API | `hendrycks/competition_math` disabled; `EleutherAI/hendrycks_math` MIT, 7 configs, train/test; MATH-500 ids are `test/...` (M2) |
| Modal pricing H100 `$4.29/h`, A100-80GB `$2.69/h`, Starter 10 GPU concurrency | modal.com/pricing (`$0.001192/s`, `$0.000747/s`) | Correct; CPU and memory billed separately (S8) |
| Preemption restarts "on the same input", timeout per attempt; `H100!` avoids H200; `A100-80GB` | Modal guides | Correct |
| Environment budgets Team/Enterprise only; workspace budget caps usage; spend-limit semantics | Modal budgets guide | Correct |
| `modal app logs --timestamps -f`; billing report full intervals; `hf repos create ... --public`; `hf upload --type space`; `gr.Workflow` top-level | local `modal` 1.5.5 and `hf` 2.2.0 `--help`; gradio guide | Correct |
| Deadline Dec 13 23:59 AoE = Dec 14 17:29 IST | docs/00 line 68; UTC-12 arithmetic | Correct |
| Cited lines in docs/08, docs/09, docs/02; org card quotes | repo files; org card lines 207-245 | Match, except docs/08 "163" (162) |
| Arithmetic: W1 gates `$14.50`, W1 `$109.50`, W2 `$45.51`, core `$155.01`; arms `$16.30`/`$50.19`; evals `$5.36`/`$7.16`; minimal `$33.63`; full-rest `$50.30`, cut `$54.55`; Seed 1 18.42 H100-h = `$79.02`; D1 `$23.83`; Lor A `$200`, Lor `$290`, 5.375 node-h; Maritime `$45`; HF `$22`; speedup 2.72x; W2 peak 9 | recomputed (python) | All correct |
| Power: SE 1.5 pp gives 51.6% / 94.9%; n=400 SE 2.72 gives 19.5% / 50.9% | recomputed (NormalDist) | Correct |
| Runner code exists | `git log --all`, worktree listing | **No**, still none at Mon 00:24 IST |

---

## 6. Recommendation

Fix M1 and M2 before the LYNX pre-registration is pushed. Both are a few hundred bytes of s3.2 text and cost no compute, but once the pre-reg is public they cannot be fixed.
- **M1 matters most.** The pinned paper-side exit rule, implemented as written, runs `c` backwards relative to the paper's own table. The `c*` matching and the explainer would then rest on a different operating point than the one claimed. The cleanest fix is to make the code-side rule (consistent with Table 2) primary and keep the literal Eq. 12 as a labelled `$0` ablation.
- **Then S1 and S2.** Both sit on the LYNX critical path: the DEER lock cannot be built as written, and the grader must run in one environment.
- **The remaining items** are consistency edits and small additions to the pre-reg.

C-GRPO is in good shape and should not wait for any of this: start the C-GRPO runner now and get the user to G0 at the first slot. Seed 0 then lands about G1-C + 12.1 h, leaving enough build buffer before the Fri Dec 11 freeze. With M1 and M2 fixed, the plan would score 6-7.
