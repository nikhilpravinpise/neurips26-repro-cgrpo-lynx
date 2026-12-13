#!/usr/bin/env python3
"""Package the open artifacts of the LYNX reproduction (E7): a model folder and a dataset folder. Local, $0, CPU.

    python tools/package_e7.py --run-dir RUN_DIR --cot-dir COT_DIR --out staging/e7 --denylist PATH

Nothing here talks to the Hub, to git or to Modal; the output folder is only staged. The numbers in the two cards come from
spaces/P2-final/paper_vs_ours.json (its `display` strings), or are computed from the data being packaged; none is typed here.

Writes into --out:
  model/    probe-seed{0,1,2}.safetensors, config.json, README.md (model card), LICENSE
  dataset/  data/items.jsonl, data/events.jsonl, data/token_ids.jsonl, calibration/calib-seed*.npz, cot_events.npz,
            features/gsm8k_cue_features.npz (unless --no-features), results.json, per_item.json, ledger.json,
            README.md (dataset card), LICENSE
  .package_e7   marker: the tool only ever clears an --out folder that carries it (or that is empty)

Hard checks before anything is kept (each one raises): chunk ids and CoT correctness equal per_item.json; the event arrays
equal cot_events.npz; every item's event count equals min(events_per_rollout, number of cues in its text); the seed-0 replay
reproduces per_item.json exactly for every c, and every seed reproduces the summary in results.json; the thresholds equal
the exit rule applied to the saved calibration logits and equal paper_vs_ours.json; the packaged probes, loaded through the
very code block printed in the model card, reproduce the saved logits of every cue event; the output passes the hygiene scan.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import shutil
import struct
import sys
import zipfile
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "lynx-repro"):  # tools/ and lynx-repro/, before any project import
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cues as CU  # noqa: E402
import exit_rule as X  # noqa: E402
import numpy as np  # noqa: E402
import protocol as P  # noqa: E402
import replay as RP  # noqa: E402

import p2_common as C  # noqa: E402

MARKER = ".package_e7"
MODEL_REPO = f"{C.HF_USER}/repro-{P.ARXIV_ID}-lynx-probe-1.5b"
DATASET_REPO = f"{C.HF_USER}/repro-{P.ARXIV_ID}-lynx-outputs"
SEEDS = tuple(P.PROBE_SEEDS)
STATE_KEYS = ("0.weight", "0.bias", "2.weight", "2.bias", "4.weight", "4.bias")
EXEMPT_FIELDS = ("think_text", "answer_text", "gold")  # model text and benchmark gold: not ours, never rewritten
FEATURES_FILE = "features/gsm8k_cue_features.npz"
LOGIT_TOL = 1e-3


class PackageError(RuntimeError):
    """A hard check failed; nothing from this run should be used."""


# ---------------------------------------------------------------------------------------------
# the single source of numbers
# ---------------------------------------------------------------------------------------------
class Paper:
    """paper_vs_ours.json with getters that raise on a missing key (a silent blank would put a hole in a card)."""

    def __init__(self, data: dict[str, Any]):
        self.data = data

    @classmethod
    def load(cls, path: Path) -> Paper:
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def disp(self, key: str) -> str:
        try:
            return str(self.data["display"][key])
        except KeyError:
            raise PackageError(f"paper_vs_ours.json has no display entry {key!r}") from None

    def raw(self, *path: str) -> Any:
        cur: Any = self.data
        for p in path:
            try:
                cur = cur[p]
            except (KeyError, TypeError):
                raise PackageError(f"paper_vs_ours.json has no entry {'.'.join(path)!r}") from None
        return cur


# ---------------------------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------------------------
def _load_npz(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def load_run(run_dir: Path) -> dict[str, Any]:
    rd = Path(run_dir)
    need = ["results.json", "per_item.json", "ledger.json", "cot_events.npz"]
    need += [f"calib-seed{s}.npz" for s in SEEDS] + [f"probe-seed{s}.pt" for s in SEEDS]
    missing = [n for n in need if not (rd / n).is_file()]
    if missing:
        raise PackageError(f"run dir {rd} lacks {missing}")
    return {
        "dir": rd,
        "results": json.loads((rd / "results.json").read_text(encoding="utf-8")),
        "per_item": json.loads((rd / "per_item.json").read_text(encoding="utf-8")),
        "events": _load_npz(rd / "cot_events.npz"),
        "calib": {s: _load_npz(rd / f"calib-seed{s}.npz") for s in SEEDS},
    }


def load_cot(cot_dir: Path) -> dict[str, Any]:
    """Chunks in sorted order; `item_local` becomes the global item index (same rule as the run's own loader)."""
    files = sorted(Path(cot_dir).glob("chunk-*.npz"))
    if not files:
        raise PackageError(f"no chunk-*.npz in {cot_dir}")
    keys = ("item_local", "event", "token_idx", "exit_think_tokens")
    arrs: dict[str, list[np.ndarray]] = {k: [] for k in keys}
    feats: list[np.ndarray] = []
    rows: list[dict[str, Any]] = []
    for f in files:
        with np.load(f, allow_pickle=False) as z:
            for k in keys:
                arrs[k].append(z[k].astype(np.int64) + (len(rows) if k == "item_local" else 0))
            feats.append(z["feats"])
        rows.extend(json.loads(f.with_suffix(".json").read_text(encoding="utf-8")))
    out: dict[str, Any] = {k: np.concatenate(v) for k, v in arrs.items()}
    out["feats"] = np.concatenate(feats)
    out["rows"] = rows
    return out


# ---------------------------------------------------------------------------------------------
# the data tables, with the hard checks
# ---------------------------------------------------------------------------------------------
def _f32(x: float) -> float:
    """A float32 value as the shortest double that round-trips it."""
    return float(f"{float(x):.9g}")


def check_and_build(run: dict[str, Any], cot: dict[str, Any], paper: Paper) -> dict[str, Any]:
    """Cross-check everything and return the three tables plus the per-c arms. Pure, in memory."""
    res, per_item, ev = run["results"], run["per_item"], run["events"]
    rows = cot["rows"]
    n_items = len(rows)
    ids = [r["id"] for r in rows]
    if ids != per_item["ids"]:
        raise PackageError("chunk item ids differ from per_item.json")
    if res["n_items"] != n_items:
        raise PackageError("results.json n_items differs from the chunk count")
    cot_correct = np.array([r["correct"] for r in rows], dtype=bool)
    cot_tokens = np.array([r["tokens"] for r in rows], dtype=np.int64)
    if not (
        np.array_equal(cot_correct, np.array(per_item["cot"]["correct"], dtype=bool))
        and np.array_equal(cot_tokens, np.array(per_item["cot"]["tokens"], dtype=np.int64))
        and [bool(r["too_long"]) for r in rows] == [bool(v) for v in per_item["cot"]["too_long"]]
    ):
        raise PackageError("chunk CoT correctness, tokens or too_long differ from per_item.json")

    item = ev["item"].astype(np.int64)
    n_ev = len(item)
    for name in ("item_local", "event", "token_idx", "exit_think_tokens"):
        theirs = cot[name]
        ours = ev["item"] if name == "item_local" else ev[name]
        if not np.array_equal(theirs, ours.astype(np.int64)):
            raise PackageError(f"event column {name!r} differs between the chunks and cot_events.npz")
    if len(cot["feats"]) != n_ev:
        raise PackageError("feature rows and cot_events.npz rows differ in number")
    if n_ev and np.any(np.diff(item) < 0):
        raise PackageError("events are not sorted by item")

    max_events = int(res["protocol"]["events_per_rollout"])
    by_item: dict[int, list[int]] = {}
    for r, i in enumerate(item.tolist()):
        by_item.setdefault(i, []).append(r)
    cue_word = [""] * n_ev
    n_cues = []
    for i, row in enumerate(rows):
        cues = CU.find_cues(row["think_text"])
        n_cues.append(len(cues))
        mine = by_item.get(i, [])
        want = min(max_events, len(cues))
        if len(mine) != want or [int(ev["event"][r]) for r in mine] != list(range(want)):
            raise PackageError(f"item {ids[i]}: event rows do not match the {want} cues found in its text")
        for r in mine:
            cue_word[r] = cues[int(ev["event"][r])].word
        if len(row["think_ids"]) != row["n_think"]:
            raise PackageError(f"item {ids[i]}: think_ids length differs from n_think")

    ex_correct = ev["exit_correct"].astype(bool)
    ex_cue = ev["exit_cue_tokens"].astype(np.int64)
    ex_ans = ev["exit_ans_tokens"].astype(np.int64)
    think_tok = ev["exit_think_tokens"].astype(np.int64)
    c_keys = [str(float(c)) for c in res["protocol"]["c_grid"]]
    arms: dict[int, dict[str, dict[str, Any]]] = {}
    for s in SEEDS:
        info = res["probes"][str(s)]
        logits = ev[f"logits_seed{s}"].astype(np.float32)
        cal = run["calib"][s]
        wrong = cal["logits"][cal["labels"] == 0]
        if len(wrong) != info["m0"] or len(cal["logits"]) != info["n_calib_cues"]:
            raise PackageError(f"seed {s}: calibration arrays disagree with results.json m0 / n_calib_cues")
        arms[s] = {}
        for ck in c_keys:
            thr = info["thr"][ck]
            if X.threshold(wrong, float(ck)) != thr or X.exit_k(len(wrong), float(ck)) != info["k"][ck]:
                raise PackageError(f"seed {s} c={ck}: threshold or k does not follow from the saved calibration logits")
            ptr = paper.raw("ours", f"seed{s}", C.ckey(ck), "thr")
            if not math.isclose(ptr, thr, rel_tol=1e-9):
                raise PackageError(f"seed {s} c={ck}: threshold differs from paper_vs_ours.json")
            er = RP.first_exit_rows(item, logits, thr, n_items)
            arm = RP.lynx_arm(er, cot_correct, cot_tokens, think_tok, ex_cue, ex_ans, ex_correct)
            arm["rows"] = er
            arms[s][ck] = arm
            summ = res["lynx_by_seed"][str(s)][ck]
            if not (
                math.isclose(float(arm["correct"].mean()), summ["acc"], rel_tol=1e-9)
                and math.isclose(float(arm["tokens"].mean()), summ["mean_tokens"], rel_tol=1e-9)
                and math.isclose(float(arm["exited"].mean()), summ["exit_rate"], rel_tol=1e-9)
            ):
                raise PackageError(f"seed {s} c={ck}: replay summary differs from results.json")
    for ck in c_keys:
        ref = per_item["lynx"][ck]
        if not (
            np.array_equal(arms[0][ck]["correct"], np.array(ref["correct"], dtype=bool))
            and np.array_equal(arms[0][ck]["tokens"], np.array(ref["tokens"], dtype=np.int64))
        ):
            raise PackageError(f"seed 0 c={ck}: replay differs from per_item.json")

    items = []
    for i, row in enumerate(rows):
        out: dict[str, Any] = {
            "id": ids[i],
            "gold": row["gold"],
            "n_think": row["n_think"],
            "natural_end": bool(row["natural_end"]),
            "think_text": row["think_text"],
            "answer_text": row["answer_text"],
            "correct": bool(cot_correct[i]),
            "too_long": bool(row["too_long"]),
            "tokens": int(cot_tokens[i]),
            "n_cues": n_cues[i],
            "n_events": len(by_item.get(i, [])),
        }
        for ck in c_keys:
            a = arms[0][ck]
            tag = f"lynx_{C.ckey(ck)}"
            r = int(a["rows"][i])
            out[f"{tag}_exited"] = r >= 0
            out[f"{tag}_event"] = int(ev["event"][r]) if r >= 0 else None
            out[f"{tag}_cue_word"] = cue_word[r] if r >= 0 else None
            out[f"{tag}_token_idx"] = int(ev["token_idx"][r]) if r >= 0 else None
            out[f"{tag}_exit_think_tokens"] = int(think_tok[r]) if r >= 0 else None
            out[f"{tag}_tokens"] = int(a["tokens"][i])
            out[f"{tag}_correct"] = bool(a["correct"][i])
        items.append(out)
    events = []
    for r in range(n_ev):
        e: dict[str, Any] = {
            "id": ids[int(item[r])],
            "event": int(ev["event"][r]),
            "cue_word": cue_word[r],
            "token_idx": int(ev["token_idx"][r]),
            "exit_think_tokens": int(think_tok[r]),
            "exit_cue_tokens": int(ex_cue[r]),
            "exit_answer_tokens": int(ex_ans[r]),
            "exit_correct": bool(ex_correct[r]),
        }
        for s in SEEDS:
            e[f"logit_seed{s}"] = _f32(ev[f"logits_seed{s}"][r])
        events.append(e)
    token_ids = [{"id": ids[i], "prompt_ids": rows[i]["prompt_ids"], "think_ids": rows[i]["think_ids"]} for i in range(n_items)]
    return {"items": items, "events": events, "token_ids": token_ids, "c_keys": c_keys, "item_idx": item}


# ---------------------------------------------------------------------------------------------
# model folder
# ---------------------------------------------------------------------------------------------
def convert_probes(run_dir: Path, model_dir: Path, res: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """One safetensors file per seed: the six MLP tensors plus input_mean and input_std (float32). Returns per-seed facts."""
    import torch
    from safetensors.torch import save_file

    proto = res["protocol"]
    facts: dict[int, dict[str, Any]] = {}
    for s in SEEDS:
        # The .pt files are pickles holding numpy arrays (mean/std), which is why torch.load needs weights_only=False
        # here (our own run files); the safetensors output has no pickle.
        ck = torch.load(Path(run_dir) / f"probe-seed{s}.pt", map_location="cpu", weights_only=False)
        state = ck["state"]
        if tuple(sorted(state)) != tuple(sorted(STATE_KEYS)):
            raise PackageError(f"seed {s}: unexpected state keys {sorted(state)}")
        if ck["activation"] != "gelu":
            raise PackageError(f"seed {s}: activation {ck['activation']!r}, expected gelu")
        in_dim = int(state["0.weight"].shape[1])
        h1, h2 = (int(v) for v in proto["probe"]["hidden"])
        shapes = {"0.weight": (h1, in_dim), "2.weight": (h2, h1), "4.weight": (1, h2)}
        for k, shp in shapes.items():
            if tuple(state[k].shape) != shp:
                raise PackageError(f"seed {s}: {k} has shape {tuple(state[k].shape)}, expected {shp}")
        if any(v.dtype != torch.float32 for v in state.values()):
            raise PackageError(f"seed {s}: the state is not float32, so the conversion would not be lossless")
        mean = np.ascontiguousarray(np.asarray(ck["mean"], dtype=np.float32))
        std = np.ascontiguousarray(np.asarray(ck["std"], dtype=np.float32))
        if mean.shape != (in_dim,) or std.shape != (in_dim,):
            raise PackageError(f"seed {s}: mean/std shape differs from the input dimension {in_dim}")
        tensors = {k: v.detach().to(torch.float32).contiguous() for k, v in state.items()}
        tensors["input_mean"] = torch.from_numpy(mean)
        tensors["input_std"] = torch.from_numpy(std)
        meta = {
            "format": "pt",
            "arxiv_id": P.ARXIV_ID,
            "seed": str(s),
            "activation": "gelu",
            "feature_layers": ",".join(str(v) for v in proto["feature_layers"]),
            "base_model": proto["model"]["id"],
            "base_model_revision": proto["model"]["revision"],
            "license": "mit",
        }
        save_file(tensors, str(Path(model_dir) / f"probe-seed{s}.safetensors"), metadata=meta)
        facts[s] = {"in_dim": in_dim}
    dims = {f["in_dim"] for f in facts.values()}
    if len(dims) != 1:
        raise PackageError(f"probes disagree on the input dimension: {sorted(dims)}")
    return facts


def build_config(res: dict[str, Any], paper: Paper, in_dim: int, files: dict[int, str]) -> dict[str, Any]:
    proto = res["protocol"]
    layers = [int(v) for v in proto["feature_layers"]]
    if in_dim % len(layers):
        raise PackageError("input dimension is not a multiple of the number of feature layers")
    return {
        "architecture": "mlp-probe",
        "arxiv_id": P.ARXIV_ID,
        "base_model": {
            "id": proto["model"]["id"],
            "revision": proto["model"]["revision"],
            "num_layers": P.NUM_LAYERS,
            "hidden_size": in_dim // len(layers),
        },
        "feature": {
            "layers": layers,
            "layer_indexing": "index into output_hidden_states: 0 is the embedding output, 28 is the final layer",
            "concat_order": "the layers in the order listed",
            "position": "hidden state at the first sub-token of the cue word",
            "cue_words": list(proto["cue_words"]),
            "cue_matching": proto["cue_matching"],
            "forward": proto["feature_dtype"],
            "in_dim": in_dim,
            "events_per_rollout": int(proto["events_per_rollout"]),
            "prompt": proto["prompt"],
        },
        "input_normalisation": {
            "type": "z-score",
            "mean_tensor": "input_mean",
            "std_tensor": "input_std",
            "note": "mean and std of the training part of the probe data; input_std already includes the +1e-6",
        },
        "probe": {
            "hidden": [int(v) for v in proto["probe"]["hidden"]],
            "activation": "gelu",
            "output": "one logit per cue (the sigmoid is used only inside the training loss)",
            "state_keys": list(STATE_KEYS),
        },
        "files": {str(s): name for s, name in files.items()},
        "decision_seed": 0,
        "reported_seeds": [s for s in SEEDS if s != 0],
        "exit_rule": {
            "population": proto["population"],
            "statement": proto["exit_rule"],
            "strict": "exit iff logit > threshold",
            "c_grid": [float(c) for c in proto["c_grid"]],
            "scope": "our reading of the exit rule, not the paper's guarantee",
        },
        "answer_cue": proto["answer_cue"],
        "calibration": {s: res["probes"][s] for s in (str(v) for v in SEEDS)},
        "scale": {
            "subset": proto["subset"],
            "train_per_category": paper.raw("run", "train_per_cat"),
            "calib_per_category": paper.raw("run", "calib_per_cat"),
            "scale_pct_of_paper": paper.raw("run", "scale_pct"),
            "probe_problems": paper.raw("run", "probe_problems"),
            "paper_probe_problems": paper.raw("run", "paper_probe_problems"),
        },
        "provenance": {
            "run_id": res["run_id"],
            "run_code_sha": paper.raw("run", "code_sha"),
            "results_space": paper.raw("links", "space_url"),
        },
    }


SNIPPET_LOAD = '''import json

import torch
from safetensors.torch import load_file
from torch import nn

cfg = json.load(open("config.json"))  # run from this folder, or prefix the paths


def load_probe(seed=0):
    t = load_file(cfg["files"][str(seed)])
    h1, h2 = cfg["probe"]["hidden"]
    net = nn.Sequential(nn.Linear(t["0.weight"].shape[1], h1), nn.GELU(), nn.Linear(h1, h2), nn.GELU(), nn.Linear(h2, 1))
    net.load_state_dict({k: v for k, v in t.items() if k in cfg["probe"]["state_keys"]})
    return net.eval(), t["input_mean"], t["input_std"]


@torch.no_grad()
def cue_logits(feats, seed=0):
    """feats: (n, in_dim) float tensor or array, the layers concatenated. Returns one logit per row."""
    net, mean, std = load_probe(seed)
    x = (torch.as_tensor(feats, dtype=torch.float32) - mean) / std
    return net(x).squeeze(-1)


def should_exit(feats, c=0.9, seed=0):
    """The exit rule: strictly above the calibrated threshold for confidence c."""
    return cue_logits(feats, seed) > cfg["calibration"][str(seed)]["thr"][str(c)]
'''

SNIPPET_FEATURE = '''from transformers import AutoModelForCausalLM

base = AutoModelForCausalLM.from_pretrained(
    cfg["base_model"]["id"], revision=cfg["base_model"]["revision"], dtype=torch.bfloat16
).eval()


@torch.no_grad()
def cue_feature(ids, cue_pos):
    """ids: prompt ids + thinking ids; cue_pos: index in ids of the first sub-token of the cue word."""
    hs = base(input_ids=torch.tensor([ids]), output_hidden_states=True, use_cache=False).hidden_states
    return torch.cat([hs[i][0, cue_pos] for i in cfg["feature"]["layers"]]).float()
'''


@contextlib.contextmanager
def _cwd(path: Path):
    here = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(here)


def round_trip(model_dir: Path, feats: np.ndarray, ev: dict[str, np.ndarray], res: dict[str, Any]) -> dict[str, Any]:
    """Load the packaged probes through the card's code and compare with the logits the run saved."""
    import torch

    ns: dict[str, Any] = {}
    with _cwd(model_dir):
        exec(compile(SNIPPET_LOAD, "<model card>", "exec"), ns)  # our own card text, run to prove it is right
    out: dict[str, Any] = {"n_events": int(len(feats)), "logit_tolerance": LOGIT_TOL, "seeds": {}}
    with _cwd(model_dir):
        for s in SEEDS:
            saved = ev[f"logits_seed{s}"].astype(np.float64)
            new = np.concatenate([ns["cue_logits"](torch.from_numpy(feats[i : i + 4096]), s).numpy() for i in range(0, len(feats), 4096)]).astype(np.float64)
            diff = float(np.max(np.abs(new - saved))) if len(saved) else 0.0
            if diff > LOGIT_TOL:
                raise PackageError(f"seed {s}: packaged probe differs from the saved logits by {diff:.3g}")
            flips = {}
            for ck, thr in res["probes"][str(s)]["thr"].items():
                flips[ck] = int(np.sum((new > thr) != (saved > thr)))
            out["seeds"][str(s)] = {"max_abs_logit_diff": diff, "exit_decision_flips_by_c": flips}
    return out


# ---------------------------------------------------------------------------------------------
# cards
# ---------------------------------------------------------------------------------------------
def _fm(items: dict[str, Any], extra: str = "") -> str:
    """YAML front matter for scalars and lists of scalars; `extra` is a verbatim block appended inside it."""
    lines = ["---"]
    for k, v in items.items():
        if isinstance(v, list):
            lines.append(f"{k}:")
            lines.extend(f"- {x}" for x in v)
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    out = "\n".join(lines[:-1]) + "\n" + extra + "---\n"
    return out


def model_card(paper: Paper, cfg: dict[str, Any], rt: dict[str, Any]) -> str:
    d = paper.disp
    layers = cfg["feature"]["layers"]
    cs = [C.ckey(c) for c in cfg["exit_rule"]["c_grid"]]
    cvals = [str(c) for c in cfg["exit_rule"]["c_grid"]]  # the keys used in config.json
    cdisp = [f"{c:.2f}" for c in cfg["exit_rule"]["c_grid"]]  # the same values as shown in the tables
    space = paper.raw("links", "space_url")
    fm = _fm(
        {
            "license": "mit",
            "base_model": f"{cfg['base_model']['id']}  # revision {cfg['base_model']['revision']}",
            "datasets": [P.MATH_ID],
            "tags": [
                "reproduction",
                "lynx",
                "early-exit",
                "chain-of-thought",
                "conformal",
                "probe",
                "safetensors",
                f"arxiv:{P.ARXIV_ID}",
                "neurips-2026",
            ],
        }
    )
    thr_rows = "\n".join(f"| {s} | " + " | ".join(f"{cfg['calibration'][str(s)]['thr'][cv]:.3f}" for cv in cvals) + " |" for s in SEEDS)
    wrong_rows = "\n".join(
        f"| {c} | {d('pins.nominal_' + ck)} | {d('posthoc.wrongcue.seed0.' + ck + '.calib_pct')} | "
        f"{d('posthoc.wrongcue.seed0.' + ck + '.gsm8k_pct')} | {d('posthoc.wrongcue.seed1.' + ck + '.gsm8k_pct')} | "
        f"{d('posthoc.wrongcue.seed2.' + ck + '.gsm8k_pct')} |"
        for c, ck in zip(cdisp, cs, strict=True)
    )
    seed_rows = "\n".join(f"| {s} | {'decides the verdict' if s == 0 else 'reported only'} | {d(f'run.probe{s}.epochs')} | {d(f'run.probe{s}.m0')} |" for s in SEEDS)
    res_rows = "\n".join(
        f"| {c} | {d('ours.seed0.' + ck + '.savings_pp')} | {d('ours.seed0.' + ck + '.acc_pp')} | {d('ours.seed0.' + ck + '.exit_rate_pct')} |"
        for c, ck in zip(cdisp, cs, strict=True)
    )
    bm, h1, h2 = cfg["base_model"], *cfg["probe"]["hidden"]
    max_diff = max(v["max_abs_logit_diff"] for v in rt["seeds"].values())
    flips = sum(sum(v["exit_decision_flips_by_c"].values()) for v in rt["seeds"].values())
    body = f"""# LYNX probe for DeepSeek-R1-Distill-Qwen-1.5B (reduced-scale reproduction)

Three small confidence probes (seeds 0, 1, 2) from our reproduction of the LYNX early-exit method for reasoning models
([arXiv {P.ARXIV_ID}]({paper.raw("links", "arxiv_url")})). A probe reads the hidden state of the base model at a cue word
("hmm", "wait", "alternatively") inside its chain of thought and outputs a logit: how likely a forced answer given now is
correct. Thresholds calibrated on held-out MATH cues turn the logit into an exit decision.

**Verdict of the reproduction: {d("verdict.value")}** ({d("verdict.reason")}). This is a reduced-scale run, so read it as
"not decided", not as a refutation. The full results page, with every number and the pre-registered protocol, is the Space
[{C.SPACE_REPO}]({space}). Data behind this model: [{DATASET_REPO}](https://huggingface.co/datasets/{DATASET_REPO}).

## Honest scale

- Minimal subset: {d("run.train_per_cat")} training and {d("run.calib_per_cat")} calibration problems per MATH category, {d("run.n_categories")} categories,
  which is {d("run.probe_problems")} problems against the paper's {d("run.paper_probe_problems")} ({d("run.scale_pct")}% of the paper's probe scale).
- Probe data: {d("run.n_calib_cues")} calibration cues ({d("run.calib_positive_pct")}% with a correct forced answer); up to
  {cfg["feature"]["events_per_rollout"]} cues per rollout were kept.
- One run, one base model, greedy GSM8K evaluation. The three seeds below differ visibly from each other.
- **This is our exit rule, not the paper's guarantee.** We implemented the rule from the paper's text alone (no upstream
  code): {cfg["exit_rule"]["statement"]}. The coverage statement needs the calibration cues and the cues it is applied to to be
  exchangeable; here calibration is MATH and use is GSM8K (see Limitations).

## Files

| File | What it is |
|---|---|
| `probe-seed0.safetensors` | the probe that decided the verdict |
| `probe-seed1.safetensors`, `probe-seed2.safetensors` | the other two seeds (reported only) |
| `config.json` | feature spec, architecture, z-scoring, calibration (m0, k, threshold per c per seed), provenance, round-trip check |

Each `.safetensors` holds the six MLP tensors (`0.weight`, `0.bias`, `2.weight`, `2.bias`, `4.weight`, `4.bias`) and two
float32 vectors, `input_mean` and `input_std`, of length {cfg["feature"]["in_dim"]}. The training checkpoints were pickles that
hold numpy arrays; the conversion to safetensors is lossless (float32 throughout) and removes the pickle.

## Input and architecture

- Base model: `{bm["id"]}`, revision `{bm["revision"]}` ({bm["num_layers"]} layers, hidden size {bm["hidden_size"]}).
- Feature: the hidden state at the cue's first sub-token, taken from `output_hidden_states` indices {layers} (0 is the embedding
  output, {layers[-1]} the final layer), concatenated in that order: {cfg["feature"]["in_dim"]} numbers. Computed by a
  {cfg["feature"]["forward"]} on the saved prompt plus thinking ids, prompt `{cfg["feature"]["prompt"]}`.
- Normalisation: z-score with `input_mean` and `input_std` (training-part statistics; `input_std` already includes +1e-6).
- Network: Linear({cfg["feature"]["in_dim"]}, {h1}), GELU, Linear({h1}, {h2}), GELU, Linear({h2}, 1). The output is a logit.
- Cue words: {", ".join(cfg["feature"]["cue_words"])}; {cfg["feature"]["cue_matching"]}.

## Calibration

Exit at a cue iff its logit is strictly above the threshold of the chosen confidence `c`. The threshold is the k-th smallest logit among
the incorrect calibration cues, with k = ceil((m0 + 1) c) and m0 the number of incorrect calibration cues. All values are in
`config.json` under `calibration`; the table shows them for the grid.

| Seed | Role | Epochs | m0 |
|---|---|---|---|
{seed_rows}

| Seed | Threshold at c = {" | c = ".join(cdisp)} |
|---|{"---|" * len(cvals)}
{thr_rows}

Seed 0, GSM8K test ({d("pins.n_items")} problems, greedy), from the replay of the saved traces:

| c | Token savings (pp) | Accuracy (%) | Exit rate (%) |
|---|---|---|---|
{res_rows}

## Load and apply at cue tokens

Needs `torch` and `safetensors`. Run from the folder that holds `config.json`.

```python
{SNIPPET_LOAD}```

`feats` is one row per cue, built as described above. To compute a feature from the base model (extra requirement:
`transformers`):

```python
{SNIPPET_FEATURE}```

Online, the decision is taken at a cue token as soon as the whole-word boundary is known; if `should_exit` is true, stop the
thinking, append the answer cue `{cfg["answer_cue"]}` and let the model finish the answer. The full policy, including how
tokens are counted, is in the code bundle of the Space.

Check: loading these files with the code above reproduces the saved logits of all cue events of the GSM8K run (largest
absolute difference {max_diff:.2e}; {flips} exit decisions changed across the {len(SEEDS)} seeds and the {len(cvals)} c values).

## Limitations

- **The wrong-cue rate on GSM8K is above nominal.** At confidence c the calibration promises that about 1 - c of the
  incorrect cues would trigger an exit. On the MATH calibration cues it holds by construction; on GSM8K it does not, so more wrong answers
  are produced early than the nominal level suggests:

| c | Nominal (%) | MATH calibration, seed 0 (%) | GSM8K, seed 0 (%) | GSM8K, seed 1 (%) | GSM8K, seed 2 (%) |
|---|---|---|---|---|---|
{wrong_rows}

- Built from {d("run.probe_problems")} MATH problems (training plus calibration) of one base model and one prompt; thresholds do not transfer to other models, prompts or
  decoding settings.
- The cues come from the first {cfg["feature"]["events_per_rollout"]} cue events of each rollout; later cues were not used for training or replay.
- Features come from a Hugging Face re-forward of saved ids in bf16, not from the serving engine that generated the text.
- GSM8K exits were evaluated by replaying greedy traces (the exit changes nothing before the cue), not by a live online run.
- No claim about other benchmarks, larger models or safety.

## Provenance and licence

Run `{d("run.id")}`, code commit `{d("run.code_sha")}`; the code is bundled in the Space (`code/`). Base model
`{cfg["base_model"]["id"]}` is released under the MIT licence; GSM8K and the MATH training data are MIT as well. These
weights and this card are released under the MIT licence (see `LICENSE`).
"""
    return fm + "\n" + body


def _col_table(cols: list[tuple[str, str, str]]) -> str:
    rows = ["| Column | Type | Meaning |", "|---|---|---|"]
    rows += [f"| `{a}` | {b} | {c} |" for a, b, c in cols]
    return "\n".join(rows)


def dataset_card(paper: Paper, cfg: dict[str, Any], stats: dict[str, Any], c_keys: list[str], features: bool) -> str:
    d = paper.disp
    space = paper.raw("links", "space_url")
    n_items, n_events = stats["n_items"], stats["n_events"]
    event_keys = ", ".join(f"`{k}`" for k in stats["event_keys"])
    configs = "configs:\n" + "".join(
        f"- config_name: {name}\n" + ("  default: true\n" if name == "items" else "") + f"  data_files:\n  - split: test\n    path: data/{name}.jsonl\n"
        for name in ("items", "events", "token_ids")
    )
    fm = _fm(
        {
            "license": "mit",
            "pretty_name": "LYNX reproduction outputs (GSM8K, DeepSeek-R1-Distill-Qwen-1.5B)",
            "language": ["en"],
            "tags": ["reproduction", "lynx", "early-exit", "chain-of-thought", "gsm8k", f"arxiv:{P.ARXIV_ID}", "neurips-2026"],
            "size_categories": ["1K<n<10K"],
            "source_datasets": [P.GSM8K_ID, P.MATH_ID],
            "task_categories": ["text-generation"],
        },
        extra=configs,
    )
    item_cols = [
        ("id", "string", "`gsm8k-test-<row>`: row of the GSM8K `main` test split at the pinned revision"),
        ("gold", "string", "gold final answer (from the GSM8K answer field)"),
        ("n_think", "int", f"thinking tokens of the vanilla chain of thought (greedy, cap {P.THINK_CAP:,})"),
        ("think_text", "string", "the vanilla thinking text (decoded generated tokens, before `</think>`)"),
        ("answer_text", "string", "the answer written after the thinking (after the inserted end-of-thinking text)"),
        ("natural_end", "bool", "the model closed its thinking itself (false: the cap ended it)"),
        ("correct", "bool", "vanilla chain of thought is correct (grader of the run)"),
        ("too_long", "bool", "no boxed answer in the response"),
        ("tokens", "int", "total tokens of the vanilla response under the run's token rule"),
        ("n_cues", "int", "cue words found in `think_text`"),
        ("n_events", "int", f"cue events kept (the first {cfg['feature']['events_per_rollout']})"),
        ("lynx_c<NNN>_exited", "bool", "seed-0 probe exits at some cue (`c097`, `c095`, `c090`, `c080`, `c070` for c = 0.97 ... 0.70)"),
        ("lynx_c<NNN>_event", "int or null", "index of the cue event where it exits (0-based)"),
        ("lynx_c<NNN>_cue_word", "string or null", "that cue word"),
        ("lynx_c<NNN>_token_idx", "int or null", "thinking-token index of the cue's first sub-token"),
        ("lynx_c<NNN>_exit_think_tokens", "int or null", "thinking tokens charged at the exit (through the lookahead token)"),
        ("lynx_c<NNN>_tokens", "int", "total tokens of the LYNX response (the vanilla count when it never exits)"),
        ("lynx_c<NNN>_correct", "bool", "the LYNX response is correct (the vanilla correctness when it never exits)"),
    ]
    event_cols = [
        ("id", "string", "item id"),
        ("event", "int", "0-based cue order inside the item"),
        ("cue_word", "string", "hmm, wait or alternatively"),
        ("token_idx", "int", "thinking-token index of the cue's first sub-token"),
        ("exit_think_tokens", "int", "thinking tokens charged if exiting here"),
        ("exit_cue_tokens", "int", "tokens of the inserted answer cue"),
        ("exit_answer_tokens", "int", "tokens of the forced answer"),
        ("exit_correct", "bool", "the forced answer given at this cue is correct (the label the probe predicts)"),
        ("logit_seed0, logit_seed1, logit_seed2", "float", "probe logit of each seed at this cue"),
    ]
    sizes = "\n".join(f"| `{p}` | {mb:.1f} |" for p, mb in stats["file_mb"])
    excluded = [
        "MATH probe-training and calibration features and rollouts (they live on the run volume, not in the local run folder; "
        "only their calibration logits and labels are here)",
        "DEER `rows.jsonl` for both arms (per-item DEER correctness, tokens and trial tokens are in `per_item.json`)",
        "the per-stage ledger entries and `prefetch.json` (totals are in `ledger.json`, revisions in `results.json`)",
    ]
    if not features:
        excluded.append(f"`{FEATURES_FILE}` (dropped with --no-features; {n_events:,} x {cfg['feature']['in_dim']} float32)")
    ex = "\n".join(f"- {e}" for e in excluded)
    feat_row = (
        f"| `{FEATURES_FILE}` | `feats` ({n_events:,} x {cfg['feature']['in_dim']}, float32): the probe input of every cue event, in `events.jsonl` order, "
        "with `item` and `event`; lets anyone re-run the probes offline |\n"
        if features
        else ""
    )
    body = f"""# LYNX reproduction outputs: GSM8K, DeepSeek-R1-Distill-Qwen-1.5B

Per-item outputs and probe artifacts from a reduced-scale reproduction of LYNX ([arXiv {P.ARXIV_ID}]({paper.raw("links", "arxiv_url")})).
Verdict of the reproduction: **{d("verdict.value")}**; the results page is the Space [{C.SPACE_REPO}]({space}) and the probes are in the model
repo [{MODEL_REPO}](https://huggingface.co/{MODEL_REPO}).

## Contents

| Path | What it is |
|---|---|
| `data/items.jsonl` | one row per GSM8K test problem ({n_items:,} rows): vanilla chain of thought and the seed-0 LYNX exit at each c |
| `data/events.jsonl` | one row per cue event ({n_events:,} rows): cue word, position, label and the three probes' logits |
| `data/token_ids.jsonl` | prompt and thinking token ids of every item (for exact re-forward) |
| `calibration/calib-seed{{0,1,2}}.npz` | `logits` and `labels` of the calibration cues (MATH) for each probe seed; label 1 = forced answer correct |
| `cot_events.npz` | the event arrays behind `events.jsonl`: {event_keys}; `item` indexes the rows of `items.jsonl` |
{feat_row}| `results.json` | the run's summary, protocol values actually used, thresholds, verdict |
| `per_item.json` | column-wise per-item correctness and tokens for CoT, DEER and LYNX at each c (seed 0) |
| `ledger.json` | compute spent |

Sizes (MB): the whole folder is {stats["total_mb"]:.1f} MB.

| File | MB |
|---|---|
{sizes}

## Schema: `data/items.jsonl`

Every row has the same keys; per-c fields are null when the probe never exits. c = 0.97, 0.95, 0.90, 0.80, 0.70 are the keys
{", ".join(f"`{C.ckey(c)}`" for c in c_keys)}.

{_col_table(item_cols)}

## Schema: `data/events.jsonl`

{_col_table(event_cols)}

`data/token_ids.jsonl` has `id`, `prompt_ids` (the chat-templated prompt) and `think_ids` (the generated thinking tokens);
`token_idx` in the other tables indexes `think_ids`.

## Provenance

- Run `{d("run.id")}` on the minimal subset ({d("run.scale_pct")}% of the paper's probe scale), one attempt, code commit `{d("run.code_sha")}`.
  The code is bundled in the Space (`code/`); the bundle differs from that commit only in `{paper.raw("code", "differs_from_run_commit")}`
  (one string literal replaced).
- Base model `{cfg["base_model"]["id"]}` at `{cfg["base_model"]["revision"]}`; GSM8K `{P.GSM8K_ID}` at `{P.GSM8K_REVISION}`; calibration and training
  problems from `{P.MATH_ID}` at `{P.MATH_REVISION}`.
- Generation: greedy, thinking cap {P.THINK_CAP:,} tokens, total cap {P.TOTAL_CAP:,}. The LYNX columns come from replaying the saved greedy
  traces (the trajectory up to an exit cue equals the vanilla one at temperature 0), then a forced answer at that cue.
- This package re-derives the seed-0 LYNX columns and checks them against `per_item.json`, and checks every threshold against
  the saved calibration logits, before writing anything.

## Excluded

{ex}

Nothing was dropped for size: the whole folder is {stats["total_mb"]:.1f} MB.

## Licence

Our outputs (the derived columns, probe logits, calibration data, summaries and this card) are MIT. `think_text` and `answer_text`
are outputs of `{cfg["base_model"]["id"]}`, released under the MIT licence; `gold` and the problem ids come from GSM8K (MIT). These
model texts are shipped exactly as generated, so they can contain characters and phrasings that our own files avoid.
"""
    return fm + "\n" + body


# ---------------------------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------------------------
def _safetensors_header(path: Path) -> str:
    with open(path, "rb") as fh:
        (n,) = struct.unpack("<Q", fh.read(8))
        return fh.read(n).decode("utf-8", errors="replace")


def _npz_findings(rel: str, path: Path) -> list[str]:
    """Member names must pass the text checks and no member may hold object (pickled) data."""
    found = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if C.hygiene_findings(rel, name, []):
                found.append(f"{rel}: member name {name!r} fails the text checks")
            with z.open(name) as fh:
                if b"'|O'" in fh.read(256):
                    found.append(f"{rel}: member {name!r} holds object (pickled) data")
    return found


def scan_hygiene(out: Path, denylist: list[str]) -> list[str]:
    """Em dash (our text only), modal.com/apps, home paths, emails, tokens and denylisted strings. Reports file:line only."""
    found: list[str] = []
    for f in sorted(out.rglob("*")):
        if not f.is_file() or f.name == MARKER:
            continue
        rel = f.relative_to(out).as_posix()
        if f.suffix == ".safetensors":
            found += C.hygiene_findings(rel, _safetensors_header(f), denylist)
        elif f.suffix == ".npz":
            found += _npz_findings(rel, f)
        else:
            text = f.read_bytes().decode("utf-8")  # bytes, so a CRLF is seen and not folded away
            if "\r" in text:
                found.append(f"{rel}: carriage return (CRLF) in a text file")
            if f.suffix != ".jsonl":
                found += C.hygiene_findings(rel, text, denylist)
                continue
            found += C.hygiene_findings(rel, text, denylist, check_em_dash=False)
            stripped = []
            for line in text.split("\n"):
                if not line.strip():
                    stripped.append("")
                    continue
                obj = json.loads(line)
                stripped.append(json.dumps({k: v for k, v in obj.items() if k not in EXEMPT_FIELDS}, ensure_ascii=False))
            found += [x for x in C.hygiene_findings(rel, "\n".join(stripped), [], check_em_dash=True) if x.endswith("em dash")]
    return found


# ---------------------------------------------------------------------------------------------
# output folder and writing
# ---------------------------------------------------------------------------------------------
def prepare_out(out: Path, inputs: list[Path]) -> Path:
    out = Path(out).resolve()
    for p in inputs:
        rp = Path(p).resolve()
        if out == rp or out in rp.parents or rp in out.parents:
            raise PackageError(f"--out {out} overlaps the input folder {rp}")
    if out.exists():
        if not out.is_dir():
            raise PackageError(f"--out {out} exists and is not a folder")
        if any(out.iterdir()) and not (out / MARKER).is_file():
            raise PackageError(f"--out {out} is not empty and has no {MARKER} marker; refusing to clear it")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARKER).write_text("written by tools/package_e7.py; this folder may be cleared by it\n", encoding="utf-8", newline="\n")
    return out


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as fh:
        for r in rows:
            fh.write((json.dumps(r, ensure_ascii=False) + "\n").encode("utf-8"))


def file_sizes(root: Path) -> list[tuple[str, float]]:
    return [(f.relative_to(root).as_posix(), f.stat().st_size / 1e6) for f in sorted(root.rglob("*")) if f.is_file() and f.name != MARKER]


def check_loadable(data_dir: Path, expect: dict[str, int]) -> dict[str, int]:
    """The three JSONL tables must load as columnar tables (what the Hub viewer does). Skipped when pyarrow is absent."""
    try:
        import pyarrow.json as pj
    except ImportError:
        return {}
    got = {}
    for name, n in expect.items():
        tb = pj.read_json(str(data_dir / "data" / f"{name}.jsonl"))
        if tb.num_rows != n:
            raise PackageError(f"{name}.jsonl loads with {tb.num_rows} rows, expected {n}")
        got[name] = tb.num_rows
    return got


def package(
    run_dir: Path,
    cot_dir: Path,
    out: Path,
    paper_path: Path,
    denylist: list[str],
    *,
    features: bool = True,
    max_mb: float = 500.0,
) -> dict[str, Any]:
    paper = Paper.load(paper_path)
    run = load_run(run_dir)
    cot = load_cot(cot_dir)
    res = run["results"]
    if res["run_id"] != paper.raw("run", "id"):
        raise PackageError("results.json run_id differs from paper_vs_ours.json")
    built = check_and_build(run, cot, paper)

    out = prepare_out(out, [Path(run_dir), Path(cot_dir)])
    model_dir, data_dir = out / "model", out / "dataset"
    model_dir.mkdir()
    facts = convert_probes(run["dir"], model_dir, res)
    in_dim = facts[0]["in_dim"]
    files = {s: f"probe-seed{s}.safetensors" for s in SEEDS}
    cfg = build_config(res, paper, in_dim, files)
    write_text(model_dir / "config.json", json.dumps(cfg, indent=2) + "\n")
    rt = round_trip(model_dir, cot["feats"], run["events"], res)
    cfg["round_trip_check"] = rt
    write_text(model_dir / "config.json", json.dumps(cfg, indent=2) + "\n")
    license_text = (C.P2_FINAL / "LICENSE").read_text(encoding="utf-8")
    write_text(model_dir / "LICENSE", license_text)
    write_text(model_dir / "README.md", model_card(paper, cfg, rt))

    write_jsonl(data_dir / "data" / "items.jsonl", built["items"])
    write_jsonl(data_dir / "data" / "events.jsonl", built["events"])
    write_jsonl(data_dir / "data" / "token_ids.jsonl", built["token_ids"])
    for s in SEEDS:
        (data_dir / "calibration").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(run_dir) / f"calib-seed{s}.npz", data_dir / "calibration" / f"calib-seed{s}.npz")
    for name in ("cot_events.npz", "results.json", "per_item.json", "ledger.json"):
        shutil.copyfile(Path(run_dir) / name, data_dir / name)
    if features:
        (data_dir / "features").mkdir(parents=True, exist_ok=True)
        np.savez(
            data_dir / FEATURES_FILE,
            feats=cot["feats"].astype(np.float32),
            item=built["item_idx"].astype(np.int64),
            event=run["events"]["event"].astype(np.int32),
        )
    write_text(data_dir / "LICENSE", license_text)
    stats = {"n_items": len(built["items"]), "n_events": len(built["events"]), "event_keys": sorted(run["events"])}
    stats["file_mb"] = file_sizes(data_dir)
    stats["total_mb"] = sum(mb for _, mb in stats["file_mb"])
    write_text(data_dir / "README.md", dataset_card(paper, cfg, stats, built["c_keys"], features))

    loaded = check_loadable(data_dir, {"items": stats["n_items"], "events": stats["n_events"], "token_ids": stats["n_items"]})
    findings = scan_hygiene(out, denylist)
    if findings:
        raise PackageError("hygiene findings:\n  " + "\n  ".join(findings))
    total = sum(mb for _, mb in file_sizes(out))
    if total > max_mb:
        raise PackageError(f"staged output is {total:.0f} MB, over the {max_mb:.0f} MB budget")
    return {"out": out, "total_mb": total, "round_trip": rt, "loadable_rows": loaded, "files": file_sizes(out), "stats": stats}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--cot-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--paper", default=str(C.P2_FINAL / "paper_vs_ours.json"), help="paper_vs_ours.json (single source of numbers)")
    ap.add_argument("--denylist", default=None, help="path of the local denylist file (required unless --no-denylist)")
    ap.add_argument("--no-denylist", action="store_true")
    ap.add_argument("--no-features", action="store_true", help="do not ship the GSM8K cue features")
    ap.add_argument("--max-mb", type=float, default=500.0)
    args = ap.parse_args(argv)
    if args.no_denylist:
        deny: list[str] = []
        print("package_e7: WARNING denylist check skipped (--no-denylist)")
    else:
        if not args.denylist or not Path(args.denylist).is_file():
            print("package_e7: give --denylist PATH (an existing file) or --no-denylist", file=sys.stderr)
            return 2
        deny = C.load_denylist(Path(args.denylist))
        if not deny:
            print("package_e7: the denylist file has no entries", file=sys.stderr)
            return 2
    try:
        info = package(
            Path(args.run_dir),
            Path(args.cot_dir),
            Path(args.out),
            Path(args.paper),
            deny,
            features=not args.no_features,
            max_mb=args.max_mb,
        )
    except PackageError as e:
        print(f"package_e7: FAILED: {e}", file=sys.stderr)
        return 1
    print(f"package_e7: staged {len(info['files'])} files, {info['total_mb']:.1f} MB, in {info['out']}")
    for rel, mb in info["files"]:
        print(f"  {mb:9.3f} MB  {rel}")
    print(f"  pyarrow load check: {info['loadable_rows'] or 'skipped (pyarrow not installed)'}")
    for s, v in info["round_trip"]["seeds"].items():
        print(f"  round trip seed {s}: max |dlogit| {v['max_abs_logit_diff']:.2e}, flips by c {v['exit_decision_flips_by_c']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
