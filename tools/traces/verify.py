"""Post-scrub verification for the trace dataset (T8). Exit code 1 on any failure.

Checks (output lists only rule names, file paths, line numbers and counts, never matched text):

1. no denylist literal, workspace/profile name, e-mail, home path or token pattern remains,
   in the raw text and (for JSONL) in the decoded string values, and no residue: a token that
   contains an identity stem (5-character prefix or suffix of a name part) or a known e-mail local
   part, or a placeholder with a letter or digit glued to it (decoded values and keys only);
2. ``MANIFEST.csv`` matches the files on disk (sha256 and row counts, no extra or missing files);
3. ``gitleaks dir`` finds nothing (run with ``--redact``, report kept outside the scanned dir);
4. raw mode (``--raw``, needs the source dirs): every output line is JSON, each output file has
   exactly the line count of its source, and every line (or ``--sample N`` evenly spaced lines per
   file) differs from its source only by ``<redacted:...>`` placeholders: same keys in the same
   order, same types, same list lengths, and each string equal to the source string or the source
   with some spans replaced by a placeholder;
5. overlap check: no file outside ``staging/`` changed since the export baseline. A file that
   only grew (old bytes are an exact prefix of the new bytes, i.e. a live log append) is
   reported but allowed; anything else fails.

Not covered here: the upstream-code overlap check of PLAN s8 T8 (shared lines versus upstream).

Usage::

    python tools/traces/verify.py --dir staging/traces
    python tools/traces/verify.py --raw --dir staging/traces-raw
"""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import scrub
from trace_sources import default_sources, raw_sources

REPO_ROOT = scrub.REPO_ROOT
STAGING_ROOT = scrub.STAGING_ROOT
SNAPSHOT_REL = Path("_state") / "overlap-before.json"
MAX_PRINT = 25


# -- snapshot / overlap check -------------------------------------------------------------
def _git_files(repo_root: Path) -> list[str]:
    out = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True,
        capture_output=True,
    ).stdout
    return sorted({p for p in out.decode("utf-8", "replace").split("\0") if p})


def take_snapshot(repo_root: Path, staging_root: Path) -> dict[str, dict]:
    """sha256 and size of every git-visible file outside staging (tracked + untracked, not ignored)."""
    snap: dict[str, dict] = {}
    staging = staging_root.resolve()
    for rel in _git_files(repo_root):
        p = (repo_root / rel).resolve()
        if not p.is_file() or p == staging or staging in p.parents:
            continue
        snap[rel] = {"size": p.stat().st_size, "sha256": scrub.sha256_file(p)}
    return snap


def save_snapshot(snap: dict[str, dict], staging_root: Path) -> Path:
    path = scrub.ensure_under(staging_root, staging_root / SNAPSHOT_REL)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snap, sort_keys=True, indent=0), encoding="utf-8", newline="\n")
    return path


def _prefix_sha256(path: Path, n: int) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        left = n
        while left > 0:
            chunk = f.read(min(1 << 20, left))
            if not chunk:
                break
            h.update(chunk)
            left -= len(chunk)
    return h.hexdigest()


def compare_snapshot(
    before: dict[str, dict], repo_root: Path, staging_root: Path, ignore: tuple[str, ...] = ()
) -> dict[str, list[str]]:
    after = take_snapshot(repo_root, staging_root)
    res: dict[str, list[str]] = {"changed": [], "appended": [], "created": [], "deleted": []}
    for rel, old in before.items():
        new = after.get(rel)
        if new is None:
            res["deleted"].append(rel)
        elif new["sha256"] != old["sha256"]:
            grew = new["size"] > old["size"] and _prefix_sha256(repo_root / rel, old["size"]) == old["sha256"]
            res["appended" if grew else "changed"].append(rel)
    res["created"] = sorted(set(after) - set(before))
    if ignore:
        res = {k: [r for r in v if not any(fnmatch.fnmatch(r, g) for g in ignore)] for k, v in res.items()}
    return res


