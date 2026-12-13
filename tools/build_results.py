#!/usr/bin/env python3
"""Results to landing page for the C-GRPO reproduction (PLAN s6.4 G2b, s6.6 item 2, s10). Local, $0, CPU.

    python tools/build_results.py --run-id seed0 [--run-id seed1 ...] --results-dir results --out spaces/E1-final

Reads results/<run-id>/{train_cgrpo,eval_cgrpo,train_g32,eval_g32,eval_base,verdict}.json and writes into --out:
    paper_vs_ours.json   the single source: every number the pages show, with display strings and statuses
    results.json         machine-readable paper-vs-ours file (claim_id, reported, measured, tolerance, entrypoint,
                         hardware, runtime_min, metrics), derived from paper_vs_ours.json only
    run.sh               entry point (dry-run plan, Modal commands), copied from tools/templates/E1-run.sh
    logs/                every Modal run log, scrubbed (tools/log_bundle.py), and a generated INDEX.md/INDEX.html
    trackio_metrics.json the same numbers flattened (summary) plus per-step series, for tools/log_trackio.py
    figures/*.png|svg    k-bar over steps, accuracy bars, $ per verdict (+ a .data.json sidecar each)
    README.md REPORT.md  rendered from tools/templates only; index.html, REPORT.html, logs/INDEX.html
    the pre-registration files (verdict.py, tests, patches, LICENSE) copied unchanged
    code/                the runnable C-GRPO code bundle with MANIFEST.sha256 (tools/bundle_code.py)
Missing seeds or stages render as "pending"; smoke results are refused ("smoke-refused") unless --allow-smoke,
which adds a SMOKE banner and refuses --out spaces/E1-final. Verdicts come from verdict.py only.
Human prose lives in <!-- HUMAN: name --> blocks and survives a re-render.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import bundle_code as BC
import e1_common as C
import log_bundle as LB
import recheck_helpers as RH
from e1_common import L, P, V, Doc

BOOT_B = V.DEFAULT_B
ACC_CI_SEED = 2  # accuracy CIs (the verdict keeps seeds 0 and 1)
MA_WINDOW = 10
ARMS = ("cgrpo", "g32")
INPUT_FILES = ("train_cgrpo", "eval_cgrpo", "train_g32", "eval_g32", "eval_base", "verdict")
PREREG_FILES = ("verdict.py", "test_cgrpo_verdict.py", "LICENSE", "ruff.toml")
LOCKFILE = C.CGRPO / "requirements.lock"  # copied unchanged (the Space's Environment item)
RUN_SH_TEMPLATE = C.TEMPLATES_DIR / "E1-run.sh"  # the Space's entry point, copied unchanged
RESULTS_JSON_NAME = "results.json"
RECHECK_SUMMARY = C.CGRPO / "recheck_summary.json"  # compact output of cgrpo-repro/recheck_analyze.py (supplementary)
RECHECK_CONFIGS = ("A", "B", "P", "Q", "R")
RECHECK_DATASET = f"{C.HF_USER}/repro-{C.ARXIV_ID}-cgrpo-mlintern-check"  # public
RECHECK_TABLE = (  # (contrast id, label) rows of the report table
    ("ours_to_a", "Our evaluation to A (batch, padding id, order)"),
    ("a_to_p", "A to P: prompt, penalty 1.00"),
    ("a_to_b", "A to B: penalty 1.05, our prompt"),
    ("p_to_q", "P to Q: penalty 1.05, re-check prompt"),
    ("b_to_q", "B to Q: prompt, penalty 1.05"),
    ("p_vs_mli", "P to the re-check"),
    ("q_vs_mli", "Q to the re-check"),
    ("ours_to_mli", "Our evaluation to the re-check (the gap)"),
    ("r_ours_to_a", "Shared items: our evaluation to A"),
    ("r_a_to_p", "Shared items: A to P"),
    ("r_p_to_q", "Shared items: P to Q"),
    ("r_a_to_b", "Shared items: A to B"),
    ("r_b_to_q", "Shared items: B to Q"),
    ("q_to_r", "Shared items: Q to R (merged to unmerged)"),
    ("r_to_mli", "Shared items: R to the re-check"),
    ("r_ours_to_mli", "Shared items: our evaluation to the re-check"),
)
# contrast ids of recheck_summary.json that the page text quotes
RECHECK_CONTRASTS = (
    "ours_to_a", "a_to_p", "a_to_b", "p_to_q", "b_to_q", "p_vs_mli", "q_vs_mli", "ours_to_mli",
    "r_ours_to_a", "r_a_to_p", "r_p_to_q", "r_a_to_b", "r_b_to_q", "q_to_r", "r_to_mli", "r_ours_to_mli",
)
RESULTS_CLAIM_ID = f"{C.ARXIV_ID}/table-7"  # the paper's Table 7 (page 19) carries the claim card numbers
HARDWARE = f"1x {P.GPU_STRING.rstrip('!')} (Modal)"  # P.GPU_STRING is Modal's no-upgrade spelling, H100!


class BuildError(Exception):
    pass


# ---------------------------------------------------------------------------------------
# reading inputs
# ---------------------------------------------------------------------------------------
def load_inputs(
    results_dir: Path, rid: str, allow_smoke: bool
) -> Tuple[Dict[str, Optional[dict]], Dict[str, str], bool]:
    """(data by name, state by name, smoke_used). state: ok | pending | smoke-refused."""
    data: Dict[str, Optional[dict]] = {}
    state: Dict[str, str] = {}
    smoke_used = False
    for name in INPUT_FILES:
        p = results_dir / rid / f"{name}.json"
        if not p.is_file():
            data[name], state[name] = None, "pending"
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("smoke") and not allow_smoke:
            data[name], state[name] = None, "smoke-refused"
        else:
            data[name], state[name] = d, "ok"
            smoke_used = smoke_used or bool(d.get("smoke"))
    if state["train_cgrpo"] != "ok" or state["eval_cgrpo"] != "ok" or state["eval_g32"] != "ok":
        # verdict.json cannot be trusted without its inputs
        if state["verdict"] == "ok":
            data["verdict"], state["verdict"] = None, "pending"
    return data, state, smoke_used


def _g(d: Optional[dict], key: str) -> Any:
    return None if d is None else d.get(key)


def pct(x: Optional[float]) -> Optional[float]:
    return None if x is None else 100.0 * float(x)


def mean(xs: Sequence[float]) -> Optional[float]:
    return (sum(xs) / len(xs)) if xs else None


def trailing_mean(xs: Sequence[float], w: int) -> List[float]:
    out = []
    for i in range(len(xs)):
        seg = xs[max(0, i - w + 1): i + 1]
        out.append(sum(seg) / len(seg))
    return out


def kbar_stats(train: Optional[dict]) -> Optional[Dict[str, float]]:
    """verdict.py's k-bar statistic on this arm alone (None when the 251-300 window is incomplete)."""
    if not train or not train.get("train_metrics"):
        return None
    per_prompt, n_steps = V.window_per_prompt(train["train_metrics"])
    if n_steps != V.WINDOW[1] - V.WINDOW[0] + 1:
        return None
    return V.k_bar_stats(per_prompt)


def acc_stats(items: List[dict], key: str) -> Optional[Dict[str, float]]:
    vals = [float(it[key]) for it in items if it.get(key) is not None]
    if not vals:
        return None
    m, lo, hi = V.bootstrap_mean_ci(vals, b=BOOT_B, seed=ACC_CI_SEED)
    return {"pct": 100 * m, "lo": 100 * lo, "hi": 100 * hi, "n": len(vals)}


def h100_h(usd: Optional[float]) -> Optional[float]:
    return None if usd is None else usd / L.rate_usd_per_hour()


def train_time_h(rec: Optional[dict]) -> Optional[float]:
    """Recorded training time of one arm in hours: the logged per-step seconds plus the calibration seconds the
    record carries. Model loading, evaluation, queueing and the steps lost to a restart are not in it. None unless
    every one of the logged steps has a time."""
    steps = (rec or {}).get("train_metrics") or []
    if not steps or any(s.get("step_seconds") is None for s in steps):
        return None
    return (sum(float(s["step_seconds"]) for s in steps) + float(rec.get("calibration_seconds") or 0.0)) / 3600.0


# ---------------------------------------------------------------------------------------
# one run
# ---------------------------------------------------------------------------------------
def put_arm_train(doc: Doc, base: str, tr: Optional[dict], st: str) -> None:
    km = kbar_stats(tr)
    metrics = (tr or {}).get("train_metrics") or []
    kg = [float(r["k_generated_mean"]) for r in metrics]
    miss_k = st if st != "ok" else "pending"
    doc.put(f"{base}.status", _g(tr, "status"), missing=st)
    doc.put(f"{base}.steps_done", _g(tr, "steps_done"), "int", missing=st)
    doc.put(f"{base}.attempts", _g(tr, "attempts"), "int", missing=st)
    doc.put(f"{base}.workspace", _g(tr, "workspace"), missing=st)
    doc.put(f"{base}.k_bar", km and km["k_bar"], "f2", missing=miss_k)
    doc.put(f"{base}.L_k", km and km["L_k"], "f2", missing=miss_k)
    doc.put(f"{base}.U_k", km and km["U_k"], "f2", missing=miss_k)
    doc.put(f"{base}.k_mean_all_steps", mean(kg), "f2", missing=st)
    doc.put(f"{base}.k_step_300_generated", V.step_value(metrics, 300) if metrics else None, "f2", missing=miss_k)
    doc.put(f"{base}.calibration_seconds", _g(tr, "calibration_seconds"), "int", missing=st)
    usd = _g(tr, "ledger_usd")
    doc.put(f"{base}.ledger_usd", usd, "f2", missing=st)
    doc.put(f"{base}.h100_h", h100_h(usd), "f2", missing=st)


