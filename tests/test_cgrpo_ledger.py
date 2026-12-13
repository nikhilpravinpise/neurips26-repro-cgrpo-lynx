"""Ledger arithmetic, attempt marker, checkpoint bookkeeping (T3, T4-kill logic without a GPU)."""
import json

import pytest

import cgrpo_ledger as L
import cgrpo_runstate as RS


class FakeClock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t

    def advance(self, s):
        self.t += s


def test_rate_matches_plan():
    # PLAN s3.1: H100 $4.29/h + 4 x $0.0473/core-h + 32 x $0.008/GiB-h
    assert L.rate_usd_per_hour() == pytest.approx(4.29 + 4 * 0.0473 + 32 * 0.008)
    assert L.rate_usd_per_hour() == pytest.approx(4.7352)
    assert L.cost_usd(3600) == pytest.approx(4.7352)
    assert L.cost_usd(0) == 0.0 and L.cost_usd(-5) == 0.0


def test_breakdown_sums():
    b = L.cost_breakdown(7200)
    assert b["gpu_usd"] == pytest.approx(8.58)
    assert b["cpu_usd"] == pytest.approx(0.3784)
    assert b["mem_usd"] == pytest.approx(0.512)
    assert b["total_usd"] == pytest.approx(b["gpu_usd"] + b["cpu_usd"] + b["mem_usd"])


def test_seconds_for_cost_roundtrip():
    assert L.cost_usd(L.seconds_for_cost(20.0)) == pytest.approx(20.0)


def test_paper_hours_fit_caps():
    assert 3.8 * L.rate_usd_per_hour() < 20.0
    assert 11.7 * L.rate_usd_per_hour() < 60.0


def _ledger(tmp_path, clk, cap=1.0, cid="c1", commits=None):
    return L.Ledger(tmp_path, "run1", cap, container_id=cid, commit=(lambda: commits.append(1)) if commits is not None else None,
                    clock=clk, wall=lambda: 5.0)


def test_record_writes_file_and_commits_every_step(tmp_path):
    clk, commits = FakeClock(), []
    led = _ledger(tmp_path, clk, cap=100.0, commits=commits)
    clk.advance(60)
    total = led.step_done(1)
    assert (tmp_path / "ledger" / "run1" / "c1.json").is_file()
    assert total == pytest.approx(L.cost_usd(60))
    clk.advance(60)
    led.step_done(2)
    assert len(commits) == 2
    data = json.loads((tmp_path / "ledger" / "run1" / "c1.json").read_text())
    assert data["step"] == 2 and data["cost_usd"] == pytest.approx(L.cost_usd(120))


def test_total_sums_across_containers(tmp_path):
    clk = FakeClock()
    a = _ledger(tmp_path, clk, cap=100.0, cid="dead")
    clk.advance(600)
    a.record(step=3)  # container 'dead' was preempted after 600 s
    clk2 = FakeClock()
    b = _ledger(tmp_path, clk2, cap=100.0, cid="restart")
    clk2.advance(300)
    assert b.total_usd() == pytest.approx(L.cost_usd(600) + L.cost_usd(300))
    assert L.sum_ledger_dir(tmp_path / "ledger" / "run1") == pytest.approx(L.cost_usd(600))


def test_exit_at_cap_with_overshoot_at_most_one_step(tmp_path):
    clk = FakeClock()
    cap = 1.0
    led = _ledger(tmp_path, clk, cap=cap)
    step_s = 100.0  # one step is 100 s -> $0.1315
    n = 0
    with pytest.raises(L.CapReached) as ei:
        for n in range(1, 1000):
            clk.advance(step_s)
            led.step_done(n)
    one_step = L.cost_usd(step_s)
    assert ei.value.total_usd >= cap
    assert ei.value.total_usd - cap < one_step  # overshoot below one step
    assert ei.value.total_usd - one_step < cap  # the previous step was still under the cap


def test_cap_boundary_is_inclusive(tmp_path):
    clk = FakeClock()
    led = _ledger(tmp_path, clk, cap=L.cost_usd(100))
    clk.advance(100)
    with pytest.raises(L.CapReached):
        led.step_done(1)


def test_check_cap_projects_long_blocks(tmp_path):
    clk = FakeClock()
    led = _ledger(tmp_path, clk, cap=1.0)
    clk.advance(60)
    led.check_cap(projected_usd=0.1)  # fine
    with pytest.raises(L.CapReached):
        led.check_cap(projected_usd=0.95, where="before recalibration")


def test_corrupt_ledger_file_is_skipped(tmp_path):
    clk = FakeClock()
    led = _ledger(tmp_path, clk)
    led.dir.mkdir(parents=True)
    (led.dir / "bad.json").write_text("{not json")
    assert led.total_usd() == 0.0


# --- attempt marker ----------------------------------------------------------------------
def test_first_attempt_is_fresh_and_marker_committed(tmp_path):
    commits = []
    m = RS.AttemptMarker(tmp_path, "r", commit=lambda: commits.append(1))
    assert m.begin("c1", resume_enabled=False, has_checkpoint=False) == RS.DECISION_FRESH
    assert m.read()["status"] == RS.STATUS_RUNNING and commits


