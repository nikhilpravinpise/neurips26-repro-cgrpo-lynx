# cgrpo-repro: C-GRPO (arXiv 2611.05591) reproduction runner

One Modal app, `repro_cgrpo.py`, plus a local verdict. Spec: `docs/PLAN.md` s3.1, s4.4, s7;
`docs/08-repro-dossier-cgrpo.md`. Nothing here has been run on Modal or a GPU yet; T1 is the first run.

## Layout
| Path | Role |
|---|---|
| `upstream/` | `AryaFayyazi/CGRPO` at `dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05` (MIT, LICENSE kept, SHA in `UPSTREAM_SHA.txt`), patches applied |
| `patches/01-binary-reward.patch` | removes the 0.1 partial credit; reward set exactly {1, 0, -1} (`assert` in the loop) |
| `patches/02-eval-sampling-t1.patch` | `eval_pareto.py` samples Ave@K at T=1.0, top_p=1.0 (training stays T=0.7, top_p=0.9) |
| `repro_cgrpo.py` | Modal app and CLI (`--stage none` is the $0 dry-run) |
| `cgrpo_protocol.py` | pins, smoke scope, caps, config resolution, startup asserts (pure) |
| `cgrpo_ledger.py`, `cgrpo_runstate.py` | GPU-seconds ledger, attempt marker, metrics, checkpoints (pure) |
| `cgrpo_loops.py` | container-side train and eval loops (call upstream functions) |
| `verdict.py`, `falsify_cgrpo.py` | verdict rule and `--from-saved` probes (local CPU, $0) |
| `requirements.in`, `requirements.lock` | `uv pip compile`, py3.10, linux, cu121 (never hand-edit the lock) |

## Usage
```
python cgrpo-repro/repro_cgrpo.py --stage none            # $0: validate, print plan and projected cost, no Modal calls
python cgrpo-repro/verdict.py --cgrpo-train results/R/train_cgrpo.json \
    --cgrpo-eval results/R/eval_cgrpo.json --g32-eval results/R/eval_g32.json
python cgrpo-repro/falsify_cgrpo.py --from-saved results/R   # $0 probes (E6-C)
```
Modal stages (spend money; need `MODAL_PROFILE`, `--confirm-gpu-cost` and an explicit `--run-id`; use
`modal run --detach` for the training arms):
```
modal run cgrpo-repro/repro_cgrpo.py --stage prefetch    --confirm-gpu-cost --run-id R --workspace W1
modal run --detach cgrpo-repro/repro_cgrpo.py --stage train-cgrpo --confirm-gpu-cost --run-id R
modal run --detach cgrpo-repro/repro_cgrpo.py --stage train-g32   --confirm-gpu-cost --run-id R
modal run cgrpo-repro/repro_cgrpo.py --stage eval-cgrpo  --confirm-gpu-cost --run-id R --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage eval-g32    --confirm-gpu-cost --run-id R --eval-rung a
modal run cgrpo-repro/repro_cgrpo.py --stage all --smoke --confirm-gpu-cost --run-id smoke1   # T5a path
```
Stages: `none | prefetch | train-cgrpo | train-g32 | eval-cgrpo | eval-g32 | eval-base | fetch-cgrpo | fetch-g32 | verdict | all`.
Foreground stages save result JSONs to `--out-dir` (default `results/<run-id>/`). A `--detach` run leaves them only on
the Volume (`runs/<key>/results_train.json`, `eval/<key>/results_eval.json`): run `--stage fetch-cgrpo` / `fetch-g32` under
the profile of the workspace that holds that arm to write `train_<arm>.json` and `eval_<arm>.json` locally. `--stage verdict`
reads `train_cgrpo.json`, `eval_cgrpo.json`, `eval_g32.json` from one directory, so fetch both arms into the same `--out-dir`.

Flags: `--stage --smoke --confirm-gpu-cost --run-id --cap-usd --seed --steps --k-max --ckpt-every` (contract) and
`--recalibrate-every --n-cal --n-eval --eval-rung --eval-shards --resume-enabled --kill-at-step --scale-deviation
--workspace --out-dir`. `--cap-usd` overrides the cap of every GPU stage in that invocation (defaults: C-GRPO
$45, G=32 $40, each eval $18 (re-capped 2026-12-09 from measured costs, user-approved); smoke: $6.50, $1.00, $1.50).

