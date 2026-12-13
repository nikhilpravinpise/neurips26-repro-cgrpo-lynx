import numpy as np
import pytest
import replay as RP


def _ids(n):
    return [f"gsm8k-test-{i}" for i in range(n)]


def test_select_check_items_returns_exactly_20_mixed_and_sorted_by_id():
    ids = _ids(100)
    exits = np.array([i % 4 != 0 for i in range(100)])  # 75 exiting, 25 staying
    sel = RP.select_check_items(ids, exits, 20)
    assert len(sel["indices"]) == 20 and sel["short_reason"] is None
    assert sel["n_staying_picked"] == 10 and sel["n_exiting_picked"] == 10
    assert [ids[i] for i in sel["indices"]] == sorted(ids[i] for i in sel["indices"])
    assert sel == RP.select_check_items(ids, exits, 20)  # deterministic


def test_select_check_items_backfills_when_a_class_runs_out():
    """The T4-L bug: 11 exiting + a cap of 3 staying gave 14 items. Now the other class backfills to 20."""
    ids = _ids(20)
    exits = np.array([i < 11 for i in range(20)])  # 11 exiting, 9 staying
    sel = RP.select_check_items(ids, exits, 20)
    assert len(sel["indices"]) == 20 and sel["n_exiting_picked"] == 11 and sel["n_staying_picked"] == 9
    few = RP.select_check_items(ids, np.array([i < 3 for i in range(20)]), 20)  # 3 exiting, 17 staying
    assert len(few["indices"]) == 20 and few["n_exiting_picked"] == 3 and few["n_staying_picked"] == 17
    allexit = RP.select_check_items(ids, np.ones(20, dtype=bool), 20)
    assert len(allexit["indices"]) == 20 and allexit["n_staying_picked"] == 0


def test_select_check_items_fewer_than_wanted_reports_why():
    sel = RP.select_check_items(_ids(12), np.array([i % 2 == 0 for i in range(12)]), 20)
    assert sorted(sel["indices"]) == list(range(12)) and "only 12 items" in sel["short_reason"]
    with pytest.raises(ValueError):
        RP.select_check_items(_ids(3), np.ones(3, dtype=bool), 0)
