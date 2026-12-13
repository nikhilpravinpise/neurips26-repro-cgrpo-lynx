#!/usr/bin/env python3
"""T7 consistency check for the E1 Space (PLAN s6.6 item 2, s8 T7). Local, $0. Exits nonzero on any finding.

    python tools/check_consistency.py --dir spaces/E1-final [--strict-human] [--allow-smoke]

Checks, in order:
  1. paper_vs_ours.json and trackio_metrics.json exist; trackio_metrics.json (summary and per-step series)
     equals the numbers derived from paper_vs_ours.json; every display string agrees with its raw value.
  2. No smoke data (unless --allow-smoke); run records match the pre-registered pins.
  3. README.md and REPORT.md: the embedded pre-registration blocks are byte-identical to the pre-registration
     Space README; every other number appears in paper_vs_ours.json (display strings); the page equals a fresh
     render of the template from paper_vs_ours.json (outside <!-- HUMAN: x --> blocks). Numbers typed into
     HUMAN blocks are listed as warnings (errors with --strict-human).
  4. Figures: sidecar values equal paper_vs_ours.json; PNG and SVG exist. index.html equals a render of README.md.
  5. Hygiene over every text file: no em dash, no entry of .local-denylist.txt (reported by file, line and entry
     number only, never printed), no modal.com/apps URL.
  6. results.json (machine-readable paper-vs-ours file) equals a fresh derivation from paper_vs_ours.json, has the
     recommended fields (claim_id, reported, measured, tolerance, entrypoint, hardware, runtime_min) and a metric entry
     per paper-vs-ours pair; run.sh (the named entrypoint) is present and matches the template.
  7. logs/ (tools/log_bundle.py): one scrubbed log per run in the manifest, failed runs included, 1:1 with the rows of
     logs/INDEX.md, byte-identical to a fresh scrub of the source logs; no local path, modal.com/apps URL, e-mail
     address, token or denylist entry. Hygiene (5) also flags drive-letter and home paths in every published file.
  8. code/ (the public code bundle, tools/bundle_code.py): present; MANIFEST.sha256 matches the files in it (none
     missing, extra or changed) and matches a fresh selection from the source tree; no home path, email address or
     token-like string; em-dash check on our files only (vendored cgrpo-repro/upstream/ and *.patch are exempt, the
     denylist check still covers them).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import bundle_code as BC
import e1_common as C
import log_bundle as LB

BARE_NUM_RE = re.compile(r"^[+-]?[\d,]*\.?\d+$")


class Result:
    def __init__(self) -> None:
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def _load(path: Path, res: Result) -> Optional[dict]:
    if not path.is_file():
        res.err(f"{path.name}: missing")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        res.err(f"{path.name}: invalid JSON ({exc})")
        return None


def _leaf_values(obj: Any, prefix: str = "") -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not prefix and k in ("display", "status"):
                continue
            if k == "series":
                continue
            out.update(_leaf_values(v, f"{prefix}.{k}" if prefix else k))
    else:
        out[prefix] = obj
    return out


def check_json_pair(paper: dict, trackio: dict, res: Result) -> None:
    want = C.build_trackio_metrics(paper)
    if trackio.get("summary") != want["summary"]:
        a, b = trackio.get("summary") or {}, want["summary"]
        keys = sorted(set(a) | set(b))
        diff = [k for k in keys if a.get(k) != b.get(k)]
        res.err(f"trackio_metrics.json summary differs from paper_vs_ours.json at {len(diff)} key(s), "
                f"first: {diff[:3]}")
    if trackio.get("series") != want["series"]:
        res.err("trackio_metrics.json series differ from paper_vs_ours.json")
    # display strings agree with their raw value
    leaves = _leaf_values({k: v for k, v in paper.items() if k not in ("display", "status")})
    for path, disp in paper.get("display", {}).items():
        if paper.get("status", {}).get(path) != "ok" or path not in leaves:
            continue
        raw = leaves[path]
        if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not BARE_NUM_RE.match(disp):
            continue
        txt = disp.replace(",", "")
        dec = len(txt.split(".")[1]) if "." in txt else 0
        if abs(float(txt) - float(raw)) > 0.5 * 10 ** (-dec) + 1e-9:
            res.err(f"paper_vs_ours.json: display {disp!r} does not match raw value {raw!r} at {path}")


def check_run_state(paper: dict, allow_smoke: bool, res: Result) -> None:
    if paper.get("smoke_data_used") and not allow_smoke:
        res.err("paper_vs_ours.json: smoke data is present (smoke_data_used); a smoke run is never a result")
    for rid in paper.get("run_ids", []):
        run = paper["runs"][rid]
        if run.get("smoke") and not allow_smoke:
            res.err(f"run {rid}: smoke run")
        for m in run.get("protocol_mismatches", []):
            res.err(f"run {rid}: protocol differs from the pre-registered pins: {m}")
        if paper["status"].get(f"runs.{rid}.verdict.value") == "ok" and not run["verdict"]["json_in_sync"]:
            res.err(f"run {rid}: verdict.json is not in sync with verdict.py")


def split_page(text: str) -> Tuple[str, List[Tuple[str, str]], Dict[str, str]]:
    """(text with prereg regions and HUMAN blocks removed, [(name, content)] prereg regions, HUMAN blocks)."""
    regions = C.prereg_regions(text)
    stripped = re.sub(r"<!-- PREREG:BEGIN (\S+) -->\n.*?\n<!-- PREREG:END \1 -->", " ", text, flags=re.S)
    humans = C.human_blocks(stripped)
    stripped = C.HUMAN_RE.sub(" ", stripped)
    return stripped, list(regions.items()), humans


def check_page(path: Path, paper: dict, prereg_path: Path, templates_dir: Path, strict_human: bool,
               require_regions: Sequence[str], rerender: bool, res: Result) -> None:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    body, regions, humans = split_page(text)
    names = {n for n, _ in regions}
    for need in require_regions:
        if need not in names:
            res.err(f"{path.name}: pre-registration block {need!r} is missing")
    for name, content in regions:
        try:
            want = C.prereg_block(name, prereg_path)
        except KeyError:
            res.err(f"{path.name}: unknown pre-registration block {name!r}")
            continue
        if content != want:
            res.err(f"{path.name}: pre-registration block {name!r} is not identical to {prereg_path.name} "
                    f"in the pre-registration Space")
    allowed = C.allowed_tokens(paper)
    for ln, tok in C.numeric_tokens(C.strip_non_prose(body)):
        if tok not in allowed:
            res.err(f"{path.name}: number {tok} is not in paper_vs_ours.json (stripped-text line {ln})")
    for hname, hcontent in humans.items():
        for _, tok in C.numeric_tokens(C.strip_non_prose(hcontent)):
            msg = f"{path.name}: HUMAN block {hname!r} contains number {tok}"
            if tok in allowed:
                continue
            (res.err if strict_human else res.warn)(msg + " that is not in paper_vs_ours.json")
    tmpl = templates_dir / f"E1-{path.name}.tmpl"
    if rerender and tmpl.is_file():
        import build_results as B

        head = paper["headline_run"]
        blocks = B.blocks_for(paper, head, prereg_path)
        fresh = C.render_template(tmpl.read_text(encoding="utf-8"), paper, {"H": f"runs.{head}"}, blocks)
        a = C.mask_human_blocks(fresh).split("\n")
        b = C.mask_human_blocks(text).split("\n")
        if a != b:
            first = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
            res.err(f"{path.name}: differs from a fresh render of its template from paper_vs_ours.json "
                    f"(first difference at line {first + 1}); edit HUMAN blocks only")


def check_figures(paper: dict, out_dir: Path, res: Result) -> None:
    import e1_figures as F

    fig_dir = out_dir / "figures"
    for name in F.fig_names():
        for ext in ("png", "svg", "data.json"):
            if not (fig_dir / f"{name}.{ext}").is_file():
                res.err(f"figures/{name}.{ext}: missing")
    for p in F.sidecar_paths(fig_dir):
        msg = F.check_sidecar(paper, p)
        if msg:
            res.err(f"figures/{msg}")


def check_html(out_dir: Path, res: Result) -> None:
    import render_prereg_html as R

    for md, html_name in (("README.md", "index.html"), ("REPORT.md", "REPORT.html")):
        h, m = out_dir / html_name, out_dir / md
        if not h.is_file() or not m.is_file():
            continue
        text = m.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            h1 = next((ln[2:].strip() for ln in text.split("\n") if ln.startswith("# ")), m.stem)
            text = f"---\ntitle: {h1}\n---\n" + text
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "x.html"
            R.main_text(text, tmp, rewrite_md_links=True)
            if tmp.read_text(encoding="utf-8") != h.read_text(encoding="utf-8"):
                res.err(f"{html_name}: not a render of {md} (re-run tools/build_results.py)")


def check_hygiene(out_dir: Path, denylist: List[str], res: Result, skip: Sequence[str] = ()) -> None:
    for p in C.iter_text_files(out_dir):
        rel = p.relative_to(out_dir)
        if any(rel.as_posix().startswith(s) for s in skip):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            res.err(f"{rel}: not valid UTF-8")
            continue
        for f in C.hygiene_findings(rel, text, denylist):
            res.err(f)
        for f in C.local_path_findings(rel, text):
            res.err(f)


REQUIRED_RESULTS_KEYS = ("claim_id", "reported", "measured", "tolerance", "entrypoint", "hardware", "runtime_min",
                         "verdict", "metrics")
PAIR_REPORTED_WORDS = ("reported", "paper", "claimed", "expected", "target")  # the official checker's name words
PAIR_MEASURED_WORDS = ("measured", "reproduc", "ours", "observed", "replicat", "independent")
MAX_RESULTS_BYTES = 1_000_000  # the official checker does not read larger text files


def check_results_json(paper: dict, out_dir: Path, res: Result) -> None:
    import build_results as B

    p = out_dir / B.RESULTS_JSON_NAME
    if not p.is_file():
        res.err(f"{p.name}: missing (the machine-readable paper-vs-ours file)")
        return
    if p.stat().st_size > MAX_RESULTS_BYTES:
        res.err(f"{p.name}: larger than {MAX_RESULTS_BYTES} bytes (the official checker skips it)")
    got = _load(p, res)
    if got is None:
        return
    complete = paper["status"].get(f"runs.{paper['headline_run']}.verdict.value") == "ok"  # pending pages: nulls are honest
    for k in REQUIRED_RESULTS_KEYS if complete else ("claim_id", "entrypoint", "hardware", "metrics"):
        if got.get(k) is None:
            res.err(f"{p.name}: field {k!r} is missing or null")
    keys = {str(k).lower() for k in got}
    if not (any(w in k for k in keys for w in PAIR_REPORTED_WORDS) and any(w in k for k in keys for w in PAIR_MEASURED_WORDS)):
        res.err(f"{p.name}: no clearly named paper and measured fields")
    want = B.build_results_json(paper)
    if got != want:
        diff = sorted(k for k in set(got) | set(want) if got.get(k) != want.get(k))
        res.err(f"{p.name}: differs from a fresh derivation from paper_vs_ours.json at {diff[:4]} "
                "(re-run tools/build_results.py)")
    for m in got.get("metrics", []) if complete else []:
        if m.get("reported") is None or m.get("measured") is None:
            res.err(f"{p.name}: metric {m.get('name')!r} lacks a reported or measured value")
    if got.get("entrypoint") and not (out_dir / str(got["entrypoint"])).is_file():
        res.err(f"{p.name}: entrypoint {got['entrypoint']!r} is not in the Space")
    run_sh = out_dir / "run.sh"
    if run_sh.is_file() and B.RUN_SH_TEMPLATE.is_file() and run_sh.read_bytes() != B.RUN_SH_TEMPLATE.read_bytes():
        res.err("run.sh: differs from tools/templates/E1-run.sh (re-run tools/build_results.py)")


def check_logs(out_dir: Path, denylist: List[str], res: Result, src_dir: Optional[Path]) -> None:
    for problem in LB.verify_logs(out_dir, src_dir, denylist=denylist):
        res.err(problem)


def check_code_bundle(out_dir: Path, denylist: List[str], res: Result, source_root: Path) -> None:
    for problem in BC.verify_bundle(out_dir / BC.BUNDLE_DIRNAME, denylist, source_root):
        res.err(problem)


def check_dir(out_dir: Path, prereg_path: Path = C.PREREG_README, templates_dir: Path = C.TEMPLATES_DIR,
              denylist_path: Path = C.DENYLIST_FILE, allow_smoke: bool = False, strict_human: bool = False,
              rerender: bool = True, extra_files: Sequence[Path] = (), source_root: Path = C.ROOT,
              logs_src: Optional[Path] = LB.SRC_LOGS) -> Result:
    res = Result()
    paper = _load(out_dir / "paper_vs_ours.json", res)
    trackio = _load(out_dir / "trackio_metrics.json", res)
    if paper is None or trackio is None:
        return res
    check_json_pair(paper, trackio, res)
    check_run_state(paper, allow_smoke, res)
    for name, need in (("README.md", ["full"]), ("REPORT.md", ["7"])):
        p = out_dir / name
        if not p.is_file():
            res.err(f"{name}: missing")
            continue
        check_page(p, paper, prereg_path, templates_dir, strict_human, need, rerender, res)
    for p in extra_files:
        check_page(p, paper, prereg_path, templates_dir, strict_human, [], False, res)
    check_figures(paper, out_dir, res)
    check_html(out_dir, res)
    check_results_json(paper, out_dir, res)
    deny = C.load_denylist(denylist_path)
    check_logs(out_dir, deny, res, logs_src)
    check_hygiene(out_dir, deny, res, skip=(BC.BUNDLE_DIRNAME + "/",))  # code/ has its own, stricter check
    check_code_bundle(out_dir, deny, res, source_root)
    return res


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=str(C.E1_FINAL), help="the Space folder written by build_results.py")
    ap.add_argument("--prereg", default=str(C.PREREG_README))
    ap.add_argument("--templates-dir", default=str(C.TEMPLATES_DIR))
    ap.add_argument("--denylist", default=str(C.DENYLIST_FILE))
    ap.add_argument("--allow-smoke", action="store_true")
    ap.add_argument("--strict-human", action="store_true",
                    help="numbers in HUMAN blocks that are not in paper_vs_ours.json are errors, not warnings")
    ap.add_argument("--no-rerender", action="store_true", help="skip the template re-render equality check")
    ap.add_argument("--extra-file", action="append", default=[], help="another markdown file to number-check")
    args = ap.parse_args(argv)
    out = Path(args.dir)
    if not out.is_dir():
        print(f"check_consistency: {out} is not a directory", file=sys.stderr)
        return 2
    res = check_dir(out, Path(args.prereg), Path(args.templates_dir), Path(args.denylist), args.allow_smoke,
                    args.strict_human, not args.no_rerender, [Path(p) for p in args.extra_file])
    for w in res.warnings:
        print(f"WARN  {w}")
    for e in res.errors:
        print(f"ERROR {e}")
    if res.errors:
        print(f"check_consistency: FAILED with {len(res.errors)} error(s), {len(res.warnings)} warning(s)")
        return 1
    print(f"check_consistency: OK ({len(res.warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
