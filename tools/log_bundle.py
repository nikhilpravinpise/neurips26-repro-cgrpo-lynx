#!/usr/bin/env python3
"""Publish the full Modal run logs of the E1 Space (hackathon rule: "the full output of each run, including failed ones").

    python tools/log_bundle.py --out spaces/E1-final            (build_results.py calls this for you)
    python tools/log_bundle.py --verify spaces/E1-final         (what check_consistency.py runs)

Source: `logs/*.log` (raw `modal run` output, kept in the repo) and the run index `logs/INDEX.md`. Output, under
<out>/logs/: every log of this Space after a deterministic scrub, and a generated INDEX.md with one row per log
(file, run, stage, workspace label, outcome, cost, what the scrub replaced).

The scrub (`scrub_text`, pure, idempotent, tested) only replaces identifying strings with neutral tokens; no line is
dropped or reordered and CRLF line endings are kept:

    modal.com/apps/... URL            -> <modal-app-url>
    <drive>:\\Users\\<name> (any case)  -> <home>
    <drive>:\\...\\worktrees\\<name>    -> <repo>          (the checkout the run was launched from)
    /Users/<name>, /home/<name>       -> <home>
    e-mail address                    -> <email>

The scrub uses generic patterns only (no private literal lives in this file). Fail closed: after the scrub, any entry of
the local denylist, any remaining drive-letter path, home path, modal.com/apps URL, e-mail address or token-like string
refuses the build; nothing is "fixed up" silently. The checker re-runs the scrub on the source logs and requires the
published files to be byte-identical.

Which logs belong to which Space is a manifest (`E1_LOGS`); a log in the source folder that is in neither this Space's
manifest nor `OTHER_SPACE_LOGS` is an error, so a new run cannot silently go unpublished.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
SRC_LOGS = ROOT / "logs"
LOGS_DIRNAME = "logs"
INDEX_NAME = "INDEX.md"
EM_DASH = chr(0x2014)  # spelled out so this file contains no em dash


class LogError(Exception):
    pass


# ---------------------------------------------------------------------------------------
# the scrub
# ---------------------------------------------------------------------------------------
_PATH_CHAR = r"[^\\/\s\"'<>|│]"  # one path segment (the box-drawing bar of Rich tables ends a path)
RULES: Tuple[Tuple[str, "re.Pattern[str]", str], ...] = (
    ("modal-app-url", re.compile(r"https?://(?:[\w-]+\.)*modal\.com/apps/[^\s)\"'<>│]*"), "<modal-app-url>"),
    ("home-path", re.compile(r"(?i)(?<![A-Za-z0-9])[A-Za-z]:[\\/]+Users[\\/]+" + _PATH_CHAR + "+"), "<home>"),
    ("repo-path", re.compile(
        r"(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\s\"'<>|│]*?[\\/]worktrees[\\/]" + _PATH_CHAR + "+"), "<repo>"),
    ("posix-home", re.compile(r"(?<![\w.<])/(?:Users|home)/(?!user\b|runner\b|ubuntu\b)[A-Za-z0-9._-]+"), "<home>"),
    ("email", re.compile(r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"), "<email>"),
)

# What must not survive the scrub (checked on the scrubbed text and, by check_consistency, on the published files).
DRIVE_PATH_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]+[^\s\"'<>|]")
USERS_PATH_RE = re.compile(r"(?i)[\\/]Users[\\/][A-Za-z0-9._-]+|/home/(?!user\b|runner\b|ubuntu\b)[A-Za-z0-9._-]+")
TOKEN_RES = (
    re.compile(r"\bhf_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:ak|as)-[A-Za-z0-9]{10,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)
EMAIL_RE = RULES[-1][1]


def scrub_text(text: str) -> Tuple[str, Dict[str, int]]:
    """(scrubbed text, {rule name: substitutions}). Pure and idempotent: scrubbing scrubbed text changes nothing."""
    counts: Dict[str, int] = {}
    for name, rx, token in RULES:
        text, n = rx.subn(token, text)
        if n:
            counts[name] = n
    return text, counts


def scrub_bytes(data: bytes) -> Tuple[bytes, Dict[str, int]]:
    """UTF-8 in, UTF-8 out; \\r and \\r\\n are untouched because only the matched spans change."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LogError(f"log is not valid UTF-8 ({exc})") from exc
    out, counts = scrub_text(text)
    return out.encode("utf-8"), counts