def put_arm_eval(doc: Doc, base: str, ev: Optional[dict], st: str) -> None:
    items = (ev or {}).get("items") or []
    ave = acc_stats(items, "ave")
    gre = acc_stats(items, "greedy")
    doc.put(f"{base}.status", _g(ev, "status"), missing=st)
    doc.put(f"{base}.n_items", _g(ev, "n_items"), "int", missing=st)
    doc.put(f"{base}.n_ave_items", _g(ev, "n_ave_items"), "int", missing=st)
    miss_a = st if st != "ok" else "not recorded"
    doc.put(f"{base}.ave32_pct", ave and ave["pct"], "f1", missing=miss_a)
    doc.put(f"{base}.ave32_lo", ave and ave["lo"], "f1", missing=miss_a)
    doc.put(f"{base}.ave32_hi", ave and ave["hi"], "f1", missing=miss_a)
    doc.put(f"{base}.greedy_pct", gre and gre["pct"], "f1", missing=miss_a)
    doc.put(f"{base}.greedy_lo", gre and gre["lo"], "f1", missing=miss_a)
    doc.put(f"{base}.greedy_hi", gre and gre["hi"], "f1", missing=miss_a)
    miss_t = st if st != "ok" else "not recorded"
    doc.put(f"{base}.trunc_sampled_pct", pct(_g(ev, "trunc_rate_sampled")), "f1", missing=miss_t)
    doc.put(f"{base}.trunc_greedy_pct", pct(_g(ev, "trunc_rate_greedy")), "f1", missing=miss_t)
    usd = _g(ev, "ledger_usd")
    doc.put(f"{base}.ledger_usd", usd, "f2", missing=st)
    doc.put(f"{base}.h100_h", h100_h(usd), "f2", missing=st)


def put_series(doc: Doc, base: str, tr: Optional[dict]) -> None:
    metrics = (tr or {}).get("train_metrics") or []
    if not metrics:
        return
    kg = [float(r["k_generated_mean"]) for r in metrics]
    doc.put_raw(f"{base}.steps", [int(r["step"]) for r in metrics])
    doc.put_raw(f"{base}.k_generated_mean", kg)
    doc.put_raw(f"{base}.k_generated_ma{MA_WINDOW}", trailing_mean(kg, MA_WINDOW))
    doc.put_raw(f"{base}.k_consumed_mean", [float(r["k_consumed_mean"]) for r in metrics])
    for key in ("avg_reward", "loss", "kl", "step_seconds", "ledger_usd"):
        doc.put_raw(f"{base}.{key}", [None if r.get(key) is None else float(r[key]) for r in metrics])


def compute_verdict(data: Dict[str, Optional[dict]], state: Dict[str, str]) -> Tuple[Optional[dict], str, str, bool]:
    """(verdict dict or None, reason when None, status when None, verdict.json in sync)."""
    need = ("train_cgrpo", "eval_cgrpo", "eval_g32")
    for n in need:
        if data[n] is None:
            kind = state[n]
            why = ("Pending: smoke results are never a verdict input" if kind == "smoke-refused"
                   else f"Pending: waiting for {n}.json")
            return None, why, kind, False
    try:
        res = V.compute_verdict(data["train_cgrpo"]["train_metrics"], data["eval_cgrpo"], data["eval_g32"])
    except V.VerdictInputError as exc:
        return None, f"Pending: verdict.py refused: {exc}", "pending", False
    in_sync = True
    if data.get("verdict") is not None:
        saved = data["verdict"]
        in_sync = (saved.get("verdict") == res["verdict"]
                   and json.dumps(saved.get("primary"), sort_keys=True) == json.dumps(res["primary"], sort_keys=True))
        if not in_sync:
            raise BuildError("verdict.json differs from a recomputation with verdict.py; refuse to render "
                             "(re-run verdict.py or remove the stale verdict.json)")
    return res, "", "ok", in_sync


def put_verdict(doc: Doc, base: str, res: Optional[dict], why: str, kind: str, in_sync: bool) -> None:
    pri = (res or {}).get("primary") or {}
    k, d, mag = pri.get("k"), pri.get("D"), pri.get("magnitude")
    if res is None:
        doc.put(f"{base}.value", "PENDING", status=kind if kind != "ok" else "pending")
        doc.put(f"{base}.reason", why, status=kind if kind != "ok" else "pending")
    else:
        doc.put(f"{base}.value", res["verdict"])
        doc.put(f"{base}.reason", pri.get("reason", ""))
    miss = kind if kind != "ok" else "pending"
    doc.put(f"{base}.k_bar", k and k["k_bar"], "f2", missing=miss)
    doc.put(f"{base}.L_k", k and k["L_k"], "f2", missing=miss)
    doc.put(f"{base}.U_k", k and k["U_k"], "f2", missing=miss)
    doc.put(f"{base}.n_prompts", k and k["n_prompts"], "int", missing=miss)
    doc.put(f"{base}.D_pp", d and d["D_pp"], "s2", missing=miss)
    doc.put(f"{base}.L_D", d and d["L_D"], "s2", missing=miss)
    doc.put(f"{base}.U_D", d and d["U_D"], "s2", missing=miss)
    doc.put(f"{base}.n_items", d and d["n_items"], "int", missing=miss)
    word = lambda b: "contains" if b else "does not contain"  # noqa: E731
    doc.put(f"{base}.magnitude.k_word", mag and word(mag["k_bar_ci_contains_10.4"]), missing=miss)
    doc.put(f"{base}.magnitude.d_word", mag and word(mag["D_ci_contains_+2.4pp"]), missing=miss)
    margin_pos = None if not d else ("inside" if d["L_D"] <= V.D_MARGIN_PP <= d["U_D"]
                                     else ("below" if V.D_MARGIN_PP < d["L_D"] else "above"))
    doc.put(f"{base}.magnitude.margin_pos", margin_pos, missing=miss)  # where the pre-registered margin sits vs D's CI
    sec = pri.get("secondary") or {}
    doc.put(f"{base}.k_step_300_generated", sec.get("k_step_300_generated"), "f2", missing=miss)
    doc.put(f"{base}.k_bar_consumed", sec.get("k_bar_consumed_251_300"), "f2", missing=miss)
    gr = (res or {}).get("secondary_greedy") or {}
    gd = gr.get("D") or {}
    miss_g = miss if res is None else "not recorded"
    doc.put(f"{base}.greedy.value", gr.get("verdict"), missing=miss_g)
    doc.put(f"{base}.greedy.D_pp", gd.get("D_pp"), "s2", missing=miss_g)
    doc.put(f"{base}.greedy.L_D", gd.get("L_D"), "s2", missing=miss_g)
    doc.put(f"{base}.greedy.U_D", gd.get("U_D"), "s2", missing=miss_g)
    doc.put(f"{base}.json_in_sync", in_sync if res is not None else None, "yn", missing=miss)


PIN_FIELDS = (
    ("steps", "int"), ("k_max", "int"), ("lora_r", "int"), ("lora_alpha", "int"), ("lora_dropout", "f2"),
    ("lr", "sci"), ("beta_kl", "f2"), ("batch_size", "int"), ("n_train", "int"), ("n_cal", "int"),
    ("recalibrate_every", "int"), ("max_new_tokens", "int"), ("temperature", "f1"), ("top_p", "f1"),
)


def pin_mismatches(rec: Optional[dict], label: str) -> List[str]:
    """Differences between a (non-smoke) record's protocol and the pre-registered pins (PLAN s3.1, T7).
    A labelled --scale-deviation run may differ in `steps` only; that is shown under Honest scale."""
    if not rec or rec.get("smoke"):
        return []
    proto = rec.get("protocol") or {}
    tc = proto.get("trainconfig") or {}
    scale_dev = bool(proto.get("scale_deviation"))
    mism: List[str] = []
    for key, want in P.TRAINCONFIG_PINS.items():
        if key in tc and not (key == "steps" and scale_dev):
            got = tuple(tc[key]) if isinstance(want, tuple) else tc[key]
            if got != want:
                mism.append(f"{label}: {key}: run record {got!r} != pin {want!r}")
    for key, want in (("eval_temperature", P.EVAL_TEMPERATURE), ("eval_top_p", P.EVAL_TOP_P),
                      ("baseline_n_rollouts", P.BASELINE_N_ROLLOUTS), ("epsilon", P.EPSILON),
                      ("model_snapshot_sha", P.MODEL_SNAPSHOT_SHA), ("upstream_sha", P.UPSTREAM_SHA),
                      ("dataset_revision", P.DATASET_REVISION)):
        if key in proto and proto[key] != want:
            mism.append(f"{label}: {key}: run record {proto[key]!r} != pin {want!r}")
    if proto.get("reward_set") is not None and tuple(proto["reward_set"]) != P.REWARD_SET:
        mism.append(f"{label}: reward_set differs from {{1, 0, -1}}")
    if scale_dev and tc.get("steps") == P.TRAINCONFIG_PINS["steps"]:
        mism.append(f"{label}: scale_deviation is set but steps equals the pin")
    return mism