## Gate commands (PLAN s6.3 / s7 budgets; caps sum to at most the budget, tested)
All take `modal run [--detach] cgrpo-repro/repro_cgrpo.py ... --confirm-gpu-cost --run-id <gate id> --workspace W1`.
Use one run id per gate (eval stages must share the run id of their train stage).

- T1 (budget $6.50):
  - `--stage train-cgrpo --smoke --steps 20 --cap-usd 4.00`
  - `--stage eval-cgrpo --smoke --cap-usd 1.25`
  - `--stage eval-base --smoke --cap-usd 1.25`
- T1b (budget $1.00):
  - `--stage train-g32 --smoke --steps 5 --cap-usd 1.00`
- T4-A/T4-B (budget $1.51):
  - `--stage train-cgrpo --smoke --steps 10 --recalibrate-every 4 --ckpt-every 5 --cap-usd 1.51`
- T4-kill (budget $2.00):
  - `--stage train-cgrpo --smoke --steps 10 --recalibrate-every 4 --ckpt-every 5 --kill-at-step 6 --resume-enabled --cap-usd 2.00`
- T5a (budget $1.99):
  - `--stage all --smoke --cap-usd 1.99`

`--stage all --cap-usd X` treats X as the TOTAL for its four GPU stages (30/30/20/20 split); `all --smoke` defaults to steps 2, n_cal 8, n_eval 8 and a $1.99 total. T1 also needs the `--run-id` shared by its three commands.

## Pins and smoke scope
Every s3.1 pin is asserted twice: at config resolution (local, `--stage none` too) and at container start on
the real upstream `TrainConfig`, the conformal `epsilon`/delta bounds, the patched sources and the model
snapshot path. `--steps`, `--k-max`, `--recalibrate-every`, `--n-cal`, `--n-eval` may change only under `--smoke`
(smoke defaults: steps 20, n_cal 40, n_eval 50); `--steps < 300` outside smoke needs `--scale-deviation`
(recorded). Smoke results are never a verdict input. `--kill-at-step N` (smoke only) SIGKILLs the first attempt
after step N for T4-kill.

## Ledger, attempt marker, resume
Per container: `ledger/<run_key>/<container>.json` on the Volume, wall-clock billed from function entry at
H100 $4.29/h + 4 cores x $0.0473 + 32 GiB x $0.008 = $4.7352/h; the run total is the sum over containers;
`vol.commit()` every step; exit at the cap with overshoot at most one step; recalibration is guarded by the
measured first-calibration cost. `modal.Function` has no `retries=` (Modal restarts a preempted input on its own).
A restart finds the marker `attempts/<run_key>.json` still `running`: it resumes from the last 5-step checkpoint
(LoRA, AdamW, thresholds, counters, all RNG states incl. `conformal._RNG`) only with `--resume-enabled` (set it only
after T4-kill passed) and a complete checkpoint, else it writes `INCONCLUSIVE (preempted)` and exits. A finished
run id is refused. On resume `metrics.jsonl` is truncated to the checkpoint step.

## Differences from upstream (read before trusting a number)
- Training and eval use our loops in `cgrpo_loops.py`, mirroring upstream `train()` / `eval_pareto.py` line by line
  and calling upstream functions; reasons: no per-step ledger/commit/resume hooks upstream, and `eval_pareto.py`
  saves no per-item hits (needed for the paired bootstrap). Patches 01 and 02 are still applied to the vendored
  files; the loops share the same reward rule (`cgrpo_reward.py`) and sampling constants and `startup_asserts`
  checks the patched sources agree.
- Not run: in-loop eval (upstream `eval_every=50`); the final eval stage is the measurement. Recorded as `in_loop_eval: false`.
- G=32 arm: no conformal calibration (upstream baseline calibrates only for its own eval) and the shared reward
  (with the -1 degenerate rule); upstream's baseline reward has no -1 rule.
- Eval: items in a fixed seed-0 order (`load_gsm8k_splits` seed 0), same for every arm; sampling seeded per batch; items
  keyed by sha1(question) and GSM8K test index. Ladder: rung a Ave@32 + greedy on 1,319, b Ave@32 on 400, c greedy only.
