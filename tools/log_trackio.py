#!/usr/bin/env python3
"""Log the E1 results to a LOCAL Trackio project (no Space push, no network). PLAN s4.2, s6.4 G2b.

    python tools/log_trackio.py --dir spaces/E1-final [--trackio-dir .trackio-results] [--no-verify]

Reads trackio_metrics.json (written by build_results.py from paper_vs_ours.json) and logs:
  one Trackio run per run id with the per-step training series (metric names like `cgrpo/k_generated_mean`),
  one run named `summary` with every summary number at step 0 (metric name = its paper_vs_ours.json path).
Then reads everything back with `trackio get metric --json` (series) and `trackio get snapshot --json` (summary)
and fails (exit 1) if the Trackio readback differs from trackio_metrics.json. The orchestrator can later push the
same project to a Space; this tool never does. Trackio is pinned at 0.46.0 (requirements-dev.txt).
The local store (default `.trackio-results/`) is gitignored.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import e1_common as C

DEFAULT_DIR = C.ROOT / ".trackio-results"
SUMMARY_RUN = "summary"
INIT_KW = dict(auto_log_gpu=False, auto_log_cpu=False, capture_console=False)


def _quiet_import():
    import trackio

    return trackio


def log_all(tm: Dict[str, Any], trackio_dir: Path) -> None:
    """Log in a fresh interpreter: Trackio reads TRACKIO_DIR once at import, so a worker process keeps the target
    store correct however many times (or in whatever process) this runs."""
    env = dict(os.environ, TRACKIO_DIR=str(trackio_dir), PYTHONUTF8="1")
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker", "--dir", str(trackio_dir),
                    "--trackio-dir", str(trackio_dir)], input=json.dumps(tm), text=True, encoding="utf-8",
                   env=env, check=True)


def _log_worker(tm: Dict[str, Any]) -> None:
    trackio = _quiet_import()
    project = tm["project"]
    trackio.delete_project(project, force=True)  # a re-run replaces the local project, never appends
    for rid, series in tm["series"].items():
        by_step: Dict[int, Dict[str, float]] = {}
        for metric, pts in series.items():
            for step, value in pts:
                by_step.setdefault(int(step), {})[metric] = float(value)
        trackio.init(project=project, name=rid, config={"run_id": rid, "source": "paper_vs_ours.json"}, **INIT_KW)
        for step in sorted(by_step):
            trackio.log(by_step[step], step=step)
        trackio.finish()
    trackio.init(project=project, name=SUMMARY_RUN, config={"source": "paper_vs_ours.json"}, **INIT_KW)
    trackio.log({k: v for k, v in tm["summary"].items()}, step=0)
    trackio.finish()


def _cli(args: List[str], trackio_dir: Path) -> Any:
    exe = Path(sys.executable).with_name("trackio.exe" if os.name == "nt" else "trackio")
    cmd = [str(exe) if exe.is_file() else "trackio", *args, "--json"]
    env = dict(os.environ, TRACKIO_DIR=str(trackio_dir), PYTHONUTF8="1")
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env, check=True)
    return json.loads(out.stdout)


def verify(tm: Dict[str, Any], trackio_dir: Path) -> List[str]:
    """Differences between Trackio's readback and trackio_metrics.json (empty when equal)."""
    project = tm["project"]
    bad: List[str] = []
    for rid, series in tm["series"].items():
        for metric, pts in series.items():
            got = _cli(["get", "metric", "--project", project, "--run", rid, "--metric", metric], trackio_dir)
            read = [[v["step"], v["value"]] for v in got["values"]]
            want = [[int(s), float(v)] for s, v in pts]
            if read != want:
                bad.append(f"series {rid}:{metric} differs after Trackio round trip")
    snap = _cli(["get", "snapshot", "--project", project, "--run", SUMMARY_RUN, "--step", "0"], trackio_dir)
    read_sum = {k: v[0]["value"] for k, v in snap["metrics"].items()}
    for k, v in tm["summary"].items():
        if k not in read_sum:
            bad.append(f"summary {k} missing in Trackio readback")
        elif read_sum[k] != v:
            bad.append(f"summary {k}: readback {read_sum[k]!r} != {v!r}")
    for k in read_sum:
        if k not in tm["summary"]:
            bad.append(f"summary {k} in Trackio but not in trackio_metrics.json")
    return bad


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=str(C.E1_FINAL), help="folder holding trackio_metrics.json")
    ap.add_argument("--trackio-dir", default=str(DEFAULT_DIR), help="local Trackio store (gitignored)")
    ap.add_argument("--no-verify", action="store_true", help="skip the readback comparison")
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.worker:
        _log_worker(json.loads(sys.stdin.read()))
        return 0
    src = Path(args.dir) / "trackio_metrics.json"
    if not src.is_file():
        print(f"log_trackio: {src} not found (run tools/build_results.py first)", file=sys.stderr)
        return 2
    tm = json.loads(src.read_text(encoding="utf-8"))
    tdir = Path(args.trackio_dir).resolve()
    tdir.mkdir(parents=True, exist_ok=True)
    log_all(tm, tdir)
    n_series = sum(len(s) for s in tm["series"].values())
    print(f"log_trackio: logged {len(tm['summary'])} summary values and {n_series} series to project "
          f"{tm['project']!r} in {tdir}")
    if args.no_verify:
        return 0
    bad = verify(tm, tdir)
    for b in bad:
        print(f"ERROR {b}")
    if bad:
        print(f"log_trackio: FAILED, Trackio readback differs from trackio_metrics.json ({len(bad)} difference(s))")
        return 1
    print("log_trackio: readback equals trackio_metrics.json "
          "(`trackio get metric --json` and `trackio get snapshot --json`)")
    print(f"view locally: TRACKIO_DIR={tdir} trackio show --project {tm['project']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
