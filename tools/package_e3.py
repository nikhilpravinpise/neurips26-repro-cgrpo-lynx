#!/usr/bin/env python3
"""Stage the E3 open artifact: LoRA adapters (model repo) and the outputs dataset. Local, $0, no upload.

    python tools/package_e3.py --run-id seed0 --volume-dir PATH [--volume-dir PATH2] --out staging/e3

Targets (PLAN s4.2): model repo `T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora` with adapter folders `cgrpo/` and
`grpo-g32/`, dataset repo `T0X1N/repro-2611.05591-cgrpo-outputs`. Output layout under --out:
    model/README.md, model/cgrpo/{adapter_config.json, adapter_model.safetensors, README.md}, model/grpo-g32/...
    dataset/README.md, dataset/eval/<arm>/{outputs.jsonl, results_eval.json}   (arm = cgrpo, g32, base)
    dataset/train/<arm>/{metrics.jsonl, results_train.json}, dataset/calibration/cgrpo/qhats.json
    dataset/ledger/<arm>/*.json (when present), dataset/paper_vs_ours.json
--volume-dir is a LOCAL copy of a Modal Volume root (repeatable: seed 0's arms live on different workspaces'
Volumes). Layout read from cgrpo-repro/cgrpo_loops.py and cgrpo_runstate.py, keys from cgrpo_protocol.arm_run_id:
    runs/<run>-train-<arm>/adapter/{adapter_config.json, adapter_model.safetensors}   (adapter_capped/ if capped)
    runs/<run>-train-<arm>/{metrics.jsonl, results_train.json}
    eval/<run>-eval-<arm>/{outputs.jsonl, results_eval.json}      ledger/<run>-<stage>/<container>.json
Fetch only those subpaths (never models/ or ckpt/), under the profile of the workspace that holds the arm:
    modal volume get cgrpo-repro runs/<run>-train-<arm>/adapter <dest>/runs/<run>-train-<arm>/adapter
    modal volume get cgrpo-repro runs/<run>-train-<arm>/metrics.jsonl  (and results_train.json)
    modal volume get cgrpo-repro eval/<run>-eval-<arm>/outputs.jsonl   (and results_eval.json)
(`--print-fetch` prints these for a run id.) Cards render numbers from paper_vs_ours.json (build_results.py output)
and are number-checked with check_consistency. Smoke results and capped adapters are refused unless
--allow-smoke / --allow-partial.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import check_consistency as CC
import e1_common as C
from e1_common import P

ADAPTER_DIR = {"cgrpo": "cgrpo", "g32": "grpo-g32"}
ARM_LABEL = {"cgrpo": "C-GRPO (conformal budget)", "g32": "static GRPO, G=32"}
VOLUME_NAME = "cgrpo-repro"
MARKER = ".package_e3"


class PackageError(Exception):
    pass


def key(run_id: str, stage: str) -> str:
    return P.arm_run_id(run_id, stage)


def fetch_commands(run_id: str) -> List[str]:
    out = []
    for arm in ("cgrpo", "g32"):
        tk, ek = key(run_id, f"train-{arm}"), key(run_id, f"eval-{arm}")
        out += [
            f"modal volume get {VOLUME_NAME} runs/{tk}/adapter dest/runs/{tk}/adapter",
            f"modal volume get {VOLUME_NAME} runs/{tk}/metrics.jsonl dest/runs/{tk}/metrics.jsonl",
            f"modal volume get {VOLUME_NAME} runs/{tk}/results_train.json dest/runs/{tk}/results_train.json",
            f"modal volume get {VOLUME_NAME} eval/{ek}/outputs.jsonl dest/eval/{ek}/outputs.jsonl",
            f"modal volume get {VOLUME_NAME} eval/{ek}/results_eval.json dest/eval/{ek}/results_eval.json",
        ]
    ek = key(run_id, "eval-base")
    out += [f"modal volume get {VOLUME_NAME} eval/{ek}/outputs.jsonl dest/eval/{ek}/outputs.jsonl",
            f"modal volume get {VOLUME_NAME} eval/{ek}/results_eval.json dest/eval/{ek}/results_eval.json"]
    return out


def find(volume_dirs: Sequence[Path], kind: str, k: str) -> Optional[Path]:
    for vd in volume_dirs:
        for cand in (vd / kind / k, vd / k):
            if cand.is_dir():
                return cand
    return None


def read_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def qhat_table(metrics: List[dict], final: Dict[str, Any], delta: Any, calib_s: Any) -> Dict[str, Any]:
    """Calibration thresholds over training: derived from the per-step logs (no separate file is saved).
    Step 1 carries the initial calibration; later entries are the steps where the thresholds changed."""
    rows: List[Dict[str, Any]] = []
    prev = None
    for r in sorted(metrics, key=lambda r: int(r["step"])):
        cur = {"qhats": r.get("qhats"), "delta": r.get("delta")}
        if cur != prev:
            rows.append({"valid_from_step": int(r["step"]), "delta": r.get("delta"), "qhats": r.get("qhats")})
            prev = cur
    return {
        "note": "Derived from metrics.jsonl: thresholds in force at each step, listed where they changed. "
                "Calibration scores and conformal sets are not saved by the runner.",
        "k_values_keys": "qhats is keyed by k (number of rollouts)",
        "thresholds_by_step": rows,
        "final_qhats": final,
        "final_delta": delta,
        "calibration_seconds_total_at_last_calibration": calib_s,
    }


def rewrite_adapter_config(src: Path, dst: Path) -> None:
    cfg = read_json(src)
    cfg["base_model_name_or_path"] = P.MODEL_REPO
    cfg["revision"] = P.MODEL_SNAPSHOT_SHA
    dst.write_text(json.dumps(cfg, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def copy_arm(run_id: str, arm: str, volume_dirs: Sequence[Path], out: Path, allow_smoke: bool,
             allow_partial: bool, notes: List[str]) -> Dict[str, bool]:
    """Copy one arm's files; returns which parts landed."""
    got = {"adapter": False, "train": False, "eval": False}
    tdir = find(volume_dirs, "runs", key(run_id, f"train-{arm}"))
    edir = find(volume_dirs, "eval", key(run_id, f"eval-{arm}"))
    if tdir is None:
        notes.append(f"{arm}: runs/{key(run_id, f'train-{arm}')} not found in any --volume-dir")
    else:
        rt = tdir / "results_train.json"
        rec = read_json(rt) if rt.is_file() else {}
        if rec.get("smoke") and not allow_smoke:
            raise PackageError(f"{arm}: results_train.json is a smoke run (use --allow-smoke only for tests)")
        status = rec.get("status", "unknown")
        ad = tdir / "adapter"
        if not ad.is_dir():
            capped = tdir / "adapter_capped"
            notes.append(f"{arm}: no complete adapter (status {status}; adapter_capped present: {capped.is_dir()}); "
                         "a capped adapter is not the pinned-step model and is not packaged")
            if not allow_partial:
                raise PackageError(notes[-1] + " (use --allow-partial to skip it)")
        else:
            dst = out / "model" / ADAPTER_DIR[arm]
            dst.mkdir(parents=True, exist_ok=True)
            for need in ("adapter_config.json", "adapter_model.safetensors"):
                if not (ad / need).is_file():
                    raise PackageError(f"{arm}: {ad / need} missing")
            rewrite_adapter_config(ad / "adapter_config.json", dst / "adapter_config.json")
            shutil.copyfile(ad / "adapter_model.safetensors", dst / "adapter_model.safetensors")
            got["adapter"] = True
        tout = out / "dataset" / "train" / arm
        tout.mkdir(parents=True, exist_ok=True)
        for name in ("metrics.jsonl", "results_train.json"):
            if (tdir / name).is_file():
                shutil.copyfile(tdir / name, tout / name)
                got["train"] = True
        if arm == "cgrpo" and (tdir / "metrics.jsonl").is_file() and rec:
            metrics = [json.loads(ln) for ln in (tdir / "metrics.jsonl").read_text(encoding="utf-8").splitlines()
                       if ln.strip()]
            cal = out / "dataset" / "calibration" / "cgrpo"
            cal.mkdir(parents=True, exist_ok=True)
            tab = qhat_table(metrics, rec.get("final_qhats", {}), rec.get("final_delta"),
                             rec.get("calibration_seconds"))
            (cal / "qhats.json").write_text(json.dumps(tab, indent=2, sort_keys=True) + "\n",
                                            encoding="utf-8", newline="\n")
        ld = find(volume_dirs, "ledger", key(run_id, f"train-{arm}"))
        if ld is not None:
            shutil.copytree(ld, out / "dataset" / "ledger" / f"train-{arm}", dirs_exist_ok=True)
    if edir is None:
        notes.append(f"{arm}: eval/{key(run_id, f'eval-{arm}')} not found in any --volume-dir")
    else:
        re_ = edir / "results_eval.json"
        if re_.is_file() and read_json(re_).get("smoke") and not allow_smoke:
            raise PackageError(f"{arm}: results_eval.json is a smoke run (use --allow-smoke only for tests)")
        eout = out / "dataset" / "eval" / arm
        eout.mkdir(parents=True, exist_ok=True)
        for name in ("outputs.jsonl", "results_eval.json"):
            if (edir / name).is_file():
                shutil.copyfile(edir / name, eout / name)
                got["eval"] = True
        ld = find(volume_dirs, "ledger", key(run_id, f"eval-{arm}"))
        if ld is not None:
            shutil.copytree(ld, out / "dataset" / "ledger" / f"eval-{arm}", dirs_exist_ok=True)
    return got


