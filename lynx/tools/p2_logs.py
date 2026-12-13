#!/usr/bin/env python3
"""Publish the full Modal run logs of the P2 Space (hackathon rule: "the full output of each run, including failed ones").

    python tools/build_p2.py --logs-dir RAW_LOG_DIR --out spaces/P2-final      (first build: scrubs the logs in)
    python tools/build_p2.py --out spaces/P2-final                             (rebuild: keeps and re-verifies logs/)
    python tools/p2_logs.py --verify spaces/P2-final                           (what check_p2.py runs)

RAW_LOG_DIR holds the raw `modal run` output of every run (read only, never copied as is). Only the files named in the
manifest `P2_LOGS` are published; the folder may hold the logs of other work. Output, under <out>/logs/: every log after
a deterministic scrub, and a generated INDEX.md with one row per log (file, run, stage, workspace label, outcome,
what the scrub replaced).

The scrub (`scrub_text`, pure, idempotent, tested) only replaces identifying strings with neutral tokens; no line is
dropped or reordered and CRLF line endings are kept:

    modal.com/apps/... URL            -> <modal-app-url>
    <drive>:\\Users\\<name> (any case)  -> <home>
    <drive>:\\...\\worktrees\\<name>    -> <repo>          (the checkout the run was launched from)
    /Users/<name>, /home/<name>       -> <home>
    e-mail address                    -> <email>

Generic patterns only: no private literal lives in this file. Fail closed: after the scrub, any entry of the local
denylist, any remaining drive-letter path, home path, modal.com/apps URL, e-mail address or token-like string refuses the
build. Because the scrub is idempotent, a rebuild and the checker can verify the published files without the raw logs:
scrubbing a published file must change nothing.

Branch rule: this file does not read or copy any upstream LYNX code or any hackathon-research document; the outcome text
of each log is written here from the log itself.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

LOGS_DIRNAME = "logs"
INDEX_NAME = "INDEX.md"
EM_DASH = chr(0x2014)  # spelled out so this file contains no em dash


class LogError(Exception):
    pass


# ---------------------------------------------------------------------------------------
# the scrub
# ---------------------------------------------------------------------------------------
_PATH_CHAR = r"[^\\/\s\"'<>|│]"  # one path segment (the box-drawing bar of Rich tables ends a path)
RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("modal-app-url", re.compile(r"https?://(?:[\w-]+\.)*modal\.com/apps/[^\s)\"'<>│]*"), "<modal-app-url>"),
    ("home-path", re.compile(r"(?i)(?<![A-Za-z0-9])[A-Za-z]:[\\/]+Users[\\/]+" + _PATH_CHAR + "+"), "<home>"),
    ("repo-path", re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\s\"'<>|│]*?[\\/]worktrees[\\/]" + _PATH_CHAR + "+"), "<repo>"),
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


def scrub_text(text: str) -> tuple[str, dict[str, int]]:
    """(scrubbed text, {rule name: substitutions}). Pure and idempotent: scrubbing scrubbed text changes nothing."""
    counts: dict[str, int] = {}
    for name, rx, token in RULES:
        text, n = rx.subn(token, text)
        if n:
            counts[name] = n
    return text, counts


def scrub_bytes(data: bytes) -> tuple[bytes, dict[str, int]]:
    """UTF-8 in, UTF-8 out; \\r and \\r\\n are untouched because only the matched spans change."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LogError(f"log is not valid UTF-8 ({exc})") from exc
    out, counts = scrub_text(text)
    return out.encode("utf-8"), counts


def residue(rel: str, text: str, denylist: Iterable[str]) -> list[str]:
    """Findings that must be empty in a published log (file:line and a category; never the matched text)."""
    found: list[str] = []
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
    run: str
    stage: str
    workspace: str
    kind: str  # ok | failed | gate-failed  (anything but ok is a failed run and must be published)
    outcome: str  # written from the log itself; no result numbers

    @property
    def is_failure(self) -> bool:
        return self.kind != "ok"


