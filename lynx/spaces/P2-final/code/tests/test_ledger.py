import ledger as L
import pytest


def test_gpu_rate_arithmetic():
    gpu_only = L.Resources(2.69, 0.0, 0.0)
    assert L.cost_usd(3600, gpu_only) == pytest.approx(2.69)
    assert L.cost_usd(1800, gpu_only) == pytest.approx(1.345)
    res = L.Resources(2.69, 4.0, 32.0)
    per_s = 2.69 / 3600 + 4 * L.CPU_USD_PER_CORE_S + 32 * L.MEM_USD_PER_GIB_S
    assert res.usd_per_second() == pytest.approx(per_s)
    assert L.cost_usd(100, res) == pytest.approx(100 * per_s)
    with pytest.raises(ValueError):
        L.cost_usd(-1, res)


def test_seconds_affordable_floor_and_zero():
    r = L.Resources(3.6, 0, 0)  # $0.001 per second
    assert L.seconds_affordable(1.0, r) == 1000.0
    assert L.seconds_affordable(1.0005, r) == 1000.0
    assert L.seconds_affordable(0.0, r) == 0.0
    assert L.seconds_affordable(-5.0, r) == 0.0


def test_charge_spent_remaining_and_cap():
    led = L.Ledger("r1", 10.0)
    r = L.Resources(3.6, 0, 0)
    assert led.charge("build", 1000, r, 1) == pytest.approx(1.0)
    led.charge("cpu", 10, L.Resources(0, 1, 0), 1)
    assert led.spent_usd == pytest.approx(1.0 + 10 * L.CPU_USD_PER_CORE_S)
    assert led.spent_gpu_seconds == 1000
    assert led.remaining_usd == pytest.approx(10 - led.spent_usd)
    assert led.can_afford(8000, r)
    assert not led.can_afford(9500, r)
    led.charge("big", 9000, r, 1)
    with pytest.raises(L.CapExceeded):
        led.assert_under_cap()


def test_attempts_share_the_cap_and_are_limited():
    led = L.Ledger("r2", 1.0)
    assert led.start_attempt(3, "t0") == 1
    led.charge("s", 1000, L.Resources(3.6, 0, 0), 1)  # spends the whole $1.00
    with pytest.raises(L.CapExceeded):
        led.start_attempt(3, "t1")  # a restart cannot reset the cap
    led2 = L.Ledger("r3", 100.0)
    for i in range(3):
        led2.start_attempt(3, f"t{i}")
    with pytest.raises(L.TooManyAttempts):
        led2.start_attempt(3, "t3")
    led2.finish_attempt(1, "t", "ok")
    assert led2.attempts[0]["status"] == "ok"


def test_roundtrip_json():
    led = L.Ledger("r4", 5.0)
    led.start_attempt(3, "t")
    led.charge("x", 12.5, L.GPU_STAGE, 1)
    back = L.Ledger.loads(led.dumps())
    assert back.spent_usd == pytest.approx(led.spent_usd)
    assert back.attempts == led.attempts and back.cap_usd == 5.0


def test_stage_resources_match_plan_rate():
    assert L.A100_80GB_USD_PER_H == 2.69
    assert L.GPU_STAGE.gpu_usd_per_h == 2.69


def test_timeout_for_cap_is_cap_time_plus_margin_clamped_and_validated():
    import pytest

    rate = L.GPU_STAGE.usd_per_second()
    assert L.timeout_for_cap(3.50, 24 * 3600) == int(3.50 / rate + 600)
    assert 4600 < L.timeout_for_cap(3.50, 24 * 3600) < 4650  # about 67 min + 10 min margin
    assert L.timeout_for_cap(3.50, 24 * 3600, margin_s=0) == int(3.50 / rate)
    assert L.timeout_for_cap(1000.0, 3600) == 3600  # clamps to the static timeout
    assert L.timeout_for_cap(0.001, 24 * 3600) == 600 + int(0.001 / rate)
    for bad in (0, 0.0, -1.0, float("nan")):
        with pytest.raises(ValueError):
            L.timeout_for_cap(bad, 3600)
    # spend bound: billing for the timeout cannot exceed cap + margin
    assert L.timeout_for_cap(3.50, 24 * 3600) * rate <= 3.50 + 600 * rate


def test_per_call_cap_splits_the_budget_across_parallel_shards():
    import pytest

    assert L.per_call_cap(40.0, 4) == 10.0 and L.per_call_cap(3.5) == 3.5
    with pytest.raises(ValueError):
        L.per_call_cap(1.0, 0)
