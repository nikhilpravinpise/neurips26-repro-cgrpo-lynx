#!/usr/bin/env python3
"""Consistency check for the P2 Space. Local, $0. Exits nonzero on any finding.

    python tools/check_p2.py --dir spaces/P2-final --denylist PATH_TO_LOCAL_DENYLIST [--prereg spaces/P2-prereg/README.md]

Checks, in order:
  1. paper_vs_ours.json: every display string agrees with its raw value; the whole file equals a fresh rebuild from
     <dir>/data (so every number is generated from the saved run data, none typed).
  2. README.md and REPORT.md: the embedded pre-registration regions are byte-identical to the pre-registration Space
     README; every number outside those regions, HUMAN slots, code fences and URLs is a display string of
     paper_vs_ours.json; the page equals a fresh render of its template; the templates themselves contain no typed
     number; every command in a code fence parses with the runner's own argument parser.
  3. Figures: files exist and the sidecar values equal paper_vs_ours.json. index.html and REPORT.html equal a render of
     their markdown and are self-contained (no script, no external request).
  4. Hygiene over every text file: no em dash (pre-registration text and vendored code excepted only where it has none
     by construction), no denylisted string (reported by file, line and entry number only, never printed), no
     modal.com/apps URL, no home path, no email address, no token-like string.
  5. results.json equals a fresh derivation from paper_vs_ours.json and has the recommended fields; run.sh (the named
     entrypoint) equals tools/templates/P2-run.sh; logs/ (tools/p2_logs.py) holds one scrubbed log per manifest entry,
     failed runs included, 1:1 with the rows of logs/INDEX.md, with nothing left for the scrub to replace;
     uv.lock and deer-env/uv.lock (tools/p2_env.py) list exactly the packages and versions the Modal images install
     (code/lynx-repro/requirements/*.lock.txt) and carry hashes. Hygiene (4) also flags drive-letter and home paths.
  6. code/: MANIFEST.sha256 matches the files in it and a fresh selection from the source tree; the pre-registered
     code files in the Space root equal the pre-registration Space copies.

The denylist file is read from the path you give; its path and contents never enter any output.
"""

from __future__ import annotations

import argparse
import re
import shlex
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_common as C  # noqa: E402
import p2_env as ENV  # noqa: E402
import p2_figures as F  # noqa: E402
import p2_logs as LG  # noqa: E402

BARE_NUM_RE = re.compile(r"^[+-]?[\d,]*\.?\d+$")
CODE_FILES_IN_ROOT = ("verdict.py", "exit_rule.py", "protocol.py", "LICENSE")
HUMAN_SLOTS = {"README.md": ("takeaway", "why"), "REPORT.md": ("gate_note",)}