def residue(rel: str, text: str, denylist: Iterable[str]) -> List[str]:
    """Findings that must be empty in a published log (file:line and a category; never the matched text)."""
    found: List[str] = []
    deny = list(denylist)
    for ln, line in enumerate(text.split("\n"), 1):
        low = line.lower()
        if EM_DASH in line:
            found.append(f"{rel}:{ln}: em dash")
        if "modal.com/apps" in low:
            found.append(f"{rel}:{ln}: modal.com/apps URL")
        if DRIVE_PATH_RE.search(line) or USERS_PATH_RE.search(line):
            found.append(f"{rel}:{ln}: local path")
        if EMAIL_RE.search(line):
            found.append(f"{rel}:{ln}: e-mail address")
        if any(rx.search(line) for rx in TOKEN_RES):
            found.append(f"{rel}:{ln}: token-like string")
        for i, entry in enumerate(deny, 1):
            if entry in low:
                found.append(f"{rel}:{ln}: denylist entry #{i}")
    return found


# ---------------------------------------------------------------------------------------
# the manifest
# ---------------------------------------------------------------------------------------
@dataclass(frozen=True)
class LogSpec:
    file: str
    stage: str
    kind: str  # ok | failed | died | capped | resumed | no-op  ("failed" kinds must be published)

    @property
    def is_failure(self) -> bool:
        return self.kind in FAILURE_KINDS


FAILURE_KINDS = ("failed", "died", "capped", "no-op")

E1_LOGS: Tuple[LogSpec, ...] = (
    LogSpec("w1-prefetch-01.log", "prefetch (image build, then GPU refused)", "failed"),
    LogSpec("w2-prefetch-01.log", "prefetch (weights and data to the volume)", "ok"),
    LogSpec("w3-prefetch-01.log", "prefetch (weights and data to the volume)", "ok"),
    LogSpec("w2-t1w-01.log", "gate T1-W: train-cgrpo smoke", "ok"),
    LogSpec("w3-t1-train-01.log", "gate T1: train-cgrpo smoke", "ok"),
    LogSpec("w3-t1-eval-cgrpo-01.log", "gate T1: eval-cgrpo smoke", "ok"),
    LogSpec("w3-t1-eval-base-01.log", "gate T1: eval-base smoke", "ok"),
    LogSpec("w3-t1b-g32-01.log", "gate T1b: train-g32 smoke", "ok"),
    LogSpec("w3-t4a-01.log", "gate T4: determinism run A (cap reached)", "capped"),
    LogSpec("w3-t4b-01.log", "gate T4: determinism run B (cap reached)", "capped"),
    LogSpec("w3-t4kill-01.log", "gate T4: kill and resume (cap reached)", "capped"),
    LogSpec("w3-calib16-01.log", "gate: calibration batch size", "ok"),
    LogSpec("w3-t5a-01.log", "gate T5a: fresh clone, dry-run, tests, smoke", "ok"),
    LogSpec("w2-seed0-train-cgrpo.log", "train-cgrpo", "ok"),
    LogSpec("w2-seed0-eval-cgrpo.log", "eval-cgrpo", "ok"),
    LogSpec("w3-seed0-eval-base.log", "eval-base", "ok"),
    LogSpec("w3-seed0-train-g32.log", "train-g32, attempt 1", "died"),
    LogSpec("w3-seed0-train-g32-resume1.log", "train-g32, attempt 2 (resume)", "resumed"),
    LogSpec("w3-seed0-fetch-g32.log", "fetch-g32 (nothing on the volume yet)", "no-op"),
    LogSpec("w3-seed0-eval-g32.log", "eval-g32", "ok"),
    LogSpec("w3-seed1-train-cgrpo.log", "train-cgrpo", "ok"),
    LogSpec("w3-seed1-eval-cgrpo.log", "eval-cgrpo", "ok"),
    LogSpec("w2-seed1-train-g32.log", "train-g32", "ok"),
    LogSpec("w2-seed1-eval-g32.log", "eval-g32", "ok"),
    LogSpec("w2-recheck-smoke-01.log", "supplementary greedy re-check: smoke, configs A to D", "ok"),
    LogSpec("w2-recheck-smoke-02.log", "supplementary greedy re-check: smoke, configs Q and R", "ok"),
    LogSpec("w2-recheck-full-01.log", "supplementary greedy re-check: full run (cap reached)", "capped"),
)
# Logs of the sibling LYNX reproduction (published with its own Space); not part of this one.
OTHER_SPACE_LOGS = (
    "w2-lynx-minimal-seed0.log", "w2-t2-smoke-01.log", "w2-t2-smoke-02.log", "w2-t2-smoke-02b.log",
    "w2-t4l-01.log", "w2-t4l-02.log", "w2-t5al-01.log",
)


