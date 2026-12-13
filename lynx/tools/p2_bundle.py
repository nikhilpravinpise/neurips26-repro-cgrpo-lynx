#!/usr/bin/env python3
"""Public code bundle for the P2 Space: the runnable LYNX reproduction code, copied next to the results page. Local, $0.

    python tools/p2_bundle.py --out spaces/P2-final/code
    python tools/p2_bundle.py --verify spaces/P2-final/code

Contents (same layout as the repository, so the tests' root lookups work):
    lynx-repro/             runner, modules, vendored grader (DEER, MIT), patches, lockfiles
    tests/                  every test of the repository except the page-pipeline tests (they import tools/)
    pyproject.toml, requirements-dev.txt, paper-only-spec.md
    README.md               generated: layout and how to run
    MANIFEST.sha256         sha256 of every file above, `sha256sum -c` format

Selection is `git ls-files --cached --others --exclude-standard`, so anything gitignored is out, then a hard exclusion
list (caches, virtualenvs). Vendored bytes (`lynx-repro/grader/**`, `*.patch`) are copied unchanged and exempt from the
em-dash check only. Our files have CRLF turned into LF. `verify_against_commit` shows that every bundled file under
lynx-repro/ and tests/ equals the file at the commit the headline run recorded.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

import p2_common as C

ROOT = C.ROOT
BUNDLE_DIRNAME = "code"
MANIFEST_NAME = "MANIFEST.sha256"
SOURCE_DIRS = ("lynx-repro", "tests")
SOURCE_FILES = ("pyproject.toml", "requirements-dev.txt", "paper-only-spec.md")
NOT_BUNDLED_TESTS = (
    "tests/test_build_p2.py",
    "tests/test_check_p2.py",
    "tests/test_p2_diag.py",
    "tests/test_package_e7.py",
    "tests/test_p2_env.py",
    "tests/test_p2_logs.py",
)  # import tools/, which is not shipped
VENDORED_PREFIXES = ("lynx-repro/grader/",)
VENDORED_SUFFIXES = (".patch",)
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".git", "results", "node_modules"}
EXCLUDED_PART_PREFIXES = (".venv", ".local-")
EXCLUDED_SUFFIXES = (".pyc", ".pyo")
# One test literal was changed after the run because the local denylist forbids the old one in a public file. The
# comparison with the run's commit allows exactly one changed line in this file, and that line must hold the new
# literal; the old literal is never written into this repo.
ALLOWED_SUBSTITUTIONS = {"tests/test_cli.py": b'"team2"'}
# files that may differ from the run's commit: they did not exist then or were added for the local driver afterwards
NEWER_THAN_RUN = ("requirements-dev.txt",)


class BundleError(Exception):
    pass


def is_excluded(rel: str) -> bool:
    parts = rel.split("/")
    return any(p in EXCLUDED_PARTS or p.startswith(EXCLUDED_PART_PREFIXES) for p in parts) or rel.endswith(EXCLUDED_SUFFIXES)


def is_vendored(rel: str) -> bool:
    return rel.startswith(VENDORED_PREFIXES) or rel.endswith(VENDORED_SUFFIXES)


def _git_files(root: Path, paths: Sequence[str]) -> list[str] | None:
    try:
        r = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *paths],
            capture_output=True, check=True,
        )  # fmt: skip
    except (OSError, subprocess.CalledProcessError):
        return None
    return [p for p in r.stdout.decode("utf-8").split("\0") if p]


def _walk_files(root: Path, paths: Sequence[str]) -> list[str]:
    out: list[str] = []
    for p in paths:
        base = root / p
        if base.is_file():
            out.append(p)
        elif base.is_dir():
            out += [f.relative_to(root).as_posix() for f in base.rglob("*") if f.is_file()]
    return out


def select_source_files(root: Path = ROOT) -> list[str]:
    paths = [*SOURCE_DIRS, *SOURCE_FILES]
    found = _git_files(root, paths)
    if found is None:
        found = _walk_files(root, paths)
    keep = set()
    for rel in found:
        rel = rel.replace("\\", "/")
        if is_excluded(rel) or rel in NOT_BUNDLED_TESTS or not (root / rel).is_file():
            continue
        if rel.startswith(tuple(d + "/" for d in SOURCE_DIRS)) or rel in SOURCE_FILES:
            keep.add(rel)
    for need in ("lynx-repro/repro_lynx.py", "lynx-repro/verdict.py", "pyproject.toml", "requirements-dev.txt"):
        if need not in keep:
            raise BundleError(f"required bundle file missing from the source tree: {need}")
    if not any(r.startswith("lynx-repro/grader/") for r in keep):
        raise BundleError("lynx-repro/grader/ is empty: the vendored grader is part of the bundle")
    return sorted(keep)


def source_bytes(root: Path, rel: str) -> bytes:
    data = (root / rel).read_bytes()
    return data if is_vendored(rel) else data.replace(b"\r\n", b"\n")


BUNDLE_README = """# LYNX reproduction: runnable code

