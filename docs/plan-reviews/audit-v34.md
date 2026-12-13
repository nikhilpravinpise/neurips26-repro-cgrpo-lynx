# Audit of v26-v33 (Dec 7, Opus): what was wrong and what v34 changes

The v26-v33 revisions, the Dec 7 setup work and the handoff were written by a session that ran on Haiku 5.5. The review rounds 26-32 were run by Opus reviewer subagents. v32 and v33 had no review. This audit re-checked the late work against primary sources:

- the LYNX paper's LaTeX source (arXiv 2512.05325);
- DEER `vllm-deer.py` at `c9dd19fb`;
- the captured Lor docs;
- the Maritime agent guide;
- the local `trackio` and `modal` CLIs;
- Modal's budget docs.

## LYNX pre-registration (must be right before the public pre-reg push)

| v33 text | Problem | v34 |
|---|---|---|
| Cue = "whole-word, **case-sensitive** match" on `hmm`, `wait`, `alternatively` | The paper's own Fig. 4 cues are "Hmm" and "Wait". A lowercase case-sensitive match misses most cues in R1 traces. | Every case-insensitive whole-word occurrence; feature at the cue's first sub-token (the paper's `h(t_e)`), via an HF re-forward in bf16, cast to fp32. |
| Label exit and LYNX exit not pinned; only DEER's `\n</think>\n\n` free decode | Paper Sec. 3.2 and Alg. 1 lines 8-9 and 30: the prefix ends before the cue, then append `</think> Final Answer: \boxed{` and generate a short answer. The probe labels depend on this. | Pinned from the LaTeX source, with a 32-token answer budget and a stop at the closing brace (marked ours). |
| "Total cap 13,000" for CoT and LYNX, with no answer room at the cap | DEER's primary arm switches at 12,740 and gets about 260 answer tokens. CoT and LYNX would get 0, so `too_long` would be asymmetric by construction. | Thinking cap 12,740 for all three systems, then `\n</think>\n\n` and a free answer inside the 13,000 total. |
| `c*` fallback grid `{0.95, 0.90, 0.80}` | The paper's grid is `{0.97, 0.95, 0.90, 0.80, 0.70}` (Sec. 4.1, Table 2). The user delegated this choice. | Full paper grid, closest to 54.8% inside the band, ties to the larger `c`. Costs `$0` from the saved replay. |
| "patch line 434, else vLLM samples at T=1.0" | Only the trial-answer call (line 434) omits `temperature`. The thinking and answer calls use `args.temperature`. | Wording fixed. |
| "Paper counts CoT plus final answer; ours adds trial answers" | Sec. 4.2 counts trial answers for every method, but says DEER's count equals its visible tokens. | Disclosure fixed. |
| Grader "parses through `latex2sympy2`" | DEER's `_parse` tries `parse_expr` before `latex2sympy` (review-32 S3). | The vendored grader drops `parse_latex` and `parse_expr` by a published diff. |

## Budget and schedule

| v33 | Problem | v34 |
|---|---|---|
| W4: 7 seeds (2-8) at `$17.00` each, ledger `$119` | The plan's own row is 4.4 H100-h per seed, which is `$18.88` at the `$4.29` ledger rate. Every seed would hit its cap during eval. Seeds 0-8 is 9 seeds; Lor L7 was 8. | 6 seeds (2-7) at `$21.00` each, so seeds 0-7 match L7's 8. Ledger `$126`. Fewer seeds if T1's projection is higher. |
| Seed 0 G=32 (MVP) on W3 and Seed 1 G=32 on W2 with no T1-W | Neither workspace runs T1 for the C-GRPO image. The "`$5.00` reserve" T1-W drew on was deleted in v33. | T1-W rows funded per workspace. W2 `$119.52`, W3 `$129.52` (full-rest cap `$60` -> `$59`), W4 `$127.51`. Total `$456.07` of `$490`. |
| Overrun menu assumes headroom | W3 has `$0.48` of headroom. | The menu names which stretch row yields in each workspace. |
| `LT1 <= $18.00` hard stop; minimal done "+5.25 h" against a table end of "+4.25 h" | Stale. | Removed. The table and the text now agree (+4.25 h). |
| Absolute LYNX cutoffs Tue Dec 8 12:00 and Wed Dec 9 12:00 | Written for a Dec 6 start. No runner code exists on Dec 7, so these would cancel full-rest and probably force `P2` INCONCLUSIVE automatically. | Re-based +24 h: Wed Dec 9 12:00 and Thu Dec 10 12:00. The backstop now reads a per-category prefix (the old 300+300 was not divisible by 7). |
| Ledger counts GPU-seconds only | Modal also bills CPU ($0.0473/core-h) and memory ($0.008/GiB-h), and a workspace budget stop kills every app in it. W3 and W4 have under $2.50 headroom. | Each GPU function pins `cpu=4` and `memory=32 GiB`, and the ledger adds them. W3 full-rest launches only if the measured balance covers the G=32 arm's remaining 1.1x projection plus its cap. |
| Natural `</think>` handling | CoT and LYNX could keep the model's own `</think>` and then append another. | `</think>` is a stop string that is not kept, as in DEER. |
| W3 image builder `2026.10`, W1 and W2 `2025.06` | The paired C-GRPO arms (W1) and G=32 arms (W3) would build on different base images. | W3 set to `2025.06` on Dec 7. G0 (a) checks every workspace and Environment. |

## Lor

| v33 | Problem | v34 |
|---|---|---|
| G0 (d): "if `lor` fails, Lor is dropped"; s5: `lor session inspect`; "`lor` throwaways" | Under the web-app decision there is no CLI, so G0 would drop Lor. | Web-app checks (Settings > Computers, Billing, auto-approve off), chat export, and an S0 smoke. |
| L2 "blind re-run of LYNX `c=0.90` on 1x L4 for `$12`"; "1x L4 is cheap" | Lor bills every GPU of the node a run touches. GPU prices are not in the docs. Regenerating 1,319 traces for `$12` is not feasible. | L2 = blind re-implementation of the exit rule and verdict over saved per-cue data. GPU only as a `lor compute` job with an estimate, never a GPU instance. |
| `lor-usage-research.md` mixed the old CLI plan with the web plan | It contradicted itself. | Rewritten as one web-app plan. |

## Tooling and hygiene

- **`trackio export`** is Lean-only in 0.46.0 (confirmed). The metrics JSON now comes from `trackio get metric --json`, cross-checked against the runner JSON.
- **Personal details.**
  - Workspace names, the GitHub login and home paths are scrubbed from every tracked file.
  - The mapping is in the gitignored `.local-workspaces.txt`.
  - History still has them, and `origin/main` (private) has had them since `013e135`.
- **Maritime.**
  - Billing is `growth`/`canceling`, `blocked: false`, `usedCents 0`, `capCents 2000`, no trial.
  - The box test was not run: the auto-mode classifier denied the create call.
  - The API key appears twice in the Haiku session transcript. It was not found in the repo, the handoff or the job tmp dirs. Rotate it.

## Draft: LYNX licence issue (approved by the user Dec 7; post only after a final OK)

> **Title:** License for this repository?
>
> Hi, thanks for releasing the LYNX code. The repository has no LICENSE file, so by default it can't be reused or adapted. We're reproducing the paper's GSM8K claims for the NeurIPS 2026 ML Intern Repro hackathon. For now we re-implement from the paper only and don't copy any code. Could you add a license (for example MIT or Apache-2.0) so that others can build on it? Thank you.