def copy_base_eval(run_id: str, volume_dirs: Sequence[Path], out: Path, allow_smoke: bool) -> bool:
    edir = find(volume_dirs, "eval", key(run_id, "eval-base"))
    if edir is None:
        return False
    re_ = edir / "results_eval.json"
    if re_.is_file() and read_json(re_).get("smoke") and not allow_smoke:
        raise PackageError("base: results_eval.json is a smoke run (use --allow-smoke only for tests)")
    eout = out / "dataset" / "eval" / "base"
    eout.mkdir(parents=True, exist_ok=True)
    ok = False
    for name in ("outputs.jsonl", "results_eval.json"):
        if (edir / name).is_file():
            shutil.copyfile(edir / name, eout / name)
            ok = True
    return ok


def render_cards(run_id: str, paper: dict, out: Path, got: Dict[str, Dict[str, bool]], has_base: bool,
                 templates: Path) -> List[Path]:
    head = f"runs.{run_id}"
    written: List[Path] = []

    def render(tmpl: str, arm: Optional[str]) -> str:
        aliases = {"H": head}
        blocks: Dict[str, Any] = {
            "model_repo": lambda: C.E3_MODEL_REPO,
            "dataset_repo": lambda: C.E3_DATA_REPO,
            "space_repo": lambda: C.SPACE_REPO,
            "base_model": lambda: P.MODEL_REPO,
            "base_revision": lambda: P.MODEL_SNAPSHOT_SHA,
            "dataset_name": lambda: f"{P.DATASET_NAME}:{P.DATASET_CONFIG}",
            "data_configs": lambda: dataset_configs(got, has_base),
            "adapters_present": lambda: ", ".join(
                f"`{ADAPTER_DIR[a]}/`" for a in ("cgrpo", "g32") if got.get(a, {}).get("adapter")) or "none staged",
        }
        if arm:
            aliases["A"] = f"{head}.arms.{arm}"
            blocks["arm_label"] = lambda: ARM_LABEL[arm]
            blocks["arm_folder"] = lambda: ADAPTER_DIR[arm]
            blocks["arm_key"] = lambda: arm
        return C.render_template((templates / tmpl).read_text(encoding="utf-8"), paper, aliases, blocks)

    p = out / "model" / "README.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render("E3-model-root.md.tmpl", None), encoding="utf-8", newline="\n")
    written.append(p)
    for arm in ("cgrpo", "g32"):
        if got.get(arm, {}).get("adapter"):
            p = out / "model" / ADAPTER_DIR[arm] / "README.md"
            p.write_text(render("E3-model-adapter.md.tmpl", arm), encoding="utf-8", newline="\n")
            written.append(p)
    p = out / "dataset" / "README.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render("E3-dataset.md.tmpl", None), encoding="utf-8", newline="\n")
    written.append(p)
    return written