# -- content scan -------------------------------------------------------------------------
def _patterns(sc: scrub.Scrubber) -> list[tuple[str, re.Pattern[str], int]]:
    """(rule label, pattern, group) for every check; group 0 means the whole match."""
    pats: list[tuple[str, re.Pattern[str], int]] = [(f"TOKEN:{s}", p, g) for s, p, g in scrub.TOKEN_RULES]
    pats.append(("EMAIL", scrub.EMAIL_RE, 0))
    pats += [(f"HOME:{s}", p, 1) for s, p in scrub.HOME_RULES]  # group 1 is the user-name part
    if sc._ws is not None:
        pats.append(("WORKSPACE", sc._ws, 0))
    pats += [("DENYLIST", p, 0) for p in sc._deny]
    pats += [("IDENTITY", p, 0) for p in sc._ident]
    pats.append(("IP", scrub.IpPattern(), 0))
    if sc._exact_re is not None:
        pats.append(("ACCOUNT", sc._exact_re, 0))  # account and organisation ids, by exact value
    if getattr(sc, "_frag_win_re", None) is not None:
        pats.append(("ACCOUNT:fragment", sc._frag_win_re, 0))  # 12+ character pieces of those ids
    # Residue: anything the literal rules can leave behind. A token with an identity stem or a known
    # e-mail local part, or a placeholder with a letter or digit stuck to it.
    if sc._stem_re is not None:
        pats.append(("RESIDUE:stem", sc._stem_re, 0))
    if sc._local_re is not None:
        pats.append(("RESIDUE:localpart", sc._local_re, 0))
    pats.append(("RESIDUE:glued", _glued_re(sc), 0))
    return pats


def _glued_re(sc: scrub.Scrubber) -> re.Pattern[str]:
    """A redaction placeholder immediately preceded or followed by a letter or digit (not a ``%XX`` escape)."""
    if sc.style == "raw":
        ph = r"<redacted:[A-Za-z0-9:_-]+>"
    else:
        ph = "|".join(re.escape(v) for v in sc.ph.values()) + r"|\[WORKSPACE:W[0-9]+\]"
    # A percent escape right before a placeholder (``%5C<redacted:user>``) is a URL-encoded separator, not glue.
    return re.compile(rf"(?<!%[0-9A-Fa-f])[A-Za-z0-9](?:{ph})|(?:{ph})[A-Za-z0-9]")


def _is_residue(label: str) -> bool:
    return label.startswith("RESIDUE:")


def _odd_backslashes_before(text: str, pos: int) -> bool:
    """True if an odd number of backslashes ends right before ``pos`` (the last one starts a JSON escape)."""
    n = 0
    while pos - n - 1 >= 0 and text[pos - n - 1] == "\\":
        n += 1
    return n % 2 == 1


def scan_text(
    text: str,
    pats,
    hits: set[tuple[int, str]],
    line_offset: int = 0,
    mask: re.Pattern[str] | None = None,
    json_text: bool = False,
) -> None:
    """Record (line, rule) hits; ``mask`` (the allowed public names) is blanked out before matching.

    ``json_text`` marks the raw text of a JSONL file: there a home-path "name" that follows an odd run
    of backslashes starts with a JSON escape (``\\n``, ``\\t``...), so it is not a name; the decoded
    values are scanned as well and show what the escape really is.
    """
    if mask is not None:
        text = mask.sub(lambda m: " " * len(m.group(0)), text)
    # Opaque ids (UUIDs, hex digests, long base64 blobs) are blanked for the stem and local-part checks
    # only: a short stem can occur in them by chance and the scrubber leaves them alone too.
    opaque = scrub.mask_opaque(text)
    for label, pat, group in pats:
        haystack = opaque if label in ("RESIDUE:stem", "RESIDUE:localpart") else text
        for m in pat.finditer(haystack):
            if json_text and label.startswith("HOME:") and _odd_backslashes_before(haystack, m.start(group)):
                continue
            hits.add((line_offset + haystack.count("\n", 0, m.start()) + 1, label))


_OPAQUE_FIELD_RE = re.compile(
    r'("(?:' + "|".join(sorted(scrub.OPAQUE_FIELDS)) + r')"\s*:\s*")[A-Za-z0-9+/=_-]*(")'
)