P2_LOGS: tuple[LogSpec, ...] = (
    LogSpec(
        "w2-t2-smoke-01.log",
        "t2-smoke-01",
        "gate T2: smoke of the whole pipeline",
        "W2",
        "failed",
        "FAILED at stage build-math: the vLLM engine did not start (FlashInfer sampler JIT compile error, the image's nvcc "
        "does not match the CUDA 13 headers); fixed by switching vLLM to its PyTorch-native sampler",
    ),
    LogSpec(
        "w2-t2-smoke-02.log",
        "t2-smoke-02",
        "gate T2: smoke of the whole pipeline",
        "W2",
        "failed",
        "FAILED at stage deer-eval-cm: the DEER image imports pyarrow, which needs NumPy 2 while vLLM 0.6.1 pins NumPy 1; fixed by capping pyarrow in the DEER lock",
    ),
    LogSpec(
        "w2-t2-smoke-02b.log",
        "t2-smoke-02b",
        "gate T2: smoke of the whole pipeline",
        "W2",
        "ok",
        "COMPLETE: every stage ran to a smoke verdict (INCONCLUSIVE at smoke scale, not a result)",
    ),
    LogSpec(
        "w2-t4l-01.log",
        "t4-l-01",
        "gate T4-L: verify-replay (free decode)",
        "W2",
        "gate-failed",
        "GATE FAILED (method): free HF decoding diverged from the saved vLLM token ids, so online and replay disagree by "
        "construction; the gate was redesigned as a teacher-forced check on the saved ids",
    ),
    LogSpec(
        "w2-t4l-02.log",
        "t4-l-02",
        "gate T4-L: verify-replay (teacher-forced)",
        "W2",
        "ok",
        "GATE PASSED: the teacher-forced check on the saved ids agreed on every item checked; the free-decode check is reported as secondary",
    ),
    LogSpec(
        "w2-t5al-01.log",
        "t5a-l-01",
        "gate T5a-L: fresh clone, dry-run, tests, smoke",
        "W2",
        "ok",
        "COMPLETE: a fresh clone ran the dry-run, the tests and the smoke pipeline end to end to a smoke verdict (INCONCLUSIVE at smoke scale)",
    ),
    LogSpec(
        "w2-lynx-minimal-seed0.log",
        "lynx-minimal-seed0",
        "all stages: prefetch, build-math, cot-eval, deer-eval, train-calib-eval",
        "W2",
        "ok",
        "COMPLETE: the minimal-subset run that produced the verdict on the results page, one attempt, exit 0",
    ),
)


def check_manifest(specs: Sequence[LogSpec]) -> list[str]:
    names = [s.file for s in specs]
    problems = []
    if len(set(names)) != len(names):
        problems.append("manifest lists a log twice")
    return problems


# ---------------------------------------------------------------------------------------
# the run index
# ---------------------------------------------------------------------------------------
def _cell(text: str) -> str:
    return text.replace("|", "/").replace("\n", " ")


