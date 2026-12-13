import json
import subprocess
import sys
from pathlib import Path

import pytest
import repro_lynx as R

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "lynx-repro" / "repro_lynx.py"

PLAN_FLAGS = [
    "--stage", "--smoke", "--confirm-gpu-cost", "--run-id", "--cap-usd", "--seed", "--subset", "--c",
    "--events-per-rollout", "--eval-policy", "--shards", "--verify-replay",
]  # fmt: skip


def test_all_plan_flags_exist_and_stage_choices():
    help_text = R.build_parser().format_help()
    for flag in PLAN_FLAGS:
        assert flag in help_text, flag
    stage_action = next(a for a in R.build_parser()._actions if a.dest == "stage")
    assert set(stage_action.choices) == {
        "none", "prefetch", "build-math", "train-calib-eval", "deer-eval", "deer-eval-cm", "cot-eval", "all",
        "verify-replay",  # extension beyond PLAN s4.4: T4-L runs the online check alone against an earlier run (--source-run)
    }  # fmt: skip
    sub = next(a for a in R.build_parser()._actions if a.dest == "subset")
    assert set(sub.choices) == {"minimal", "full-rest"}


def test_defaults():
    a = R.build_parser().parse_args([])
    assert a.stage == "none" and a.seed == 0 and a.subset == "minimal"
    assert a.c == [0.97, 0.95, 0.90, 0.80, 0.70]
    assert a.events_per_rollout == 25 and a.shards == 1
    assert not a.confirm_gpu_cost and not a.smoke and not a.verify_replay


def test_cap_defaults_by_scale():
    p = R.build_parser()
    assert R.effective_cap(p.parse_args(["--smoke"])) == 3.50
    assert R.effective_cap(p.parse_args([])) == 40.00
    assert R.effective_cap(p.parse_args(["--subset", "full-rest"])) == 59.00
    assert R.effective_cap(p.parse_args(["--cap-usd", "7"])) == 7.0


def test_all_chain_and_verify_replay_added():
    p = R.build_parser()
    assert R.stage_list(p.parse_args(["--stage", "all"])) == [
        "prefetch", "build-math", "cot-eval", "deer-eval-cm", "deer-eval", "train-calib-eval",
    ]  # fmt: skip
    assert R.stage_list(p.parse_args(["--stage", "train-calib-eval", "--verify-replay"]))[-1] == "verify-replay"


@pytest.mark.parametrize(
    "argv", [["--c", "1.2"], ["--c", "0"], ["--shards", "0"], ["--cap-usd", "-1"], ["--events-per-rollout", "0"]]
)
def test_invalid_values_exit(argv):
    with pytest.raises(SystemExit):
        R.validate(R.build_parser().parse_args(argv))


def test_gpu_stage_without_confirmation_refuses_before_importing_modal(capsys):
    sys.modules.pop("modal_app", None)
    assert R.main(["--stage", "build-math"]) == R.EXIT_USAGE
    assert "modal_app" not in sys.modules
    assert "--confirm-gpu-cost" in capsys.readouterr().err


def test_stage_none_runs_offline_in_a_subprocess_without_modal_and_without_network():
    code = f"""
import json, socket, sys
def _blocked(*a, **k):
    raise RuntimeError("network access attempted")
socket.socket.connect = _blocked
socket.create_connection = _blocked
socket.getaddrinfo = _blocked
sys.argv = ["repro_lynx.py", "--stage", "none"]
sys.path.insert(0, {str(SCRIPT.parent)!r})
import repro_lynx
rc = repro_lynx.main(["--stage", "none"])
assert rc == 0
assert "modal" not in sys.modules, "modal was imported by --stage none"
assert "modal_app" not in sys.modules
print("OK")
"""
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert out.stdout.rstrip().endswith("OK")


def test_stage_none_script_exit_zero_and_plan_contents():
    out = subprocess.run([sys.executable, str(SCRIPT), "--stage", "none", "--smoke"], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    plan = json.loads(out.stdout)
    assert plan["dry_run"] is True and plan["modal_api_calls"] == 0
    assert plan["cap_usd"] == 3.50 and plan["gpu"] == "A100-80GB"
    proto = plan["protocol"]
    assert proto["smoke"] is True and proto["thinking_cap"] == 12740 and proto["exit_rule"].startswith("k=ceil")


def test_workspace_is_a_validated_label_and_the_modal_profile_is_never_read(monkeypatch, capsys):
    monkeypatch.setenv("MODAL_PROFILE", "secret-profile-name")
    monkeypatch.setenv("MODAL_WORKSPACE", "secret-workspace-name")
    assert R.make_protocol(R.build_parser().parse_args([]))["workspace"] is None
    assert R.make_protocol(R.build_parser().parse_args(["--workspace", "W3"]))["workspace"] == "W3"
    for ok in ("W1", "W2", "W3", "W4"):
        R.build_parser().parse_args(["--workspace", ok])
    for bad in ("w1", "W0", "W5", "W12", "team2", "secret-profile-name", "", " W1"):
        with pytest.raises(SystemExit):
            R.build_parser().parse_args(["--workspace", bad])
    capsys.readouterr()
    assert R.main(["--stage", "none", "--smoke", "--workspace", "W2"]) == 0
    out = capsys.readouterr().out
    assert "secret-profile-name" not in out and "secret-workspace-name" not in out and '"workspace": "W2"' in out


def test_protocol_records_code_version_at_run_time():
    rec = R.make_protocol(R.build_parser().parse_args([]))
    assert set(rec["code"]) == {"sha", "dirty"}
    assert rec["code"]["sha"] is None or len(rec["code"]["sha"]) == 40
    assert set(rec["lock_sha256"]) == {"lynx.lock.txt", "deer.lock.txt"}
    assert all(len(v) == 64 for v in rec["lock_sha256"].values())


def test_verify_replay_stage_with_source_run_and_its_timeout(capsys):
    p = R.build_parser()
    a = p.parse_args(
        ["--stage", "verify-replay", "--smoke", "--confirm-gpu-cost", "--run-id", "t4l", "--source-run", "t2-smoke-02"]
    )
    assert R.stage_list(a) == ["verify-replay"]
    assert R.stage_list(p.parse_args(["--stage", "verify-replay", "--verify-replay"])) == ["verify-replay"]
    assert R.main(["--stage", "none", "--smoke", "--cap-usd", "1.0"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["gpu_call_timeouts_s"]["verify-replay"] == [1748]
    for bad in (["--stage", "all", "--source-run", "x"], ["--stage", "verify-replay", "--source-run", "../x"]):
        with pytest.raises(SystemExit):
            R.validate(p.parse_args(bad))