This folder is the code behind the results page of this Space. It is copied from the project repository by
`tools/p2_bundle.py`; every file is listed with its sha256 in `MANIFEST.sha256`. The files under `lynx-repro/` and
`tests/` are the files of the commit the headline run recorded (checked at build time), with one exception: one string
literal in `tests/test_cli.py` is replaced by a neutral one, because the original text is on the project's publication
denylist, so the sha256 of that file differs from the file at the commit. The page-pipeline code (`tools/`) is not part
of this bundle.

| Path | What it is |
|---|---|
| `lynx-repro/repro_lynx.py` | the runner: one CLI (`--stage none` is the $0 dry-run) |
| `lynx-repro/*.py` | protocol pins, verdict rule, exit rule, replay, probe, ledger, cues, container code, ablations |
| `lynx-repro/grader/`, `lynx-repro/patches/` | the vendored DEER grader (MIT, licence kept) and the published patches |
| `lynx-repro/requirements/` | the pinned container environments |
| `tests/` | the runner and protocol tests (no GPU, no network, no Modal calls) |
| `paper-only-spec.md` | the written spec the implementation followed |
| `requirements-dev.txt` | what the local driver and the tests need |

Quick start (from this folder):

```
pip install -r requirements-dev.txt
python lynx-repro/repro_lynx.py --stage none
python -m pytest -q
sha256sum -c MANIFEST.sha256
```