def check_manifest(specs: Sequence[LogSpec], src_dir: Path, other: Sequence[str] = OTHER_SPACE_LOGS) -> List[str]:
    """Problems: a manifest file missing from the source, or a source log in no manifest."""
    problems = []
    have = {p.name for p in src_dir.glob("*.log")} if src_dir.is_dir() else set()
    names = [s.file for s in specs]
    if len(set(names)) != len(names):
        problems.append("manifest lists a log twice")
    for n in names:
        if n not in have:
            problems.append(f"{n}: in the manifest but not in {src_dir.name}/")
    for n in sorted(have - set(names) - set(other)):
        problems.append(f"{n}: a source log in no manifest (add it to E1_LOGS or OTHER_SPACE_LOGS)")
    return problems


# ---------------------------------------------------------------------------------------
# the run index (source of the outcome and cost cells)
# ---------------------------------------------------------------------------------------
def parse_index_rows(md: str) -> List[List[str]]:
    rows = []
    for line in md.replace("\r\n", "\n").split("\n"):
        s = line.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows


def index_cells(rows: Sequence[Sequence[str]]) -> Dict[str, Tuple[str, str, str, str]]:
    """{log file: (run id, workspace, status, cost)} from rows `run | workspace | status | cost | log file(s)`."""
    out: Dict[str, Tuple[str, str, str, str]] = {}
    for cells in rows:
        if len(cells) < 5:
            continue
        for f in re.findall(r"logs/([\w.-]+\.log)", cells[-1]):
            out.setdefault(f, (cells[0], cells[1], cells[2], cells[3]))
    return out


def _cell(text: str) -> str:
    return text.replace("|", "/").replace("\n", " ")


