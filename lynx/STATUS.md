# STATUS (lynx-reimpl, paper-first LYNX re-implementation)

## Done (local, untested remotely)
- Pins and protocol record: lynx-repro/protocol.py
- Pure modules: exit_rule.py, verdict.py, ledger.py, cues.py, subsets.py, probe_data.py, replay.py, grading.py
- Vendored DEER grader (lynx-repro/grader, MIT) + patches/ (vendoring + published _parse diff, DEER trial-log patch)
- Container code (never run): remote_common.py, remote_stages.py, remote_eval.py, remote_online.py, modal_app.py
- CLI: repro_lynx.py (`--stage none` is offline, no modal import)

## Done
- Pins, pure modules, vendored grader + patches, container code (never run), CLI, falsify_lynx.py, lockfiles, paper-only-spec.md
- tests/: 80 passing; ruff clean; `--stage none` exits 0 offline without importing modal

## Next (if resumed)
- Independent review of container code (never executed: remote_*.py, modal_app.py); first GPU use is the T2 smoke gate
- DEER vs LYNX prompt BOS check at T2 (DEER passes text to vLLM 0.6.1, LYNX passes ids with add_special_tokens=False)
- Verify at first prefetch: EleutherAI/hendrycks_math config names/splits, vLLM 0.34 finish_reason/stop handling

## Open questions
- 25 events = first 25 cues (ours); feature z-scoring (ours); DEER trial answers made greedy (patch); online replay check
  semantics for --eval-policy online; CPU/memory price constants in ledger.py (verify with modal billing report)

## Local CPU smoke (task 2)
- lynx-repro/local_backend.py, local_smoke.py: stage bodies run on CPU with stand-in engines; tests/test_local_smoke.py (`pytest -m slow`)
- Findings: DEER image double BOS (fixed in deer-trial-log.patch); hidden_states[28] is post-final-norm; bf16 full-forward vs KV-cache features can flip near-threshold decisions (T4 allows 1/20)
- Hub check: hendrycks_math 7 configs with train/test at pinned SHA (all train >= 746 rows); MATH-500 is a single test.jsonl, no config
- Real model (CPU bf16, real weights) smoke: forced answer `</think> Final Answer: oxed{` gives '42' closed for 17+25, 4608-dim features, online-vs-replay 3/3; it exposed falsify_lynx crashing on an empty calibration class (fixed, regression test) and unclosed np.load handles (fixed)

## Ledger backstop (task 3)
- ledger.timeout_for_cap / per_call_cap; modal_app wraps every GPU call in `fn.with_options(timeout=timeout_for_cap(cap, STATIC_TIMEOUT_S))`
  with cap = remaining ledger budget (re-read via ledger_status before each stage) / shards. `--stage none` prints `gpu_call_timeouts_s`.
- full-rest is CUT by the orchestrator: no MATH-500 stage will be added. The `--subset full-rest` paths (CLI, subsets.py, build/eval) are left
  in place (removing them touches tests and the spec); do not use them.

## Post-T2 fixes (task 4)
- `--workspace W1-W4` label recorded in results; MODAL_PROFILE / MODAL_WORKSPACE are never read (tests assert the env value appears in no artifact)
- results.json now records per DEER arm: rows_file, rows_sha256, n_rows, think_cap_tokens, max_think_tokens, n_rows_at_cap, plus top-level
  `deer_arms_check` (distinct files; identical rows are legitimate only if no trace reached the smaller cap). Arm dirs also get meta.json
  (think_ratio, DEER output file name) for new runs. Repo-setting arm now also records mean_trial_tokens.
- `--stage verify-replay [--source-run RUN_ID]`: T4-L alone under its own ledger, reading probe/results from an earlier run id (extension beyond PLAN s4.4)

## T4 gate redesign (task 5)
- T4-L run t4-l-01 checked 14 not 20: select was `exiting[:17] + staying[:3]`, so 11 exiting + 3 staying = 14. Now `replay.select_check_items`
  returns exactly min(20, n) items by id, mixing classes with backfill, and records `selection` (with a reason if fewer exist).
- Primary T4 gate is teacher-forced: streaming KV-cache decisions over the SAVED vLLM ids vs the replay (>= 19/20). Free HF decode is a disclosed
  secondary (`free_decode_agree`, `first_token_divergence`), every 3rd checked item, bounded to saved length + 256 tokens; never the gate.
  vLLM vs HF bf16 greedy decodes diverge at tokens 73-154, so free decode cannot gate.