- k-bar uses the GENERATED count (2, or k_max for a hard prompt); consumed `k_used` is logged and reported as secondary.
- Upstream's `sample_every` block also draws from `conformal._RNG` (tie-breaking); our loop omits it, so the conformal RNG
  stream (and trajectories) differ from upstream at the same seed.
- DISCLOSED DEVIATION, final recalibration skipped: upstream recalibrates after every `recalibrate_every` steps including
  the last (step 300). Nothing consumes the step-300 qhats (no further training, eval does not use them), so we skip it
  (saves about $1 of the tight $20 cap). Recorded as `final_recalibration: false` in the protocol record and in
  `results_train.json`. Recalibrations at steps 50..250 are unchanged.
- DISCLOSED DEVIATION, calibration generation batch: `--calib-batch-size` (default 16 prompts, allowed 4..32) is used ONLY
  for the generation inside `calibrate_conformal` (via `dataclasses.replace(cfg, batch_size=...)`; upstream files are not
  edited and nothing else in calibration reads `batch_size`). Training batch_size stays at the pinned 4. Statistically
  equivalent to calibrating at batch 4 (same prompts, same temperature/top_p, same scoring) but different RNG draws, and
  slightly different bf16 numerics from different padding. Reason: calibration dominated the GPU bill (about 34 s per
  4-prompt batch at k_max=32, about 1,700 s per n_cal=200 calibration at batch 4). `generate_n` samples at most 8
  sequences per prompt per `generate()` call (`_SAMPLE_CHUNK`), so a calibration batch of B prompts issues k_max/8 calls
  of B*8 sequences (not B*32); left padding and the attention mask come from the tokenizer, and HF groups
  `num_return_sequences` per prompt, so any B is handled correctly. Estimated peak memory on Qwen2.5-7B bf16
  (KV 56 KiB per token; `cgrpo_protocol.calib_peak_gib`): B=16 is about 24 GiB, B=32 about 34 GiB, and even the 512
  sequence reading (16 x 32 with no chunking) is about 55 GiB, all below 80 GiB; a test asserts at most 85 percent for
  every allowed B. Recorded as `calib_batch_size` in the protocol record and every results JSON.
- Truncation (report only): each eval item records `greedy_trunc` and `n_trunc_sampled` (of `n_sampled`), and the
  eval JSON carries `trunc_rate_sampled` and `trunc_rate_greedy`; `verdict.py` prints them and stores them under
  `truncation`, but the decision rule ignores them. A completion counts as truncated when its re-tokenised text has
  at least `max_new_tokens` (256) tokens: `generate_n` returns text only (EOS is stripped), so this is a proxy computed
  with no extra generation call and no RNG draw.
- Preemption: only ordinary exceptions mark a run FAILED; any other termination leaves the marker `running` so the Modal
  restart takes the resume / `INCONCLUSIVE (preempted)` path. The dataset cache is copied off the Volume at start because
  open memory-mapped files can make `Volume.commit()` fail; the first commit happens right after the model load.
- Trackio is best-effort; `metrics.jsonl` is the source of truth.

## Tests
`pytest tests -q` and `ruff check cgrpo-repro tests` (ruff 0.9.3; `cgrpo-repro/ruff.toml` excludes `upstream/`).
`git apply -R --check` proves the patches match the vendored tree. Upstream files keep their original bytes
(`.gitattributes`), including a few em dashes; our own files contain none.

`tests/test_cgrpo_cpu_smoke.py` (marked `slow`, skipped unless `--runslow`) is the $0 CPU end-to-end smoke of
`cgrpo_loops.py` through the same stage entry points the Modal functions call (`run_train_stage`, `run_eval_shard_stage`,
`run_merge_stage`), against a temp dir standing in for the Volume and a tiny random-weight Qwen2 model with the real
tokenizer and GSM8K. It needs a separate venv with CPU wheels (`.venv-cpu`, gitignored: `torch==2.5.1` from the PyTorch CPU
index plus the pinned `transformers`, `peft`, `datasets`, `accelerate`, `safetensors`, `pyarrow` from `requirements.lock`) and
network once. Run: `.venv-cpu/Scripts/python -m pytest tests/test_cgrpo_cpu_smoke.py --runslow -q` (about 7 minutes). The
worker substitutes only a hash-based answer verifier (a random model is never correct), short generation lengths, and pins
the model to the CPU (no GPU, so `device_map="auto"` would choose `meta`); everything else is the real code path.
