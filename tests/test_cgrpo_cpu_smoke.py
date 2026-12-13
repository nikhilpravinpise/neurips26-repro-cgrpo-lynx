"""CPU end-to-end smoke of the container-side loops (cgrpo_loops.py). Slow: run with --runslow.

Runs the same stage entry points the Modal functions call (cgrpo_loops.run_train_stage,
run_eval_shard_stage, run_merge_stage) in subprocesses, with a temp dir as the Volume stand-in and a
tiny random-weight Qwen2 model (real Qwen2.5 tokenizer, real GSM8K). Needs torch, peft, transformers
and datasets (the gitignored .venv-cpu) and network access once, to fetch the tokenizer and GSM8K.

    .venv-cpu/Scripts/python -m pytest tests/test_cgrpo_cpu_smoke.py --runslow -q

What it proves (see cgrpo-repro/STATUS.md): (a) 4-step C-GRPO train with a checkpoint at step 2 and the
final-step recalibration skipped, (b) a simulated kill after step 3 and a resume that reproduces the
uninterrupted run bit-exactly (metrics, thresholds, counters, final LoRA) with a continuing ledger,
(c) a 2-step G=32-style train, (d) eval on 4 GSM8K items with per-item Ave@k and greedy hits,
(e) verdict.py refuses smoke input and the internal rule runs on the outputs.
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

for _mod in ("torch", "peft", "transformers", "datasets", "safetensors"):
    pytest.importorskip(_mod)

import torch  # noqa: E402
from safetensors.torch import load_file  # noqa: E402

import cgrpo_ledger as L  # noqa: E402
import cgrpo_protocol as P  # noqa: E402
import verdict as V  # noqa: E402

HERE = Path(__file__).resolve().parent
WORKER = HERE / "cgrpo_smoke_worker.py"
N_EVAL = 4
STEPS = 4
CALIB_BS = 8  # calibration batch differs from the pinned training batch_size 4


def _run_cfg(stage: str, run_id: str, **kw) -> P.RunConfig:
    base = dict(stage=stage, smoke=True, confirm_gpu_cost=True, run_id=run_id, steps=STEPS, k_max=4,
                ckpt_every=2, recalibrate_every=2, n_cal=8, n_eval=N_EVAL, resume_enabled=True,
                calib_batch_size=CALIB_BS)
    base.update(kw)
    return P.build_run_config(**base)


def _worker(root: Path, stage: str, arm: str, run: P.RunConfig, timeout: int = 1200):
    cfg = {"root": str(root), "stage": stage, "arm": arm, "run": run.as_dict()}
    return subprocess.run(
        [sys.executable, str(WORKER), json.dumps(cfg)], capture_output=True, text=True, timeout=timeout,
        env={**__import__("os").environ, "PYTHONUTF8": "1"}, encoding="utf-8", errors="replace",
    )


def _metrics(root: Path, key: str):
    f = root / "runs" / key / "metrics.jsonl"
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]


def _stable(m: dict) -> dict:
    return {k: v for k, v in m.items() if k not in ("step_seconds", "ledger_usd")}


@pytest.fixture(scope="module")
def vol(tmp_path_factory) -> Path:
    sys.path.insert(0, str(HERE))
    import cgrpo_tiny

    root = tmp_path_factory.mktemp("volume")
    try:
        cgrpo_tiny.make_tiny_volume(root)
    except Exception as exc:  # no network for tokenizer / GSM8K
        pytest.skip(f"cannot build the tiny volume: {exc!r}")
    return root


def test_cpu_smoke_end_to_end(vol: Path):
    # (a) reference: uninterrupted C-GRPO train, checkpoint at step 2, recalibration at 2 only.
    ref_run = _run_cfg("train-cgrpo", "ref")
    p = _worker(vol, "train", "cgrpo", ref_run)
    assert p.returncode == 0, p.stderr[-3000:]
    ref_key = "ref-train-cgrpo"
    res = json.loads((vol / "runs" / ref_key / "results_train.json").read_text(encoding="utf-8"))
    assert res["status"] == "complete" and res["steps_done"] == STEPS
    assert res["final_recalibration"] is False and res["protocol"]["final_recalibration"] is False
    assert p.stdout.count("[recalibration] step") == 1, "step 2 recalibrates; the final step must not"
    assert "[recalibration] step 4" not in p.stdout
    assert p.stdout.count(f"[spy] calibrate_conformal batch_size={CALIB_BS}") == 2  # initial + step 2
    assert res["protocol"]["calib_batch_size"] == CALIB_BS
    assert res["protocol"]["trainconfig"]["batch_size"] == 4, "training batch_size stays pinned"
    ref_metrics = _metrics(vol, ref_key)
    assert [m["step"] for m in ref_metrics] == list(range(1, STEPS + 1))
    assert all(m["k_generated_mean"] >= 2 for m in ref_metrics)

    # (b) kill after step 3 (checkpoint exists at step 2 only), then resume in a fresh process.
    kill_run = _run_cfg("train-cgrpo", "kil", kill_at_step=3)
    key = "kil-train-cgrpo"
    p1 = _worker(vol, "train", "cgrpo", kill_run)
    assert p1.returncode != 0 and "[T4-kill hook]" in p1.stdout
    assert not (vol / "runs" / key / "results_train.json").exists()
    assert (vol / "ckpt" / key / "step_000002" / "COMPLETE").is_file()
    assert json.loads((vol / "attempts" / f"{key}.json").read_text())["status"] == "running"
    killed_usd = L.sum_ledger_dir(vol / "ledger" / key)
    assert killed_usd > 0

    p2 = _worker(vol, "train", "cgrpo", kill_run)
    assert p2.returncode == 0, p2.stderr[-3000:]
    assert "[resume] restored step 2" in p2.stdout
    rec = json.loads((vol / "runs" / key / "results_train.json").read_text(encoding="utf-8"))
    assert rec["attempt_decision"] == "resume" and rec["attempts"] == 2 and rec["status"] == "complete"
    assert [_stable(m) for m in _metrics(vol, key)] == [_stable(m) for m in ref_metrics], \
        "resumed run must reproduce the uninterrupted run (loss, KL, thresholds, k counters, rewards)"
    assert rec["final_qhats"] == res["final_qhats"] and rec["final_delta"] == res["final_delta"]
    a = load_file(str(vol / "runs" / ref_key / "adapter" / "adapter_model.safetensors"))
    b = load_file(str(vol / "runs" / key / "adapter" / "adapter_model.safetensors"))
    assert a.keys() == b.keys() and all(torch.equal(a[k], b[k]) for k in a), "LoRA must restore bit-exact"
    files = list((vol / "ledger" / key).glob("*.json"))
    assert len(files) == 2, "one ledger file per container"
    total = L.sum_ledger_dir(vol / "ledger" / key)
    assert total > killed_usd and rec["ledger_usd"] == pytest.approx(total, abs=0.01)  # total_usd adds live elapsed

    # (c) G=32-style baseline, small G, 2 steps.
    g_run = _run_cfg("train-g32", "ref", steps=2)
    pg = _worker(vol, "train", "g32", g_run)
    assert pg.returncode == 0, pg.stderr[-3000:]
    g = json.loads((vol / "runs" / "ref-train-g32" / "results_train.json").read_text(encoding="utf-8"))
    assert g["status"] == "complete" and g["steps_done"] == 2
    assert all(m["k_generated"] == [4] * 4 for m in _metrics(vol, "ref-train-g32"))

    # (d) eval 4 GSM8K items: per-item Ave@k and greedy for C-GRPO, G=32 and base.
    evals = {}
    for arm in ("cgrpo", "g32", "base"):
        pe = _worker(vol, "eval", arm, _run_cfg(f"eval-{arm}", "ref"))
        assert pe.returncode == 0, pe.stderr[-3000:]
        ev = json.loads((vol / "eval" / f"ref-eval-{arm}" / "results_eval.json").read_text(encoding="utf-8"))
        assert ev["status"] == "complete" and ev["n_items"] == N_EVAL and ev["n_ave_items"] == N_EVAL
        full = {}
        for line in (vol / "eval" / f"ref-eval-{arm}" / "outputs.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            full[row["item_id"]] = row
        for it in ev["items"]:
            assert it["greedy"] in (0, 1) and 0.0 <= it["ave"] <= 1.0
            assert isinstance(it["greedy_trunc"], bool) and it["n_sampled"] == 4
            assert 0 <= it["n_trunc_sampled"] <= 4
            ac = full[it["item_id"]]["ave_correct"]
            assert len(ac) == 4 and it["ave"] == pytest.approx(sum(ac) / 4)
        assert 0.0 <= ev["trunc_rate_sampled"] <= 1.0 and 0.0 <= ev["trunc_rate_greedy"] <= 1.0
        assert ev["trunc_rate_sampled"] == pytest.approx(
            sum(i["n_trunc_sampled"] for i in ev["items"]) / (4 * N_EVAL))
        evals[arm] = ev
    ids = [[it["item_id"] for it in evals[a]["items"]] for a in evals]
    assert ids[0] == ids[1] == ids[2] and len(set(ids[0])) == N_EVAL

    # (e) verdict.py refuses smoke results; the internal rule still computes on the same outputs.
    paths = {}
    for name, obj in (("t", res), ("c", evals["cgrpo"]), ("g", evals["g32"])):
        paths[name] = vol / f"{name}.json"
        paths[name].write_text(json.dumps(obj), encoding="utf-8")
    rc = V.main(["--cgrpo-train", str(paths["t"]), "--cgrpo-eval", str(paths["c"]), "--g32-eval", str(paths["g"])])
    assert rc == 2
    ec, eg = copy.deepcopy(evals["cgrpo"]), copy.deepcopy(evals["g32"])
    ec["smoke"] = eg["smoke"] = False
    tm = (ref_metrics * 13)[:50]
    for i, m in enumerate(tm):
        tm[i] = {**m, "step": 251 + i}
    out1 = V.compute_verdict(tm, ec, eg, b=300, seed=0)
    out2 = V.compute_verdict(tm, ec, eg, b=300, seed=0)
    assert out1 == out2
    assert out1["primary"]["verdict"] in (V.VERIFIED, V.FALSIFIED, V.INCONCLUSIVE)
    assert 2 <= out1["primary"]["k"]["k_bar"] <= 4