def blank_opaque_fields(text: str) -> str:
    """Raw JSON text with the base64 value of every ``signature`` / ``encrypted_content`` field blanked."""
    return _OPAQUE_FIELD_RE.sub(lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1)) - len(m.group(2))) + m.group(2), text)


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk_strings(v)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            if k in scrub.OPAQUE_FIELDS and isinstance(v, str):
                continue  # opaque base64 (signatures, encrypted reasoning) is kept verbatim and not scanned
            yield from _walk_strings(v)


def scan_file(path: Path, pats, mask: re.Pattern[str] | None = None) -> tuple[set[tuple[int, str]], int]:
    """Return ({(line, rule)}, invalid_json_lines) for one file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    hits: set[tuple[int, str]] = set()
    is_jsonl = path.suffix == ".jsonl"
    # In JSONL the raw text holds escape sequences (a newline escape glued to a name looks like
    # an address, a name glued to an escape looks like a stem or a glued placeholder), so e-mail
    # and residue checks only run on decoded values there.
    scan_text(
        blank_opaque_fields(text) if is_jsonl else text,
        [p for p in pats if not (is_jsonl and (p[0] == "EMAIL" or _is_residue(p[0])))],
        hits,
        mask=mask,
        json_text=is_jsonl,
    )
    bad = 0
    if is_jsonl:
        for i, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            for s in _walk_strings(obj):
                sub: set[tuple[int, str]] = set()
                scan_text(s, pats, sub, mask=mask)
                hits.update((i, label) for _, label in sub)
    return hits, bad


def check_content(out_dir: Path, sc: scrub.Scrubber) -> tuple[Counter, list[str]]:
    pats = _patterns(sc)
    counts: Counter = Counter()
    lines: list[str] = []
    bad_total = 0
    for p in sorted(x for x in out_dir.rglob("*") if x.is_file()):
        hits, bad = scan_file(p, pats, sc._allow_re)
        bad_total += bad
        rel = p.relative_to(out_dir).as_posix()
        for line, label in sorted(hits):
            counts[label.split(":")[0]] += 1
            if len(lines) < MAX_PRINT:
                lines.append(f"  {rel}:{line} rule={label}")
    if bad_total:
        counts["INVALID_JSON"] = bad_total
    return counts, lines


# -- raw mode: line counts and diff against the source --------------------------------------
_PLACEHOLDER_RE = re.compile(r"<redacted:[A-Za-z0-9:_-]+>")


def matches_with_placeholders(out: str, src: str) -> bool:
    """True if ``out`` equals ``src`` or ``src`` with spans replaced by ``<redacted:...>`` placeholders.

    Each placeholder stands for at least one source character; the literal pieces between
    placeholders must appear in order (greedy leftmost match is optimal for this).
    """
    if out == src:
        return True
    parts = _PLACEHOLDER_RE.split(out)
    if len(parts) == 1 or not src.startswith(parts[0]):
        return False
    pos = len(parts[0])
    for part in parts[1:-1]:
        i = src.find(part, pos + 1)
        if i < 0:
            return False
        pos = i + len(part)
    last = parts[-1]
    start = len(src) - len(last)
    return src.endswith(last) and start >= pos + 1


def _structure_diff(out, src, path: str = "$") -> str | None:
    """First difference other than placeholder substitution, as a path description (never values)."""
    if isinstance(out, str) and isinstance(src, str):
        return None if matches_with_placeholders(out, scrub.fix_surrogates(src)) else path
    if type(out) is not type(src):
        return path
    if isinstance(out, dict):
        if len(out) != len(src):
            return path
        for (ko, vo), (ks, vs) in zip(out.items(), src.items(), strict=True):
            if not matches_with_placeholders(ko, scrub.fix_surrogates(ks)):
                return f"{path}.<key>"
            d = _structure_diff(vo, vs, f"{path}.{ks if ko == ks else '<key>'}")
            if d:
                return d
        return None
    if isinstance(out, list):
        if len(out) != len(src):
            return path
        for i, (vo, vs) in enumerate(zip(out, src, strict=True)):
            d = _structure_diff(vo, vs, f"{path}[{i}]")
            if d:
                return d
        return None
    return None if out == src else path


def _nonblank_lines(path: Path) -> list[str]:
    with open(path, encoding="utf-8", errors="replace", newline="\n") as f:
        return [ln.rstrip("\r\n") for ln in f if ln.strip()]


def _recorded_source_lines(out_dir: Path) -> dict[str, int]:
    """``raw/<rel>`` -> source line count recorded in MANIFEST.csv at export time (empty if absent)."""
    mpath = out_dir / "MANIFEST.csv"
    if not mpath.is_file():
        return {}
    with open(mpath, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if "source_lines" not in (reader.fieldnames or []):
            return {}
        return {r["file"]: int(r["source_lines"]) for r in reader if r.get("source_lines")}


def check_raw(
    out_dir: Path, sc: scrub.Scrubber, src_dirs: list[Path], sample: int = 0
) -> tuple[list[str], list[str], dict[str, int]]:
    """Compare a raw export with its sources. Returns (errors, info lines, aggregate stats).

    The export is a snapshot and a live session keeps growing, so the source is compared on its
    first N lines, N being the line count recorded in the manifest at export time. A source that
    grew since then is reported as info; it is an error if the output has a different number of
    lines than recorded, if the source has fewer lines than recorded, or if any compared line
    differs by more than placeholder substitutions.
    """
    errors: list[str] = []
    infos: list[str] = []
    st = {"files": 0, "lines": 0, "lines_diffed": 0, "lines_identical": 0, "grown_files": 0, "grown_lines": 0}
    recorded = _recorded_source_lines(out_dir)
    manifest = out_dir / "MANIFEST.csv"
    exported_at = manifest.stat().st_mtime if manifest.is_file() else 0.0
    expected = {rel: src for src, rel in raw_sources(src_dirs, sc.scrub)}
    on_disk = {p.relative_to(out_dir / "raw").as_posix(): p for p in (out_dir / "raw").rglob("*.jsonl")} if (out_dir / "raw").is_dir() else {}
    for rel in sorted(set(on_disk) - set(expected)):
        errors.append(f"output file without a source: raw/{rel}")
    new_after = 0
    for rel in sorted(set(expected) - set(on_disk)):
        if _nonblank_lines(expected[rel]):
            if expected[rel].stat().st_mtime > exported_at:
                new_after += 1  # a file that was empty or did not exist at export time
            else:
                errors.append(f"source file missing from output: {rel}")
    if new_after:
        infos.append(f"{new_after} source file(s) created or first written after export (not in the snapshot)")
    for rel in sorted(set(on_disk) & set(expected)):
        out_lines = _nonblank_lines(on_disk[rel])
        src_lines = _nonblank_lines(expected[rel])
        st["files"] += 1
        st["lines"] += len(out_lines)
        n = recorded.get(f"raw/{rel}", len(src_lines))
        if len(out_lines) != n:
            errors.append(f"line count differs: raw/{rel} (output {len(out_lines)}, recorded snapshot {n})")
            continue
        if len(src_lines) < n:
            errors.append(f"line count differs: raw/{rel} (source {len(src_lines)} now, recorded snapshot {n})")
            continue
        if len(src_lines) > n:
            st["grown_files"] += 1
            st["grown_lines"] += len(src_lines) - n
        idx = list(range(n)) if sample <= 0 or sample >= n else sorted({i * n // sample for i in range(sample)})
        for i in idx:
            if out_lines[i] == src_lines[i]:
                st["lines_identical"] += 1
                st["lines_diffed"] += 1
                continue
            try:
                o = json.loads(out_lines[i])
                s = json.loads(src_lines[i])
            except json.JSONDecodeError:
                errors.append(f"not JSON: raw/{rel}:{i + 1}")
                continue
            st["lines_diffed"] += 1
            d = _structure_diff(o, s)
            if d:
                errors.append(f"differs from source beyond placeholders: raw/{rel}:{i + 1} at {d}")
    if st["grown_files"]:
        infos.append(
            f"source grew since export: {st['grown_files']} file(s), +{st['grown_lines']} line(s) "
            "(compared against the first lines recorded in the manifest)"
        )
    return errors, infos, st


def check_manifest(out_dir: Path) -> list[str]:
    errors: list[str] = []
    mpath = out_dir / "MANIFEST.csv"
    if not mpath.is_file():
        return ["MANIFEST.csv missing"]
    with open(mpath, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        count_col = "lines" if "lines" in (reader.fieldnames or []) else "rows"
        listed = {r["file"]: r for r in reader}
    on_disk = {p.relative_to(out_dir).as_posix(): p for p in out_dir.rglob("*") if p.is_file()}
    on_disk.pop("MANIFEST.csv", None)
    for rel in sorted(set(listed) - set(on_disk)):
        errors.append(f"listed but missing: {rel}")
    for rel in sorted(set(on_disk) - set(listed)):
        errors.append(f"on disk but not listed: {rel}")
    for rel in sorted(set(listed) & set(on_disk)):
        p = on_disk[rel]
        if scrub.sha256_file(p) != listed[rel]["sha256"]:
            errors.append(f"sha256 mismatch: {rel}")
        text = p.read_text(encoding="utf-8", errors="replace")
        if scrub.count_rows(text) != int(listed[rel][count_col]):
            errors.append(f"row count mismatch: {rel}")
    return errors


def gitleaks_config() -> str:
    """Default gitleaks rules plus the reviewed false positives from ``scrub.GITLEAKS_ALLOW``."""
    regexes = ", ".join(f"'''{rx}'''" for rx, _ in scrub.GITLEAKS_ALLOW)
    match_regexes = ", ".join(f"'''{rx}'''" for rx, _ in scrub.GITLEAKS_ALLOW_MATCH)
    return (
        'title = "trace dataset"\n'
        "[extend]\nuseDefault = true\n"
        "[[allowlists]]\n"
        'description = "reviewed false positives"\n'
        'targetRules = ["generic-api-key"]\n'
        f"regexes = [{regexes}]\n"
        "[[allowlists]]\n"
        'description = "reviewed false positives, matched on the whole flagged match"\n'
        'targetRules = ["generic-api-key"]\n'
        'regexTarget = "match"\n'
        f"regexes = [{match_regexes}]\n"
    )


def run_gitleaks(out_dir: Path, report_dir: Path, staging_root: Path) -> tuple[bool, list[str]]:
    exe = shutil.which("gitleaks")
    if exe is None:
        return False, ["gitleaks not found on PATH"]
    scrub.ensure_under(staging_root, report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    report = report_dir / "gitleaks.json"
    cfg = report_dir / "gitleaks.toml"
    cfg.write_text(gitleaks_config(), encoding="utf-8", newline="\n")
    if report.exists():
        report.unlink()
    proc = subprocess.run(
        [exe, "dir", str(out_dir), "--no-banner", "--redact", "-c", str(cfg), "-f", "json", "-r", str(report), "--exit-code", "1"],
        capture_output=True,
    )
    findings = json.loads(report.read_text(encoding="utf-8")) if report.is_file() and report.stat().st_size else []
    if proc.returncode not in (0, 1):
        return False, [f"gitleaks error (exit {proc.returncode})"]
    lines = []
    for f in findings[:MAX_PRINT]:
        file = Path(f.get("File", "")).resolve()
        try:
            rel = file.relative_to(out_dir.resolve()).as_posix()
        except ValueError:
            rel = file.name
        lines.append(f"  {rel}:{f.get('StartLine')} rule={f.get('RuleID')}")
    return not findings, [f"{len(findings)} finding(s)", *lines] if findings else []


def verify(
    out_dir: Path,
    sc: scrub.Scrubber,
    repo_root: Path = REPO_ROOT,
    staging_root: Path = STAGING_ROOT,
    run_leaks: bool = True,
    check_overlap: bool = True,
    ignore: tuple[str, ...] = (),
    emit=print,
    raw_src: list[Path] | None = None,
    sample: int = 0,
) -> bool:
    ok = True

    counts, lines = check_content(out_dir, sc)
    if counts:
        ok = False
        emit("FAIL content scan: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
        for ln in lines:
            emit(ln)
    else:
        emit("PASS content scan (denylist, workspaces, emails, home paths, tokens, JSON validity)")

    if raw_src is not None:
        errs, infos, st = check_raw(out_dir, sc, raw_src, sample)
        for note in infos:
            emit(f"INFO {note}")
        if errs:
            ok = False
            emit(f"FAIL raw check: {len(errs)} problem(s)")
            for e in errs[:MAX_PRINT]:
                emit(f"  {e}")
        else:
            emit(
                f"PASS raw check: {st['files']} files, {st['lines']} lines equal to the source snapshot, "
                f"{st['lines_diffed']} lines diffed ({st['lines_identical']} byte-identical, "
                f"rest placeholder substitutions only)"
            )

    errs = check_manifest(out_dir)
    if errs:
        ok = False
        emit(f"FAIL manifest: {len(errs)} problem(s)")
        for e in errs[:MAX_PRINT]:
            emit(f"  {e}")
    else:
        emit("PASS manifest (sha256, rows, file set)")

    if run_leaks:
        clean, detail = run_gitleaks(out_dir, staging_root / "_verify", staging_root)
        if clean:
            emit("PASS gitleaks")
        else:
            ok = False
            emit("FAIL gitleaks: " + (detail[0] if detail else "unknown"))
            for ln in detail[1:]:
                emit(ln)
    else:
        emit("SKIP gitleaks")

    if check_overlap:
        base = staging_root / SNAPSHOT_REL
        if not base.is_file():
            ok = False
            emit("FAIL overlap check: no baseline snapshot (run export_traces.py first)")
        else:
            res = compare_snapshot(json.loads(base.read_text(encoding="utf-8")), repo_root, staging_root, ignore)
            bad = {k: v for k, v in res.items() if k != "appended" and v}
            if bad:
                ok = False
                emit("FAIL overlap check: " + ", ".join(f"{k}={len(v)}" for k, v in bad.items()))
                for k, v in bad.items():
                    for rel in v[:MAX_PRINT]:
                        emit(f"  {k}: {rel}")
            else:
                note = f" ({len(res['appended'])} file(s) grew by append since export; re-export)" if res["appended"] else ""
                emit("PASS overlap check: no file outside staging modified" + note)
    else:
        emit("SKIP overlap check")
    return ok


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", type=Path, default=STAGING_ROOT / "traces")
    ap.add_argument("--denylist", type=Path, default=REPO_ROOT / ".local-denylist.txt")
    ap.add_argument("--workspaces", type=Path, default=REPO_ROOT / ".local-workspaces.txt")
    ap.add_argument("--raw", action="store_true", help="verify a raw export (export_traces.py --raw)")
    ap.add_argument("--src", type=Path, action="append", help="source transcript dir (repeatable; default: the project dirs); --raw diffs against it, both modes scan it for e-mail local parts")
    ap.add_argument("--sample", type=int, default=0, help="--raw: diff only N evenly spaced lines per file (default: all)")
    ap.add_argument("--allow", action="append", default=[], help="public name that may appear (repeatable); the Hub user name is added automatically")
    ap.add_argument("--stem-allow", type=Path, default=REPO_ROOT / ".local-stem-allow.txt", help="local file of derived stems and e-mail local parts that are ordinary words and are ignored (see export_traces.py)")
    ap.add_argument("--no-hf-whoami", action="store_true", help="do not look up the Hub user name")
    ap.add_argument("--skip-gitleaks", action="store_true")
    ap.add_argument("--skip-overlap", action="store_true")
    ap.add_argument(
        "--ignore",
        action="append",
        default=[],
        help="glob (repo-relative, repeatable) of outside-staging paths another job is expected to change",
    )
    args = ap.parse_args(argv)
    sc = scrub.build_scrubber(
        args.denylist, args.workspaces, "raw" if args.raw else "flat", args.src or default_sources(), args.allow, not args.no_hf_whoami, args.stem_allow
    )
    if not sc.denylist:
        print("FAIL denylist is empty or missing (refusing to verify without it)")
        return 1
    ok = verify(
        args.dir.resolve(),
        sc,
        run_leaks=not args.skip_gitleaks,
        check_overlap=not args.skip_overlap,
        ignore=tuple(args.ignore),
        raw_src=(args.src or default_sources()) if args.raw else None,
        sample=args.sample,
    )
    print("VERIFY " + ("OK" if ok else "FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
