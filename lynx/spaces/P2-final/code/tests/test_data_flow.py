import json
from pathlib import Path

import falsify_lynx as F
import numpy as np
import protocol as P
import replay as RP
from probe_data import class_weights, grouped_stratified_split

ROOT = Path(__file__).resolve().parents[1]


def test_grouped_split_has_no_leakage_and_stratifies():
    rng = np.random.default_rng(0)
    groups, labels = [], []
    for g in range(200):
        n = int(rng.integers(3, 12))
        pos = g % 4 == 0  # a quarter of the problems have positive cues
        groups += [g] * n
        labels += [int(pos and rng.random() < 0.7) for _ in range(n)]
    groups, labels = np.array(groups), np.array(labels)
    tr, va = grouped_stratified_split(groups, labels, 0.2, seed=3)
    assert not (set(groups[tr]) & set(groups[va]))
    assert (tr ^ va).all()
    assert abs(len(set(groups[va])) / 200 - 0.2) < 0.03
    # same seed, same split; different seed, different split
    tr2, _ = grouped_stratified_split(groups, labels, 0.2, seed=3)
    tr3, _ = grouped_stratified_split(groups, labels, 0.2, seed=4)
    assert (tr == tr2).all() and not (tr == tr3).all()


def test_class_weights_paper_formula():
    y = np.array([1, 0, 0, 0])
    w0, w1 = class_weights(y)
    assert (w0, w1) == (4 / (2 * 3), 4 / (2 * 1))
    assert class_weights(np.zeros(5)) == (0.5, 1.0)  # missing positive class gets weight 1


def test_lynx_arm_exit_cost_and_passthrough():
    exit_rows = np.array([1, -1])
    arm = RP.lynx_arm(
        exit_rows,
        cot_correct=np.array([False, True]),
        cot_tokens=np.array([1000, 800]),
        exit_think_tokens=np.array([0, 120, 0]),
        cue_tokens=np.array([0, 9, 0]),
        ans_tokens=np.array([0, 4, 0]),
        exit_correct=np.array([False, True, False]),
    )
    assert arm["tokens"].tolist() == [120 + 9 + 4, 800]
    assert arm["correct"].tolist() == [True, True]
    assert arm["exited"].tolist() == [True, False]


def test_falsify_variants_on_synthetic_saved_run(tmp_path):
    rng = np.random.default_rng(0)
    n_items, per = 60, 6
    item = np.repeat(np.arange(n_items), per)
    n_ev = len(item)
    correct_ev = rng.random(n_ev) < 0.5
    logits = np.where(correct_ev, 1.0, -1.0) + rng.normal(scale=1.0, size=n_ev)
    ev = {
        "item": item, "event": np.tile(np.arange(per), n_items), "token_idx": np.arange(n_ev) * 10,
        "exit_think_tokens": np.tile(np.arange(per), n_items) * 50 + 5, "exit_correct": correct_ev,
        "exit_ans_tokens": np.full(n_ev, 3), "exit_cue_tokens": np.full(n_ev, 9), "logits_seed0": logits,
    }  # fmt: skip
    np.savez(tmp_path / "cot_events.npz", **ev)
    m = 400
    y = rng.random(m) < 0.5
    cal_lg = np.where(y, 1.0, -1.0) + rng.normal(scale=1.0, size=m)
    np.savez(tmp_path / "calib-seed0.npz", logits=cal_lg, labels=y.astype(int))
    per_item = {
        "ids": list(range(n_items)),
        "cot": {"correct": [True] * n_items, "tokens": [1000] * n_items, "too_long": [False] * n_items},
    }
    (tmp_path / "per_item.json").write_text(json.dumps(per_item), encoding="utf-8")
    out = F.variants(tmp_path)
    assert set(out) == {"primary", "literal_eq12", "class_conditional"}
    for v in out.values():
        assert set(v) == {str(c) for c in P.C_GRID}
    prim = out["primary"]
    # lower c -> more exits -> larger savings
    assert prim["0.7"]["savings_pp"] >= prim["0.9"]["savings_pp"] >= prim["0.97"]["savings_pp"]
    # P(exit | incorrect cue) on the synthetic exchangeable data is near or below 1 - c
    assert prim["0.8"]["p_exit_given_incorrect_cue_gsm8k"] <= 0.2 + 0.08
    # literal Eq. 12 exits MORE as c rises (the contradiction with Sec. 5.1 that the spec documents)
    lit = out["literal_eq12"]
    assert lit["0.97"]["exit_rate"] >= lit["0.7"]["exit_rate"]


def test_deer_patch_contents():
    patch = (ROOT / "lynx-repro" / "patches" / "deer-trial-log.patch").read_bytes().decode("utf-8")
    for needle in (
        '"role": "user", "content": question_data[\'problem\'] + " " + sys_prompt',
        "temperature=args.temperature, # LYNX repro patch: uncommented",
        "'trial_answers': []",
        "od['id'] = state['question_data'].get('id')",
        "x['question_index']",
    ):
        assert needle in patch, needle
    assert '"role": "system"' in patch  # removed by the patch (appears on '-' lines)