def put_protocol(doc: Doc, base: str, rec: Optional[dict], st: str) -> None:
    """Protocol values actually used (run record)."""
    proto = (rec or {}).get("protocol") or {}
    tc = proto.get("trainconfig") or {}
    for key, fmt in PIN_FIELDS:  # k_max is recorded at the protocol top level, not in trainconfig
        doc.put(f"{base}.{key}", tc[key] if key in tc else proto.get(key), fmt, missing=st)
    for key, fmt in (("eval_temperature", "f1"), ("eval_top_p", "f1"), ("eval_ave_k", "int"),
                     ("calib_batch_size", "int"), ("epsilon", "f2"), ("baseline_n_rollouts", "int"),
                     ("seed", "int")):
        doc.put(f"{base}.{key}", proto.get(key), fmt, missing=st)
    for key in ("delta_mode", "eval_rung", "model_snapshot_sha", "dataset_revision", "upstream_sha"):
        doc.put(f"{base}.{key}", proto.get(key), missing=st)
    for key in ("repo_commit", "lock_sha256"):
        doc.put(f"{base}.{key}", (rec or {}).get(key), missing=st)
    doc.put(f"{base}.reward_set", " ".join(f"{x:g}" for x in proto["reward_set"]) if proto.get("reward_set") else None,
            missing=st)
    doc.put(f"{base}.final_recalibration", proto.get("final_recalibration"), "yn", missing=st)
    doc.put(f"{base}.in_loop_eval", proto.get("in_loop_eval"), "yn", missing=st)
    doc.put(f"{base}.scale_deviation", proto.get("scale_deviation"), "yn", missing=st)


def build_run(doc: Doc, rid: str, results_dir: Path, allow_smoke: bool) -> bool:
    """Fill runs.<rid>.*; returns True when smoke data was used."""
    data, state, smoke_used = load_inputs(results_dir, rid, allow_smoke)
    base = f"runs.{rid}"
    doc.put(f"{base}.run_id", rid)
    doc.put(f"{base}.smoke", smoke_used, "yn")
    for name in INPUT_FILES:
        doc.put_raw(f"{base}.inputs.{name}", state[name])
    # arms
    for arm in ARMS:
        put_arm_train(doc, f"{base}.arms.{arm}.train", data[f"train_{arm}"], state[f"train_{arm}"])
        put_arm_eval(doc, f"{base}.arms.{arm}.eval", data[f"eval_{arm}"], state[f"eval_{arm}"])
        put_series(doc, f"{base}.series.{arm}", data[f"train_{arm}"])
    put_arm_eval(doc, f"{base}.arms.base.eval", data["eval_base"], state["eval_base"])
    # derived rollout reduction vs the G=32 arm's own k-bar
    kc = kbar_stats(data["train_cgrpo"])
    kg = kbar_stats(data["train_g32"])
    red = None
    if kc and kg:
        red = {"pct": 100 * (1 - kc["k_bar"] / kg["k_bar"]),
               "lo": 100 * (1 - kc["U_k"] / kg["k_bar"]), "hi": 100 * (1 - kc["L_k"] / kg["k_bar"])}
    for key in ("pct", "lo", "hi"):
        doc.put(f"{base}.reduction.{key}", red and red[key], "f1")
    # verdict
    res, why, kind, in_sync = compute_verdict(data, state)
    put_verdict(doc, f"{base}.verdict", res, why, kind, in_sync)
    # cost per verdict (the four verdict-input ledgers) and the base-eval extra
    parts = [(_g(data[n], "ledger_usd")) for n in ("train_cgrpo", "eval_cgrpo", "train_g32", "eval_g32")]
    total = sum(parts) if all(x is not None for x in parts) else None
    doc.put(f"{base}.cost.per_verdict_usd", total, "f2")
    doc.put(f"{base}.cost.per_verdict_h100_h", h100_h(total), "f2")
    times = {arm: train_time_h(data[f"train_{arm}"]) for arm in ARMS}
    for arm in ARMS:
        doc.put(f"{base}.cost.train_time_h.{arm}", times[arm], "f1")
    doc.put(f"{base}.cost.train_time_h.longest",
            max(times.values()) if all(x is not None for x in times.values()) else None, "f1")
    for arm in ARMS:
        tu, eu = _g(data[f"train_{arm}"], "ledger_usd"), _g(data[f"eval_{arm}"], "ledger_usd")
        a = tu + eu if tu is not None and eu is not None else None
        doc.put(f"{base}.arms.{arm}.total_usd", a, "f2")
        doc.put(f"{base}.arms.{arm}.total_h100_h", h100_h(a), "f2")
    # protocol record (from whichever train record exists)
    rec = data["train_cgrpo"] or data["train_g32"]
    put_protocol(doc, f"{base}.protocol", rec, "pending")
    mism: List[str] = []
    for name in INPUT_FILES[:-1]:  # every record present: both train files, all eval files
        mism += pin_mismatches(data[name], name)
    doc.put_raw(f"{base}.protocol_mismatches", mism)
    # honest scale
    doc.put(f"{base}.scale.eval_items_expected", _g(data["eval_cgrpo"] or data["eval_g32"], "n_items_expected"), "int")
    doc.put(f"{base}.scale.eval_rung", _g(data["eval_cgrpo"] or data["eval_g32"], "eval_rung"))
    pend = [f"{n}.json: {state[n]}" for n in INPUT_FILES if state[n] != "ok"]
    doc.put_raw(f"{base}.pending_reasons", pend)
    return smoke_used


def greedy_vs_reference(ev_c: Optional[dict], ref_g32: Optional[dict]) -> Optional[Dict[str, float]]:
    """Unpaired-seed D on the greedy metric against the headline run's G=32 eval (labelled secondary)."""
    if not ev_c or not ref_g32:
        return None
    a = {it["item_id"]: it.get("greedy") for it in ev_c.get("items", [])}
    b = {it["item_id"]: it.get("greedy") for it in ref_g32.get("items", [])}
    ids = sorted(i for i in a if i in b and a[i] is not None and b[i] is not None)
    if not ids:
        return None
    return V.paired_d_stats([float(a[i]) for i in ids], [float(b[i]) for i in ids])


def put_seeds(doc: Doc, run_ids: List[str], results_dir: Path, allow_smoke: bool) -> None:
    head = run_ids[0]
    ref_g32, _, _ = load_inputs(results_dir, head, allow_smoke)
    ref = ref_g32["eval_g32"]
    for rid in run_ids:
        data, state, _ = load_inputs(results_dir, rid, allow_smoke)
        base = f"runs.{rid}.vs_headline_g32"
        if rid == head or data["eval_g32"] is not None:
            for k in ("D_pp", "L_D", "U_D", "n_items"):
                doc.put(f"{base}.{k}", None, missing="n/a")
            continue
        st = greedy_vs_reference(data["eval_cgrpo"], ref)
        miss = "pending" if state["eval_cgrpo"] != "ok" else ("pending" if ref is None else "not recorded")
        doc.put(f"{base}.D_pp", st and st["D_pp"], "s2", missing=miss)
        doc.put(f"{base}.L_D", st and st["L_D"], "s2", missing=miss)
        doc.put(f"{base}.U_D", st and st["U_D"], "s2", missing=miss)
        doc.put(f"{base}.n_items", st and st["n_items"], "int", missing=miss)
    # seed aggregates
    kbars = [doc.get(f"runs.{r}.arms.cgrpo.train.k_bar") for r in run_ids]
    kbars = [x for x in kbars if x is not None]
    doc.put("seeds.n_runs_requested", len(run_ids), "int")
    doc.put("seeds.n_with_k_bar", len(kbars), "int")
    doc.put("seeds.k_bar_mean", mean(kbars), "f2")
    doc.put("seeds.k_bar_min", min(kbars) if kbars else None, "f2")
    doc.put("seeds.k_bar_max", max(kbars) if kbars else None, "f2")
    paired = [(r, doc.get(f"runs.{r}.verdict.value")) for r in run_ids
              if doc.status.get(f"runs.{r}.verdict.value") == "ok"]
    doc.put("seeds.n_paired_verdicts", len(paired), "int")
    if len(paired) >= 2:
        vals = {v for _, v in paired}
        agree = len(vals) == 1
        comb = next(iter(vals)) if agree else V.INCONCLUSIVE
        why = "all paired seeds agree" if agree else "paired seeds disagree"
        doc.put("seeds.combined_verdict", comb)
        doc.put("seeds.combined_reason", why)
    else:
        doc.put("seeds.combined_verdict", None, missing="pending")
        doc.put("seeds.combined_reason", "needs at least two completed paired seeds", status="pending")