Vendored text: files under `lynx-repro/grader/` and the `.patch` files are third-party or derived from third-party
text and are shipped unchanged. The project's rule against the em dash applies to our own files only.
"""


def generated_files() -> dict[str, bytes]:
    return {"README.md": BUNDLE_README.encode("utf-8")}


def expected_entries(root: Path = ROOT) -> dict[str, bytes]:
    out = {rel: source_bytes(root, rel) for rel in select_source_files(root)}
    for rel, data in generated_files().items():
        if rel in out:
            raise BundleError(f"generated file {rel} collides with a source file")
        out[rel] = data
    return out


def scan_entries(entries: dict[str, bytes], denylist: Iterable[str]) -> list[str]:
    found: list[str] = []
    deny = list(denylist)
    for rel in sorted(entries):
        try:
            text = entries[rel].decode("utf-8")
        except UnicodeDecodeError:
            found.append(f"{rel}: not valid UTF-8 text")
            continue
        found += C.hygiene_findings(rel, text, deny, check_em_dash=not is_vendored(rel))
    return found


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def manifest_text(entries: dict[str, bytes]) -> str:
    return "".join(f"{sha256_hex(entries[rel])}  {rel}\n" for rel in sorted(entries))


def parse_manifest(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for n, line in enumerate(text.split("\n"), 1):
        if not line:
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line)
        if not m:
            raise BundleError(f"{MANIFEST_NAME}:{n}: malformed line")
        out[m.group(2)] = m.group(1)
    return out


def verify_against_commit(entries: dict[str, bytes], sha: str, root: Path = ROOT) -> list[str] | None:
    """Files of the bundle that differ from the same path at commit `sha`. None when git or the commit is unavailable."""
    probe = subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{sha}^{{commit}}"], capture_output=True)
    if probe.returncode != 0:
        return None
    bad = []
    for rel, data in sorted(entries.items()):
        if rel in NEWER_THAN_RUN or rel in generated_files():
            continue
        r = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{rel}"], capture_output=True)
        if r.returncode != 0:
            bad.append(f"{rel}: not in commit {sha[:7]}")
            continue
        want = r.stdout if is_vendored(rel) else r.stdout.replace(b"\r\n", b"\n")
        if rel in ALLOWED_SUBSTITUTIONS:
            a, b = want.splitlines(), data.splitlines()
            diff = [i for i in range(max(len(a), len(b))) if i >= len(a) or i >= len(b) or a[i] != b[i]]
            if len(a) == len(b) and len(diff) == 1 and ALLOWED_SUBSTITUTIONS[rel] in b[diff[0]]:
                continue
        if want != data:
            bad.append(f"{rel}: differs from commit {sha[:7]}")
    return bad


def build_bundle(out_dir: Path, denylist: Iterable[str] = (), root: Path = ROOT) -> dict[str, str]:
    entries = expected_entries(root)
    findings = scan_entries(entries, denylist)
    if findings:
        raise BundleError("hygiene findings in the code bundle:\n  " + "\n  ".join(findings[:40]))
    bad = verify_against_commit(entries, C.RUN_CODE_SHA, root)
    if bad:
        raise BundleError("bundled files differ from the run's code commit:\n  " + "\n  ".join(bad[:40]))
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    for rel, data in entries.items():
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    (out_dir / MANIFEST_NAME).write_bytes(manifest_text(entries).encode("utf-8"))
    return {rel: sha256_hex(data) for rel, data in entries.items()}


def verify_bundle(bundle_dir: Path, denylist: Iterable[str] = (), root: Path = ROOT) -> list[str]:
    """Problems (empty list = the bundle is exactly what the source tree produces now, and is clean)."""
    bundle_dir = Path(bundle_dir)
    if not bundle_dir.is_dir():
        return [f"{bundle_dir.name}/: the code bundle is missing (run tools/build_p2.py)"]
    mpath = bundle_dir / MANIFEST_NAME
    if not mpath.is_file():
        return [f"{BUNDLE_DIRNAME}/{MANIFEST_NAME}: missing"]
    try:
        manifest = parse_manifest(mpath.read_bytes().decode("utf-8"))
    except (BundleError, UnicodeDecodeError) as exc:
        return [f"{BUNDLE_DIRNAME}/{MANIFEST_NAME}: {exc}"]
    problems: list[str] = []
    present = {f.relative_to(bundle_dir).as_posix(): f for f in bundle_dir.rglob("*") if f.is_file()}
    present = {r: f for r, f in present.items() if not C.CACHE_DIRS.intersection(r.split("/"))}
    present.pop(MANIFEST_NAME, None)
    for rel in sorted(set(manifest) - set(present)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: listed in the manifest but missing from the bundle")
    for rel in sorted(set(present) - set(manifest)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: in the bundle but not in the manifest")
    data: dict[str, bytes] = {}
    for rel in sorted(set(manifest) & set(present)):
        data[rel] = present[rel].read_bytes()
        if sha256_hex(data[rel]) != manifest[rel]:
            problems.append(f"{BUNDLE_DIRNAME}/{rel}: content differs from its manifest sha256")
    try:
        want = expected_entries(root)
    except BundleError as exc:
        return [*problems, f"source tree: {exc}"]
    for rel in sorted(set(want) - set(manifest)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: in the source tree but not in the bundle (re-run build_p2)")
    for rel in sorted(set(manifest) - set(want)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: in the bundle but no longer selected from the source tree")
    for rel in sorted(set(want) & set(manifest)):
        if sha256_hex(want[rel]) != manifest[rel]:
            problems.append(f"{BUNDLE_DIRNAME}/{rel}: the source file changed since the bundle was built (re-run build_p2)")
    problems += [f"{BUNDLE_DIRNAME}/{f}" for f in scan_entries(data, denylist)]
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out")
    ap.add_argument("--verify")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--denylist", default=None)
    args = ap.parse_args(argv)
    if bool(args.out) == bool(args.verify):
        ap.error("give exactly one of --out and --verify")
    deny = C.load_denylist(Path(args.denylist) if args.denylist else None)
    root = Path(args.root)
    if args.out:
        try:
            m = build_bundle(Path(args.out), deny, root)
        except BundleError as exc:
            print(f"p2_bundle: refusing: {exc}", file=sys.stderr)
            return 2
        print(f"p2_bundle: wrote {len(m)} files + {MANIFEST_NAME} into {args.out}")
        return 0
    probs = verify_bundle(Path(args.verify), deny, root)
    for p in probs:
        print(f"ERROR {p}")
    print("p2_bundle: " + (f"FAILED with {len(probs)} problem(s)" if probs else "OK"))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