def dataset_configs(got: Dict[str, Dict[str, bool]], has_base: bool) -> str:
    lines = ["configs:"]
    for arm in ("cgrpo", "g32"):
        if got.get(arm, {}).get("eval"):
            lines += [f"- config_name: eval_{arm}", f"  data_files: eval/{arm}/outputs.jsonl"]
    if has_base:
        lines += ["- config_name: eval_base", "  data_files: eval/base/outputs.jsonl"]
    # train_g32 gets no viewer config on purpose: its `qhats` is an empty object on every line, which pyarrow
    # reads as an empty struct that cannot be written to Parquet (the Hub viewer needs that). File stays in repo.
    if got.get("cgrpo", {}).get("train"):
        lines += ["- config_name: train_cgrpo", "  data_files: train/cgrpo/metrics.jsonl"]
    return "\n".join(lines) if len(lines) > 1 else "configs: []"


def check_outputs(out: Path, paper: dict, cards: List[Path], denylist_path: Path) -> CC.Result:
    res = CC.Result()
    for p in cards:
        CC.check_page(p, paper, C.PREREG_README, C.TEMPLATES_DIR, True, [], False, res)
    deny = C.load_denylist(denylist_path)
    for p in C.iter_text_files(out):
        rel = p.relative_to(out)
        data_file = p.suffix.lower() == ".jsonl"
        for ln, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            for f in C.hygiene_findings(rel, line, deny, first_line=ln):
                if data_file and f.endswith("em dash"):
                    continue  # model outputs are data, not our prose
                res.err(f)
    return res


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--volume-dir", action="append", default=[], help="local Volume root copy; repeatable")
    ap.add_argument("--out", default="staging/e3")
    ap.add_argument("--paper-json", default=str(C.E1_FINAL / "paper_vs_ours.json"))
    ap.add_argument("--templates-dir", default=str(C.TEMPLATES_DIR))
    ap.add_argument("--denylist", default=str(C.DENYLIST_FILE))
    ap.add_argument("--allow-smoke", action="store_true")
    ap.add_argument("--allow-partial", action="store_true", help="skip arms whose complete adapter is missing")
    ap.add_argument("--print-fetch", action="store_true", help="print the `modal volume get` commands and exit")
    args = ap.parse_args(argv)
    if args.print_fetch:
        print("\n".join(fetch_commands(args.run_id)))
        return 0
    if not args.volume_dir:
        print("package_e3: at least one --volume-dir is required", file=sys.stderr)
        return 2
    vds = [Path(v) for v in args.volume_dir]
    for v in vds:
        if not v.is_dir():
            print(f"package_e3: {v} is not a directory", file=sys.stderr)
            return 2
    pj = Path(args.paper_json)
    if not pj.is_file():
        print(f"package_e3: {pj} not found; run tools/build_results.py --run-id {args.run_id} first", file=sys.stderr)
        return 2
    paper = json.loads(pj.read_text(encoding="utf-8"))
    if args.run_id not in paper.get("runs", {}):
        print(f"package_e3: run {args.run_id!r} is not in {pj.name}", file=sys.stderr)
        return 2
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        if not (out / MARKER).is_file():
            print(f"package_e3: refusing: {out} is not empty and was not created by package_e3 (no {MARKER}); "
                  "choose an empty or new --out", file=sys.stderr)
            return 2
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / MARKER).write_text("staged by tools/package_e3.py; safe to delete and re-create\n", encoding="utf-8")
    notes: List[str] = []
    try:
        got = {arm: copy_arm(args.run_id, arm, vds, out, args.allow_smoke, args.allow_partial, notes)
               for arm in ("cgrpo", "g32")}
        has_base = copy_base_eval(args.run_id, vds, out, args.allow_smoke)
    except PackageError as exc:
        print(f"package_e3: refusing: {exc}", file=sys.stderr)
        shutil.rmtree(out, ignore_errors=True)
        return 2
    if not any(g["adapter"] for g in got.values()):
        print("package_e3: no adapter staged:\n  " + "\n  ".join(notes), file=sys.stderr)
        shutil.rmtree(out, ignore_errors=True)
        return 2
    shutil.copyfile(pj, out / "dataset" / "paper_vs_ours.json")
    cards = render_cards(args.run_id, paper, out, got, has_base, Path(args.templates_dir))
    res = check_outputs(out, paper, cards, Path(args.denylist))
    for n in notes:
        print(f"NOTE  {n}")
    for w in res.warnings:
        print(f"WARN  {w}")
    for e in res.errors:
        print(f"ERROR {e}")
    if res.errors:
        print(f"package_e3: staged in {out} but FAILED the checks ({len(res.errors)} error(s)); do not upload")
        return 1
    print(f"package_e3: staged {out} (model/ -> {C.E3_MODEL_REPO}, dataset/ -> {C.E3_DATA_REPO}); not uploaded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