def put_reference(doc: Doc) -> None:
    pp = C.PAPER
    doc.put("reference.paper.k_bar_rollouts", pp["k_bar_rollouts"], "f1")
    doc.put("reference.paper.g32_rollouts", pp["g32_rollouts"], "int")
    doc.put("reference.paper.reduction_pct", pp["reduction_pct"], "int")
    doc.put("reference.paper.pass1_cgrpo_pct", pp["pass1_cgrpo_pct"], "f1")
    doc.put("reference.paper.pass1_g32_pct", pp["pass1_g32_pct"], "f1")
    doc.put("reference.paper.d_pp", pp["d_pp"], "s1")
    doc.put("reference.paper.train_h100_h_cgrpo", pp["train_h100_h_cgrpo"], "f1")
    doc.put("reference.paper.train_h100_h_g32", pp["train_h100_h_g32"], "f1")
    for k in ("base_pass1", "greedy", "trunc"):
        doc.put(f"reference.paper.{k}", None, missing="not in claim card")
    doc.put("reference.thresholds.k_max", V.K_THRESHOLD, "int")
    doc.put("reference.thresholds.d_margin_pp", V.D_MARGIN_PP, "s1")
    doc.put("reference.thresholds.d_margin_abs_pp", abs(V.D_MARGIN_PP), "f1")
    doc.put("reference.thresholds.window_start", V.WINDOW[0], "int")
    doc.put("reference.thresholds.window_end", V.WINDOW[1], "int")
    doc.put("reference.thresholds.bootstrap_b", BOOT_B, "int")
    doc.put("reference.thresholds.ci_level_pct", int(round(100 * V.CI_LEVEL)), "int")
    doc.put("reference.pinned.steps", P.TRAINCONFIG_PINS["steps"], "int")
    doc.put("reference.pinned.n_eval", P.EVAL_N_ITEMS, "int")
    doc.put("reference.pinned.ave_k", P.EVAL_AVE_K, "int")
    doc.put("reference.pinned.max_new_tokens", P.EVAL_MAX_NEW_TOKENS, "int")
    doc.put("reference.pinned.k_max", P.K_MAX, "int")
    doc.put("reference.pinned.eval_temperature", P.EVAL_TEMPERATURE, "f1")
    doc.put("reference.pinned.eval_top_p", P.EVAL_TOP_P, "f1")
    doc.put("reference.pinned.train_temperature", P.TRAINCONFIG_PINS["temperature"], "f1")
    doc.put("reference.pinned.train_top_p", P.TRAINCONFIG_PINS["top_p"], "f1")
    doc.put("reference.pinned.baseline_n_rollouts", P.BASELINE_N_ROLLOUTS, "int")
    doc.put("reference.pinned.seeds_planned", 8, "int")
    doc.put("reference.pinned.seed_last_index", 7, "int")
    doc.put("reference.pinned.seed_first_index", 0, "int")
    doc.put("reference.pinned.seed_second_index", 1, "int")
    doc.put("reference.pinned.seed_third_index", 2, "int")
    doc.put("reference.caps.train_cgrpo_usd", P.CAP_DEFAULTS_USD["train-cgrpo"], "f2")
    doc.put("reference.caps.train_g32_usd", P.CAP_DEFAULTS_USD["train-g32"], "f2")
    doc.put("reference.caps.eval_usd", P.CAP_DEFAULTS_USD["eval-cgrpo"], "f2")
    doc.put("reference.ledger.rate_usd_per_h", L.rate_usd_per_hour(), "f2")
    doc.put("reference.ledger.h100_usd_per_h", L.GPU_USD_PER_H, "f2")
    doc.put("reference.caps.smoke_all_usd", P.SMOKE_ALL_TOTAL_USD, "f2")
    doc.put("reference.dryrun.cost_usd", 0, "int")


def put_recheck(doc: Doc, path: Path) -> None:
    """Supplementary greedy re-check (never a verdict input): numbers from cgrpo-repro/recheck_summary.json under
    `supp.recheck`. A missing file gives "pending" values and the blocks say so."""
    b = "supp.recheck"
    rs = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    doc.put(f"{b}.available", None if rs is None else True, "yn")
    if rs is None:
        return
    ours, mli, cfg, con, st, cost = (rs["ours_published"], rs["mli_published"], rs["configs"], rs["contrasts"],
                                     rs["stop_token"], rs["cost"])
    doc.put(f"{b}.ours_pct", ours["acc_pct"], "f2")
    doc.put(f"{b}.mli_pct", mli["acc_pct"], "f2")
    doc.put(f"{b}.gap_pp", ours["acc_pct"] - mli["acc_pct"], "f2")
    doc.put(f"{b}.n_items", rs["n_items"], "int")
    doc.put(f"{b}.n_items_r", rs["n_items_r"], "int")
    doc.put(f"{b}.im_end_id", str(RH.IM_END), "str")
    doc.put(f"{b}.endoftext_id", str(RH.ENDOFTEXT), "str")
    doc.put(f"{b}.boot_b", rs["boot_b"], "int")
    doc.put(f"{b}.batch_size", cfg["A"]["spec"]["bs"], "int")
    for name in RECHECK_CONFIGS:
        c = cfg.get(name)
        if c is None:
            continue
        doc.put(f"{b}.cfg.{name}.n", c["n_items"], "int")
        doc.put(f"{b}.cfg.{name}.pct", 100 * c["acc_full"], "f1")
        doc.put(f"{b}.cfg.{name}.lo", c["acc_full_ci_pct"][0], "f1")
        doc.put(f"{b}.cfg.{name}.hi", c["acc_full_ci_pct"][1], "f1")
        pen = c["spec"]["rep"] if c["spec"]["rep"] is not None else rs["generation_config"]["repetition_penalty"]
        doc.put(f"{b}.cfg.{name}.rep", pen, "f2")
        doc.put(f"{b}.cfg.{name}.no_stop_pct", 100 * c["trunc_no_stop"], "f1")
        sub = c.get("text_vs_mli_stop2_r896")
        if sub:
            doc.put(f"{b}.cfg.{name}.ident_mli", sub["n_identical"], "int")
            doc.put(f"{b}.cfg.{name}.first100_mli", c["first100_vs_mli_stop2_r896"]["n_match"], "int")
    for cid in RECHECK_CONTRASTS:
        c = con.get(cid)
        if c is None:
            continue
        doc.put(f"{b}.con.{cid}.delta", c["delta_pp"], "s1")
        doc.put(f"{b}.con.{cid}.lo", c["delta_lo"], "s1")
        doc.put(f"{b}.con.{cid}.hi", c["delta_hi"], "s1")
        doc.put(f"{b}.con.{cid}.only_base", c["only_base"], "int")
        doc.put(f"{b}.con.{cid}.only_other", c["only_other"], "int")
        doc.put(f"{b}.con.{cid}.p", c["mcnemar_p"], "p3")
        doc.put(f"{b}.con.{cid}.n", c["n_common"], "int")
    pc = st["per_config"]
    doc.put(f"{b}.stop.n_generations", sum(v["n_items"] for v in pc.values()), "int")
    doc.put(f"{b}.stop.n_with_im_end", sum(v["n_with_im_end"] for v in pc.values()), "int")
    doc.put(f"{b}.stop.n_at_cap", sum(v["n_new_equals_cap"] for v in pc.values()), "int")
    doc.put(f"{b}.stop.a_via_endoftext_pct", 100 * pc["A"]["n_via_endoftext"] / pc["A"]["n_items"], "f1")
    doc.put(f"{b}.stop.a_no_stop_pct", 100 * pc["A"]["n_no_stop"] / pc["A"]["n_items"], "f1")
    doc.put(f"{b}.stop.max_hit_diff", max(v["n_hit_differs_full_vs_stop2"] for v in pc.values()), "int")
    doc.put(f"{b}.stop.ours_trunc_n", st["ours_trunc_vs_a_no_stop"]["ours_n_trunc"], "int")
    doc.put(f"{b}.stop.a_no_stop_n", st["ours_trunc_vs_a_no_stop"]["a_n_no_stop"], "int")
    doc.put(f"{b}.stop.ours_trunc_agree_pct",
            100 * st["ours_trunc_vs_a_no_stop"]["n_agree"] / st["ours_trunc_vs_a_no_stop"]["n_common"], "f1")
    doc.put(f"{b}.stop.mli_trunc_agree_pct",
            100 * st["mli_trunc_vs_r_no_stop"]["n_agree"] / st["mli_trunc_vs_r_no_stop"]["n_common"], "f1")
    doc.put(f"{b}.cost.total_usd", cost["total_usd"], "f2")
    doc.put(f"{b}.cost.full_usd", cost["full_usd"], "f2")
    doc.put(f"{b}.cost.cap_usd", cost["full_cap_usd"], "f2")
    doc.put(f"{b}.cost.smoke_usd", sum(cost["smoke_usd"]), "f2")
    doc.put(f"{b}.cost.full_min", cost["full_elapsed_s"] / 60.0, "int")