def test_restart_without_resume_writes_inconclusive_preempted(tmp_path):
    m = RS.AttemptMarker(tmp_path, "r")
    m.begin("c1", False, False)
    d = RS.AttemptMarker(tmp_path, "r").begin("c2", resume_enabled=False, has_checkpoint=True)
    assert d == RS.DECISION_PREEMPTED
    assert m.read()["status"] == "INCONCLUSIVE (preempted)"


def test_restart_resume_enabled_but_no_checkpoint_is_inconclusive(tmp_path):
    m = RS.AttemptMarker(tmp_path, "r")
    m.begin("c1", True, False)
    assert m.begin("c2", resume_enabled=True, has_checkpoint=False) == RS.DECISION_PREEMPTED


def test_restart_with_resume_and_checkpoint_resumes(tmp_path):
    m = RS.AttemptMarker(tmp_path, "r")
    m.begin("c1", True, False)
    assert m.begin("c2", resume_enabled=True, has_checkpoint=True) == RS.DECISION_RESUME
    assert m.read()["status"] == RS.STATUS_RUNNING and m.n_attempts() == 2


def test_finished_run_id_cannot_be_reused(tmp_path):
    m = RS.AttemptMarker(tmp_path, "r")
    m.begin("c1", False, False)
    m.finish(RS.STATUS_COMPLETE)
    with pytest.raises(RS.RunAlreadyFinished):
        m.begin("c2", True, True)


# --- metrics and checkpoints -------------------------------------------------------------
def test_truncate_metrics_drops_steps_after_checkpoint(tmp_path):
    p = tmp_path / "runs" / "r" / "metrics.jsonl"
    for s in range(1, 8):
        RS.append_metric(p, {"step": s, "k_generated": [2, 2, 2, 32]})
    kept = RS.truncate_metrics(p, 5)  # killed at step 7, checkpoint at 5
    assert kept == 5
    assert [r["step"] for r in RS.read_metrics(p)] == [1, 2, 3, 4, 5]


def _mk_ckpt(root, step, complete=True):
    d = RS.ckpt_dir(root, "r", step)
    d.mkdir(parents=True)
    (d / "lora.pt").write_bytes(b"x")
    if complete:
        RS.mark_complete(d)


def test_latest_complete_checkpoint_ignores_incomplete(tmp_path):
    _mk_ckpt(tmp_path, 5)
    _mk_ckpt(tmp_path, 10)
    _mk_ckpt(tmp_path, 15, complete=False)  # killed mid-write
    step, d = RS.latest_complete_checkpoint(tmp_path, "r")
    assert step == 10 and d.name == "step_000010"


def test_prune_keeps_two_newest_and_removes_incomplete(tmp_path):
    for s in (5, 10, 15):
        _mk_ckpt(tmp_path, s)
    _mk_ckpt(tmp_path, 20, complete=False)
    removed = RS.prune_checkpoints(tmp_path, "r", keep=2)
    assert removed == [5]
    left = sorted(p.name for p in RS.ckpt_root(tmp_path, "r").iterdir())
    assert left == ["step_000010", "step_000015"]


def test_no_checkpoint_returns_none(tmp_path):
    assert RS.latest_complete_checkpoint(tmp_path, "r") is None


def test_truncated_trailing_metrics_line_is_skipped(tmp_path):
    p = tmp_path / "m.jsonl"
    RS.append_metric(p, {"step": 1})
    RS.append_metric(p, {"step": 2})
    with open(p, "a", encoding="utf-8") as f:
        f.write('{"step": 3, "k_gen')  # kill mid-write
    assert [r["step"] for r in RS.read_metrics(p)] == [1, 2]
    assert RS.truncate_metrics(p, 2) == 2


def test_corrupt_middle_metrics_line_still_raises(tmp_path):
    p = tmp_path / "m.jsonl"
    p.write_text('{"step": 1}' + chr(10) + 'not json' + chr(10) + '{"step": 3}' + chr(10))
    with pytest.raises(ValueError):
        RS.read_metrics(p)


def test_timeout_for_cap_backstops_ledger():
    import pytest

    import cgrpo_ledger as L

    # $4.00 at the all-in rate is ~50.7 min, plus the 10 min margin.
    t = L.timeout_for_cap(4.00, 86400)
    assert t == int(4.00 / L.rate_usd_per_second() + L.TIMEOUT_MARGIN_S)
    assert 3500 < t < 3700
    # Overshoot past the cap is bounded by the margin's cost.
    assert (t * L.rate_usd_per_second()) - 4.00 <= L.TIMEOUT_MARGIN_S * L.rate_usd_per_second() + 1e-9
    # Never above the static timeout; large caps clamp.
    assert L.timeout_for_cap(1000.0, 86400) == 86400
    with pytest.raises(ValueError):
        L.timeout_for_cap(0.0, 86400)
