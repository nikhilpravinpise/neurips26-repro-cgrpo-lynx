"""Post-hoc, exploratory diagnostics for the P2 page (never part of the verdict). Pure numpy, $0.

Inputs are the saved run files only: per_item.json, cot_events.npz, calib-seed<S>.npz, results.json and the small
per-item file derived from the CoT chunks (`cot_diag.json`, written by `derive_cot_diag`).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import replay as RP
import verdict as V

REPEAT_N = 16  # token-id n-gram length for the repetition measure
TAIL_TOKENS = 4000  # the last this-many thinking tokens are the "tail"
LOOP_THRESHOLD = 0.5  # a trace is "loop-like" if at least this share of its tail n-grams are repeats
BIN_EDGES = (0.0, 0.1, 0.5, 0.8, 1.0000001)


def ngram_repeat_rate(ids: list[int] | np.ndarray, n: int = REPEAT_N) -> float:
    """1 - (distinct n-grams / n-grams): 0 for a trace with no repeated n-gram, near 1 for a loop. 0 if too short."""
    a = list(map(int, ids))
    total = len(a) - n + 1
    if total <= 0:
        return 0.0
    distinct = len({tuple(a[i : i + n]) for i in range(total)})
    return 1.0 - distinct / total


def derive_cot_diag(cot_dir: Path) -> dict[str, Any]:
    """Per-item facts from the CoT chunks (the only place think_ids and natural_end live). Small enough to commit."""
    rows: list[dict] = []
    for f in sorted(Path(cot_dir).glob("chunk-*.json")):
        rows += json.loads(f.read_text(encoding="utf-8"))
    return {
        "schema": 1,
        "repeat_n": REPEAT_N,
        "tail_tokens": TAIL_TOKENS,
        "ids": [r["id"] for r in rows],
        "n_think": [int(r["n_think"]) for r in rows],
        "natural_end": [bool(r["natural_end"]) for r in rows],
        "tokens": [int(r["tokens"]) for r in rows],
        "too_long": [bool(r["too_long"]) for r in rows],
        "repeat_rate_all": [round(ngram_repeat_rate(r["think_ids"]), 6) for r in rows],
        "repeat_rate_tail": [round(ngram_repeat_rate(r["think_ids"][-TAIL_TOKENS:]), 6) for r in rows],
    }


def load_events(data_dir: Path) -> dict[str, np.ndarray]:
    with np.load(Path(data_dir) / "cot_events.npz") as z:
        return {k: z[k] for k in z.files}


def load_calib(data_dir: Path, seed: int) -> tuple[np.ndarray, np.ndarray]:
    with np.load(Path(data_dir) / f"calib-seed{seed}.npz") as z:
        return z["logits"], z["labels"].astype(int)


def replay_arm(ev: dict[str, np.ndarray], per_item: dict, seed: int, thr: float) -> dict[str, np.ndarray]:
    """LYNX at one threshold on the saved events (same arithmetic as the runner's replay)."""
    n = len(per_item["ids"])
    cot = per_item["cot"]
    rows = RP.first_exit_rows(ev["item"], ev[f"logits_seed{seed}"], thr, n)
    arm = RP.lynx_arm(
        rows, np.array(cot["correct"]), np.array(cot["tokens"]), ev["exit_think_tokens"].astype(np.int64),
        ev["exit_cue_tokens"].astype(np.int64), ev["exit_ans_tokens"].astype(np.int64), ev["exit_correct"],
    )  # fmt: skip
    arm["rows"] = rows
    return arm


def summarise_arm(arm: dict[str, np.ndarray], cot_tokens: np.ndarray) -> dict[str, float]:
    ex = arm["exited"]
    return {
        "acc_pp": 100.0 * float(arm["correct"].mean()),
        "mean_tokens": float(arm["tokens"].mean()),
        "savings_pp": V.savings_pp(arm["tokens"], cot_tokens),
        "exit_rate_pct": 100.0 * float(ex.mean()),
        # item-level: share of exiting items whose forced answer is wrong (compare with 1 - c)
        "wrong_given_exit_pct": 100.0 * float((~arm["correct"][ex]).mean()) if ex.any() else float("nan"),
    }


def wrong_cue_rates(ev: dict[str, np.ndarray], calib: tuple[np.ndarray, np.ndarray], seed: int, thr: float) -> dict:
    """P(probe exits | cue is incorrect) per cue, on GSM8K events (applied after the MATH to GSM8K shift) and on the
    calibration cues (in sample: about 1 - c by construction)."""
    wrong = ev["exit_correct"] == 0
    lg = ev[f"logits_seed{seed}"]
    cal_lg, cal_y = calib
    cal_wrong = cal_lg[cal_y == 0]
    return {
        "gsm8k_pct": 100.0 * float((lg[wrong] > thr).mean()),
        "gsm8k_n_incorrect_cues": int(wrong.sum()),
        "calib_pct": 100.0 * float((cal_wrong > thr).mean()),
        "calib_n_incorrect_cues": int(cal_wrong.size),
        "gsm8k_n_cues": int(lg.size),
        "gsm8k_incorrect_cue_share_pct": 100.0 * float(wrong.mean()),
    }


def _paired_savings(method: np.ndarray, base: np.ndarray, keep: np.ndarray) -> float:
    return V.savings_pp(method[keep], base[keep])


def cot_length_diagnosis(per_item: dict, diag: dict) -> dict[str, Any]:
    """CoT length facts and the cap-hit / repetition picture."""
    cot = per_item["cot"]
    tok = np.array(cot["tokens"], dtype=np.int64)
    tl = np.array(cot["too_long"], dtype=bool)
    nt = np.array(diag["n_think"], dtype=np.int64)
    nat = np.array(diag["natural_end"], dtype=bool)
    if [*diag["ids"]] != [*per_item["ids"]] or not np.array_equal(tok, np.array(diag["tokens"])):
        raise ValueError("cot_diag.json does not match per_item.json (ids or tokens differ)")
    if not np.array_equal(tl, np.array(diag["too_long"], dtype=bool)):
        raise ValueError("cot_diag.json too_long differs from per_item.json")
    cap = ~nat  # the thinking budget bound: no natural </think>
    rep_tail = np.array(diag["repeat_rate_tail"])
    rep_all = np.array(diag["repeat_rate_all"])
    loop = rep_tail >= LOOP_THRESHOLD

    def grp(mask: np.ndarray) -> dict[str, float]:
        if not mask.any():
            return {"n": 0}
        return {
            "n": int(mask.sum()),
            "tail_median": float(np.median(rep_tail[mask])),
            "all_median": float(np.median(rep_all[mask])),
            "n_loop_like": int((loop & mask).sum()),
            "loop_like_pct": 100.0 * float((loop & mask).sum() / mask.sum()),
        }

    bins = [
        {"lo": BIN_EDGES[i], "hi": BIN_EDGES[i + 1], "n_cap_hit": int((cap & (rep_tail >= BIN_EDGES[i]) & (rep_tail < BIN_EDGES[i + 1])).sum())}
        for i in range(len(BIN_EDGES) - 1)
    ]  # fmt: skip
    return {
        "n": int(tok.size),
        "mean_tokens": float(tok.mean()),
        "mean_tokens_excl_too_long": float(tok[~tl].mean()),
        "mean_tokens_excl_cap_hit": float(tok[~cap].mean()),
        "median_tokens": float(np.median(tok)),
        "median_tokens_excl_too_long": float(np.median(tok[~tl])),
        "mean_think_tokens": float(nt.mean()),
        "median_think_tokens": float(np.median(nt)),
        "mean_other_tokens": float((tok - nt).mean()),  # inserted </think> text plus the generated answer
        "n_too_long": int(tl.sum()),
        "too_long_pct": 100.0 * float(tl.mean()),
        "n_cap_hit": int(cap.sum()),
        "cap_hit_pct": 100.0 * float(cap.mean()),
        "n_cap_hit_too_long": int((cap & tl).sum()),
        "n_cap_hit_answered": int((cap & ~tl).sum()),
        "n_at_total_cap": int((tok >= 13000).sum()),
        "cap_hit_share_of_token_sum_pct": 100.0 * float(tok[cap].sum() / tok.sum()),
        "mean_tokens_cap_hit": float(tok[cap].mean()) if cap.any() else None,
        "mean_tokens_not_cap_hit": float(tok[~cap].mean()),
        "acc_cap_hit_pct": 100.0 * float(np.array(cot["correct"], dtype=bool)[cap].mean()) if cap.any() else None,
        "acc_not_cap_hit_pct": 100.0 * float(np.array(cot["correct"], dtype=bool)[~cap].mean()),
        "repeat": {
            "ngram": diag["repeat_n"],
            "tail_tokens": diag["tail_tokens"],
            "loop_threshold": LOOP_THRESHOLD,
            "cap_hit": grp(cap),
            "not_cap_hit": grp(~cap),
            "cap_hit_bins": bins,
        },
    }


def savings_variants(per_item: dict, diag: dict, arm: dict[str, np.ndarray], cot_think: np.ndarray, paper_cot_tokens: float) -> dict[str, float]:
    """Savings at one c against each baseline variant (all values in pp). The paired variants drop the same items
    from both arms. The paper-CoT variant mixes our LYNX mean with the paper's CoT mean and is labelled as such."""
    cot_tok = np.array(per_item["cot"]["tokens"], dtype=np.int64)
    tl = np.array(per_item["cot"]["too_long"], dtype=bool)
    cap = ~np.array(diag["natural_end"], dtype=bool)
    n = cot_tok.size
    lynx_tok = arm["tokens"].astype(np.float64)
    lynx_think = np.where(arm["rows"] >= 0, arm["think_at_exit"], cot_think).astype(np.float64)
    allk = np.ones(n, dtype=bool)
    return {
        "all": _paired_savings(lynx_tok, cot_tok, allk),
        "excl_too_long": _paired_savings(lynx_tok, cot_tok, ~tl),
        "excl_cap_hit": _paired_savings(lynx_tok, cot_tok, ~cap),
        "thinking_only": _paired_savings(lynx_think, cot_think.astype(np.float64), allk),
        "vs_paper_cot": 100.0 * (1.0 - float(lynx_tok.mean()) / paper_cot_tokens),
    }


def attach_think_at_exit(arm: dict[str, np.ndarray], ev: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    rows = arm["rows"]
    t = np.zeros(rows.size, dtype=np.int64)
    ex = rows >= 0
    t[ex] = ev["exit_think_tokens"].astype(np.int64)[rows[ex]]
    arm["think_at_exit"] = t
    return arm


def cap_hit_exit_picture(arm: dict[str, np.ndarray], per_item: dict, diag: dict) -> dict[str, float]:
    """How LYNX treats the traces that hit the thinking cap (c fixed by the caller)."""
    cap = ~np.array(diag["natural_end"], dtype=bool)
    ex = arm["exited"]
    cc = np.array(per_item["cot"]["correct"], dtype=bool)
    return {
        "n_cap_hit": int(cap.sum()),
        "n_cap_hit_exited": int((cap & ex).sum()),
        "cap_hit_exited_pct": 100.0 * float((cap & ex).sum() / max(cap.sum(), 1)),
        "acc_cap_hit_cot_pct": 100.0 * float(cc[cap].mean()) if cap.any() else None,
        "acc_cap_hit_lynx_pct": 100.0 * float(arm["correct"][cap].mean()) if cap.any() else None,
        "mean_tokens_cap_hit_lynx": float(arm["tokens"][cap].mean()) if cap.any() else None,
        "mean_tokens_other_lynx": float(arm["tokens"][~cap].mean()),
        "mean_tokens_other_cot": float(np.array(per_item["cot"]["tokens"])[~cap].mean()),
        "acc_other_cot_pct": 100.0 * float(cc[~cap].mean()),
        "acc_other_lynx_pct": 100.0 * float(arm["correct"][~cap].mean()),
    }
