#!/usr/bin/env python3
"""Results to landing page for the LYNX reproduction (P2). Local, $0, CPU. No Modal call, no Hub call.

    python tools/build_p2.py --run-dir RUN_DIR --cot-dir COT_DIR --out spaces/P2-final      (first build: copies data)
    python tools/build_p2.py --out spaces/P2-final                                          (rebuild from out/data)
    python tools/build_p2.py --logs-dir RAW_LOG_DIR --out spaces/P2-final                   (also scrub the run logs in)

RUN_DIR is the downloaded run folder (results.json, per_item.json, cot_events.npz, calib-seed*.npz, ledger.json,
entries/) and COT_DIR the CoT chunks. They are read once: small files are copied into <out>/data, a per-item CoT
summary is derived (data/cot_diag.json), and falsify_lynx.py --from-saved is run ($0). Everything after that reads
<out>/data only, so check_p2 can rebuild into a temp folder and diff paper_vs_ours.json.

Writes into --out: paper_vs_ours.json (the single source of numbers), results.json (machine-readable paper-vs-ours
file derived from it), run.sh (entry point), uv.lock + pyproject.toml and deer-env/ (exact environment lockfiles,
tools/p2_env.py), logs/ (scrubbed Modal run logs and their index, tools/p2_logs.py), figures/*.png|svg, README.md,
REPORT.md, index.html, REPORT.html, logs/INDEX.html, code/ (bundle with MANIFEST.sha256). The verdict is recomputed with verdict.py and must equal
the one in results.json. Human prose lives in <!-- HUMAN: name --> slots and survives a re-render. Takeaways are never
written here.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "lynx-repro"):  # tools/ and lynx-repro/, before any project import
    sys.path.insert(0, str(_p))
import exit_rule as X  # noqa: E402
import numpy as np  # noqa: E402
import verdict as V  # noqa: E402

import p2_bundle as B  # noqa: E402
import p2_common as C  # noqa: E402  (must come first: it puts lynx-repro/ on sys.path)
import p2_diag as D  # noqa: E402
import p2_env as ENV  # noqa: E402
import p2_figures as F  # noqa: E402
import p2_logs as LG  # noqa: E402
from p2_common import Doc, P, ckey  # noqa: E402

PREREG_CODE_FILES = ("verdict.py", "exit_rule.py", "protocol.py")  # must be byte-identical to the pre-registration Space
RUN_FILES = ("results.json", "per_item.json", "ledger.json", "cot_events.npz")
SEEDS = tuple(P.PROBE_SEEDS)
SEED_KEY = {0: "decider", 1: "second", 2: "third"}  # paper_vs_ours display keys of the seed numbers
GRID_DESC = tuple(sorted(P.C_GRID, reverse=True))  # 0.97 ... 0.70 (the runner's order)
GRID_ASC = tuple(sorted(P.C_GRID))
C_HEAD = P.C_DEFAULT
STAGE_LABELS = {
    "build-math": "Build the MATH probe and calibration data (rollouts, forced exits, features)",
    "cot-eval": "CoT baseline on GSM8K, with a forced exit at every cue",
    "deer-eval-cm": "DEER, cap-matched arm (primary)",
    "deer-eval-repo": "DEER, repo-setting arm (secondary)",
    "train-calib-eval": "Train probes (three seeds), calibrate, replay LYNX, grade, verdict",
}
VERDICT_INPUT_EXCLUDED = ("deer-eval-repo",)  # the repo-setting arm is reported, never a verdict input
RUN_SH_TEMPLATE = C.TEMPLATES_DIR / "P2-run.sh"  # the Space's entry point, copied unchanged
RESULTS_JSON_NAME = "results.json"
RESULTS_CLAIM_ID = f"{C.ARXIV_ID}/table-2"  # the paper's Table 2 (page 13) carries the LYNX numbers
HARDWARE = f"1x {P.GPU} (Modal)"  # the GPU the runner pins for every stage


class BuildError(Exception):
    pass


# ---------------------------------------------------------------------------------------
# stage 1: copy the small run files, derive the per-item CoT summary, run falsify_lynx ($0)
# ---------------------------------------------------------------------------------------
def stage_data(run_dir: Path, cot_dir: Path | None, data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in RUN_FILES:
        shutil.copyfile(run_dir / name, data_dir / name)
    for s in SEEDS:
        shutil.copyfile(run_dir / f"calib-seed{s}.npz", data_dir / f"calib-seed{s}.npz")
    ent = data_dir / "entries"
    if ent.exists():
        shutil.rmtree(ent)
    ent.mkdir()
    for f in sorted((run_dir / "entries").glob("*.json")):
        shutil.copyfile(f, ent / f.name)
    if cot_dir is not None:
        C.dump_json(data_dir / "cot_diag.json", D.derive_cot_diag(cot_dir))
    falsify = C.REPRO / "falsify_lynx.py"
    cmd = [sys.executable, str(falsify), "--from-saved", str(run_dir), "--out", str(data_dir / "falsify_lynx.json")]
    if cot_dir is not None:
        cmd += ["--cot-dir", str(cot_dir)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise BuildError("falsify_lynx.py failed:\n" + r.stderr[-2000:])


def load_data(data_dir: Path) -> dict[str, Any]:
    d: dict[str, Any] = {
        "results": C.read_json(data_dir / "results.json"),
        "per_item": C.read_json(data_dir / "per_item.json"),
        "ledger": C.read_json(data_dir / "ledger.json"),
        "diag": C.read_json(data_dir / "cot_diag.json"),
        "falsify": C.read_json(data_dir / "falsify_lynx.json"),
        "sources": C.read_json(data_dir / "paper_text_check.json"),
        "ev": D.load_events(data_dir),
        "calib": {s: D.load_calib(data_dir, s) for s in SEEDS},
        "entries": [C.read_json(f) for f in sorted((data_dir / "entries").glob("*.json"))],
    }
    return d


# ---------------------------------------------------------------------------------------
# paper values: read from the pre-registration text, never typed
# ---------------------------------------------------------------------------------------
def parse_paper(prereg_text: str) -> dict[str, Any]:
    import re

    body = prereg_text

    def one(pat: str, what: str) -> re.Match[str]:
        m = re.search(pat, body)
        if not m:
            raise BuildError(f"pre-registration text: cannot find {what}")
        return m

    lynx = one(r"\| LYNX \| ([\d.]+)% \| ([\d.]+) mean tokens, -([\d.]+)% vs the baseline's ([\d.]+) \|", "LYNX row")
    deer = one(r"\| DEER \| ([\d.]+)% \| paper gap to LYNX \+([\d.]+) pp", "DEER row")
    cot = one(r"\| CoT \| ([\d.]+)% \| paper gap to LYNX \+([\d.]+) pp", "CoT row")
    out = {
        "lynx_acc_pp": float(lynx.group(1)),
        "lynx_tokens": float(lynx.group(2)),
        "savings_pp": float(lynx.group(3)),
        "cot_tokens": float(lynx.group(4)),
        "deer_acc_pp": float(deer.group(1)),
        "gap_deer_pp": float(deer.group(2)),
        "cot_acc_pp": float(cot.group(1)),
        "gap_cot_pp": float(cot.group(2)),
    }
    if abs(out["savings_pp"] - P.SAVINGS_TARGET_PP) > 1e-9:
        raise BuildError("pre-registration savings target differs from protocol.py")
    claim = one(r"\*\*Claim under test \(our pre-registered reading of Table 2\):\*\* ([^\n]+)", "claim paragraph")
    out["claim_text"] = claim.group(1).strip()
    return out


# ---------------------------------------------------------------------------------------
# cross-checks (any failure stops the build)
# ---------------------------------------------------------------------------------------
def _close(a: float, b: float, tol: float = 1e-6) -> bool:
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))


def check_verdict(res: dict, per_item: dict) -> dict[str, Any]:
    mine = V.compute_from_results(per_item)
    saved = res["verdict"]
    bad = []
    for k in ("ids_n", "c_star", "savings_nonincreasing", "verdict", "rule", "reasons"):
        if mine.get(k) != saved.get(k):
            bad.append(k)
    for c, s in saved["savings_pp_by_c"].items():
        if not _close(mine["savings_pp_by_c"][c], s):
            bad.append(f"savings_pp_by_c.{c}")
    return {"recomputed": mine, "mismatches": bad}


def check_summaries(res: dict, per_item: dict) -> list[str]:
    bad: list[str] = []
    cot = per_item["cot"]
    if not _close(100 * np.mean(cot["correct"]), 100 * res["cot"]["acc"]):
        bad.append("cot acc")
    if not _close(np.mean(cot["tokens"]), res["cot"]["mean_tokens"]):
        bad.append("cot tokens")
    if not _close(np.mean(cot["too_long"]), res["cot"]["too_long"]):
        bad.append("cot too_long")
    d = per_item["deer"]
    cm = res["deer_cap_matched"]
    if not _close(np.mean(d["correct"]), cm["acc"]) or not _close(np.mean(d["tokens"]), cm["mean_tokens"]):
        bad.append("deer cap-matched summary")
    for c, a in res["lynx_by_seed"]["0"].items():
        arm = per_item["lynx"][c]
        if not _close(np.mean(arm["correct"]), a["acc"]) or not _close(np.mean(arm["tokens"]), a["mean_tokens"]):
            bad.append(f"lynx seed 0 c={c} summary")
    return bad


def check_pins(res: dict) -> list[str]:
    want = P.protocol_record(subset="minimal", smoke=False, seed=0, events_per_rollout=25, eval_policy="replay", c_values=P.C_GRID)
    got = res["protocol"]
    return [k for k in want if got.get(k) != want[k]]


def check_prereg_code(prereg_dir: Path) -> list[str]:
    bad = []
    for name in PREREG_CODE_FILES:
        a, b = C.REPRO / name, prereg_dir / name
        if not b.is_file() or a.read_bytes() != b.read_bytes():
            bad.append(name)
    return bad


# ---------------------------------------------------------------------------------------
# the paper_vs_ours document
# ---------------------------------------------------------------------------------------
def build_doc(data_dir: Path, prereg_path: Path, prereg_code_dir: Path | None = None) -> Doc:
    d = load_data(data_dir)
    res, per_item, ledger, diag, ev = d["results"], d["per_item"], d["ledger"], d["diag"], d["ev"]
    prereg_code_dir = prereg_code_dir or prereg_path.parent
    paper = parse_paper(C.prereg_body(prereg_path))
    doc = Doc()
    errs: list[str] = []

    # ---- identity, links, claim -------------------------------------------------------
    doc.put_raw("schema_version", C.SCHEMA_VERSION)
    doc.put_raw("generated_by", "tools/build_p2.py")
    doc.put("claim.arxiv_id", C.ARXIV_ID)
    doc.put("claim.text", paper["claim_text"])
    for k, v in C.LINKS.items():
        doc.put(f"links.{k}", v)
    doc.put("links.space_repo", C.SPACE_REPO)
    doc.put("external.kt.user", C.KT_USER)
    doc.put("external.kt.cot_mean_tokens", C.KT_COT_MEAN_TOKENS, "f1c")

    # ---- paper values (pre-registration text only) -------------------------------------
    for k, fmt in (("lynx_acc_pp", "f2"), ("lynx_tokens", "f2c"), ("savings_pp", "f1"), ("cot_acc_pp", "f2"),
                   ("cot_tokens", "f2c"), ("deer_acc_pp", "f2"), ("gap_deer_pp", "s2"), ("gap_cot_pp", "s2")):  # fmt: skip
        doc.put(f"paper.{k}", paper[k], fmt)
    doc.put("paper.deer_tokens", None, missing="not in the pre-registration")

    # ---- thresholds and pins ------------------------------------------------------------
    t = "thresholds"
    doc.put(f"{t}.band_lo_pp", P.SAVINGS_LO_PP, "int")
    doc.put(f"{t}.band_hi_pp", P.SAVINGS_HI_PP, "int")
    doc.put(f"{t}.g_deer_min_pp", P.G_DEER_MIN_PP, "f1")
    doc.put(f"{t}.parity_pp", P.PARITY_PP, "int")
    doc.put(f"{t}.too_long_margin_pp", P.TOO_LONG_MARGIN_PP, "int")
    doc.put(f"{t}.bootstrap_b", P.BOOTSTRAP_B, "int")
    doc.put(f"{t}.ci_level_pct", round(100 * (1 - P.BOOTSTRAP_ALPHA)), "int")
    doc.put("pins.thinking_cap", P.THINK_CAP, "int")
    doc.put("pins.total_cap", P.TOTAL_CAP, "int")
    doc.put("pins.events_per_rollout", P.EVENTS_PER_ROLLOUT, "int")
    doc.put("pins.cap_usd", P.CAP_USD["minimal"], "f2")
    doc.put("pins.deer_think_cap_cm", P.deer_think_cap(P.DEER_THINK_RATIO_CAP_MATCHED), "int")
    doc.put("pins.deer_think_cap_repo", P.deer_think_cap(P.DEER_THINK_RATIO_REPO), "int")
    doc.put("pins.n_items", P.GSM8K_TEST_N, "int")
    doc.put("pins.seed_decider", 0, "int")
    doc.put("pins.seed_second", 1, "int")
    doc.put("pins.seed_third", 2, "int")
    doc.put("pins.c_headline", C_HEAD, "f2")
    for c in GRID_ASC:
        doc.put(f"pins.{ckey(c)}", c, "f2")
        doc.put(f"pins.nominal_{ckey(c)}", 100 * (1 - c), "f1")
    doc.put("pins.rollout_temperature", P.ROLLOUT_TEMPERATURE, "g")
    doc.put("pins.eval_temperature", P.EVAL_TEMPERATURE, "g")

    # ---- the run ---------------------------------------------------------------------------
    proto = res["protocol"]
    sizes = proto["subset_sizes"]
    ncat = len(P.MATH_CATEGORIES)
    full = P.SUBSETS["full"]
    ours_probe = (sizes["train_per_cat"] + sizes["calib_per_cat"]) * ncat
    paper_probe = (full["train_per_cat"] + full["calib_per_cat"]) * ncat
    doc.put("run.id", res["run_id"])
    doc.put("run.workspace", proto["workspace"])
    doc.put("run.attempts", res["attempts"], "int")
    doc.put("run.n_items", res["n_items"], "int")
    doc.put("run.code_sha", proto["code"]["sha"])
    doc.put("run.code_sha_short", proto["code"]["sha"][:7])
    doc.put("run.code_dirty", proto["code"]["dirty"], "yn")
    doc.put("run.train_per_cat", sizes["train_per_cat"], "int")
    doc.put("run.calib_per_cat", sizes["calib_per_cat"], "int")
    doc.put("run.n_categories", ncat, "int")
    doc.put("run.probe_problems", ours_probe, "int")
    doc.put("run.paper_train_per_cat", full["train_per_cat"], "int")
    doc.put("run.paper_calib_per_cat", full["calib_per_cat"], "int")
    doc.put("run.paper_probe_problems", paper_probe, "int")
    doc.put("run.scale_pct", 100 * ours_probe / paper_probe, "int")
    doc.put("run.n_events", int(ev["item"].size), "int")
    doc.put("run.n_items_with_events", int(np.unique(ev["item"]).size), "int")
    doc.put("run.n_items_without_events", res["n_items"] - int(np.unique(ev["item"]).size), "int")
    doc.put("run.lock_lynx_sha256", proto["lock_sha256"]["lynx.lock.txt"])
    doc.put("run.lock_deer_sha256", proto["lock_sha256"]["deer.lock.txt"])
    if proto["code"]["sha"] != C.RUN_CODE_SHA:
        errs.append("results.json code sha differs from the sha recorded in p2_common")
    t0 = datetime.fromisoformat(ledger["attempts"][0]["started"])
    t1 = datetime.fromisoformat(ledger["attempts"][-1]["finished"])
    tp = datetime.fromisoformat(C.PREREG_COMMIT_TIME_UTC.replace(" ", "T") + "+00:00")
    doc.put("run.start_after_prereg_s", (t0 - tp).total_seconds(), "int")
    doc.put("run.wall_hours", (t1 - t0).total_seconds() / 3600, "f2")
    for s in SEEDS:
        p = res["probes"][str(s)]
        doc.put(f"run.probe{s}.m0", p["m0"], "int")
        doc.put(f"run.probe{s}.epochs", p["epochs"], "int")
    doc.put("run.n_calib_cues", res["probes"]["0"]["n_calib_cues"], "int")
    doc.put("run.calib_positive_pct", 100 * res["probes"]["0"]["positive_rate_calib"], "f1")

    # ---- cross-checks ------------------------------------------------------------------------
    vc = check_verdict(res, per_item)
    if vc["mismatches"]:
        errs.append(f"verdict recomputed from per_item.json differs from results.json: {vc['mismatches']}")
    if bad := check_summaries(res, per_item):
        errs.append(f"per_item.json disagrees with results.json summaries: {bad}")
    if bad := check_pins(res):
        errs.append(f"results.json protocol record differs from protocol.py pins: {bad}")
    if bad := check_prereg_code(prereg_code_dir):
        errs.append(f"lynx-repro files differ from the pre-registration Space copies: {bad}")
    doc.put("checks.verdict_recomputed_matches", not vc["mismatches"], "yn")
    doc.put("checks.pins_match", not check_pins(res), "yn")
    doc.put("checks.prereg_code_identical", not check_prereg_code(prereg_code_dir), "yn")
    doc.put("checks.summaries_match", not check_summaries(res, per_item), "yn")

    # ---- verdict --------------------------------------------------------------------------------
    vd = res["verdict"]
    doc.put("verdict.value", vd["verdict"])
    doc.put("verdict.rule", vd["rule"])
    doc.put("verdict.reason", "; ".join(vd["reasons"]))
    doc.put("verdict.c_star", vd["c_star"], missing="none")
    doc.put("verdict.badge_class", vd["verdict"].lower())
    doc.put("verdict.savings_nonincreasing", vd["savings_nonincreasing"], "yn")
    for c in GRID_DESC:
        doc.put(f"verdict.savings_{ckey(c)}", vd["savings_pp_by_c"][str(c)], "f2")

    # ---- ours: CoT, DEER ------------------------------------------------------------------------
    cot = per_item["cot"]
    cot_tok = np.array(cot["tokens"], dtype=np.int64)
    cot_cor = np.array(cot["correct"], dtype=bool)
    doc.put("ours.cot.acc_pp", 100 * float(cot_cor.mean()), "f2")
    doc.put("ours.cot.mean_tokens", float(cot_tok.mean()), "f2c")
    doc.put("ours.cot.too_long_pct", 100 * float(np.mean(cot["too_long"])), "f1")
    doc.put("ours.cot.n_too_long", int(np.sum(cot["too_long"])), "int")
    doc.put("ours.cot.tokens_ratio_to_paper", float(cot_tok.mean()) / paper["cot_tokens"], "f2")
    dr = per_item["deer"]
    cm, rp = res["deer_cap_matched"], res["deer_repo_setting"]
    deer_tok = np.array(dr["tokens"], dtype=np.int64)
    doc.put("ours.deer_cm.acc_pp", 100 * float(np.mean(dr["correct"])), "f2")
    doc.put("ours.deer_cm.mean_tokens", float(deer_tok.mean()), "f2c")
    doc.put("ours.deer_cm.savings_pp", V.savings_pp(deer_tok, cot_tok), "f2")
    doc.put("ours.deer_cm.too_long_pct", 100 * float(np.mean(dr["too_long"])), "f1")
    doc.put("ours.deer_cm.trial_tokens_mean", cm["mean_trial_tokens"], "f1")
    doc.put("ours.deer_cm.think_cap", cm["think_cap_tokens"], "int")
    doc.put("ours.deer_cm.n_rows_at_cap", cm["n_rows_at_cap"], "int")
    doc.put("ours.deer_cm.rows_sha256", cm["rows_sha256"])
    doc.put("ours.deer_repo.acc_pp", 100 * rp["acc"], "f2")
    doc.put("ours.deer_repo.mean_tokens", rp["mean_tokens"], "f2c")
    doc.put("ours.deer_repo.savings_pp", 100 * (1 - rp["mean_tokens"] / float(cot_tok.mean())), "f2")
    doc.put("ours.deer_repo.trial_tokens_mean", rp["mean_trial_tokens"], "f1")
    doc.put("ours.deer_repo.think_cap", rp["think_cap_tokens"], "int")
    doc.put("ours.deer_repo.n_rows_at_cap", rp["n_rows_at_cap"], "int")
    doc.put("ours.deer_repo.rows_sha256", rp["rows_sha256"])
    ac = res["deer_arms_check"]
    doc.put("ours.deer_arms.distinct_files", ac["distinct_files"], "yn")
    doc.put("ours.deer_arms.rows_identical", ac["rows_identical"], "yn")
    doc.put("ours.deer_arms.legitimate", ac["legitimate"], "yn")

    # ---- ours: LYNX per seed and c (replayed from the saved events, checked against results.json) -------
    cot_think = np.array(diag["n_think"], dtype=np.int64)
    arms: dict[tuple[int, float], dict] = {}
    all_thr_ok = True
    for s in SEEDS:
        thr_ok = True
        for c in GRID_ASC:
            lg, y = d["calib"][s]
            thr = X.threshold(lg[y == 0], c)
            if not _close(thr, res["probes"][str(s)]["thr"][str(c)], 1e-5):
                thr_ok = False
            if X.exit_k(int(res["probes"][str(s)]["m0"]), c) != res["probes"][str(s)]["k"][str(c)]:
                thr_ok = False
            arm = D.attach_think_at_exit(D.replay_arm(ev, per_item, s, thr), ev)
            arms[(s, c)] = arm
            sm = D.summarise_arm(arm, cot_tok)
            saved = res["lynx_by_seed"][str(s)][str(c)]
            if not (_close(sm["acc_pp"], 100 * saved["acc"]) and _close(sm["mean_tokens"], saved["mean_tokens"])
                    and _close(sm["savings_pp"], saved["savings_pp"]) and _close(sm["exit_rate_pct"], 100 * saved["exit_rate"])):  # fmt: skip
                errs.append(f"replay of seed {s} c={c} differs from results.json lynx_by_seed")
            k = f"ours.seed{s}.{ckey(c)}"
            doc.put(f"{k}.acc_pp", sm["acc_pp"], "f2")
            doc.put(f"{k}.mean_tokens", sm["mean_tokens"], "f2c")
            doc.put(f"{k}.savings_pp", sm["savings_pp"], "f2")
            doc.put(f"{k}.exit_rate_pct", sm["exit_rate_pct"], "f1")
            doc.put(f"{k}.wrong_given_exit_pct", sm["wrong_given_exit_pct"], "f1")
            doc.put(f"{k}.in_band", V.in_band(sm["savings_pp"]), "yn")
            doc.put(f"{k}.thr", float(thr), "f2")
        all_thr_ok = all_thr_ok and thr_ok
        if not thr_ok:
            errs.append(f"thresholds re-derived from calib-seed{s}.npz differ from results.json")
        in_band_cs = [c for c in GRID_DESC if V.in_band(arms_savings(arms[(s, c)], cot_tok))]
        doc.put(f"ours.seed{s}.band_cs", ", ".join(f"{c:.2f}" for c in in_band_cs) if in_band_cs else None, missing="none")
    doc.put("checks.thresholds_rederived", all_thr_ok, "yn")
    for s in SEEDS:
        doc.put_raw(f"series.seed{s}.acc_pp", [doc.get(f"ours.seed{s}.{ckey(c)}.acc_pp") for c in GRID_ASC])
        doc.put_raw(f"series.seed{s}.mean_tokens", [doc.get(f"ours.seed{s}.{ckey(c)}.mean_tokens") for c in GRID_ASC])
        doc.put_raw(f"series.seed{s}.savings_pp", [doc.get(f"ours.seed{s}.{ckey(c)}.savings_pp") for c in GRID_ASC])
    doc.put_raw("series.c_grid", list(GRID_ASC))
    doc.put_raw("series.seeds", list(SEEDS))
    doc.put_raw("series.c_headline", C_HEAD)

    # ---- descriptive comparison at c = 0.90, seed 0 (c* does not exist; these are NOT V1 and V2) ------
    head = per_item["lynx"][str(C_HEAD)]
    g_deer = V.paired_bootstrap_gap(head["correct"], dr["correct"])
    g_cot = V.paired_bootstrap_gap(head["correct"], cot["correct"])
    for name, g in (("g_deer", g_deer), ("g_cot", g_cot)):
        doc.put(f"desc.{name}", g[0], "s2")
        doc.put(f"desc.{name}_lo", g[1], "s2")
        doc.put(f"desc.{name}_hi", g[2], "s2")
    s_l = doc.get(f"ours.seed0.{ckey(C_HEAD)}.savings_pp")
    s_d = doc.get("ours.deer_cm.savings_pp")
    doc.put("desc.parity_gap_pp", abs(s_l - s_d), "f1")
    doc.put("desc.parity_over_limit", round(abs(s_l - s_d), 9) > P.PARITY_PP, "yn")
    doc.put("desc.too_long_gap_pp", doc.get("ours.deer_cm.too_long_pct") - doc.get("ours.cot.too_long_pct"), "s1")
    doc.put("desc.g_deer_repo_point", doc.get(f"ours.seed0.{ckey(C_HEAD)}.acc_pp") - doc.get("ours.deer_repo.acc_pp"), "s2")
    doc.put("desc.acc_gap_to_paper_pp", doc.get(f"ours.seed0.{ckey(C_HEAD)}.acc_pp") - paper["lynx_acc_pp"], "s2")
    doc.put("desc.tokens_gap_to_paper", doc.get(f"ours.seed0.{ckey(C_HEAD)}.mean_tokens") - paper["lynx_tokens"], "s1")
    doc.put("desc.savings_above_band_pp", s_l - P.SAVINGS_HI_PP, "f1")
    sv0 = [doc.get(f"ours.seed0.{ckey(c)}.savings_pp") for c in GRID_ASC]
    doc.put("desc.savings_min_pp", min(sv0), "f1")
    doc.put("desc.savings_max_pp", max(sv0), "f1")

    # ---- cost ------------------------------------------------------------------------------------------
    ents = d["entries"]
    spent = sum(e["usd"] for e in ents)
    if not _close(spent, ledger["spent_usd"], 1e-9):
        errs.append("ledger entries do not sum to ledger.spent_usd")
    verdict_ents = [e for e in ents if e["stage"] not in VERDICT_INPUT_EXCLUDED]
    doc.put("cost.total_usd", ledger["spent_usd"], "f2")
    doc.put("cost.cap_usd", ledger["cap_usd"], "f2")
    doc.put("cost.remaining_usd", ledger["remaining_usd"], "f2")
    doc.put("cost.per_verdict_usd", sum(e["usd"] for e in verdict_ents), "f2")
    doc.put("cost.total_gpu_h", sum(e["seconds"] for e in ents) / 3600, "f2")
    doc.put("cost.per_verdict_gpu_h", sum(e["seconds"] for e in verdict_ents) / 3600, "f2")
    doc.put("cost.n_stages", len(ents), "int")
    doc.put_raw("cost.stage_order", [e["stage"] for e in ents])
    for e in ents:
        k = f"cost.stage.{e['stage'].replace('-', '_')}"
        doc.put(f"{k}.usd", e["usd"], "f2")
        doc.put(f"{k}.gpu_h", e["seconds"] / 3600, "f2")
    doc.put("cost.verify_replay_stage_present", any(e["stage"] == "verify-replay" for e in ents), "yn")

    # ---- post-hoc, exploratory ---------------------------------------------------------------------------
    ph = "posthoc"
    diagn = D.cot_length_diagnosis(per_item, diag)
    for k in ("mean_tokens", "mean_tokens_excl_too_long", "mean_tokens_excl_cap_hit", "median_tokens", "median_tokens_excl_too_long",
              "mean_think_tokens", "median_think_tokens", "mean_other_tokens", "mean_tokens_cap_hit", "mean_tokens_not_cap_hit"):  # fmt: skip
        doc.put(f"{ph}.cot.{k}", diagn[k], "f1" if k.startswith("mean_other") else "int")
    for k in ("too_long_pct", "cap_hit_pct", "cap_hit_share_of_token_sum_pct", "acc_cap_hit_pct", "acc_not_cap_hit_pct"):
        doc.put(f"{ph}.cot.{k}", diagn[k], "f1")
    for k in ("n_too_long", "n_cap_hit", "n_cap_hit_too_long", "n_cap_hit_answered", "n_at_total_cap"):
        doc.put(f"{ph}.cot.{k}", diagn[k], "int")
    rp_ = diagn["repeat"]
    doc.put(f"{ph}.repeat.ngram", rp_["ngram"], "int")
    doc.put(f"{ph}.repeat.tail_tokens", rp_["tail_tokens"], "int")
    doc.put(f"{ph}.repeat.loop_threshold", rp_["loop_threshold"], "f2")
    for grp in ("cap_hit", "not_cap_hit"):
        g = rp_[grp]
        doc.put(f"{ph}.repeat.{grp}.n", g["n"], "int")
        doc.put(f"{ph}.repeat.{grp}.n_loop_like", g["n_loop_like"], "int")
        doc.put(f"{ph}.repeat.{grp}.loop_like_pct", g["loop_like_pct"], "f1")
        doc.put(f"{ph}.repeat.{grp}.tail_median", g["tail_median"], "f2")
    for i, b in enumerate(rp_["cap_hit_bins"]):
        doc.put(f"{ph}.repeat.bin{i}.lo", b["lo"], "f1")
        doc.put(f"{ph}.repeat.bin{i}.hi", min(b["hi"], 1.0), "f1")
        doc.put(f"{ph}.repeat.bin{i}.n", b["n_cap_hit"], "int")
    doc.put_raw(f"{ph}.repeat.n_bins", len(rp_["cap_hit_bins"]))

    arm_head = arms[(0, C_HEAD)]
    pic = D.cap_hit_exit_picture(arm_head, per_item, diag)
    for k, v in pic.items():
        doc.put(f"{ph}.cap_hit_exit.{k}", v, "int" if k.startswith("n_") else ("int" if "tokens" in k else "f1"))

    for c in GRID_DESC:
        sv = D.savings_variants(per_item, diag, arms[(0, c)], cot_think, paper["cot_tokens"])
        for k, v in sv.items():
            doc.put(f"{ph}.savings.{ckey(c)}.{k}", v, "f1")
    doc.put_raw(f"{ph}.savings.variants", ["all", "excl_too_long", "excl_cap_hit", "thinking_only", "vs_paper_cot"])

    for s in SEEDS:
        for c in GRID_DESC:
            r = D.wrong_cue_rates(ev, d["calib"][s], s, arms_thr(res, s, c))
            k = f"{ph}.wrongcue.seed{s}.{ckey(c)}"
            doc.put(f"{k}.gsm8k_pct", r["gsm8k_pct"], "f1")
            doc.put(f"{k}.calib_pct", r["calib_pct"], "f1")
            if s == 0 and c == C_HEAD:
                doc.put(f"{ph}.wrongcue.n_incorrect_cues", r["gsm8k_n_incorrect_cues"], "int")
                doc.put(f"{ph}.wrongcue.n_cues", r["gsm8k_n_cues"], "int")
                doc.put(f"{ph}.wrongcue.incorrect_share_pct", r["gsm8k_incorrect_cue_share_pct"], "f1")
                doc.put(f"{ph}.wrongcue.n_calib_incorrect", r["calib_n_incorrect_cues"], "int")

    # falsify_lynx --from-saved (exploratory ablations; never the verdict)
    fz = d["falsify"]
    for name, rows in fz["variants"].items():
        for cs, v in rows.items():
            k = f"{ph}.falsify.{name}.{ckey(cs)}"
            doc.put(f"{k}.acc_pp", v["acc_pp"], "f2")
            doc.put(f"{k}.savings_pp", v["savings_pp"], "f2")
            doc.put(f"{k}.exit_rate_pct", 100 * v["exit_rate"], "f1")
            doc.put(f"{k}.p_exit_wrong_cue_pct", None if v["p_exit_given_incorrect_cue_gsm8k"] is None
                    else 100 * v["p_exit_given_incorrect_cue_gsm8k"], "f1")  # fmt: skip
    prim = fz["variants"]["primary"][str(C_HEAD)]
    mine = arms[(0, C_HEAD)]
    if not _close(prim["acc_pp"], 100 * float(mine["correct"].mean())):
        errs.append("falsify_lynx primary variant disagrees with the replay")
    if not _close(100 * prim["p_exit_given_incorrect_cue_gsm8k"], doc.get(f"{ph}.wrongcue.seed0.{ckey(C_HEAD)}.gsm8k_pct")):
        errs.append("falsify_lynx per-cue exit rate disagrees with wrong_cue_rates")
    gs = fz.get("grader_strict")
    if isinstance(gs, dict):
        doc.put(f"{ph}.falsify.grader.n", gs["n"], "int")
        doc.put(f"{ph}.falsify.grader.acc_deer_pp", 100 * gs["acc_deer_grader"], "f2")
        doc.put(f"{ph}.falsify.grader.acc_strict_pp", 100 * gs["acc_strict"], "f2")
        doc.put(f"{ph}.falsify.grader.agree_pct", 100 * gs["agree"], "f1")
    else:
        doc.put(f"{ph}.falsify.grader.n", None, missing="skipped")
    doc.put(f"{ph}.falsify.relu_status", "skipped" if isinstance(fz.get("relu_probe"), str) else "ran")

    # paper's token counting (quoted)
    src = d["sources"]
    missing = [q["text"][:40] for q in src["paper"]["quotes"] if not q["found_exact"]]
    if missing:
        errs.append(f"paper quotes not found verbatim in the paper text: {missing}")
    doc.put_raw("paper_token_quotes", [{"where": q["where"], "text": q["text"]} for q in src["paper"]["quotes"]])
    hub = src["hub_prereg"]
    local_sha = hashlib.sha256(prereg_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if hub["hub_sha256_lf"] != local_sha or not hub["equal_after_lf"]:
        errs.append("the Hub copy of the pre-registration (data/paper_text_check.json) differs from the local pre-registration README")
    if hub["commit"] != C.PREREG_COMMIT or (hub["commit_date_utc"] or "")[:19].replace("T", " ") != C.PREREG_COMMIT_TIME_UTC:
        errs.append("Hub commit id or time differs from the pre-registration commit recorded in p2_common")
    doc.put("prereg_hub.equal_after_lf", hub["equal_after_lf"], "yn")
    doc.put("prereg_hub.crlf_lines", hub["hub_crlf_lines"], "int")
    doc.put("prereg_hub.retrieved", src["retrieved"])
    doc.put("prereg_hub.commit_title", hub["commit_title"])
    doc.put("code.differs_from_run_commit", ", ".join(sorted(B.ALLOWED_SUBSTITUTIONS)))

    if errs:
        raise BuildError("cross-checks failed:\n  " + "\n  ".join(errs))
    return doc


def arms_savings(arm: dict, cot_tok: np.ndarray) -> float:
    return V.savings_pp(arm["tokens"], cot_tok)


def arms_thr(res: dict, seed: int, c: float) -> float:
    return float(res["probes"][str(seed)]["thr"][str(c)])


# ---------------------------------------------------------------------------------------
# results.json: the machine-readable paper-vs-ours file (derived from paper_vs_ours.json only)
# ---------------------------------------------------------------------------------------
def _raw(paper: dict, path: str, nd: int | None = 4) -> Any:
    """Raw value at a dotted path, or None unless its status is ok. Floats are rounded to nd decimals."""
    if paper["status"].get(path) != "ok":
        return None
    v = C.get_path(paper, path)
    return round(v, nd) if isinstance(v, float) and nd is not None else v


RUNTIME_BASIS = "wall-clock minutes from the first stage start to the last stage end in the run ledger (stages ran one after another on one GPU at a time)"


def _minutes(paper: dict, hours_path: str) -> float | None:
    hours = _raw(paper, hours_path, None)
    return None if hours is None else round(60 * hours, 1)


def build_results_json(paper: dict) -> dict:
    """The root results.json: recommended shape (claim_id, reported, measured, tolerance, entrypoint, hardware,
    runtime_min) plus one entry per paper-vs-ours pair. Every number is a leaf of paper_vs_ours.json; nothing typed."""
    h = f"ours.seed{paper['pins']['seed_decider']}.{ckey(C_HEAD)}"
    th = "thresholds"

    def pair(name: str, unit: str, rep: str, ours: str, **extra: Any) -> dict:
        return {"name": name, "unit": unit, "reported": _raw(paper, rep), "measured": _raw(paper, ours), **extra}

    def gap(name: str, rep: str, key: str) -> dict:
        return {"name": name, "unit": "percentage points", "reported": _raw(paper, rep), "measured": _raw(paper, f"desc.{key}"),
                "measured_ci95": [_raw(paper, f"desc.{key}_lo"), _raw(paper, f"desc.{key}_hi")]}  # fmt: skip

    metrics = [
        pair("lynx_savings_vs_cot", "percent", "paper.savings_pp", f"{h}.savings_pp"),
        pair("lynx_accuracy", "percent", "paper.lynx_acc_pp", f"{h}.acc_pp"),
        pair("lynx_mean_tokens", "tokens", "paper.lynx_tokens", f"{h}.mean_tokens"),
        pair("cot_accuracy", "percent", "paper.cot_acc_pp", "ours.cot.acc_pp"),
        pair("cot_mean_tokens", "tokens", "paper.cot_tokens", "ours.cot.mean_tokens"),
        pair("deer_accuracy_cap_matched", "percent", "paper.deer_acc_pp", "ours.deer_cm.acc_pp"),
        gap("lynx_minus_deer_accuracy", "paper.gap_deer_pp", "g_deer"),
        gap("lynx_minus_cot_accuracy", "paper.gap_cot_pp", "g_cot"),
    ]
    head = metrics[0]
    band = [_raw(paper, f"{th}.band_lo_pp"), _raw(paper, f"{th}.band_hi_pp")]
    value = _raw(paper, "verdict.value")
    return {
        "claim_id": RESULTS_CLAIM_ID,
        "paper_reference": f"arXiv {paper['claim']['arxiv_id']}, Table 2 (page 13)",
        "claim": paper["claim"]["text"],
        "primary_metric": head["name"],
        "unit": head["unit"],
        "reported": head["reported"],
        "measured": head["measured"],
        "operating_point": {"c": _raw(paper, "pins.c_headline"), "probe_seed": _raw(paper, "pins.seed_decider"), "subset": "minimal"},
        "tolerance": {
            "kind": "pre-registered band for the savings",
            "lo_pp": band[0],
            "hi_pp": band[1],
            "note": "the rule needs a grid value c whose savings against our own CoT fall in the band; verdict.py holds the rule",
        },
        "verdict": value.lower() if value else None,
        "verdict_rule": _raw(paper, "verdict.rule"),
        "verdict_rule_output": _raw(paper, "verdict.reason"),
        "entrypoint": "run.sh",
        "hardware": HARDWARE,
        "runtime_min": _minutes(paper, "run.wall_hours"),
        "runtime_basis": RUNTIME_BASIS,
        "gpu_minutes_verdict_stages": _minutes(paper, "cost.per_verdict_gpu_h"),
        "metrics": metrics,
    }


# ---------------------------------------------------------------------------------------
# table blocks (cells composed only from display strings)
# ---------------------------------------------------------------------------------------
def _tbl(head: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def table_paper_vs_ours(p: dict) -> str:
    d = p["display"]
    h = f"ours.seed0.{ckey(C_HEAD)}"
    rows = [
        ["LYNX accuracy (%), probe seed 0", d["paper.lynx_acc_pp"], d[f"{h}.acc_pp"]],
        ["LYNX mean tokens", d["paper.lynx_tokens"], d[f"{h}.mean_tokens"]],
        ["LYNX token savings vs the CoT of the same column (%)", d["paper.savings_pp"], d[f"{h}.savings_pp"]],
        ["CoT accuracy (%)", d["paper.cot_acc_pp"], d["ours.cot.acc_pp"]],
        ["CoT mean tokens", d["paper.cot_tokens"], d["ours.cot.mean_tokens"]],
        ["CoT traces with no `\\boxed{}` by the total cap (%)", "not in the pre-registration", d["ours.cot.too_long_pct"]],
        ["DEER accuracy (%), cap-matched arm (primary)", d["paper.deer_acc_pp"], d["ours.deer_cm.acc_pp"]],
        ["DEER mean tokens, cap-matched arm", d["paper.deer_tokens"], d["ours.deer_cm.mean_tokens"]],
        ["DEER accuracy (%), repo-setting arm (secondary)", "not in the pre-registration", d["ours.deer_repo.acc_pp"]],
        [
            f"LYNX minus DEER (pp); ours with {d['thresholds.ci_level_pct']}% interval, descriptive",
            d["paper.gap_deer_pp"],
            f"{d['desc.g_deer']} [{d['desc.g_deer_lo']}, {d['desc.g_deer_hi']}]",
        ],
        [
            f"LYNX minus CoT (pp); ours with {d['thresholds.ci_level_pct']}% interval, descriptive",
            d["paper.gap_cot_pp"],
            f"{d['desc.g_cot']} [{d['desc.g_cot_lo']}, {d['desc.g_cot_hi']}]",
        ],
    ]
    return _tbl(["Quantity (GSM8K, c = " + d["pins.c_headline"] + ")", "Paper (Table 2, from the pre-registration)", "Ours"], rows)


def table_seeds(p: dict) -> str:
    d = p["display"]
    rows = []
    for s in SEEDS:
        role = "decides" if s == 0 else "reported only"
        for c in GRID_DESC:
            k = f"ours.seed{s}.{ckey(c)}"
            rows.append([f"{d[f'pins.seed_{SEED_KEY[s]}']} ({role})", d[f"pins.{ckey(c)}"], d[f"{k}.acc_pp"],
                         d[f"{k}.mean_tokens"], d[f"{k}.savings_pp"], d[f"{k}.exit_rate_pct"], d[f"{k}.in_band"]])  # fmt: skip
    return _tbl(["Probe seed", "c", "Accuracy (%)", "Mean tokens", "Savings vs our CoT (%)", "Exit rate (%)", "Savings in the band"], rows)


def table_deer(p: dict) -> str:
    d = p["display"]
    rows = []
    for key, label in (("deer_cm", "Cap-matched (primary)"), ("deer_repo", "Repo setting (secondary)")):
        k = f"ours.{key}"
        rows.append([label, d[f"{k}.think_cap"], d[f"{k}.acc_pp"], d[f"{k}.mean_tokens"], d[f"{k}.savings_pp"],
                     d[f"{k}.trial_tokens_mean"], d[f"{k}.n_rows_at_cap"]])  # fmt: skip
    return _tbl(
        [
            "DEER arm",
            "Thinking cap",
            "Accuracy (%)",
            "Mean tokens",
            "Savings vs our CoT (%)",
            "Mean trial-answer tokens",
            "Items at the cap",
        ],
        rows,
    )


def table_cost(p: dict) -> str:
    d = p["display"]
    rows = []
    for st in p["cost"]["stage_order"]:
        k = f"cost.stage.{st.replace('-', '_')}"
        role = "secondary, not a verdict input" if st in VERDICT_INPUT_EXCLUDED else "verdict input"
        rows.append([f"`{st}`: {STAGE_LABELS.get(st, st)}", role, d[f"{k}.gpu_h"], d[f"{k}.usd"]])
    rows.append(["**Per verdict (verdict-input stages)**", "", f"**{d['cost.per_verdict_gpu_h']}**", f"**{d['cost.per_verdict_usd']}**"])
    rows.append(["**Whole run ledger**", "", f"**{d['cost.total_gpu_h']}**", f"**{d['cost.total_usd']}**"])
    return _tbl(["Stage", "Role", "A100-h", "Ledger ($)"], rows)


def table_savings(p: dict) -> str:
    d = p["display"]
    rows = []
    for c in GRID_DESC:
        k = f"posthoc.savings.{ckey(c)}"
        rows.append(
            [
                d[f"pins.{ckey(c)}"],
                d[f"{k}.all"],
                d[f"{k}.excl_too_long"],
                d[f"{k}.excl_cap_hit"],
                d[f"{k}.thinking_only"],
                d[f"{k}.vs_paper_cot"],
            ]
        )
    return _tbl(["c", "vs our CoT, all items (%)", "paired, without the items that have no answer (%)", "paired, without every cap-hit trace (%)",
                 "thinking tokens only (%)", "vs the paper's CoT mean (mixed, %)"], rows)  # fmt: skip


def table_wrongcue(p: dict) -> str:
    d = p["display"]
    rows = []
    for c in GRID_DESC:
        cells = [d[f"pins.{ckey(c)}"], d[f"pins.nominal_{ckey(c)}"]]
        for s in SEEDS:
            k = f"posthoc.wrongcue.seed{s}.{ckey(c)}"
            cells += [d[f"{k}.gsm8k_pct"], d[f"{k}.calib_pct"]]
        rows.append(cells)
    head = ["c", "Nominal 1 - c (%)"]
    for s in SEEDS:
        sd = d[f"pins.seed_{SEED_KEY[s]}"]
        head += [f"GSM8K, seed {sd} (%)", f"calibration, seed {sd} (%)"]
    return _tbl(head, rows)


def table_cot_diag(p: dict) -> str:
    d = p["display"]
    k = "posthoc.cot"
    rows = [
        ["Mean tokens, all items", d[f"{k}.mean_tokens"]],
        ["Mean tokens, excluding the items with no `\\boxed{}` answer", d[f"{k}.mean_tokens_excl_too_long"]],
        ["Mean tokens, excluding every trace that hit the thinking cap", d[f"{k}.mean_tokens_excl_cap_hit"]],
        ["Median tokens, all items", d[f"{k}.median_tokens"]],
        ["Median tokens, excluding the items with no answer", d[f"{k}.median_tokens_excl_too_long"]],
        ["Mean thinking-only tokens", d[f"{k}.mean_think_tokens"]],
        ["Median thinking-only tokens", d[f"{k}.median_think_tokens"]],
        ["Mean of the rest (inserted `</think>` text plus the answer)", d[f"{k}.mean_other_tokens"]],
        ["Traces that hit the thinking cap (no natural `</think>`)", f"{d[f'{k}.n_cap_hit']} ({d[f'{k}.cap_hit_pct']}%)"],
        ["... of which no `\\boxed{}` answer by the total cap", d[f"{k}.n_cap_hit_too_long"]],
        ["... of which an answer after the forced `</think>`", d[f"{k}.n_cap_hit_answered"]],
        ["Traces at the total cap", d[f"{k}.n_at_total_cap"]],
        ["Share of the CoT token sum spent on cap-hit traces (%)", d[f"{k}.cap_hit_share_of_token_sum_pct"]],
        ["Mean tokens, cap-hit traces / other traces", f"{d[f'{k}.mean_tokens_cap_hit']} / {d[f'{k}.mean_tokens_not_cap_hit']}"],
        ["CoT accuracy (%), cap-hit traces / other traces", f"{d[f'{k}.acc_cap_hit_pct']} / {d[f'{k}.acc_not_cap_hit_pct']}"],
    ]
    return _tbl(["CoT length diagnosis (our CoT, GSM8K, greedy)", "Value"], rows)


def table_repeat(p: dict) -> str:
    d = p["display"]
    r = "posthoc.repeat"
    rows = []
    for g, lab in (("cap_hit", "Traces that hit the thinking cap"), ("not_cap_hit", "Other traces (control)")):
        rows.append([lab, d[f"{r}.{g}.n"], d[f"{r}.{g}.tail_median"], d[f"{r}.{g}.n_loop_like"], d[f"{r}.{g}.loop_like_pct"]])
    t = _tbl(["Group", "Traces", "Median repeated share of the tail", "Loop-like traces", "Loop-like (%)"], rows)
    bins = [[f"{d[f'{r}.bin{i}.lo']} to {d[f'{r}.bin{i}.hi']}", d[f"{r}.bin{i}.n"]] for i in range(p["posthoc"]["repeat"]["n_bins"])]
    return t + "\n\n" + _tbl(["Repeated share of the tail (cap-hit traces)", "Traces"], bins)


def table_falsify(p: dict) -> str:
    d = p["display"]
    rows = []
    for name, lab in (("primary", "primary (the pinned rule)"), ("literal_eq12", "paper exit equations read literally"),
                      ("class_conditional", "class-conditional set rule (ours)")):  # fmt: skip
        for c in GRID_DESC:
            k = f"posthoc.falsify.{name}.{ckey(c)}"
            rows.append(
                [
                    lab,
                    d[f"pins.{ckey(c)}"],
                    d[f"{k}.acc_pp"],
                    d[f"{k}.savings_pp"],
                    d[f"{k}.exit_rate_pct"],
                    d[f"{k}.p_exit_wrong_cue_pct"],
                ]
            )
    return _tbl(
        ["Variant (seed 0)", "c", "Accuracy (%)", "Savings vs our CoT (%)", "Exit rate (%)", "P(exit given incorrect cue) (%)"],
        rows,
    )


def table_quotes(p: dict) -> str:
    return "\n".join(f'- {q["where"]}: "{q["text"]}"' for q in p["paper_token_quotes"])


def table_deviations(p: dict) -> str:
    d = p["display"]
    rows = [
        [
            "Reduced probe scale, no MATH-500",
            f"As pre-registered: {d['run.train_per_cat']} train and {d['run.calib_per_cat']} calibration problems per category over "
            f"{d['run.n_categories']} categories = {d['run.probe_problems']} problems, {d['run.scale_pct']}% of the paper's "
            f"{d['run.paper_probe_problems']}. {d['run.n_calib_cues']} calibration cues, {d['run.calib_positive_pct']}% with a correct forced answer.",
        ],
        [
            "Events per rollout",
            f"As pre-registered: first {d['pins.events_per_rollout']} cues. {d['run.n_events']} GSM8K cue events over "
            f"{d['run.n_items_with_events']} items; {d['run.n_items_without_events']} item had no cue and never exits.",
        ],
        [
            "Exit rule is ours",
            "As pre-registered; thresholds re-derived on this page from the saved calibration logits with the pre-registered `exit_rule.py` "
            f"and equal to the run's (re-derived thresholds equal the run's: {d['checks.thresholds_rederived']}).",
        ],  # fmt: skip
        [
            "Paper-side pins and our additions",
            f"As pre-registered; the run's protocol record equals `protocol.py` for every pin (pins match: {d['checks.pins_match']}). "
            f"Run code commit {d['run.code_sha_short']}, working tree dirty at run time: {d['run.code_dirty']}.",
        ],
        [
            "DEER arms",
            f"As pre-registered: cap-matched thinking cap {d['ours.deer_cm.think_cap']}, repo setting {d['ours.deer_repo.think_cap']}; "
            f"distinct row files: {d['ours.deer_arms.distinct_files']}, identical rows: {d['ours.deer_arms.rows_identical']}, check legitimate: "
            f"{d['ours.deer_arms.legitimate']}. Trial-answer tokens are counted (mean {d['ours.deer_cm.trial_tokens_mean']} per item). "
            f"Items at the cap: {d['ours.deer_cm.n_rows_at_cap']} (cap-matched) and {d['ours.deer_repo.n_rows_at_cap']} (repo setting).",
        ],
        ["DEER recommended MATH settings", "As pre-registered (recorded in the run's protocol record)."],
        [
            f"Probe trained at T = {d['pins.rollout_temperature']} on MATH, applied at T = {d['pins.eval_temperature']} on GSM8K",
            "As pre-registered. The pre-registration said the runner reports the GSM8K exit rate on incorrect cues. `results.json` does not contain it; "
            f"this page computes it afterwards from the saved events (post-hoc section): {d[f'posthoc.wrongcue.seed0.{ckey(C_HEAD)}.gsm8k_pct']}% at "
            f"c = {d['pins.c_headline']} against a nominal {d[f'pins.nominal_{ckey(C_HEAD)}']}%.",
        ],
        [
            "Online-versus-replay gate (T4)",
            "Not part of this run's record: `results.json` has no gate entry and the ledger has no `verify-replay` stage "
            f"(present: {d['cost.verify_replay_stage_present']}). "
            "The pre-registered check therefore has no result on this page.",
        ],
        [
            "Single probe seed decides",
            f"As pre-registered: seed {d['pins.seed_decider']} decides, seeds {d['pins.seed_second']} and {d['pins.seed_third']} are reported only "
            "(seed table). The verdict above uses seed 0 alone.",
        ],
    ]
    return _tbl(["Pre-registered deviation (same order as the pre-registered list)", "As run"], rows)


def table_run_record(p: dict) -> str:
    d = p["display"]
    rows = [
        ["Run id", f"`{d['run.id']}`"],
        ["Workspace label", d["run.workspace"]],
        ["Attempts", d["run.attempts"]],
        ["GSM8K items", d["run.n_items"]],
        ["Run code commit", f"`{d['run.code_sha']}`"],
        ["Seconds from the pre-registration upload to the first stage", d["run.start_after_prereg_s"]],
        ["Wall-clock hours of the run", d["run.wall_hours"]],
        ["Probe epochs, seeds in order", " / ".join(d[f"run.probe{s}.epochs"] for s in SEEDS)],
        ["Incorrect calibration cues (m0), seeds in order", " / ".join(d[f"run.probe{s}.m0"] for s in SEEDS)],
        ["lynx lockfile sha256", f"`{d['run.lock_lynx_sha256']}`"],
        ["deer lockfile sha256", f"`{d['run.lock_deer_sha256']}`"],
    ]
    return _tbl(["Item", "Value"], rows)


def table_key_numbers(p: dict) -> str:
    """The headline numbers, paper beside ours (c = headline operating point, probe seed 0), display strings only."""
    d = p["display"]
    h = f"ours.seed{p['pins']['seed_decider']}.{ckey(C_HEAD)}"
    rows = [
        ["LYNX accuracy (%)", d["paper.lynx_acc_pp"], d[f"{h}.acc_pp"]],
        ["LYNX mean tokens", d["paper.lynx_tokens"], d[f"{h}.mean_tokens"]],
        ["LYNX token savings vs the CoT of the same column (%)", d["paper.savings_pp"], d[f"{h}.savings_pp"]],
        ["CoT mean tokens", d["paper.cot_tokens"], d["ours.cot.mean_tokens"]],
        ["CoT accuracy (%)", d["paper.cot_acc_pp"], d["ours.cot.acc_pp"]],
        ["DEER accuracy (%), cap-matched arm", d["paper.deer_acc_pp"], d["ours.deer_cm.acc_pp"]],
    ]
    return _tbl([f"Key numbers (GSM8K, c = {d['pins.c_headline']}, probe seed {d['pins.seed_decider']})", "Paper", "Ours"], rows)


def block_findings(p: dict) -> str:
    """Plain-English evidence summary; every number is a display string of paper_vs_ours.json. Facts only, no opinion."""
    d = p["display"]
    h = f"ours.seed{p['pins']['seed_decider']}.{ckey(C_HEAD)}"
    has_cstar = p["status"]["verdict.c_star"] == "ok"
    band = f"{d['thresholds.band_lo_pp']} to {d['thresholds.band_hi_pp']}%"
    cstar = (
        f"and c* = {d['verdict.c_star']}" if has_cstar else f"so no grid value has savings in the pre-registered band of {band} and no matched operating point c* exists"
    )
    grid = f"over the c grid our savings against our own CoT range from {d['desc.savings_min_pp']}% to {d['desc.savings_max_pp']}%, {cstar}"
    text = (
        f"**What we found.** At the paper's operating point (c = {d['pins.c_headline']}, probe seed {d['pins.seed_decider']}, "
        f"{d['run.scale_pct']}% of the paper's probe data) LYNX reaches {d[f'{h}.acc_pp']}% accuracy against the paper's "
        f"{d['paper.lynx_acc_pp']}% (difference {d['desc.acc_gap_to_paper_pp']} pp) and {d[f'{h}.mean_tokens']} mean tokens against "
        f"{d['paper.lynx_tokens']} (difference {d['desc.tokens_gap_to_paper']}). The savings differ: {d[f'{h}.savings_pp']}% against "
        f"our own CoT, versus the paper's {d['paper.savings_pp']}%, because our CoT baseline averages {d['ours.cot.mean_tokens']} tokens, "
        f"{d['ours.cot.tokens_ratio_to_paper']} times the paper's {d['paper.cot_tokens']}. In our CoT, {d['posthoc.cot.n_cap_hit']} "
        f"traces ({d['posthoc.cot.cap_hit_pct']}%) hit the {d['pins.thinking_cap']}-token thinking cap, and a post-hoc repeated-n-gram "
        f"count flags {d['posthoc.repeat.cap_hit.n_loop_like']} of the {d['posthoc.repeat.cap_hit.n']} cap-hit traces as loop-like. "
        f"Under pre-registered rule {d['verdict.rule']} the verdict is {d['verdict.value']}: {grid}."
    )
    return f'<div class="found">{chr(10) * 2}{text}{chr(10) * 2}</div>{chr(10)}'


def blocks_for(p: dict, prereg_path: Path) -> dict[str, Any]:
    return {
        "table_paper_vs_ours": lambda: table_paper_vs_ours(p),
        "table_seeds": lambda: table_seeds(p),
        "table_key_numbers": lambda: table_key_numbers(p),
        "what_we_found": lambda: block_findings(p),
        "table_deer": lambda: table_deer(p),
        "table_cost": lambda: table_cost(p),
        "table_savings": lambda: table_savings(p),
        "table_wrongcue": lambda: table_wrongcue(p),
        "table_cot_diag": lambda: table_cot_diag(p),
        "table_repeat": lambda: table_repeat(p),
        "table_falsify": lambda: table_falsify(p),
        "table_quotes": lambda: table_quotes(p),
        "table_deviations": lambda: table_deviations(p),
        "table_run_record": lambda: table_run_record(p),
        "prereg_full": lambda: C.wrap_prereg("full", prereg_path),
        "prereg_section9": lambda: C.wrap_prereg("9", prereg_path),
    }


# ---------------------------------------------------------------------------------------
# writing outputs
# ---------------------------------------------------------------------------------------
def render_pages(paper: dict, out: Path, templates: Path, prereg_path: Path) -> list[Path]:
    blocks = blocks_for(paper, prereg_path)
    written = []
    for name in ("README.md", "REPORT.md"):
        tmpl = (templates / f"P2-{name}.tmpl").read_text(encoding="utf-8")
        text = C.render_template(tmpl, paper, blocks)
        target = out / name
        old = target.read_text(encoding="utf-8") if target.is_file() else None
        text = C.merge_human_blocks(text, old)
        target.write_text(text, encoding="utf-8", newline="\n")
        written.append(target)
    return written


def render_html_pages(out: Path) -> list[Path]:
    done = []
    for src, dst in ((out / "README.md", out / "index.html"), (out / "REPORT.md", out / "REPORT.html")):
        dst.write_text(C.render_html_text(src.read_text(encoding="utf-8"), rewrite_md_links=True), encoding="utf-8", newline="\n")
        done.append(dst)
    return done


def copy_static(out: Path, prereg_dir: Path) -> None:
    lic = prereg_dir / "LICENSE"
    if lic.is_file():
        shutil.copyfile(lic, out / "LICENSE")
    for name in PREREG_CODE_FILES:
        shutil.copyfile(prereg_dir / name, out / name)
    if RUN_SH_TEMPLATE.is_file():
        shutil.copyfile(RUN_SH_TEMPLATE, out / "run.sh")
    ENV.copy_into_space(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", default=None, help="downloaded run folder (read only); copies small files into <out>/data")
    ap.add_argument("--cot-dir", default=None, help="downloaded CoT chunks (read only); derives data/cot_diag.json")
    ap.add_argument("--out", default=str(C.P2_FINAL))
    ap.add_argument("--data-dir", default=None, help="default: <out>/data")
    ap.add_argument("--prereg", default=str(C.PREREG_README))
    ap.add_argument("--templates-dir", default=str(C.TEMPLATES_DIR))
    ap.add_argument("--no-figures", action="store_true")
    ap.add_argument("--no-html", action="store_true")
    ap.add_argument("--no-code", action="store_true", help="skip the code/ bundle (check_p2 requires it)")
    ap.add_argument("--denylist", default=None, help="path of a denylist file; entries are never printed")
    ap.add_argument("--logs-dir", default=None, help="raw Modal run logs (read only), scrubbed into <out>/logs; without it an existing <out>/logs is re-verified")
    ap.add_argument("--no-logs", action="store_true", help="skip logs/ (check_p2 requires it)")
    args = ap.parse_args(argv)

    out = Path(args.out).resolve()
    data_dir = Path(args.data_dir) if args.data_dir else out / "data"
    prereg_path = Path(args.prereg)
    try:
        if args.run_dir:
            stage_data(Path(args.run_dir), Path(args.cot_dir) if args.cot_dir else None, data_dir)
        doc = build_doc(data_dir, prereg_path)
    except BuildError as exc:
        print(f"build_p2: refusing: {exc}", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    paper = doc.to_json()
    C.dump_json(out / "paper_vs_ours.json", paper)
    C.dump_json(out / RESULTS_JSON_NAME, build_results_json(paper))
    copy_static(out, prereg_path.parent)
    if not args.no_logs:
        deny = C.load_denylist(Path(args.denylist) if args.denylist else None)
        try:
            if args.logs_dir:
                files = LG.build_logs(out, Path(args.logs_dir), denylist=deny)
                print(f"published {len(files)} run logs into logs/")
            else:
                if (out / LG.LOGS_DIRNAME / LG.INDEX_NAME).is_file():
                    LG.rebuild_index(out)
                problems = LG.verify_logs(out, denylist=deny)
                if problems:
                    raise LG.LogError("no --logs-dir given and the existing logs/ does not verify: " + "; ".join(problems[:5]))
                print("kept and re-verified the published logs/")
        except (LG.LogError, OSError) as exc:
            print(f"build_p2: refusing: {exc}", file=sys.stderr)
            return 2
    if not args.no_code:
        try:
            files = B.build_bundle(out / B.BUNDLE_DIRNAME, C.load_denylist(Path(args.denylist) if args.denylist else None))
        except B.BundleError as exc:
            print(f"build_p2: refusing: {exc}", file=sys.stderr)
            return 2
        print(f"bundled {len(files)} code files into code/")
    if not args.no_figures:
        F.make_all(paper, out / "figures")
    pages = render_pages(paper, out, Path(args.templates_dir), prereg_path)
    if not args.no_html:
        pages += render_html_pages(out)
    print(f"built {out.name}: {len(paper['display'])} display values; verdict {paper['verdict']['value']}")
    for p in pages:
        print(f"  wrote {p.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
