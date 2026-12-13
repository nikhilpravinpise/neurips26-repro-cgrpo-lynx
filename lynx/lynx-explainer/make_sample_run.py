"""Write a SYNTHETIC run directory in the exact on-disk layout of a real LYNX run (illustrative, NOT results).

It exists so that build_data.py can be exercised end to end on CPU today (and in tests), and so the explainer ships a
working data.sample.json. Everything here is made up: the questions are original GSM8K-style problems, the reasoning
traces are templated, and the probe scores are drawn from a simple noisy model of "is a forced exit at this cue right".
The results.json it writes carries "illustrative": true, which the page turns into a visible banner.

Usage: python make_sample_run.py OUT_DIR   (then: python build_data.py --run-dir OUT_DIR/runs/sample-illustrative
                                                   --questions OUT_DIR/questions.jsonl --out data.sample.json)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from build_data import last_boxed, load_repro

RUN_ID = "sample-illustrative"
N_ITEMS = 120
TOK_PER_CHAR = 1 / 3.6
C_GRID = (0.97, 0.95, 0.90, 0.80, 0.70)

# (question template, ordered computation steps, answer fn). Original wording; all numbers are drawn at random.
PROBLEMS = [
    {
        "q": "A bakery packs {a} muffins in each box. It fills {b} boxes in the morning and {c} boxes in the afternoon. "
        "How many muffins did it pack in total?",
        "steps": ["The morning boxes hold {b} * {a} = {s1} muffins.", "The afternoon boxes hold {c} * {a} = {s2} muffins."],
        "final": "Adding both parts, {s1} + {s2} = {ans}.",
        "vals": lambda r: dict(a=int(r.integers(6, 15)), b=int(r.integers(3, 9)), c=int(r.integers(2, 8))),
        "calc": lambda v: dict(s1=v["b"] * v["a"], s2=v["c"] * v["a"], ans=(v["b"] + v["c"]) * v["a"]),
        "wrong": lambda v: v["b"] * v["a"],
    },
    {
        "q": "Maya saves ${a} each week. After {w} weeks she spends ${s} on a gift for her sister. "
        "How much money does she have left?",
        "steps": ["Her savings after {w} weeks are {w} * {a} = {s1} dollars."],
        "final": "Subtracting the gift, {s1} - {s} = {ans} dollars.",
        "vals": lambda r: dict(a=int(r.integers(8, 30)), w=int(r.integers(4, 12)), s=int(r.integers(10, 60))),
        "calc": lambda v: dict(s1=v["w"] * v["a"], ans=v["w"] * v["a"] - v["s"]),
        "wrong": lambda v: v["w"] * v["a"],
    },
    {
        "q": "A train travels {v} miles per hour for {h} hours and then {v2} miles per hour for {h2} hours. "
        "How many miles does it travel in total?",
        "steps": ["The first leg is {v} * {h} = {s1} miles.", "The second leg is {v2} * {h2} = {s2} miles."],
        "final": "Total distance is {s1} + {s2} = {ans} miles.",
        "vals": lambda r: dict(
            v=int(r.integers(30, 70)), h=int(r.integers(2, 6)), v2=int(r.integers(40, 90)), h2=int(r.integers(1, 5))
        ),
        "calc": lambda v: dict(s1=v["v"] * v["h"], s2=v["v2"] * v["h2"], ans=v["v"] * v["h"] + v["v2"] * v["h2"]),
        "wrong": lambda v: v["v"] * v["h"],
    },
    {
        "q": "A garden has {r} rows with {p} plants in each row. A storm destroys {d} plants. How many plants are left?",
        "steps": ["The garden starts with {r} * {p} = {s1} plants."],
        "final": "After the storm, {s1} - {d} = {ans} plants are left.",
        "vals": lambda r: dict(r=int(r.integers(4, 12)), p=int(r.integers(5, 14)), d=int(r.integers(5, 30))),
        "calc": lambda v: dict(s1=v["r"] * v["p"], ans=v["r"] * v["p"] - v["d"]),
        "wrong": lambda v: v["r"] * v["p"],
    },
    {
        "q": "Sam reads {a} pages on each weekday and {b} pages on each weekend day. How many pages does he read in {w} weeks?",
        "steps": ["In one week he reads 5 * {a} = {s1} pages on weekdays.", "On the weekend he reads 2 * {b} = {s2} pages."],
        "final": "One week is {s1} + {s2} = {s3} pages, so {w} weeks give {w} * {s3} = {ans} pages.",
        "vals": lambda r: dict(a=int(r.integers(10, 30)), b=int(r.integers(20, 50)), w=int(r.integers(2, 6))),
        "calc": lambda v: dict(s1=5 * v["a"], s2=2 * v["b"], s3=5 * v["a"] + 2 * v["b"], ans=v["w"] * (5 * v["a"] + 2 * v["b"])),
        "wrong": lambda v: 5 * v["a"] * v["w"],
    },
]

EARLY_CUES = [
    "Wait, I should make sure I use every number in the problem before I answer.",
    "Hmm, that is only part of what the question asks for.",
    "Alternatively, I could set this up as one expression instead of pieces.",
    "Wait, let me reread the question to see what is actually being asked.",
]
LATE_CUES = [
    "Wait, let me double check the arithmetic once more. Redoing it step by step gives the same value, so that part is fine.",
    "Hmm, let me make sure I did not misread the question. Reading it again, the setup matches what I did.",
    "Alternatively, I can verify this by working backwards from the result and checking each step, and it all lines up.",
    "Wait, is there any trick in the wording? No, the numbers are used exactly as stated, so the result stands.",
    "Hmm, let me verify the multiplication by splitting the numbers into tens and ones. The pieces add up the same way.",
    "Alternatively, estimating roughly first: the answer should be close to the value I found, and it is.",
]
WRONG_CUES = [
    "Wait, that seems like enough, but let me think about whether I missed anything.",
    "Hmm, I think this is the full computation, so I will go with it.",
    "Alternatively, I could try another approach, but this one looks fine to me.",
]


def _build_item(rng: np.random.Generator, i: int) -> dict:
    p = PROBLEMS[int(rng.integers(len(PROBLEMS)))]
    v = p["vals"](rng)
    c = p["calc"](v)
    allv = {**v, **c}
    model_wrong = bool(rng.random() < 0.25)
    given = c["ans"] if not model_wrong else p["wrong"](v)
    if model_wrong and given == c["ans"]:
        given = c["ans"] + 1
    allv["given"] = given
    intro = "Okay, so I need to work through this problem carefully. " + p["q"].format(**allv) + " "
    parts: list[tuple[str, str]] = [("plain", intro)]
    n_pre = int(rng.integers(0, 3))
    steps = [s.format(**allv) for s in p["steps"]]
    for k, s in enumerate(steps):
        parts.append(("plain", s + " "))
        if k < n_pre and not model_wrong:
            parts.append(("pre", EARLY_CUES[int(rng.integers(len(EARLY_CUES)))] + " "))
    if model_wrong:
        parts.append(("plain", f"So the answer is {given}. "))
        for _ in range(int(rng.integers(2, 6))):
            parts.append(("wrong", WRONG_CUES[int(rng.integers(len(WRONG_CUES)))] + " "))
    else:
        parts.append(("plain", p["final"].format(**allv) + " "))
        for _ in range(int(rng.integers(3, 16))):
            parts.append(("late", LATE_CUES[int(rng.integers(len(LATE_CUES)))] + " "))
    parts.append(("plain", f"So the final answer is {given}."))
    text = "".join(t for _, t in parts)
    labels, pos = [], 0
    for kind, t in parts:
        if kind in ("pre", "late", "wrong"):
            labels.append((pos, kind == "late"))
        pos += len(t)
    return {"i": i, "question": p["q"].format(**allv), "gold": str(c["ans"]), "given": given, "text": text, "labels": labels}


def make(out_dir: Path, repro_dir: Path | None = None, seed: int = 7) -> Path:
    cues_mod, xr, rp = load_repro(repro_dir)
    rng = np.random.default_rng(seed)
    items = [_build_item(rng, i) for i in range(N_ITEMS)]

    rows, ev_rows = [], []
    ex_correct, ex_ans, ex_cue, logits, think_tok = [], [], [], [], []
    for it in items:
        text = it["text"]
        found = cues_mod.find_cues(text)
        assert len(found) == len(it["labels"]), "cue bookkeeping mismatch"
        off = float(rng.normal(0, 0.5))
        for e, (cue, (pos, ok)) in enumerate(zip(found, it["labels"], strict=True)):
            assert cue.start == pos
            ok = bool(ok and rng.random() < 0.96) or bool((not ok) and rng.random() < 0.04)
            lg = (1.2 if ok else -1.2) + off + float(rng.normal(0, 1.3))
            tok = int(round(cue.start * TOK_PER_CHAR))
            ev_rows.append((it["i"], e, tok))
            think_tok.append(tok + 2)
            ex_correct.append(ok)
            ex_cue.append(8)
            ex_ans.append(int(rng.integers(2, 5)))
            logits.append(lg)
        n_think = int(round(len(text) * TOK_PER_CHAR))
        correct = str(it["given"]) == it["gold"]
        rows.append({"id": f"gsm8k-test-{it['i']}", "gold": it["gold"], "natural_end": True, "n_think": n_think,
                     "tokens": n_think + 5 + 14, "correct": correct, "too_long": False, "think_text": text,
                     "answer_text": f"The answer is $\\boxed{{{it['given']}}}$."})  # fmt: skip
    ev = np.array(ev_rows, dtype=np.int64)
    item_idx, event, tok_idx = ev[:, 0], ev[:, 1], ev[:, 2]
    logits_a = np.array(logits)
    ex_correct_a = np.array(ex_correct)

    # calibration cues: same generative model, independent draws; thresholds from the repo's exit rule
    n_cal = 700
    cal_lab = (rng.random(n_cal) < 0.55).astype(int)
    cal_lg = np.where(cal_lab == 1, 1.2, -1.2) + rng.normal(0, 1.5, n_cal)
    wrong_lg = cal_lg[cal_lab == 0]
    thr = xr.thresholds_for_grid(wrong_lg, C_GRID)
    m0 = len(wrong_lg)

    cot_correct = np.array([r["correct"] for r in rows])
    cot_tokens = np.array([r["tokens"] for r in rows])
    arms = {}
    for c in C_GRID:
        er = rp.first_exit_rows(item_idx, logits_a, thr[c], N_ITEMS)
        arms[c] = rp.lynx_arm(er, cot_correct, cot_tokens, np.array(think_tok), np.array(ex_cue), np.array(ex_ans), ex_correct_a)

    run = out_dir / "runs" / RUN_ID
    cot = out_dir / "data" / "cot" / "gsm8k-seed0"
    run.mkdir(parents=True, exist_ok=True)
    cot.mkdir(parents=True, exist_ok=True)
    (cot / "chunk-00000.json").write_text(json.dumps(rows), encoding="utf-8")
    qlines = [json.dumps({"id": f"gsm8k-test-{it['i']}", "question": it["question"]}) for it in items]
    (out_dir / "questions.jsonl").write_text("\n".join(qlines) + "\n", encoding="utf-8")
    np.savez(run / "calib-seed0.npz", logits=cal_lg, labels=cal_lab)
    np.savez(
        run / "cot_events.npz", item=item_idx, event=event, token_idx=tok_idx, exit_think_tokens=np.array(think_tok),
        exit_correct=ex_correct_a, exit_ans_tokens=np.array(ex_ans), exit_cue_tokens=np.array(ex_cue), logits_seed0=logits_a,
    )  # fmt: skip
    per_item = {
        "ids": [r["id"] for r in rows],
        "cot": {"correct": cot_correct.tolist(), "tokens": cot_tokens.tolist(), "too_long": [False] * N_ITEMS},
        "deer": {"ran": False},
        "lynx": {str(c): {"correct": a["correct"].tolist(), "tokens": a["tokens"].tolist()} for c, a in arms.items()},
    }
    (run / "per_item.json").write_text(json.dumps(per_item), encoding="utf-8")
    deer_acc = float(cot_correct.mean()) - 0.06
    results = {
        "illustrative": True,
        "run_id": RUN_ID,
        "protocol": {"subset": "illustrative", "smoke": False, "c_grid": list(C_GRID), "model": {"id": "synthetic"},
                     "datasets": {"gsm8k": {"revision": "synthetic"}}},
        "n_items": N_ITEMS,
        "cot": {"acc": float(cot_correct.mean()), "mean_tokens": float(cot_tokens.mean())},
        "probes": {"0": {"m0": m0, "k": {str(c): xr.exit_k(m0, c) for c in C_GRID},
                         "thr": {str(c): float(t) for c, t in thr.items()}}},
        "deer_cap_matched": {"acc": deer_acc, "mean_tokens": float(cot_tokens.mean()) * 0.62},
    }  # fmt: skip
    (run / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    assert last_boxed(rows[0]["answer_text"]) == str(items[0]["given"])
    return run


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--repro-dir", type=Path)
    a = ap.parse_args()
    print(make(a.out_dir, a.repro_dir))