class Result:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def _leaf_values(obj: Any, prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not prefix and k in ("display", "status"):
                continue
            out.update(_leaf_values(v, f"{prefix}.{k}" if prefix else k))
    else:
        out[prefix] = obj
    return out


def check_paper(paper: dict, out_dir: Path, prereg_path: Path, res: Result) -> None:
    leaves = _leaf_values({k: v for k, v in paper.items() if k not in ("display", "status")})
    for path, disp in paper.get("display", {}).items():
        if paper.get("status", {}).get(path) != "ok" or path not in leaves:
            continue
        raw = leaves[path]
        if isinstance(raw, bool) or not isinstance(raw, int | float) or not BARE_NUM_RE.match(disp):
            continue
        txt = disp.replace(",", "")
        dec = len(txt.split(".")[1]) if "." in txt else 0
        if abs(float(txt) - float(raw)) > 0.5 * 10 ** (-dec) + 1e-9:
            res.err(f"paper_vs_ours.json: display {disp!r} does not match raw value {raw!r} at {path}")
    data_dir = out_dir / "data"
    if not data_dir.is_dir():
        res.err("data/: missing (the rebuild check needs the saved run data)")
        return
    try:
        import build_p2 as B

        fresh = B.build_doc(data_dir, prereg_path, prereg_path.parent).to_json()
    except Exception as exc:  # noqa: BLE001 - any failure of the rebuild is a finding
        res.err(f"paper_vs_ours.json: rebuild from data/ failed: {exc}")
        return
    if C.json.loads(C.json.dumps(fresh)) != paper:
        keys = sorted(set(_leaf_values(fresh)) ^ set(_leaf_values(paper)) | {k for k, v in _leaf_values(fresh).items() if _leaf_values(paper).get(k) != v})
        res.err(f"paper_vs_ours.json differs from a fresh rebuild from data/ at {len(keys)} key(s), first: {keys[:3]}")


def split_page(text: str) -> tuple[str, dict[str, str], dict[str, str]]:
    """(text without prereg regions and HUMAN slots, prereg regions, HUMAN slots)."""
    regions = C.prereg_regions(text)
    humans = C.human_blocks(text)
    masked, _ = C._mask_prereg(text)
    stripped = C.HUMAN_RE.sub(" ", masked)
    stripped = re.sub("\x00PREREG\\d+\x00", " ", stripped)
    return stripped, regions, humans


def check_commands(text: str, res: Result, name: str, space_dir: Path | None = None) -> None:
    """Every command in a fenced block that runs the runner must parse, and the script it names must exist under the Space."""
    import repro_lynx as R

    for fence in re.findall(r"^```\n(.*?)^```", text, re.S | re.M):
        for line in fence.splitlines():
            line = line.strip()
            for seg in (s.strip() for s in line.split("&&")):
                try:
                    argv = shlex.split(seg)
                except ValueError:
                    res.err(f"{name}: cannot parse command {seg!r}")
                    continue
                if (
                    len(argv) >= 2
                    and argv[0] == "python"
                    and space_dir is not None
                    and argv[1].endswith(".py")
                    and not argv[1].startswith("tools/")
                    and not (space_dir / argv[1]).is_file()
                ):
                    res.err(f"{name}: command names a script that does not exist from the Space root: {argv[1]}")
                if len(argv) >= 2 and argv[0] == "python" and argv[1].endswith("repro_lynx.py"):
                    try:
                        args = R.build_parser().parse_args(argv[2:])
                        R.validate(args)
                    except SystemExit:
                        res.err(f"{name}: command rejected by the runner's own parser: {seg}")


def check_page(path: Path, paper: dict, prereg_path: Path, templates_dir: Path, regions_needed: list[str], res: Result) -> None:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    body, regions, humans = split_page(text)
    for need in regions_needed:
        if need not in regions:
            res.err(f"{path.name}: pre-registration block {need!r} is missing")
    prereg = C.prereg_body(prereg_path)
    for name, content in regions.items():
        want = prereg if name == "full" else C.prereg_section(prereg, int(name))
        if content != want:
            res.err(f"{path.name}: pre-registration block {name!r} is not byte-identical to the pre-registration Space README")
    allowed = C.allowed_tokens(paper)
    for ln, tok in C.numeric_tokens(C.strip_non_prose(body)):
        if tok not in allowed:
            res.err(f"{path.name}: number {tok} is not in paper_vs_ours.json (stripped-text line {ln})")
    for slot in HUMAN_SLOTS.get(path.name, ()):
        if slot not in humans:
            res.err(f"{path.name}: HUMAN slot {slot!r} is missing")
    for hname, hcontent in humans.items():
        for _, tok in C.numeric_tokens(C.strip_non_prose(hcontent)):
            if tok not in allowed:
                res.warn(f"{path.name}: HUMAN slot {hname!r} contains number {tok} that is not in paper_vs_ours.json")
    tmpl = templates_dir / f"P2-{path.name}.tmpl"
    if tmpl.is_file():
        ttext = tmpl.read_text(encoding="utf-8")
        for f in C.template_number_findings(ttext):
            res.err(f"{tmpl.name}: {f}")
        import build_p2 as B

        fresh = C.render_template(ttext, paper, B.blocks_for(paper, prereg_path))
        a = C.mask_human_blocks(fresh).split("\n")
        b = C.mask_human_blocks(text).split("\n")
        if a != b:
            first = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
            res.err(f"{path.name}: differs from a fresh render of its template (first difference at line {first + 1}); edit HUMAN slots only")
    check_commands(text, res, path.name, path.parent)


def check_figures(paper: dict, out_dir: Path, res: Result) -> None:
    fig_dir = out_dir / "figures"
    for name in F.FIGURES:
        for ext in ("png", "svg", "data.json"):
            if not (fig_dir / f"{name}.{ext}").is_file():
                res.err(f"figures/{name}.{ext}: missing")
    for p in F.sidecar_paths(fig_dir):
        msg = F.check_sidecar(paper, p)
        if msg:
            res.err(f"figures/{msg}")


EXTERNAL_RE = re.compile(r"<script|<link\b|@import|(?:src|srcset)=[\"']\s*(?:https?:)?//|url\(\s*[\"']?(?:https?:)?//", re.I)


def check_html(out_dir: Path, res: Result) -> None:
    for md, name in (("README.md", "index.html"), ("REPORT.md", "REPORT.html")):
        h, m = out_dir / name, out_dir / md
        if not h.is_file() or not m.is_file():
            res.err(f"{name}: missing")
            continue
        want = C.render_html_text(m.read_text(encoding="utf-8"), rewrite_md_links=True)
        got = h.read_text(encoding="utf-8")
        if got != want:
            res.err(f"{name}: not a render of {md} (re-run tools/build_p2.py)")
        if EXTERNAL_RE.search(got):
            res.err(f"{name}: not self-contained (script, link, import or external resource)")


def check_hygiene(out_dir: Path, denylist: list[str], res: Result) -> None:
    for p in C.iter_files(out_dir):
        rel = p.relative_to(out_dir)
        if rel.parts[0] == "code" or p.suffix.lower() not in C.TEXT_SUFFIXES:
            continue  # code/ has its own, stricter check below; npz and png are binary
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            res.err(f"{rel.as_posix()}: not valid UTF-8")
            continue
        for f in C.hygiene_findings(rel.as_posix(), text, denylist):
            res.err(f)
        for f in C.local_path_findings(rel.as_posix(), text):
            res.err(f)


REQUIRED_RESULTS_KEYS = ("claim_id", "reported", "measured", "tolerance", "entrypoint", "hardware", "runtime_min", "verdict", "metrics")
PAIR_REPORTED_WORDS = ("reported", "paper", "claimed", "expected", "target")  # the official checker's name words
PAIR_MEASURED_WORDS = ("measured", "reproduc", "ours", "observed", "replicat", "independent")
MAX_RESULTS_BYTES = 1_000_000  # the official checker does not read larger text files


def check_results_json(paper: dict, out_dir: Path, res: Result) -> None:
    import build_p2 as B

    p = out_dir / B.RESULTS_JSON_NAME
    if not p.is_file():
        res.err(f"{p.name}: missing (the machine-readable paper-vs-ours file)")
        return
    if p.stat().st_size > MAX_RESULTS_BYTES:
        res.err(f"{p.name}: larger than {MAX_RESULTS_BYTES} bytes (the official checker skips it)")
    try:
        got = C.read_json(p)
    except ValueError as exc:
        res.err(f"{p.name}: invalid JSON ({exc})")
        return
    for k in REQUIRED_RESULTS_KEYS:
        if got.get(k) is None:
            res.err(f"{p.name}: field {k!r} is missing or null")
    keys = {str(k).lower() for k in got}
    if not (any(w in k for k in keys for w in PAIR_REPORTED_WORDS) and any(w in k for k in keys for w in PAIR_MEASURED_WORDS)):
        res.err(f"{p.name}: no clearly named paper and measured fields")
    want = B.build_results_json(paper)
    if got != want:
        diff = sorted(k for k in set(got) | set(want) if got.get(k) != want.get(k))
        res.err(f"{p.name}: differs from a fresh derivation from paper_vs_ours.json at {diff[:4]} (re-run tools/build_p2.py)")
    for m in got.get("metrics", []):
        if m.get("measured") is None or m.get("reported") is None:
            res.err(f"{p.name}: metric {m.get('name')!r} lacks a reported or measured value")
    if got.get("entrypoint") and not (out_dir / str(got["entrypoint"])).is_file():
        res.err(f"{p.name}: entrypoint {got['entrypoint']!r} is not in the Space")
    run_sh = out_dir / "run.sh"
    if run_sh.is_file() and B.RUN_SH_TEMPLATE.is_file() and run_sh.read_bytes() != B.RUN_SH_TEMPLATE.read_bytes():
        res.err("run.sh: differs from tools/templates/P2-run.sh (re-run tools/build_p2.py)")


def check_logs_and_env(out_dir: Path, denylist: list[str], res: Result) -> None:
    for problem in LG.verify_logs(out_dir, denylist=denylist):
        res.err(problem)
    for problem in ENV.verify_space(out_dir):
        res.err(problem)


def check_root_code(out_dir: Path, prereg_dir: Path, res: Result) -> None:
    for name in CODE_FILES_IN_ROOT:
        a, b = out_dir / name, prereg_dir / name
        if not a.is_file() or not b.is_file() or a.read_bytes() != b.read_bytes():
            res.err(f"{name}: missing or not identical to the pre-registration Space copy")


def check_dir(out_dir: Path, prereg_path: Path, templates_dir: Path, denylist: list[str], source_root: Path = C.ROOT) -> Result:
    import p2_bundle as BC

    res = Result()
    pj = out_dir / "paper_vs_ours.json"
    if not pj.is_file():
        res.err("paper_vs_ours.json: missing")
        return res
    paper = C.read_json(pj)
    check_paper(paper, out_dir, prereg_path, res)
    for name, need in (("README.md", ["full"]), ("REPORT.md", ["9"])):
        p = out_dir / name
        if not p.is_file():
            res.err(f"{name}: missing")
            continue
        check_page(p, paper, prereg_path, templates_dir, need, res)
    check_figures(paper, out_dir, res)
    check_html(out_dir, res)
    check_results_json(paper, out_dir, res)
    check_logs_and_env(out_dir, denylist, res)
    check_hygiene(out_dir, denylist, res)
    check_root_code(out_dir, prereg_path.parent, res)
    for problem in BC.verify_bundle(out_dir / BC.BUNDLE_DIRNAME, denylist, source_root):
        res.err(problem)
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=str(C.P2_FINAL))
    ap.add_argument("--prereg", default=str(C.PREREG_README))
    ap.add_argument("--templates-dir", default=str(C.TEMPLATES_DIR))
    ap.add_argument("--denylist", default=None, help="path of the local denylist file (required unless --no-denylist)")
    ap.add_argument("--no-denylist", action="store_true", help="skip the denylist check (reported as a warning)")
    args = ap.parse_args(argv)
    out = Path(args.dir)
    if not out.is_dir():
        print(f"check_p2: {out} is not a directory", file=sys.stderr)
        return 2
    warnings: list[str] = []
    if args.no_denylist:
        deny: list[str] = []
        warnings.append("denylist check skipped (--no-denylist)")
    else:
        if not args.denylist or not Path(args.denylist).is_file():
            print("check_p2: give --denylist PATH (an existing file) or --no-denylist", file=sys.stderr)
            return 2
        deny = C.load_denylist(Path(args.denylist))
        if not deny:
            print("check_p2: the denylist file has no entries", file=sys.stderr)
            return 2
    res = check_dir(out, Path(args.prereg), Path(args.templates_dir), deny)
    for w in [*warnings, *res.warnings]:
        print(f"WARN  {w}")
    for e in res.errors:
        print(f"ERROR {e}")
    if res.errors:
        print(f"check_p2: FAILED with {len(res.errors)} error(s), {len(res.warnings)} warning(s)")
        return 1
    print(f"check_p2: OK ({len(res.warnings) + len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
