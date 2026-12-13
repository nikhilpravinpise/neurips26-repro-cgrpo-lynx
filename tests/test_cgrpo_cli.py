"""CLI contract (PLAN s4.4), $0 dry-run with zero network, refusals, eval merge, falsify probes (T7)."""
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import cgrpo_loops as CL
import cgrpo_protocol as P
import cgrpo_runstate as RS
import falsify_cgrpo as F
import repro_cgrpo as RC

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "cgrpo-repro" / "repro_cgrpo.py"

# Runs the script with every network primitive made fatal and no Modal credentials: proves the
# dry-run and the refusals make zero Modal API calls.
_WRAPPER = """
import runpy, sys
def hook(event, args):
    if event.startswith("socket.") and event in (
            "socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.bind", "socket.sendto"):
        raise RuntimeError("NETWORK CALL ATTEMPTED: " + event)
sys.addaudithook(hook)
sys.argv = ["repro_cgrpo.py"] + sys.argv[2:]
runpy.run_path(sys.argv[0] if False else {script!r}, run_name="__main__")
"""


def _run(args, tmp_path):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("MODAL_") and k not in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN")}
    env["MODAL_CONFIG_PATH"] = str(tmp_path / "no-modal.toml")
    env["HOME"] = env["USERPROFILE"] = str(tmp_path)
    code = _WRAPPER.format(script=str(SCRIPT))
    return subprocess.run([sys.executable, "-c", code, "x"] + args, cwd=tmp_path, env=env,
                          capture_output=True, text=True, timeout=120)


def test_contract_flags_exist_in_parser():
    opts = {o for a in RC.build_parser()._actions for o in a.option_strings}
    for flag in RC.CONTRACT_FLAGS + RC.EXTRA_FLAGS:
        assert flag in opts, flag


def test_contract_params_exist_on_modal_entrypoint():
    params = set(inspect.signature(RC._main).parameters)
    for flag in RC.CONTRACT_FLAGS + RC.EXTRA_FLAGS:
        assert flag.lstrip("-").replace("-", "_") in params, flag
    assert RC.main is not None  # registered with app.local_entrypoint()


def test_stage_names_cover_contract():
    for s in ("none", "prefetch", "all", "train-cgrpo", "train-g32", "eval-cgrpo", "eval-g32"):
        assert s in P.STAGES
    assert set(P.GPU_STAGES) <= set(P.CONFIRM_STAGES) and "prefetch" in P.CONFIRM_STAGES


def test_gpu_function_pins():
    assert RC._GPU_KW["gpu"] == "H100!"
    assert RC._GPU_KW["cpu"] == (4, 4) and RC._GPU_KW["memory"] == (32768, 32768)


def test_stage_none_runs_offline_with_no_network_and_no_modal_auth(tmp_path):
    r = _run(["--stage", "none"], tmp_path)
    assert r.returncode == 0, r.stderr + r.stdout
    assert "no Modal calls were made" in r.stdout
    assert "$4.7352/h" in r.stdout and "cap $45.00" in r.stdout and "cap $40.00" in r.stdout


def test_stage_none_smoke_prints_scoped_overrides(tmp_path):
    r = _run(["--stage", "none", "--smoke", "--steps", "10", "--recalibrate-every", "4"], tmp_path)
    assert r.returncode == 0, r.stderr
    assert "SMOKE overrides" in r.stdout and "steps=10" in r.stdout


def test_calib_batch_size_flag(tmp_path):
    r = _run(["--stage", "none"], tmp_path)
    assert "calibration generation batch: 16 prompts per call" in r.stdout
    r = _run(["--stage", "none", "--calib-batch-size", "8"], tmp_path)
    assert r.returncode == 0 and "calibration generation batch: 8 prompts per call" in r.stdout
    assert "training batch_size 4" in r.stdout
    for bad in ("3", "33"):
        r = _run(["--stage", "none", "--calib-batch-size", bad], tmp_path)
        assert r.returncode != 0 and "--calib-batch-size must be in 4..32" in (r.stderr + r.stdout)


