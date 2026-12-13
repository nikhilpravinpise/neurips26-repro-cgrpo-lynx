"""$0 CPU ablations from saved run artifacts (never the verdict). PLAN s3.2.

  python lynx-repro/falsify_lynx.py --from-saved RUN_DIR [--cot-dir DIR] [--build-dir DIR] [--deer-rows FILE]

RUN_DIR holds what train-calib-eval wrote: per_item.json, cot_events.npz (logits per seed, forced-answer
labels for EVERY saved cue event), calib-seed{s}.npz. Variants (seed 0 unless stated):
  primary            the pinned rule (k-th smallest incorrect-cue logit), as a consistency check
  literal_eq12       paper Eq. 10-12 read literally: q = c-quantile of 1-p over CORRECT calibration cues, exit iff 1-p <= q
  class_conditional  set-collapse reading of Sec. 5.2 (ours): exit iff 1-p <= q1 (correct cues) and p > q0, q0 = c-quantile
                     of p over INCORRECT cues (class-0 threshold that Eq. 11-12 do not define)
  relu_probe         needs --build-dir and --cot-dir and torch; retrains with ReLU (paper Eq. 7) instead of GELU (App. B)
  grader_strict      CoT arm re-graded with string equality (needs --cot-dir), compared with the DEER grader
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import exit_rule as X
import numpy as np
import protocol as P
import replay as RP
import verdict as V


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x.astype(np.float64)))


def _arms(ev, per_item, exit_mask_by_c):
    cot = per_item["cot"]
    n = len(per_item["ids"])
    out = {}
    for c, mask in exit_mask_by_c.items():
        er = RP.first_true_rows(ev["item"], mask, n)
        out[c] = RP.lynx_arm(
            er, np.array(cot["correct"]), np.array(cot["tokens"]), ev["exit_think_tokens"].astype(np.int64),
            ev["exit_cue_tokens"].astype(np.int64), ev["exit_ans_tokens"].astype(np.int64), ev["exit_correct"],
        )  # fmt: skip
    return out


def _summ(arms, ev, per_item, masks):
    cot_tokens = np.array(per_item["cot"]["tokens"])
    wrong = ev["exit_correct"] == 0
    return {
        str(c): {
            "acc_pp": 100 * float(a["correct"].mean()),
            "savings_pp": V.savings_pp(a["tokens"], cot_tokens),
            "exit_rate": float(a["exited"].mean()),
            "p_exit_given_incorrect_cue_gsm8k": float(masks[c][wrong].mean()) if wrong.any() else None,
        }
        for c, a in arms.items()
    }


def variants(run_dir: Path, seed: int = 0) -> dict:
    per_item = json.loads((run_dir / "per_item.json").read_text(encoding="utf-8"))
    with np.load(run_dir / "cot_events.npz") as z:
        ev = dict(z)
    with np.load(run_dir / f"calib-seed{seed}.npz") as cal:
        lg, y = cal["logits"], cal["labels"].astype(int)
    ev_lg = ev[f"logits_seed{seed}"]
    ev_p = _sigmoid(ev_lg)
    cal_p = _sigmoid(lg)
    grid = list(P.C_GRID)
    res: dict = {}

    masks = {c: ev_lg > X.threshold(lg[y == 0], c) for c in grid}
    res["primary"] = _summ(_arms(ev, per_item, masks), ev, per_item, masks)

    # a calibration class that is empty cannot define a quantile: no calibration, no exit (same as exit_rule's +inf)
    no_exit = np.zeros(len(ev_p), dtype=bool)
    masks = {}
    for c in grid:
        masks[c] = (1.0 - ev_p) <= float(np.quantile(1.0 - cal_p[y == 1], c)) if (y == 1).any() else no_exit
    res["literal_eq12"] = _summ(_arms(ev, per_item, masks), ev, per_item, masks)

    masks = {}
    for c in grid:
        if not ((y == 1).any() and (y == 0).any()):
            masks[c] = no_exit
            continue
        q1 = float(np.quantile(1.0 - cal_p[y == 1], c))
        q0 = float(np.quantile(cal_p[y == 0], c))
        masks[c] = ((1.0 - ev_p) <= q1) & (ev_p > q0)
    res["class_conditional"] = _summ(_arms(ev, per_item, masks), ev, per_item, masks)
    return res


def grader_strict(cot_dir: Path) -> dict:
    import grading as G

    n = agree = 0
    acc_d = acc_s = 0
    for f in sorted(cot_dir.glob("chunk-*.json")):
        for r in json.loads(f.read_text(encoding="utf-8")):
            full = r["think_text"] + P.NATURAL_END_INSERT + r["answer_text"]
            d = G.grade_response(full, r["gold"], mode="deer")[0]
            s = G.grade_response(full, r["gold"], mode="strict")[0]
            n += 1
            acc_d += d
            acc_s += s
            agree += int(d == s)
    return {"n": n, "acc_deer_grader": acc_d / max(n, 1), "acc_strict": acc_s / max(n, 1), "agree": agree / max(n, 1)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from-saved", required=True, metavar="RUN_DIR")
    ap.add_argument("--cot-dir", default=None)
    ap.add_argument("--build-dir", default=None)
    ap.add_argument("--deer-rows", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    run_dir = Path(args.from_saved)
    out = {"note": "ablations only; never the verdict", "variants": variants(run_dir, args.seed)}
    if args.cot_dir:
        out["grader_strict"] = grader_strict(Path(args.cot_dir))
    else:
        out["grader_strict"] = "skipped: needs --cot-dir"
    try:
        import torch  # noqa: F401

        have_torch = True
    except ImportError:
        have_torch = False
    if not (args.build_dir and args.cot_dir and have_torch):
        out["relu_probe"] = "skipped: needs --build-dir, --cot-dir and torch"
    else:
        out["relu_probe"] = relu_variant(run_dir, Path(args.build_dir), Path(args.cot_dir), args.seed)
    text = json.dumps(out, indent=2, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


def relu_variant(run_dir: Path, build_dir: Path, cot_dir: Path, seed: int) -> dict:
    import remote_eval as RE
    from probe import train_probe

    z, _ = RE._load_chunks(build_dir, ["feats", "label", "is_calib", "group"])
    tr = z["is_calib"] == 0
    pr = train_probe(z["feats"][tr], z["label"][tr], z["group"][tr], seed, activation="relu")
    lg = pr.logits(z["feats"][~tr])
    wrong = lg[z["label"][~tr] == 0]
    with np.load(run_dir / "cot_events.npz") as z:
        ev_saved = dict(z)
    cot_ev, _ = RE._load_chunks(cot_dir, ["feats", "item_local"])
    ev_lg = pr.logits(cot_ev["feats"])
    per_item = json.loads((run_dir / "per_item.json").read_text(encoding="utf-8"))
    masks = {c: ev_lg > X.threshold(wrong, c) for c in P.C_GRID}
    return _summ(_arms(ev_saved, per_item, masks), ev_saved, per_item, masks)


if __name__ == "__main__":
    sys.exit(main())