def build_doc(run_ids: List[str], results_dir: Path, allow_smoke: bool,
              recheck_path: Path = RECHECK_SUMMARY) -> Tuple[Doc, bool]:
    doc = Doc()
    doc.put_raw("schema_version", C.SCHEMA_VERSION)
    doc.put_raw("generated_by", "tools/build_results.py")
    doc.put("claim.arxiv_id", C.ARXIV_ID)
    doc.put("claim.text", C.CLAIM_TEXT)
    for k, v in C.LINKS.items():
        doc.put(f"links.{k}", v)
    put_reference(doc)
    smoke_any = False
    for rid in run_ids:
        smoke_any |= build_run(doc, rid, results_dir, allow_smoke)
    put_seeds(doc, run_ids, results_dir, allow_smoke)
    put_recheck(doc, recheck_path)
    doc.put_raw("headline_run", run_ids[0])
    doc.put_raw("run_ids", list(run_ids))
    doc.put("smoke_data_used", smoke_any, "yn")
    doc.put("verdict_py_sha_matches_prereg_space", _verdict_in_sync(), "yn")
    return doc, smoke_any


def _verdict_in_sync() -> bool:
    a = C.CGRPO / "verdict.py"
    b = C.PREREG_README.parent / "verdict.py"
    return b.is_file() and hashlib.sha256(a.read_bytes()).hexdigest() == hashlib.sha256(b.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------------------
# results.json: the machine-readable paper-vs-ours file (derived from paper_vs_ours.json only)
# ---------------------------------------------------------------------------------------
def _raw(paper: dict, path: str, nd: Optional[int] = 4) -> Any:
    """Raw value at a dotted path, or None unless its status is ok. Floats are rounded to nd decimals."""
    if paper["status"].get(path) != "ok":
        return None
    v = C.get_path(paper, path)
    return round(v, nd) if isinstance(v, float) and nd is not None else v


def build_results_json(paper: dict) -> dict:
    """The root results.json: recommended shape (claim_id, reported, measured, tolerance, entrypoint, hardware,
    runtime_min) plus one entry per paper-vs-ours pair. Every number is a leaf of paper_vs_ours.json; nothing typed."""
    head = paper["headline_run"]
    h = f"runs.{head}"
    a = f"{h}.arms"
    ref = "reference"

    def pair(name: str, unit: str, rep: str, ours: str, lo: Optional[str] = None, hi: Optional[str] = None,
             **extra: Any) -> dict:
        out: Dict[str, Any] = {"name": name, "unit": unit, "reported": _raw(paper, rep) if rep else None,
                               "measured": _raw(paper, ours)}
        if lo and hi:
            out["measured_ci95"] = [_raw(paper, lo), _raw(paper, hi)]
        out.update(extra)
        return out

    metrics = [
        pair("k_bar_cgrpo_rollouts_per_prompt", "rollouts", f"{ref}.paper.k_bar_rollouts", f"{a}.cgrpo.train.k_bar",
             f"{a}.cgrpo.train.L_k", f"{a}.cgrpo.train.U_k", threshold_max=_raw(paper, f"{ref}.thresholds.k_max")),
        pair("rollouts_static_g32", "rollouts", f"{ref}.paper.g32_rollouts", f"{a}.g32.train.k_bar",
             f"{a}.g32.train.L_k", f"{a}.g32.train.U_k"),
        pair("rollout_reduction_vs_g32", "percent", f"{ref}.paper.reduction_pct", f"{h}.reduction.pct",
             f"{h}.reduction.lo", f"{h}.reduction.hi"),
        pair("pass_at_1_cgrpo_ave32", "percent", f"{ref}.paper.pass1_cgrpo_pct", f"{a}.cgrpo.eval.ave32_pct",
             f"{a}.cgrpo.eval.ave32_lo", f"{a}.cgrpo.eval.ave32_hi"),
        pair("pass_at_1_g32_ave32", "percent", f"{ref}.paper.pass1_g32_pct", f"{a}.g32.eval.ave32_pct",
             f"{a}.g32.eval.ave32_lo", f"{a}.g32.eval.ave32_hi"),
        pair("d_cgrpo_minus_g32", "percentage points", f"{ref}.paper.d_pp", f"{h}.verdict.D_pp",
             f"{h}.verdict.L_D", f"{h}.verdict.U_D", threshold_min=_raw(paper, f"{ref}.thresholds.d_margin_pp")),
    ]
    d_metric = metrics[-1]
    verdict = _raw(paper, f"{h}.verdict.value")
    runs = []
    for rid in paper["run_ids"]:
        r = f"runs.{rid}"
        runs.append({"run_id": rid, "verdict": (_raw(paper, f"{r}.verdict.value") or "pending").lower(),
                     "k_bar_cgrpo": _raw(paper, f"{r}.arms.cgrpo.train.k_bar"),
                     "d_pp": _raw(paper, f"{r}.verdict.D_pp"),
                     "d_ci95": [_raw(paper, f"{r}.verdict.L_D"), _raw(paper, f"{r}.verdict.U_D")]})
    h100_h = _raw(paper, f"{h}.cost.per_verdict_h100_h", None)
    train_wall_h = _raw(paper, f"{h}.cost.train_time_h.longest", None)
    return {
        "claim_id": RESULTS_CLAIM_ID,
        "paper_reference": "arXiv " + paper["claim"]["arxiv_id"] + ", Table 7 (page 19)",
        "claim": paper["claim"]["text"],
        "primary_metric": d_metric["name"],
        "unit": d_metric["unit"],
        "reported": d_metric["reported"],
        "measured": d_metric["measured"],
        "measured_ci95": d_metric["measured_ci95"],
        "tolerance": abs(_raw(paper, f"{ref}.thresholds.d_margin_pp") or 0.0) or None,
        "tolerance_note": "pre-registered margin in percentage points: C-GRPO more than this far below static G=32 "
                          "on Ave@32 falsifies the claim; the rule and its second threshold are in verdict.py",
        "verdict": verdict.lower() if verdict else None,
        "verdict_rule_output": _raw(paper, f"{h}.verdict.reason"),
        "headline_run": head,
        "entrypoint": "run.sh",
        "hardware": HARDWARE,
        "runtime_min": None if h100_h is None else round(60 * h100_h, 1),
        "runtime_basis": "GPU minutes of the four verdict-input stages of the headline run (two training arms, two "
                         "evaluations), ledger dollars divided by the all-in ledger rate; the arms ran on different "
                         "workspaces, so this is not wall-clock",
        "training_wall_clock_min": None if train_wall_h is None else round(60 * train_wall_h, 1),
        "wall_clock_basis": "recorded training time of the slower arm (logged per-step seconds plus calibration "
                            "seconds; the two training arms ran concurrently); evaluation, model loading and queueing "
                            "time were not recorded, so there is no end-to-end wall clock",
        "metrics": metrics,
        "runs": runs,
    }


# ---------------------------------------------------------------------------------------
# table blocks (cells composed only from display strings)
# ---------------------------------------------------------------------------------------
class Cells:
    def __init__(self, paper: dict, head: str):
        self.d, self.s, self.h = paper["display"], paper["status"], f"runs.{head}"

    def v(self, path: str) -> str:
        return self.d[path]

    def r(self, suffix: str) -> str:
        return self.d[f"{self.h}.{suffix}"]

    def ci(self, lo: str, hi: str, pre: str = "") -> str:
        for p in (lo, hi):
            if self.s[p] != "ok":
                return self.d[p]
        return f"[{self.d[lo]}, {self.d[hi]}]"

    def with_ci(self, mid: str, lo: str, hi: str) -> str:
        if self.s[mid] != "ok":
            return self.d[mid]
        return f"{self.d[mid]} {self.ci(lo, hi)}"


def table_paper_vs_ours(paper: dict, head: str) -> str:
    c = Cells(paper, head)
    h = f"runs.{head}"
    a = f"{h}.arms"
    w = lambda s: f"{h}.{s}"  # noqa: E731
    rows: List[Tuple[str, str, str]] = [
        (f"Rollouts per prompt, C-GRPO (k-bar, steps {c.v('reference.thresholds.window_start')} to "
         f"{c.v('reference.thresholds.window_end')})", c.v("reference.paper.k_bar_rollouts"),
         c.with_ci(w("arms.cgrpo.train.k_bar"), w("arms.cgrpo.train.L_k"), w("arms.cgrpo.train.U_k"))),
        ("Rollouts per prompt, static G=32 arm", c.v("reference.paper.g32_rollouts"),
         c.with_ci(w("arms.g32.train.k_bar"), w("arms.g32.train.L_k"), w("arms.g32.train.U_k"))),
        ("Rollout reduction vs G=32 (%)", c.v("reference.paper.reduction_pct"),
         c.with_ci(w("reduction.pct"), w("reduction.lo"), w("reduction.hi"))),
        ("pass@1 C-GRPO (Ave@32, T=1, %)", c.v("reference.paper.pass1_cgrpo_pct"),
         c.with_ci(f"{a}.cgrpo.eval.ave32_pct", f"{a}.cgrpo.eval.ave32_lo", f"{a}.cgrpo.eval.ave32_hi")),
        ("pass@1 G=32 (Ave@32, T=1, %)", c.v("reference.paper.pass1_g32_pct"),
         c.with_ci(f"{a}.g32.eval.ave32_pct", f"{a}.g32.eval.ave32_lo", f"{a}.g32.eval.ave32_hi")),
        ("D = C-GRPO minus G=32 (pp)", c.v("reference.paper.d_pp"),
         c.with_ci(w("verdict.D_pp"), w("verdict.L_D"), w("verdict.U_D"))),
        ("Base model pass@1 (Ave@32, %)", c.v("reference.paper.base_pass1"),
         c.with_ci(f"{a}.base.eval.ave32_pct", f"{a}.base.eval.ave32_lo", f"{a}.base.eval.ave32_hi")),
        ("Greedy T=0, C-GRPO (secondary, %)", c.v("reference.paper.greedy"),
         c.with_ci(f"{a}.cgrpo.eval.greedy_pct", f"{a}.cgrpo.eval.greedy_lo", f"{a}.cgrpo.eval.greedy_hi")),
        ("Greedy T=0, G=32 (secondary, %)", c.v("reference.paper.greedy"),
         c.with_ci(f"{a}.g32.eval.greedy_pct", f"{a}.g32.eval.greedy_lo", f"{a}.g32.eval.greedy_hi")),
        ("Greedy T=0, base model (secondary, %)", c.v("reference.paper.greedy"),
         c.with_ci(f"{a}.base.eval.greedy_pct", f"{a}.base.eval.greedy_lo", f"{a}.base.eval.greedy_hi")),
        (f"Truncated at {c.v('reference.pinned.max_new_tokens')} tokens, sampled, C-GRPO / G=32 / base (%)",
         c.v("reference.paper.trunc"),
         " / ".join(c.v(f"{a}.{x}.eval.trunc_sampled_pct") for x in ("cgrpo", "g32", "base"))),
        (f"Truncated at {c.v('reference.pinned.max_new_tokens')} tokens, greedy, C-GRPO / G=32 / base (%)",
         c.v("reference.paper.trunc"),
         " / ".join(c.v(f"{a}.{x}.eval.trunc_greedy_pct") for x in ("cgrpo", "g32", "base"))),
        ("Training H100-h, C-GRPO arm", c.v("reference.paper.train_h100_h_cgrpo"),
         c.v(f"{a}.cgrpo.train.h100_h")),
        ("Training H100-h, G=32 arm", c.v("reference.paper.train_h100_h_g32"), c.v(f"{a}.g32.train.h100_h")),
    ]
    out = ["| Quantity | Paper (claim card) | Ours |", "|---|---|---|"]
    out += [f"| {q} | {p} | {o} |" for q, p, o in rows]
    return "\n".join(out)


def table_cost(paper: dict, head: str) -> str:
    c = Cells(paper, head)
    a = f"runs.{head}.arms"
    rows = []
    for arm, label in (("cgrpo", "C-GRPO arm"), ("g32", "Static G=32 arm")):
        rows.append((label, c.v(f"{a}.{arm}.train.ledger_usd"), c.v(f"{a}.{arm}.eval.ledger_usd"),
                     c.v(f"{a}.{arm}.total_usd"), c.v(f"{a}.{arm}.total_h100_h")))
    out = ["| Arm | Train ($) | Eval ($) | Total ($) | H100-h (train + eval) |", "|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in rows]
    out.append(f"| **Per verdict (both arms)** | | | **{c.r('cost.per_verdict_usd')}** | "
               f"**{c.r('cost.per_verdict_h100_h')}** |")
    out.append(f"| Base-model eval (extra, not in the verdict) | | {c.r('arms.base.eval.ledger_usd')} | "
               f"{c.r('arms.base.eval.ledger_usd')} | {c.r('arms.base.eval.h100_h')} |")
    return "\n".join(out)


def table_seeds(paper: dict, head: str) -> str:
    d, s = paper["display"], paper["status"]
    out = ["| Run | Train steps C-GRPO / G=32 | k-bar C-GRPO | pass@1 C-GRPO (%) | D (pp) [95% CI] | Verdict |"
           " Greedy D vs headline G=32 (pp, secondary) |", "|---|---|---|---|---|---|---|"]
    for rid in paper["run_ids"]:
        h = f"runs.{rid}"
        cc = Cells(paper, rid)
        dcell = cc.with_ci(f"{h}.verdict.D_pp", f"{h}.verdict.L_D", f"{h}.verdict.U_D")
        gcell = cc.with_ci(f"{h}.vs_headline_g32.D_pp", f"{h}.vs_headline_g32.L_D", f"{h}.vs_headline_g32.U_D")
        out.append(f"| `{rid}` | {d[h + '.arms.cgrpo.train.steps_done']} / {d[h + '.arms.g32.train.steps_done']} | "
                   f"{d[h + '.arms.cgrpo.train.k_bar']} | {d[h + '.arms.cgrpo.eval.ave32_pct']} | {dcell} | "
                   f"{d[h + '.verdict.value']} | {gcell} |")
    del s
    return "\n".join(out)


def _found_box(text: str) -> str:
    return '<div class="found">' + chr(10)*2 + text + chr(10)*2 + '</div>' + chr(10)


def table_key_numbers(paper: dict, head: str) -> str:
    """The headline numbers, paper beside ours, composed from display strings only (a subset of the full table)."""
    c = Cells(paper, head)
    a = f"runs.{head}.arms"
    w = lambda s: f"runs.{head}.{s}"  # noqa: E731
    rows = [
        ("Rollouts per prompt, C-GRPO (k-bar)", c.v("reference.paper.k_bar_rollouts"),
         c.with_ci(w("arms.cgrpo.train.k_bar"), w("arms.cgrpo.train.L_k"), w("arms.cgrpo.train.U_k"))),
        ("Rollouts per prompt, static G=32", c.v("reference.paper.g32_rollouts"),
         c.with_ci(w("arms.g32.train.k_bar"), w("arms.g32.train.L_k"), w("arms.g32.train.U_k"))),
        ("pass@1 C-GRPO (%)", c.v("reference.paper.pass1_cgrpo_pct"),
         c.with_ci(f"{a}.cgrpo.eval.ave32_pct", f"{a}.cgrpo.eval.ave32_lo", f"{a}.cgrpo.eval.ave32_hi")),
        ("pass@1 G=32 (%)", c.v("reference.paper.pass1_g32_pct"),
         c.with_ci(f"{a}.g32.eval.ave32_pct", f"{a}.g32.eval.ave32_lo", f"{a}.g32.eval.ave32_hi")),
        ("D = C-GRPO minus G=32 (pp)", c.v("reference.paper.d_pp"),
         c.with_ci(w("verdict.D_pp"), w("verdict.L_D"), w("verdict.U_D"))),
        ("Pre-registered margin for D (pp)", "n/a", c.v("reference.thresholds.d_margin_pp")),
    ]
    out = [f"| Key numbers | Paper (claim card) | Ours (run `{head}`, {c.v('reference.thresholds.ci_level_pct')}% CI) |",
           "|---|---|---|"]
    out += [f"| {q} | {p} | {o} |" for q, p, o in rows]
    return "\n".join(out)


def block_findings(paper: dict, head: str) -> str:
    """Plain-English evidence summary, every number a display string of paper_vs_ours.json. Facts only, no opinion."""
    c = Cells(paper, head)
    status = paper["status"]
    if status[f"runs.{head}.verdict.value"] != "ok":
        text = f"**What we found.** Nothing to report yet. {c.r('verdict.reason')}"
        return _found_box(text)
    a = f"runs.{head}.arms"
    w = lambda s: f"runs.{head}.{s}"  # noqa: E731
    k_match = c.r("verdict.magnitude.k_word") == "contains"
    k_ci = c.with_ci(w("arms.cgrpo.train.k_bar"), w("arms.cgrpo.train.L_k"), w("arms.cgrpo.train.U_k"))
    rollouts = (
        f"Rollouts per prompt {'match the paper' if k_match else 'differ from the paper'}: C-GRPO generated {k_ci} per prompt over steps "
        f"{c.v('reference.thresholds.window_start')} to {c.v('reference.thresholds.window_end')}, against the "
        f"paper's {c.v('reference.paper.k_bar_rollouts')} and the static G=32 arm's "
        f"{c.r('arms.g32.train.k_bar')}; our interval {c.r('verdict.magnitude.k_word')} the paper's value, "
        f"and the card's falsification threshold is {c.v('reference.thresholds.k_max')}."
    )
    d_ci = c.with_ci(w("verdict.D_pp"), w("verdict.L_D"), w("verdict.U_D"))
    acc = (
        f"Accuracy: pass@1 is {c.with_ci(f'{a}.cgrpo.eval.ave32_pct', f'{a}.cgrpo.eval.ave32_lo', f'{a}.cgrpo.eval.ave32_hi')} "
        f"for C-GRPO and {c.with_ci(f'{a}.g32.eval.ave32_pct', f'{a}.g32.eval.ave32_lo', f'{a}.g32.eval.ave32_hi')} "
        f"for static G=32 (paper: {c.v('reference.paper.pass1_cgrpo_pct')} and {c.v('reference.paper.pass1_g32_pct')}). "
        f"The difference D is {d_ci} pp against the paper's {c.v('reference.paper.d_pp')} pp; our interval "
        f"{c.r('verdict.magnitude.d_word')} the paper's value, and the pre-registered margin of "
        f"{c.v('reference.thresholds.d_margin_pp')} pp lies {c.r('verdict.magnitude.margin_pos')} our interval, "
        f"so the pre-registered rule outputs {c.r('verdict.value')}."
    )
    others = [r for r in paper["run_ids"] if r != head]
    parts = []
    for rid in others:
        if status[f"runs.{rid}.verdict.value"] == "ok":
            parts.append(f"`{rid}` is complete (D {paper['display'][f'runs.{rid}.verdict.D_pp']} pp, "
                         f"{paper['display'][f'runs.{rid}.verdict.value']})")
        else:
            parts.append(f"`{rid}` is pending and not in any number above")
    seeds = (f"Seeds with a complete verdict: {c.v('seeds.n_paired_verdicts')} of {c.v('reference.pinned.seeds_planned')} "
             f"planned (the headline run `{head}`" + (("; " + "; ".join(parts)) if parts else "") + "). "
             "Intervals cover prompts or items, not training-seed variance.")
    text = f"**What we found.** {rollouts} {acc} {seeds}"
    return _found_box(text)


def _recheck_ready(paper: dict) -> bool:
    return paper["status"].get("supp.recheck.available") == "ok"


def _rc_delta(d: Dict[str, str], cid: str, with_p: bool = False) -> str:
    """'-4.1 pp [-6.2, -2.0]' (plus '(130 items correct only before, 76 only after; McNemar p 0.003)') for one recheck
    contrast, from display strings."""
    b = f"supp.recheck.con.{cid}"
    out = f"{d[b + '.delta']} pp [{d[b + '.lo']}, {d[b + '.hi']}]"
    if with_p:
        out += (f" ({d[b + '.only_base']} items correct only before, {d[b + '.only_other']} only after; "
                f"McNemar p {d[b + '.p']})")
    return out


RECHECK_NOT_READY = (
    "**Supplementary: independent greedy re-check.** pending: the re-check summary file is not present, so no "
    "number is shown. This section is never a verdict input."
)


def block_supp_recheck(paper: dict, head: str, full: bool = False) -> str:
    """Supplementary independent greedy re-check: facts only, every number a display string. Never feeds the verdict."""
    if not _recheck_ready(paper):
        return RECHECK_NOT_READY
    d = paper["display"]
    r = "supp.recheck"
    c = lambda cid, p=False: _rc_delta(d, cid, p)  # noqa: E731
    cfg = lambda n, k: d[f"{r}.cfg.{n}.{k}"]  # noqa: E731
    prompt_lbl = {"A": "ours (newline after `Answer:`)", "B": "ours (newline after `Answer:`)",
                  "P": "re-check (no newline)", "Q": "re-check (no newline)", "R": "re-check (no newline)"}
    lora = {"A": "merged", "B": "merged", "P": "merged", "Q": "merged", "R": "unmerged"}
    rows = ["| Setting | Prompt | Repetition penalty | LoRA | Items | Greedy accuracy (%) [95% CI] |",
            "|---|---|---|---|---|---|"]
    for n in RECHECK_CONFIGS:
        if f"{r}.cfg.{n}.pct" not in d:
            continue
        rows.append(f"| {n} | {prompt_lbl[n]} | {cfg(n, 'rep')} | {lora[n]} | {cfg(n, 'n')} | "
                    f"{cfg(n, 'pct')} [{cfg(n, 'lo')}, {cfg(n, 'hi')}] |")
    stop = lambda k: d[f"{r}.stop.{k}"]  # noqa: E731
    out = [
        "*Supplementary. This section is not a verdict input and cannot change the verdict above; the verdict "
        "rests on the pre-registered Ave@" + d["reference.pinned.ave_k"] + " rule only. Greedy accuracy is a "
        "secondary metric.*",
        "",
        f"Our seed-0 C-GRPO adapter scored {d[r + '.ours_pct']}% greedy (T=0) on {d[r + '.n_items']} GSM8K test items "
        f"in our evaluation. An independent ML Intern re-check of the same adapter scored {d[r + '.mli_pct']}%, a gap "
        f"of {d[r + '.gap_pp']} pp. We re-ran the adapter greedily on one H100 with the settings below, all with "
        f"batch size {d[r + '.batch_size']} in test order and generation capped at {d['reference.pinned.max_new_tokens']} new tokens. "
        f"Setting R ran out of budget after {cfg('R', 'n')} items.",
        "",
        *rows,
        "",
        f"Paired differences below are on the same items, with {d['reference.thresholds.ci_level_pct']}% bootstrap "
        f"intervals over items (B = {d[r + '.boot_b']}) and exact McNemar tests.",
        "",
        f"- **Our number reproduces.** Setting A scores {cfg('A', 'pct')}% against our {d[r + '.ours_pct']}%: "
        f"{c('ours_to_a', True)}; the interval includes zero. A differs from our evaluation in batch size, padding id and item order together; "
        "their separate effects were not tested.",
        f"- **Prompt.** Dropping the newline after `Answer:` changes accuracy by {c('a_to_p', True)} at "
        f"repetition penalty {cfg('A', 'rep')}.",
        f"- **Repetition penalty.** The base model's shipped generation config sets {cfg('B', 'rep')}; our "
        f"evaluation overrides it to {cfg('A', 'rep')}. Applying {cfg('B', 'rep')} changes accuracy by "
        f"{c('a_to_b', True)} with our prompt and {c('p_to_q', True)} with the re-check prompt. "
        "The prompt and penalty effects interact, so any split of the gap is path dependent.",
        f"- **LoRA merged or not.** On the {d[r + '.n_items_r']} items R finished, leaving the LoRA unmerged changes accuracy by "
        f"{c('q_to_r', True)} against merged, measured only with the re-check prompt and penalty "
        f"{cfg('Q', 'rep')}. Whether it carries over to our settings was not tested.",
        f"- **What the re-check ran.** Its script (in its session trace, linked under Agent traces below) loads the "
        f"adapter with `PeftModel.from_pretrained` and never merges it, and calls `generate` with no repetition "
        f"penalty and no stop-id argument, so the base generation config applies (penalty {cfg('R', 'rep')}, stops "
        f"on either id): setting R. Its completions are identical to R's on {cfg('R', 'ident_mli')} of "
        f"{d[r + '.n_items_r']} items, against {cfg('Q', 'ident_mli')} for Q and {cfg('P', 'ident_mli')} for P, "
        f"consistent with that. R against the re-check still differs by "
        f"{c('r_to_mli', True)}; that remainder is unexplained (its job asked for an A100, ours ran on an H100; "
        "hardware and kernel differences are plausible but untested).",
        f"- **Stop token.** The adapter ends answers with `<|endoftext|>` ({d[r + '.endoftext_id']}), never with "
        f"`<|im_end|>` ({d[r + '.im_end_id']}): {stop('n_with_im_end')} of {stop('n_generations')} generations "
        f"contain {d[r + '.im_end_id']} in these re-runs. Our evaluation stops only on {d[r + '.im_end_id']}, so "
        f"a generation continues past the answer to the {d['reference.pinned.max_new_tokens']}-token cap "
        f"(all {stop('n_at_cap')} of {stop('n_generations')} re-run generations did). Cutting each generation at the first of "
        f"the two ids instead changes the correctness of at most {stop('max_hit_diff')} item per setting. Our "
        f"greedy truncation flag ({stop('ours_trunc_n')} items) matches the strict count of A "
        f"({stop('a_no_stop_n')} items with neither id), with {stop('ours_trunc_agree_pct')}% item-level agreement. "
        "Sampled (Ave@" + d["reference.pinned.ave_k"] + ") answers were not re-generated, so their effect is "
        "untested.",
        f"- **Not established.** Batch size and padding id separately (settings C and D never ran: the "
        f"${d[r + '.cost.cap_usd']} cap was reached); the cause of the "
        "remaining difference between R and the re-check. One adapter (seed 0), one GPU type.",
        "",
        f"Cost: ${d[r + '.cost.total_usd']} of ledger dollars in total, the capped full run "
        f"(${d[r + '.cost.full_usd']} of a ${d[r + '.cost.cap_usd']} cap, {d[r + '.cost.full_min']} minutes) plus "
        f"two smoke runs (${d[r + '.cost.smoke_usd']}). The re-check's own per-item outputs "
        "are in the public dataset [" + RECHECK_DATASET + "](https://huggingface.co/datasets/" + RECHECK_DATASET + "). Our re-run's "
        "per-item files with the raw generated ids are not yet published. The analysis code is "
        "`cgrpo-repro/recheck_analyze.py` and its output `cgrpo-repro/recheck_summary.json` in `code/`.",
    ]
    if full:
        out += ["", "Every paired contrast (accuracy after minus accuracy before, same items):", "",
                "| Contrast | Items | Change (pp) [95% CI] | Correct only before / only after | McNemar p |",
                "|---|---|---|---|---|"]
        for cid, lbl in RECHECK_TABLE:
            b = f"{r}.con.{cid}"
            if f"{b}.delta" not in d:
                continue
            out.append(f"| {lbl} | {d[b + '.n']} | {d[b + '.delta']} [{d[b + '.lo']}, {d[b + '.hi']}] | "
                       f"{d[b + '.only_base']} / {d[b + '.only_other']} | {d[b + '.p']} |")
        out += ["", "Two telescoping paths from our evaluation to the re-check on the shared items add up to the same "
                "total, with different step sizes (prompt first: "
                f"{d[r + '.con.r_a_to_p.delta']}, {d[r + '.con.r_p_to_q.delta']}; penalty first: "
                f"{d[r + '.con.r_a_to_b.delta']}, {d[r + '.con.r_b_to_q.delta']}; then merge "
                f"{d[r + '.con.q_to_r.delta']} and residual {d[r + '.con.r_to_mli.delta']} pp in both)."]
    return "\n".join(out)


def block_supp_recheck_report(paper: dict, head: str) -> str:
    return block_supp_recheck(paper, head, full=True)


def block_banner(paper: dict, head: str) -> str:
    if paper["smoke_data_used"]:
        return ('<div class="smoke-banner"><strong>SMOKE RUN: not a result.</strong> These numbers come from '
                'smoke or gate runs and never feed a verdict.</div>\n')
    return ""


def badge_class(paper: dict, head: str) -> str:
    v = paper["runs"][head]["verdict"]["value"]
    return {"VERIFIED": "verified", "FALSIFIED": "falsified", "INCONCLUSIVE": "inconclusive"}.get(v, "pending")


def blocks_for(paper: dict, head: str, prereg_path: Path) -> Dict[str, Any]:
    return {
        "table_paper_vs_ours": lambda: table_paper_vs_ours(paper, head),
        "table_cost": lambda: table_cost(paper, head),
        "table_seeds": lambda: table_seeds(paper, head),
        "table_key_numbers": lambda: table_key_numbers(paper, head),
        "what_we_found": lambda: block_findings(paper, head),
        "supp_recheck": lambda: block_supp_recheck(paper, head),
        "supp_recheck_report": lambda: block_supp_recheck_report(paper, head),
        "banner": lambda: block_banner(paper, head),
        "badge_class": lambda: badge_class(paper, head),
        "prereg_full": lambda: C.wrap_prereg("full", prereg_path),
        "prereg_deviations": lambda: C.wrap_prereg("7", prereg_path),
    }


# ---------------------------------------------------------------------------------------
# writing outputs
# ---------------------------------------------------------------------------------------
def render_pages(paper: dict, out: Path, templates: Path, prereg_path: Path) -> List[Path]:
    head = paper["headline_run"]
    aliases = {"H": f"runs.{head}"}
    blocks = blocks_for(paper, head, prereg_path)
    written = []
    for name in ("README.md", "REPORT.md"):
        tmpl = (templates / f"E1-{name}.tmpl").read_text(encoding="utf-8")
        text = C.render_template(tmpl, paper, aliases, blocks)
        target = out / name
        old = target.read_text(encoding="utf-8") if target.is_file() else None
        text = C.merge_human_blocks(text, old)
        target.write_text(text, encoding="utf-8", newline="\n")
        written.append(target)
    return written


def render_html_pages(out: Path) -> List[Path]:
    import render_prereg_html as R

    pairs = [(out / "README.md", out / "index.html"), (out / "REPORT.md", out / "REPORT.html")]
    idx = out / "logs" / "INDEX.md"
    if idx.is_file():
        pairs.append((idx, out / "logs" / "INDEX.html"))
    done = []
    for src, dst in pairs:
        text = src.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            h1 = next((ln[2:].strip() for ln in text.split("\n") if ln.startswith("# ")), src.stem)
            text = f"---\ntitle: {h1}\n---\n" + text
        R.main_text(text, dst, rewrite_md_links=True)
        done.append(dst)
    return done


def copy_static(out: Path, prereg_dir: Path) -> None:
    for name in PREREG_FILES:
        s = prereg_dir / name
        if s.is_file():
            shutil.copyfile(s, out / name)
    pd = prereg_dir / "patches"
    if pd.is_dir():
        (out / "patches").mkdir(exist_ok=True)
        for p in sorted(pd.iterdir()):
            if p.is_file():
                shutil.copyfile(p, out / "patches" / p.name)
    if LOCKFILE.is_file():
        shutil.copyfile(LOCKFILE, out / "requirements.lock")
    if RUN_SH_TEMPLATE.is_file():
        shutil.copyfile(RUN_SH_TEMPLATE, out / "run.sh")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", action="append", required=True, help="repeatable; the first is the headline run")
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--out", default=str(C.E1_FINAL))
    ap.add_argument("--recheck-summary", default=str(RECHECK_SUMMARY),
                    help="compact supplementary greedy re-check summary (cgrpo-repro/recheck_analyze.py)")
    ap.add_argument("--allow-smoke", action="store_true",
                    help="render smoke results with a SMOKE banner (never into spaces/E1-final)")
    ap.add_argument("--templates-dir", default=str(C.TEMPLATES_DIR))
    ap.add_argument("--prereg", default=str(C.PREREG_README))
    ap.add_argument("--no-figures", action="store_true")
    ap.add_argument("--no-html", action="store_true")
    ap.add_argument("--no-code", action="store_true",
                    help="skip the code/ bundle (never for spaces/E1-final: check_consistency requires it)")
    ap.add_argument("--denylist", default=str(C.DENYLIST_FILE))
    ap.add_argument("--logs-dir", default=str(LB.SRC_LOGS), help="raw run logs and logs/INDEX.md (scrubbed into <out>/logs)")
    ap.add_argument("--no-logs", action="store_true", help="skip logs/ (never for spaces/E1-final: check_consistency requires it)")
    args = ap.parse_args(argv)

    run_ids: List[str] = []
    for r in args.run_id:
        if "." in r or not r:
            print(f"build_results: run id {r!r} must not contain '.'", file=sys.stderr)
            return 2
        if r not in run_ids:
            run_ids.append(r)
    out = Path(args.out).resolve()
    results_dir = Path(args.results_dir)
    try:
        doc, smoke_any = build_doc(run_ids, results_dir, args.allow_smoke, Path(args.recheck_summary))
    except BuildError as exc:
        print(f"build_results: refusing: {exc}", file=sys.stderr)
        return 2
    if smoke_any and out == C.E1_FINAL.resolve():
        print("build_results: smoke data must never be written into spaces/E1-final; choose another --out",
              file=sys.stderr)
        return 2
    bad = {r: doc.data["runs"][r]["protocol_mismatches"] for r in run_ids if doc.data["runs"][r]["protocol_mismatches"]}
    if bad:
        print("build_results: run records differ from the pre-registered pins: " + json.dumps(bad), file=sys.stderr)
        return 2

    out.mkdir(parents=True, exist_ok=True)
    paper = doc.to_json()
    C.dump_json(out / "paper_vs_ours.json", paper)
    C.dump_json(out / "trackio_metrics.json", C.build_trackio_metrics(paper))
    C.dump_json(out / RESULTS_JSON_NAME, build_results_json(paper))
    copy_static(out, Path(args.prereg).parent)
    if not args.no_logs:
        try:
            files = LB.build_logs(out, Path(args.logs_dir), denylist=C.load_denylist(Path(args.denylist)))
        except LB.LogError as exc:
            print(f"build_results: refusing: {exc}", file=sys.stderr)
            return 2
        print(f"published {len(files)} run logs into {out / LB.LOGS_DIRNAME}")
    if not args.no_code:
        try:
            files = BC.build_bundle(out / BC.BUNDLE_DIRNAME, C.load_denylist(Path(args.denylist)))
        except BC.BundleError as exc:
            print(f"build_results: refusing: {exc}", file=sys.stderr)
            return 2
        print(f"bundled {len(files)} code files into {out / BC.BUNDLE_DIRNAME}")
    if not args.no_figures:
        import e1_figures as F

        F.make_all(paper, out / "figures")
    pages = render_pages(paper, out, Path(args.templates_dir), Path(args.prereg))
    if not args.no_html:
        pages += render_html_pages(out)
    pend = sum(1 for v in paper["status"].values() if v != "ok")
    print(f"built {out}: {len(paper['display'])} display values, {pend} not ok "
          f"(pending / not recorded / smoke-refused / n/a); headline run {run_ids[0]!r}; "
          f"verdict {paper['runs'][run_ids[0]]['verdict']['value']}")
    for p in pages:
        print(f"  wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
