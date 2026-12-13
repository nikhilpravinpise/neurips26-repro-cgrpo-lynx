# cgrpo-repro STATUS (resume notes)

Nothing here has run on Modal or a GPU. `cgrpo_loops.py` HAS now run end to end on CPU (tiny model, see below).
Acceptance: `pytest tests -q` (default skips the slow smoke), `ruff check cgrpo-repro tests` (clean),
`python cgrpo-repro/repro_cgrpo.py --stage none` (exit 0, offline).

## Calibration batch (disclosed deviation)
`--calib-batch-size` (default 16, 4..32) is passed to `calibrate_conformal` only through a replaced cfg; training stays at
batch 4. Recorded as `calib_batch_size`; README lists it. The CPU smoke runs it at 8 and spies the cfg batch size.

## CPU smoke (tests/test_cgrpo_cpu_smoke.py, `--runslow`, uses gitignored `.venv-cpu`)
Ran: 4-step C-GRPO train (ckpt at 2, recalibration at 2 only), kill after step 3 + resume (metrics, thresholds,
counters and final LoRA bit-exact vs the uninterrupted run; ledger continues across two containers), 2-step G=32-style
train, 4-item eval for cgrpo/g32/base (per-item Ave@k + greedy), verdict.py refusal and the internal rule.
Bugs found and fixed in real code: `eval_shard` divided by `run.eval_shards` (default 0, would have crashed the first
real eval) - now `P.eval_shards_for`; `verdict.py` smoke refusal was a traceback - now a clean exit 2; `torch.load`
now `weights_only=True` for lora/opt; CUDA assumptions factored into `pick_device()` (CPU only if `ALLOW_CPU`, set by
tests); stage bodies moved from Modal functions to `run_train_stage` / `run_eval_shard_stage` / `run_merge_stage`
(the Modal functions are thin wrappers, behaviour unchanged). Final step-300 recalibration skipped
(`final_recalibration: false`, README disclosed deviation).

## Done
- Upstream vendored at dd4af76 (`upstream/`), patches 01 (binary reward) and 02 (eval T=1.0, top_p=1.0) applied.
- `repro_cgrpo.py` (Modal app, CLI, dry-run, refusals), `cgrpo_protocol.py`, `cgrpo_ledger.py`, `cgrpo_runstate.py`,
  `cgrpo_reward.py`, `cgrpo_loops.py`, `verdict.py`, `falsify_cgrpo.py`, `requirements.in` + `requirements.lock`,
  `README.md`, `tests/` (verdict, ledger, protocol, cli, slow CPU smoke).

## Next (needs real runs, owner approval)
- Gate commands with caps are in README (data in `GATES`, tested to fit s7 budgets); fetch stages pull detached results.
- `--stage prefetch`, then T1 smoke: first GPU execution of `cgrpo_loops.py`; expect small fixes there.
- Unverified until run: HF offline dataset cache lookup (`load_dataset` without revision under HF_DATASETS_OFFLINE),
  Trackio API shape, that a SIGKILL (`--kill-at-step`) is restarted on the same input by Modal, `cpu`/`memory`
  tuple billing, PEFT state-dict resume bit-exactness (T4).

## Open questions
- G=32 arm uses the shared reward (with -1 degenerate); upstream baseline has no -1 rule. Confirm.
- In-loop eval not run (upstream eval_every=50); G=32 arm skips calibration. Confirm.
- `--confirm-gpu-cost` is also required for `prefetch` (CPU spend). Confirm.
- Root-level pytest/ruff config not created (per-folder `cgrpo-repro/ruff.toml`); orchestrator may unify.