@pytest.mark.parametrize("stage", ["prefetch", "train-cgrpo", "train-g32", "eval-cgrpo", "eval-g32", "eval-base", "fetch-cgrpo", "fetch-g32", "all"])
def test_modal_stages_refused_without_confirm_flag(stage, tmp_path):
    r = _run(["--stage", stage, "--run-id", "r1"], tmp_path)
    assert r.returncode == 2
    assert "--confirm-gpu-cost" in r.stderr and "refusing" in r.stderr


def test_refusal_precedes_other_validation(tmp_path):
    # even a run with no run id and a pinned-value override reports the confirmation refusal first
    r = _run(["--stage", "train-cgrpo", "--steps", "5"], tmp_path)
    assert r.returncode == 2 and "--confirm-gpu-cost" in r.stderr


def test_pinned_override_refused_offline(tmp_path):
    r = _run(["--stage", "none", "--steps", "20"], tmp_path)
    assert r.returncode == 2 and "pinned" in r.stderr


def test_in_process_refusals_raise_before_any_modal_object_is_used():
    for stage in ("prefetch", "train-cgrpo", "eval-g32", "all"):
        with pytest.raises(P.ProtocolError, match="confirm-gpu-cost"):
            P.build_run_config(stage=stage, run_id="r")


def test_direct_python_refuses_to_launch_modal_stage_even_when_confirmed(monkeypatch, capsys):
    # Validation-only check: with the confirm flag the direct-python entry still launches nothing.
    called = []
    monkeypatch.setattr(RC, "run_stages", lambda run: called.append(run))
    rc = RC.cli(["--stage", "train-cgrpo", "--confirm-gpu-cost", "--run-id", "r"])
    assert rc == 2 and not called
    assert "modal run" in capsys.readouterr().err


def test_plan_text_mentions_no_calls_and_caps():
    txt = RC.plan_text(P.build_run_config())
    assert "~$17.99" in txt and "~$55.40" in txt and "$0 stage" in txt


# --- eval merge, item ids, rungs -----------------------------------------------------------
def test_rung_item_counts():
    assert CL.rung_ave_items("a", 1319) == 1319
    assert CL.rung_ave_items("b", 1319) == 400
    assert CL.rung_ave_items("b", 50) == 50
    assert CL.rung_ave_items("c", 1319) == 0


def test_make_item_id_unique_per_position():
    assert CL.make_item_id(3, "same question") != CL.make_item_id(4, "same question")
    assert CL.make_item_id(3, "q") == CL.make_item_id(3, "q")


def test_item_id_is_stable():
    assert CL.item_id_for("q") == CL.item_id_for("q") and CL.item_id_for("q") != CL.item_id_for("r")
    assert len(CL.item_id_for("q")) == 12


def _write_shard(root, key, shard, rows):
    for r in rows:
        RS.append_metric(root / "eval" / key / f"items_shard{shard}.jsonl", r)


def _row(pos, ave):
    return {"pos": pos, "item_id": f"i{pos}", "test_index": pos, "greedy": pos % 2, "greedy_text": "t",
            "ave": ave, "ave_correct": None, "samples": None, "gold": "1"}


def test_merge_eval_complete_and_partial(tmp_path):
    run = P.build_run_config(smoke=True, n_eval=4, eval_rung="a")
    _write_shard(tmp_path, "k", 0, [_row(0, 0.5), _row(2, 1.0)])
    _write_shard(tmp_path, "k", 1, [_row(1, 0.0)])
    res = CL.merge_eval(run, "cgrpo", "k", tmp_path)
    assert res["status"] == "PARTIAL" and res["n_items"] == 3
    _write_shard(tmp_path, "k", 1, [_row(3, 0.25)])
    res = CL.merge_eval(run, "cgrpo", "k", tmp_path)
    assert res["status"] == "complete" and res["ave32_mean"] == pytest.approx((0.5 + 1 + 0 + 0.25) / 4)
    assert [i["pos"] for i in res["items"]] == [0, 1, 2, 3]
    assert (tmp_path / "eval" / "k" / "outputs.jsonl").is_file()


def test_merge_eval_rung_c_needs_no_ave(tmp_path):
    run = P.build_run_config(smoke=True, n_eval=2, eval_rung="c")
    _write_shard(tmp_path, "k", 0, [_row(0, None), _row(1, None)])
    assert CL.merge_eval(run, "g32", "k", tmp_path)["status"] == "complete"


