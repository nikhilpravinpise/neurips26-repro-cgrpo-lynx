"""Worker for the local CPU smoke of cgrpo_loops.py (used by test_cgrpo_cpu_smoke.py, never by Modal).

    python cgrpo_smoke_worker.py '<json>'   with keys: root, stage, arm, run (RunConfig dict), shard, ave_k, g32_n

Runs the SAME stage entry points the Modal functions call (cgrpo_loops.run_*_stage) against a temp dir
standing in for the Volume. Only the model-quality-dependent pieces are replaced:
  - verifier.verify_answer / canonicalize_answer return hash-derived values so that a random-weight model
    yields mixed rewards and mixed answers (a random model is never correct);
  - small sampling constants (EVAL_AVE_K, BASELINE_N_ROLLOUTS) to fit a CPU.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CG = HERE.parent / "cgrpo-repro"
for p in (str(CG),):
    if p not in sys.path:
        sys.path.insert(0, p)


def _h(text: str) -> int:
    return hashlib.md5(text.encode("utf-8")).digest()[0]


def patch_upstream(ave_k: int, g32_n: int, max_new: int) -> None:
    import cgrpo_loops as CL
    import cgrpo_protocol as P

    CL.ALLOW_CPU = True
    CL.UPSTREAM_DIR = str(CG / "upstream")
    P.EVAL_AVE_K = ave_k
    P.TRAINCONFIG_PINS["max_new_tokens"] = max_new  # CPU: a random model never emits EOS
    P.EVAL_MAX_NEW_TOKENS = max_new
    P.BASELINE_N_ROLLOUTS = g32_n
    if CL.UPSTREAM_DIR not in sys.path:
        sys.path.insert(0, CL.UPSTREAM_DIR)
    import transformers

    # build_models picks the single-GPU "shared reference" path (device_map="auto" + per-GPU max_memory).
    # With no GPU that maps everything to the meta device, so pin the whole model to the CPU instead.
    # LoRA wrapping, gradient checkpointing and adapter-off reference all remain the real code.
    _orig = transformers.AutoModelForCausalLM.from_pretrained.__func__

    def _cpu_from_pretrained(cls, *a, **kw):
        if kw.get("device_map") == "auto":
            kw["device_map"] = {"": "cpu"}
            kw.pop("max_memory", None)
        return _orig(cls, *a, **kw)

    transformers.AutoModelForCausalLM.from_pretrained = classmethod(_cpu_from_pretrained)
    # Observe (without changing) the cfg that cgrpo_loops hands to calibrate_conformal. Upstream must be
    # imported only after setup_env (model_registry reads CGRPO_MODEL_ROOT at import), so hook import_upstream.
    _orig_import = CL.import_upstream

    def _import_with_spy():
        up = _orig_import()
        _orig_cal = up.up_train.calibrate_conformal

        def _spy_cal(cfg, *a, **kw):
            print(f"[spy] calibrate_conformal batch_size={cfg.batch_size}", flush=True)
            return _orig_cal(cfg, *a, **kw)

        up.up_train.calibrate_conformal = _spy_cal
        return up

    CL.import_upstream = _import_with_spy
    import verifier

    verifier.verify_answer = lambda pred, gold, ds: _h(pred) % 2
    verifier.canonicalize_answer = lambda text, ds: "A" if _h(text) % 2 else "B"


def main(argv) -> int:
    cfg = json.loads(argv[1])
    patch_upstream(cfg.get("ave_k", 4), cfg.get("g32_n", 4), cfg.get("max_new", 16))
    import cgrpo_loops as CL
    import cgrpo_protocol as P

    run_d = dict(cfg["run"])
    run_d["k_values"] = tuple(run_d["k_values"])
    run = P.RunConfig(**run_d)
    root = Path(cfg["root"])
    info = {"repo_commit": "test", "repo_dirty": False, "lock_sha256": "x", "patches_sha256": {}}
    if cfg["stage"] == "train":
        res = CL.run_train_stage(run, cfg["arm"], root, lambda: None, "input-1", info)
    elif cfg["stage"] == "eval":
        res = CL.run_eval_shard_stage(run, cfg["arm"], cfg.get("shard", 0), root, lambda: None)
        merged = CL.run_merge_stage(run, cfg["arm"], root, lambda: None, info)
        res = {"shard": res, "merged_status": merged["status"]}
    else:
        raise SystemExit("unknown stage")
    print("WORKER_RESULT " + json.dumps({k: v for k, v in res.items() if k != "train_metrics"}, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