def render_index(specs: Sequence[LogSpec], cells: Dict[str, Tuple[str, str, str, str]],
                 counts: Dict[str, Dict[str, int]], sizes: Dict[str, int]) -> str:
    lines = [
        "# Run logs",
        "",
        "The full output of every Modal run behind this page, including the failed, capped and resumed ones, in one file "
        "per run (`modal run` console output, unedited apart from the scrub below). Nothing was dropped or reordered, "
        "including Modal's repeated `Logs may not be continuous` warnings. Modal workspaces are shown by label (W1 to W3) "
        "only.",
        "",
        "Scrub (generated by `tools/log_bundle.py`, deterministic): each Modal app URL became `<modal-app-url>`, "
        "local checkout paths became `<repo>`, home folders `<home>`, e-mail addresses `<email>`. The last column counts "
        "the replacements per file.",
        "",
        "| log file | run | stage | workspace | outcome | cost | scrubbed (URL / path) | size (KiB) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s in specs:
        run, ws, status, cost = cells[s.file]
        c = counts[s.file]
        paths = c.get("home-path", 0) + c.get("repo-path", 0) + c.get("posix-home", 0)
        lines.append("| " + " | ".join([
            f"[{s.file}]({s.file})", _cell(run), _cell(s.stage), _cell(ws), _cell(status), _cell(cost),
            f"{c.get('modal-app-url', 0)} / {paths}", f"{sizes[s.file] / 1024:.0f}"]) + " |")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------
# build and verify
# ---------------------------------------------------------------------------------------
def build_logs(out_dir: Path, src_dir: Path = SRC_LOGS, specs: Sequence[LogSpec] = E1_LOGS,
               denylist: Iterable[str] = (), index_path: Optional[Path] = None,
               other: Sequence[str] = OTHER_SPACE_LOGS) -> List[str]:
    """Write <out_dir>/logs/*.log (scrubbed) and INDEX.md; returns the published file names. Fail closed."""
    deny = list(denylist)
    problems = check_manifest(specs, src_dir, other)
    index_path = index_path or src_dir / INDEX_NAME
    if not index_path.is_file():
        raise LogError(f"run index {index_path} is missing")
    cells = index_cells(parse_index_rows(index_path.read_text(encoding="utf-8")))
    for s in specs:
        if s.file not in cells:
            problems.append(f"{s.file}: no row in the run index {index_path.name}")
    if problems:
        raise LogError("; ".join(problems))
    counts: Dict[str, Dict[str, int]] = {}
    sizes: Dict[str, int] = {}
    bad: List[str] = []
    outputs: Dict[str, bytes] = {}
    for s in specs:
        data, counts[s.file] = scrub_bytes((src_dir / s.file).read_bytes())
        sizes[s.file] = len(data)
        bad += residue(f"logs/{s.file}", data.decode("utf-8"), deny)
        outputs[s.file] = data
    if bad:
        raise LogError("log scrub left identifying or local strings (build refused): " + "; ".join(bad[:10])
                       + (f" and {len(bad) - 10} more" if len(bad) > 10 else ""))
    dest = out_dir / LOGS_DIRNAME
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*.log"):
        old.unlink()
    for name, data in outputs.items():
        (dest / name).write_bytes(data)
    (dest / INDEX_NAME).write_text(render_index(specs, cells, counts, sizes), encoding="utf-8", newline="\n")
    return [s.file for s in specs]


def verify_logs(out_dir: Path, src_dir: Optional[Path] = SRC_LOGS, specs: Sequence[LogSpec] = E1_LOGS,
                denylist: Iterable[str] = (), other: Sequence[str] = OTHER_SPACE_LOGS) -> List[str]:
    """Problems with the published logs (empty list = OK). With src_dir, the files must equal a fresh scrub of it."""
    deny = list(denylist)
    dest = out_dir / LOGS_DIRNAME
    if not dest.is_dir():
        return [f"{LOGS_DIRNAME}/: missing"]
    problems: List[str] = []
    want = {s.file for s in specs}
    have = {p.name for p in dest.glob("*.log")}
    for n in sorted(want - have):
        problems.append(f"{LOGS_DIRNAME}/{n}: missing")
    for n in sorted(have - want):
        problems.append(f"{LOGS_DIRNAME}/{n}: not in the manifest")
    idx = dest / INDEX_NAME
    if not idx.is_file():
        problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: missing")
    else:
        listed = re.findall(r"^\| \[([\w.-]+\.log)\]\(([\w.-]+\.log)\) \|", idx.read_text(encoding="utf-8"), re.M)
        names = [a for a, _ in listed]
        if any(a != b for a, b in listed):
            problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: a row's link target differs from its file name")
        if sorted(names) != sorted(have):
            problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: table rows differ from the log files "
                            f"(table {len(names)}, folder {len(have)}; need a 1:1 match)")
        for s in specs:
            if s.is_failure and s.file not in names:
                problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: failed run {s.file} has no row")
    for n in sorted(have & want):
        raw = (dest / n).read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            problems.append(f"{LOGS_DIRNAME}/{n}: not valid UTF-8")
            continue
        problems += residue(f"{LOGS_DIRNAME}/{n}", text, deny)
        if src_dir is not None and (src_dir / n).is_file():
            fresh, _ = scrub_bytes((src_dir / n).read_bytes())
            if fresh != raw:
                problems.append(f"{LOGS_DIRNAME}/{n}: differs from a fresh scrub of the source log "
                                "(re-run tools/build_results.py)")
    if src_dir is not None and src_dir.is_dir():
        problems += check_manifest(specs, src_dir, other)
    return problems


def main(argv: Optional[Sequence[str]] = None) -> int:
    import e1_common as C

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="Space folder to write logs/ into")
    ap.add_argument("--verify", help="Space folder whose logs/ to verify")
    ap.add_argument("--src", default=str(SRC_LOGS))
    ap.add_argument("--denylist", default=str(C.DENYLIST_FILE))
    args = ap.parse_args(argv)
    deny = C.load_denylist(Path(args.denylist))
    try:
        if args.out:
            files = build_logs(Path(args.out), Path(args.src), denylist=deny)
            print(f"published {len(files)} logs into {Path(args.out) / LOGS_DIRNAME}")
        if args.verify:
            problems = verify_logs(Path(args.verify), Path(args.src), denylist=deny)
            for p in problems:
                print(f"ERROR {p}")
            return 1 if problems else 0
    except LogError as exc:
        print(f"log_bundle: refusing: {exc}", file=sys.stderr)
        return 2
    if not (args.out or args.verify):
        ap.error("give --out or --verify")
    return 0


if __name__ == "__main__":
    sys.exit(main())