# --- falsify probes -------------------------------------------------------------------------
def _saved_dir(tmp_path, hard=0.9, n_items=60):
    import numpy as np

    rs = np.random.RandomState(0)
    tm = []
    for s in range(1, 301):
        h = (rs.rand(4) < hard).astype(int)
        tm.append({"step": s, "k_generated": [32 if x else 2 for x in h], "k_consumed": [8 if x else 2 for x in h],
                   "hard_rate": float(h.mean()), "avg_reward": 0.5})

    def ev(seed):
        r = np.random.RandomState(seed)
        return {"status": "complete", "smoke": False,
                "items": [{"item_id": f"i{i}", "pos": i, "greedy": int(r.rand() < 0.6),
                           "ave": float(r.binomial(32, 0.6) / 32)} for i in range(n_items)]}

    d = tmp_path / "saved"
    d.mkdir()
    (d / "train_cgrpo.json").write_text(json.dumps({"smoke": False, "train_metrics": tm}))
    (d / "eval_cgrpo.json").write_text(json.dumps(ev(1)))
    (d / "eval_g32.json").write_text(json.dumps(ev(2)))
    return d


def test_falsify_from_saved_reports_failed_clause(tmp_path):
    d = _saved_dir(tmp_path, hard=0.9)
    rep = F.run_probes(d, b=200)
    assert rep["verdict"] == "FALSIFIED"
    assert rep["clauses"]["failed_clause"] == "cost"
    assert len(rep["k_trajectory"]) == 6 and rep["k_trajectory"][0]["steps"] == [1, 50]
    assert set(rep["metric_sensitivity_D_pp"]) == {"ave", "greedy"}
    g = rep["greedy_item_agreement"]
    assert g["both_correct"] + g["only_cgrpo_correct"] + g["only_g32_correct"] + g["both_wrong"] == g["n_items"]


def test_falsify_cli_and_smoke_refusal(tmp_path, capsys):
    d = _saved_dir(tmp_path, hard=0.1)
    assert F.main(["--from-saved", str(d), "--bootstrap", "100", "--out", str(tmp_path / "p.json")]) == 0
    assert (tmp_path / "p.json").is_file()
    bad = json.loads((d / "eval_g32.json").read_text())
    bad["smoke"] = True
    (d / "eval_g32.json").write_text(json.dumps(bad))
    with pytest.raises(Exception, match="smoke"):
        F.run_probes(d, b=50)


class _FakeTok:
    def __call__(self, text, add_special_tokens=False):
        return type("E", (), {"input_ids": text.split()})()


def test_truncation_counting_from_text_only():
    tok = _FakeTok()
    assert CL.is_truncated(tok, "a b c d", 4) and not CL.is_truncated(tok, "a b c", 4)
    items = [
        {"n_sampled": 4, "n_trunc_sampled": 1, "greedy_trunc": True},
        {"n_sampled": 4, "n_trunc_sampled": 3, "greedy_trunc": False},
        {"n_sampled": None, "n_trunc_sampled": None, "greedy_trunc": False},  # greedy-only item
    ]
    r = CL.trunc_rates(items)
    assert r == {"trunc_rate_sampled": 0.5, "trunc_rate_greedy": pytest.approx(1 / 3)}
    assert CL.trunc_rates([{}]) == {"trunc_rate_sampled": None, "trunc_rate_greedy": None}


def test_merge_eval_carries_truncation_fields(tmp_path):
    run = P.build_run_config(stage="eval-cgrpo", smoke=True, confirm_gpu_cost=True, run_id="t", n_eval=2)
    d = tmp_path / "eval" / "t-eval-cgrpo"
    d.mkdir(parents=True)
    rows = [{"pos": i, "item_id": f"i{i}", "test_index": i, "greedy": 1, "ave": 0.5, "greedy_trunc": i == 0,
             "n_trunc_sampled": i, "n_sampled": 4} for i in range(2)]
    (d / "items_shard0.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    out = CL.merge_eval(run, "cgrpo", "t-eval-cgrpo", tmp_path)
    assert out["trunc_rate_sampled"] == 0.125 and out["trunc_rate_greedy"] == 0.5
    assert out["items"][1]["n_trunc_sampled"] == 1 and out["items"][0]["greedy_trunc"] is True