def render_index(specs: Sequence[LogSpec], counts: dict[str, dict[str, int]], sizes: dict[str, int]) -> str:
    lines = [
        "# Run logs",
        "",
        "The full output of every Modal run behind this page, including the failed and gate-failed ones, in one file per run "
        "(`modal run` console output, unedited apart from the scrub below). Nothing was dropped or reordered. Modal "
        "workspaces are shown by label only.",
        "",
        "Scrub (generated by `tools/p2_logs.py`, deterministic): each Modal app URL became `<modal-app-url>`, local checkout "
        "paths became `<repo>`, home folders `<home>`, e-mail addresses `<email>`. The last columns count the replacements "
        "per file and give its size.",
        "",
        "| log file | run | stage | workspace | outcome | scrubbed (URL / path) | size (KiB) |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in specs:
        c = counts[s.file]
        paths = c.get("home-path", 0) + c.get("repo-path", 0) + c.get("posix-home", 0)
        lines.append(
            "| "
            + " | ".join(
                [
                    f"[{s.file}]({s.file})",
                    _cell(s.run),
                    _cell(s.stage),
                    _cell(s.workspace),
                    _cell(s.outcome),
                    f"{c.get('modal-app-url', 0)} / {paths}",
                    f"{sizes[s.file] / 1024:.0f}",
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------
# build and verify
# ---------------------------------------------------------------------------------------
def build_logs(out_dir: Path, src_dir: Path, specs: Sequence[LogSpec] = P2_LOGS, denylist: Iterable[str] = ()) -> list[str]:
    """Write <out_dir>/logs/*.log (scrubbed) and INDEX.md; returns the published file names. Fail closed."""
    deny = list(denylist)
    problems = check_manifest(specs)
    for s in specs:
        if not (src_dir / s.file).is_file():
            problems.append(f"{s.file}: in the manifest but not in {src_dir.name}/")
    if problems:
        raise LogError("; ".join(problems))
    counts: dict[str, dict[str, int]] = {}
    sizes: dict[str, int] = {}
    outputs: dict[str, bytes] = {}
    bad: list[str] = []
    for s in specs:
        data, counts[s.file] = scrub_bytes((src_dir / s.file).read_bytes())
        sizes[s.file] = len(data)
        bad += residue(f"logs/{s.file}", data.decode("utf-8"), deny)
        outputs[s.file] = data
    if bad:
        raise LogError("log scrub left identifying or local strings (build refused): " + "; ".join(bad[:10]) + (f" and {len(bad) - 10} more" if len(bad) > 10 else ""))
    dest = out_dir / LOGS_DIRNAME
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*.log"):
        old.unlink()
    for name, data in outputs.items():
        (dest / name).write_bytes(data)
    (dest / INDEX_NAME).write_text(render_index(specs, counts, sizes), encoding="utf-8", newline="\n")
    return [s.file for s in specs]


def rebuild_index(out_dir: Path, specs: Sequence[LogSpec] = P2_LOGS) -> None:
    """Rewrite INDEX.md from the published logs (a rebuild without the raw logs); counts come from the manifest only."""
    dest = out_dir / LOGS_DIRNAME
    sizes = {s.file: (dest / s.file).stat().st_size for s in specs}
    old = (dest / INDEX_NAME).read_text(encoding="utf-8") if (dest / INDEX_NAME).is_file() else ""
    counts: dict[str, dict[str, int]] = {s.file: {} for s in specs}
    for s in specs:  # keep the counts the first build recorded
        m = re.search(rf"^\| \[{re.escape(s.file)}\]\(.*?\) \|.*\| (\d+) / (\d+) \| \d+ \|$", old, re.M)
        if m:
            counts[s.file] = {"modal-app-url": int(m.group(1)), "home-path": int(m.group(2))}
    (dest / INDEX_NAME).write_text(render_index(specs, counts, sizes), encoding="utf-8", newline="\n")


def verify_logs(out_dir: Path, specs: Sequence[LogSpec] = P2_LOGS, denylist: Iterable[str] = (), src_dir: Path | None = None) -> list[str]:
    """Problems with the published logs (empty list = OK). Scrubbing a published file must change nothing; with src_dir
    the file must also equal a fresh scrub of the raw log."""
    deny = list(denylist)
    dest = out_dir / LOGS_DIRNAME
    if not dest.is_dir():
        return [f"{LOGS_DIRNAME}/: missing"]
    problems: list[str] = []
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
        text = idx.read_text(encoding="utf-8")
        listed = re.findall(r"^\| \[([\w.-]+\.log)\]\(([\w.-]+\.log)\) \|", text, re.M)
        names = [a for a, _ in listed]
        if any(a != b for a, b in listed):
            problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: a row's link target differs from its file name")
        if sorted(names) != sorted(have):
            problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: table rows differ from the log files (table {len(names)}, folder {len(have)}; need a 1:1 match)")
        for s in specs:
            if s.is_failure and s.file not in names:
                problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: failed run {s.file} has no row")
            elif s.file in names:
                row = next((ln for ln in text.split("\n") if ln.startswith(f"| [{s.file}]")), "")
                if _cell(s.outcome) not in row:
                    problems.append(f"{LOGS_DIRNAME}/{INDEX_NAME}: outcome of {s.file} differs from the manifest (re-run tools/build_p2.py)")
    for n in sorted(have & want):
        raw = (dest / n).read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            problems.append(f"{LOGS_DIRNAME}/{n}: not valid UTF-8")
            continue
        problems += residue(f"{LOGS_DIRNAME}/{n}", text, deny)
        again, _ = scrub_bytes(raw)
        if again != raw:
            problems.append(f"{LOGS_DIRNAME}/{n}: still contains scrubbable strings (re-run tools/build_p2.py with --logs-dir)")
        if src_dir is not None and (src_dir / n).is_file():
            fresh, _ = scrub_bytes((src_dir / n).read_bytes())
            if fresh != raw:
                problems.append(f"{LOGS_DIRNAME}/{n}: differs from a fresh scrub of the raw log")
    return problems


def main(argv: list[str] | None = None) -> int:
    import p2_common as C

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verify", required=True, help="Space folder whose logs/ to verify")
    ap.add_argument("--src", default=None, help="raw log folder to compare with (optional)")
    ap.add_argument("--denylist", default=None)
    args = ap.parse_args(argv)
    deny = C.load_denylist(Path(args.denylist) if args.denylist else None)
    problems = verify_logs(Path(args.verify), denylist=deny, src_dir=Path(args.src) if args.src else None)
    for p in problems:
        print(f"ERROR {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
