"""Convert saved LYNX run outputs into one compact data.json for the E5 explainer page.

Inputs (all produced by lynx-repro/remote_eval.py and remote_stages.py; nothing here calls Modal):

  <run-dir>/results.json        protocol, probes[seed].{m0,k,thr}, lynx_by_seed, cot, deer_cap_matched
  <run-dir>/per_item.json       ids, cot.{correct,tokens,too_long}, lynx[c].{correct,tokens}
  <run-dir>/cot_events.npz      item, event, token_idx, exit_think_tokens, exit_correct,
                                exit_ans_tokens, exit_cue_tokens, logits_seed<S>
  <run-dir>/calib-seed<S>.npz   logits, labels   (calibration cues; label 0 = a forced exit there is wrong)
  <cot-dir>/chunk-*.json        per-item rows with think_text, answer_text, gold, n_think
                                (default: <run-dir>/../../data/cot/gsm8k-seed0[-smoke])

GSM8K question text is not saved by the run. Give it with --questions FILE.jsonl ({"id","question"} per line) or
--fetch-questions (loads the pinned openai/gsm8k revision with `datasets`). Without either, the page still works but
shows a placeholder instead of the question.

Cue words and character offsets are not saved either; they are recomputed with lynx-repro/cues.py (find_cues) and the
count is checked against the saved events for every item shown. Exit decisions are precomputed here with the repo's
exit_rule/replay modules (so the page never re-implements a strict comparison on rounded numbers) and are cross-checked
against per_item.json.

Usage:
    python build_data.py --run-dir RUN_DIR [--cot-dir DIR] [--questions FILE | --fetch-questions] [--out data.json]
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

SCHEMA = 1
HERE = Path(__file__).resolve().parent
DEFAULT_REPRO = HERE.parent / "lynx-repro"
GSM8K_REVISION = "740312add88f781978c0658806c59bc2815b9866"  # openai/gsm8k, pinned in protocol.py

# Paper Table 2 (GSM8K, DeepSeek-R1-Distill-Qwen-1.5B, c = 0.90). These are the only paper numbers used.
PAPER = {
    "c": 0.9,
    "n": 1319,
    "lynx": {"acc": 78.70, "mean_tokens": 792.24, "savings_pp": 54.8},
    "cot": {"acc": 75.97, "mean_tokens": 1751.23},
    "deer": {"acc": 69.14},
    "source": "paper Table 2, full probe scale",
}

TAG_ORDER = ["early_correct", "premature", "rescued", "no_exit", "wrong_anyway"]
TAG_QUOTA = {"early_correct": 3, "premature": 3, "rescued": 2, "no_exit": 2, "wrong_anyway": 1}
CTX_BEFORE = 88
CTX_AFTER = 68
MAX_CALIB_POINTS = 3000


# ---------------------------------------------------------------------------------------------
def load_repro(repro_dir: Path | str | None = None) -> tuple[Any, Any, Any]:
    """Import cues, exit_rule, replay from lynx-repro (kept out of module scope so this file imports anywhere)."""
    d = Path(repro_dir) if repro_dir else DEFAULT_REPRO
    if not (d / "exit_rule.py").exists():
        raise SystemExit(f"lynx-repro modules not found in {d}; pass --repro-dir")
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    return importlib.import_module("cues"), importlib.import_module("exit_rule"), importlib.import_module("replay")


def _fkey(d: dict[str, Any]) -> dict[float, Any]:
    """Normalise c keys: results.json uses str(float) ('0.9'), never '0.90'."""
    return {float(k): v for k, v in d.items()}


def _num(x: float) -> float | None:
    """Finite float or None (JSON has no Infinity)."""
    x = float(x)
    return x if math.isfinite(x) else None


def _r(x: float, nd: int = 4) -> float:
    return round(float(x), nd)


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def last_boxed(text: str) -> str | None:
    """Content of the last \\boxed{...} in text (brace matched), or None."""
    i = text.rfind("\\boxed{")
    if i < 0:
        return None
    j, depth, start = i + len("\\boxed{"), 1, i + len("\\boxed{")
    while j < len(text):
        ch = text[j]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:j].strip()
        j += 1
    return None


def scale_label(results: dict[str, Any], illustrative: bool) -> str:
    proto = results.get("protocol", {})
    if illustrative:
        return "illustrative sample - synthetic data, not results"
    if proto.get("smoke"):
        return "smoke test (tiny probe set, not the minimal run)"
    sizes = proto.get("subset_sizes") or {}
    train, calib = sizes.get("train_per_cat"), sizes.get("calib_per_cat")
    if proto.get("subset") == "minimal" and train and calib:
        pct = round(100 * (train + calib) / (400 + 200))
        return f"reduced probe scale (minimal subset, {pct}%)"
    return f"probe scale: {proto.get('subset', 'unknown')} subset"


# ---------------------------------------------------------------------------------------------
def load_cot_rows(cot_dir: Path) -> list[dict[str, Any]]:
    files = sorted(cot_dir.glob("chunk-*.json"))
    if not files:
        raise SystemExit(f"no chunk-*.json files in {cot_dir} (download <vol>/data/cot/gsm8k-seed0[-smoke])")
    rows: list[dict[str, Any]] = []
    for f in files:
        for r in json.loads(f.read_text(encoding="utf-8")):
            rows.append({k: r.get(k) for k in ("id", "gold", "n_think", "think_text", "answer_text", "natural_end")})
    return rows


def load_questions(path: Path | None, fetch: bool, ids: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    if path is not None:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                out[rec["id"]] = rec["question"]
    elif fetch:
        from datasets import load_dataset  # lazy; only for --fetch-questions

        ds = load_dataset("openai/gsm8k", "main", split="test", revision=GSM8K_REVISION)
        for i in ids:
            m = re.fullmatch(r"gsm8k-test-(\d+)", i)
            if m:
                out[i] = ds[int(m.group(1))]["question"]
    return out


def excerpt(text: str, start: int, end: int) -> dict[str, str]:
    pre = _clean(text[max(0, start - CTX_BEFORE) : start])
    post = _clean(text[end : end + CTX_AFTER])
    if start - CTX_BEFORE > 0 and " " in pre:
        pre = "... " + pre.split(" ", 1)[1]
    if end + CTX_AFTER < len(text) and " " in post:
        post = post.rsplit(" ", 1)[0] + " ..."
    return {"pre": pre.lstrip(), "w": text[start:end], "post": post.rstrip()}


# ---------------------------------------------------------------------------------------------
def pick_featured(tags: dict[int, str], n_events: dict[int, int], max_items: int) -> list[int]:
    """Deterministic, outcome-diverse selection: quotas per tag (spread evenly over item order), then top up."""
    by_tag: dict[str, list[int]] = {t: [] for t in TAG_ORDER}
    for i in sorted(tags):
        by_tag[tags[i]].append(i)
    chosen: list[int] = []

    def spread(cands: list[int], n: int) -> list[int]:
        rich = [i for i in cands if n_events.get(i, 0) >= 3] or cands
        if n >= len(rich):
            return list(rich)
        step = len(rich) / n
        return [rich[int(k * step + step / 2)] for k in range(n)]

    for t in TAG_ORDER:
        chosen += spread(by_tag[t], TAG_QUOTA[t])
    for t in TAG_ORDER:  # top up, never beyond max_items
        for i in by_tag[t]:
            if len(chosen) >= max_items:
                break
            if i not in chosen and n_events.get(i, 0) >= 3:
                chosen.append(i)
    chosen = chosen[:max_items]
    return sorted(chosen, key=lambda i: (TAG_ORDER.index(tags[i]), i))


def subsample_sorted(values: np.ndarray, cap: int) -> list[float]:
    v = np.sort(np.asarray(values, dtype=np.float64))
    if len(v) > cap:
        v = v[np.linspace(0, len(v) - 1, cap).round().astype(int)]
    return [_r(x) for x in v]


# ---------------------------------------------------------------------------------------------
def build(
    run_dir: Path,
    cot_dir: Path | None = None,
    questions: dict[str, str] | None = None,
    probe_seed: int = 0,
    max_items: int = 12,
    illustrative: bool | None = None,
    repro_dir: Path | str | None = None,
) -> dict[str, Any]:
    cues_mod, xr, rp = load_repro(repro_dir)
    run_dir = Path(run_dir)
    results = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    per_item = json.loads((run_dir / "per_item.json").read_text(encoding="utf-8"))
    proto = results.get("protocol", {})
    illus = bool(results.get("illustrative")) if illustrative is None else illustrative
    if cot_dir is None:
        smoke = "-smoke" if proto.get("smoke") else ""
        cot_dir = run_dir.parent.parent / "data" / "cot" / f"gsm8k-seed0{smoke}"
    rows = load_cot_rows(Path(cot_dir))
    ids: list[str] = per_item["ids"]
    n_items = len(ids)
    if [r["id"] for r in rows] != ids:
        raise SystemExit("cot chunk ids do not match per_item.json ids (wrong --cot-dir for this run?)")

    ev = np.load(run_dir / "cot_events.npz")
    item_idx = ev["item"].astype(np.int64)
    logit_key = f"logits_seed{probe_seed}"
    if logit_key not in ev.files:
        raise SystemExit(f"{logit_key} not in cot_events.npz (have {[k for k in ev.files if k.startswith('logits')]})")
    logits = ev[logit_key].astype(np.float64)
    ex_correct = ev["exit_correct"].astype(bool)
    ex_think = ev["exit_think_tokens"].astype(np.int64)
    ex_cue = ev["exit_cue_tokens"].astype(np.int64)
    ex_ans = ev["exit_ans_tokens"].astype(np.int64)
    tok_idx = ev["token_idx"].astype(np.int64)

    pinfo = results["probes"][str(probe_seed)]
    thr = {c: float(v) if v is not None else math.inf for c, v in _fkey(pinfo["thr"]).items()}
    kmap = {c: int(v) for c, v in _fkey(pinfo["k"]).items()}
    c_grid = sorted(thr)
    cot_correct = np.array(per_item["cot"]["correct"], dtype=bool)
    cot_tokens = np.array(per_item["cot"]["tokens"], dtype=np.int64)
    pi_lynx = _fkey(per_item["lynx"])

    # exits per c, via the repo's own replay code, cross-checked against per_item.json
    exit_rows: dict[float, np.ndarray] = {}
    arms: dict[float, dict[str, np.ndarray]] = {}
    for c in c_grid:
        er = rp.first_exit_rows(item_idx, logits, thr[c], n_items)
        arm = rp.lynx_arm(er, cot_correct, cot_tokens, ex_think, ex_cue, ex_ans, ex_correct)
        if probe_seed == 0 and c in pi_lynx:
            if list(arm["tokens"]) != list(pi_lynx[c]["tokens"]) or list(arm["correct"]) != list(pi_lynx[c]["correct"]):
                raise SystemExit(f"replay at c={c} disagrees with per_item.json; refusing to build inconsistent data")
        exit_rows[c], arms[c] = er, arm

    # aggregate over ALL items
    cot_mean = float(cot_tokens.mean())
    wrong_ev = ~ex_correct
    agg_lynx: dict[str, Any] = {}
    for c in c_grid:
        a = arms[c]
        wrong_above = int(((logits > thr[c]) & wrong_ev).sum()) if math.isfinite(thr[c]) else 0
        agg_lynx[str(c)] = {
            "acc": _r(100 * a["correct"].mean(), 3),
            "mean_tokens": _r(a["tokens"].mean(), 2),
            "savings_pp": _r(100 * (1 - a["tokens"].mean() / cot_mean), 2),
            "exit_rate": _r(a["exited"].mean(), 4),
            "n_exited": int(a["exited"].sum()),
            "harmed": int((cot_correct & ~a["correct"]).sum()),
            "rescued": int((~cot_correct & a["correct"]).sum()),
            "wrong_event_above_thr": _r(wrong_above / max(1, int(wrong_ev.sum())), 4),
        }
    deer = results.get("deer_cap_matched")
    aggregate = {
        "n_items": n_items,
        "n_events": int(len(item_idx)),
        "n_wrong_events": int(wrong_ev.sum()),
        "cot": {"acc": _r(100 * cot_correct.mean(), 3), "mean_tokens": _r(cot_mean, 2)},
        "lynx": agg_lynx,
        "deer": None if not deer else {"acc": _r(100 * deer["acc"], 3), "mean_tokens": _r(deer["mean_tokens"], 2)},
    }

    # calibration distributions (what the threshold is drawn from)
    cal = np.load(run_dir / f"calib-seed{probe_seed}.npz")
    cal_lg, cal_lab = cal["logits"].astype(np.float64), cal["labels"].astype(int)
    wrong_lg = cal_lg[cal_lab == 0]
    if len(wrong_lg) != int(pinfo["m0"]):
        raise SystemExit("calib-seed npz incorrect-cue count differs from results.json probes.m0")
    calib = {
        "m0": int(pinfo["m0"]),
        "n_cues": int(len(cal_lg)),
        "wrong_lg": subsample_sorted(wrong_lg, MAX_CALIB_POINTS),
        "right_lg": subsample_sorted(cal_lg[cal_lab == 1], MAX_CALIB_POINTS),
        "subsampled": bool(len(wrong_lg) > MAX_CALIB_POINTS or int((cal_lab == 1).sum()) > MAX_CALIB_POINTS),
        "k": {str(c): kmap[c] for c in c_grid},
        "thr_lg": {str(c): _num(thr[c]) for c in c_grid},
    }

    # item selection
    c0 = 0.9 if 0.9 in c_grid else c_grid[len(c_grid) // 2]
    n_events = np.bincount(item_idx, minlength=n_items)
    tags: dict[int, str] = {}
    for i in range(n_items):
        exited = bool(arms[c0]["exited"][i])
        lc, cc = bool(arms[c0]["correct"][i]), bool(cot_correct[i])
        if not exited:
            tags[i] = "no_exit"
        elif cc and lc:
            tags[i] = "early_correct"
        elif cc and not lc:
            tags[i] = "premature"
        elif not cc and lc:
            tags[i] = "rescued"
        else:
            tags[i] = "wrong_anyway"
    featured = pick_featured(tags, {i: int(n_events[i]) for i in range(n_items)}, max_items)

    questions = questions or {}
    items = []
    for i in featured:
        row = rows[i]
        text = row["think_text"] or ""
        sel = np.nonzero(item_idx == i)[0]
        found = cues_mod.find_cues(text)[: len(sel)]
        if len(found) != len(sel):
            raise SystemExit(f"item {ids[i]}: {len(found)} cues recomputed from text but {len(sel)} saved events")
        events = []
        for cue, r in zip(found, sel, strict=True):
            events.append(
                {
                    "word": cue.word,
                    "tok": int(tok_idx[r]),
                    "lg": _r(logits[r]),
                    "ec": bool(ex_correct[r]),
                    "ctx": excerpt(text, cue.start, cue.end),
                    "cost": int(ex_think[r] + ex_cue[r] + ex_ans[r]),
                }
            )
        exit_ev = {}
        lynx = {}
        for c in c_grid:
            r = int(exit_rows[c][i])
            exit_ev[str(c)] = None if r < 0 else int(np.nonzero(sel == r)[0][0])
            lynx[str(c)] = {"correct": bool(arms[c]["correct"][i]), "tokens": int(arms[c]["tokens"][i])}
        items.append(
            {
                "id": ids[i],
                "n": i,
                "tag": tags[i],
                "question": questions.get(ids[i]),
                "gold": row["gold"],
                "cot": {
                    "correct": bool(cot_correct[i]),
                    "tokens": int(cot_tokens[i]),
                    "n_think": int(row["n_think"]),
                    "answer": last_boxed(row["answer_text"] or ""),
                    "natural_end": bool(row["natural_end"]),
                },
                "head": _clean(text[:170]),
                "events": events,
                "exit": exit_ev,
                "lynx": lynx,
            }
        )

    return {
        "schema": SCHEMA,
        "illustrative": illus,
        "scale_label": scale_label(results, illus),
        "rule_label": "our exit rule, not the paper's guarantee",
        "source": {
            "run_id": results.get("run_id"),
            "model": proto.get("model", {}).get("id"),
            "gsm8k_revision": proto.get("datasets", {}).get("gsm8k", {}).get("revision"),
            "probe_seed": probe_seed,
            "subset": proto.get("subset"),
            "smoke": bool(proto.get("smoke")),
            "default_c": c0,
            "n_items_shown": len(items),
        },
        "c_grid": c_grid,
        "calib": calib,
        "aggregate": aggregate,
        "paper": PAPER,
        "items": items,
    }


def write(data: dict[str, Any], out: Path) -> None:
    out.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False, ensure_ascii=False), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", required=True, type=Path, help="<vol>/runs/<run_id> (results.json, per_item.json, npz files)")
    ap.add_argument("--cot-dir", type=Path, help="<vol>/data/cot/gsm8k-seed0[-smoke] (default: derived from --run-dir)")
    ap.add_argument("--questions", type=Path, help="JSONL with {id, question} per line")
    ap.add_argument("--fetch-questions", action="store_true", help="load GSM8K questions with `datasets` (pinned revision)")
    ap.add_argument("--probe-seed", type=int, default=0)
    ap.add_argument("--max-items", type=int, default=12)
    ap.add_argument("--illustrative", action="store_true", help="force the 'illustrative, not results' flag")
    ap.add_argument("--repro-dir", type=Path, help="folder with cues.py/exit_rule.py/replay.py (default ../lynx-repro)")
    ap.add_argument("--out", type=Path, default=HERE / "data.json")
    a = ap.parse_args(argv)

    rows_ids = None
    if a.fetch_questions and not a.questions:
        pi = json.loads((a.run_dir / "per_item.json").read_text(encoding="utf-8"))
        rows_ids = pi["ids"]
    qs = load_questions(a.questions, a.fetch_questions, rows_ids or [])
    data = build(a.run_dir, a.cot_dir, qs, a.probe_seed, a.max_items, True if a.illustrative else None, a.repro_dir)
    write(data, a.out)
    n_q = sum(1 for it in data["items"] if it["question"])
    print(f"wrote {a.out} ({a.out.stat().st_size / 1024:.1f} KB): {len(data['items'])} items shown of "
          f"{data['aggregate']['n_items']}, questions found for {n_q}, scale label: {data['scale_label']!r}")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
