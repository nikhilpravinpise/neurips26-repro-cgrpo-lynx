#!/usr/bin/env python3
"""Public code bundle for the E1 Space: the runnable C-GRPO code, copied next to the results page. Local, $0.

    python tools/bundle_code.py --out spaces/E1-final/code            (build_results.py calls this for you)
    python tools/bundle_code.py --verify spaces/E1-final/code          (what check_consistency.py runs)

The GitHub repository stays private, so the Space carries what a reader needs to re-run the reproduction:

    cgrpo-repro/    runner, our modules, vendored upstream (LICENSE kept), patches, requirements.lock, README, STATUS
    tests/          conftest.py, cgrpo_smoke_worker.py, cgrpo_tiny.py, test_cgrpo_*.py (same layout as the repo, so
                    their `parents[1]` root lookups work)
    README.md       generated: layout, how to run, how to verify the manifest
    requirements-local.txt   generated from requirements-dev.txt: only what the local launcher and the tests import
    ruff.toml       generated: keeps a parent folder's ruff config off the bundle and the vendored upstream unlinted
    MANIFEST.sha256 sha256 of every file above, `sha256sum -c` format

Selection: `git ls-files --cached --others --exclude-standard` under the source paths, so anything gitignored is out,
then a hard exclusion list (caches, virtualenvs, results, logs, `.local-*`). Without git a directory walk with the same
exclusions is used. Every file must be UTF-8 text (fail closed).

Bytes: vendored upstream files and `.patch` files are copied byte for byte (upstream is MIT, third-party text may
contain em dashes, and `.gitattributes` marks both as `-text`). Our own files have CRLF turned into LF, so the bundle
and its manifest are the same on every platform; the manifest hashes the bytes that are written.

Hygiene (checked before anything is written, and again by check_consistency.py on the written bundle): our files must
have no em dash; every file, vendored or not, must have no denylisted string (reported by file, line and entry number
only), no modal.com/apps URL, no home path, no email address and no token-like string. The ONE exemption: the em-dash
check is skipped for vendored paths (`cgrpo-repro/upstream/` and `*.patch`), because those bytes are not ours to edit.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_DIRNAME = "code"
MANIFEST_NAME = "MANIFEST.sha256"
EM_DASH = chr(0x2014)  # spelled out so this file contains no em dash

SOURCE_DIRS = ("cgrpo-repro",)
TEST_FILES = ("tests/conftest.py", "tests/cgrpo_smoke_worker.py", "tests/cgrpo_tiny.py")
TEST_GLOBS = ("tests/test_cgrpo_*.py",)
VENDORED_PREFIXES = ("cgrpo-repro/upstream/",)
VENDORED_SUFFIXES = (".patch",)
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".git", "results", "logs", "staging", "node_modules"}
CACHE_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache"}
EXCLUDED_PART_PREFIXES = (".venv", ".local-", ".trackio")
EXCLUDED_SUFFIXES = (".pyc", ".pyo")
LOCAL_REQUIREMENTS = ("modal", "numpy", "pytest", "ruff")

HOME_PATH_RE = re.compile(r"(?i)(?:\b[a-z]:[\\/]+users[\\/]|/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+)")
EMAIL_RE = re.compile(r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
TOKEN_RES = (
    re.compile(r"\bhf_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:ak|as)-[A-Za-z0-9]{10,}"),  # Modal token id / secret
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


class BundleError(Exception):
    pass


# ---------------------------------------------------------------------------------------
# selection
# ---------------------------------------------------------------------------------------
def is_excluded(rel: str) -> bool:
    parts = rel.split("/")
    return (
        any(p in EXCLUDED_PARTS or p.startswith(EXCLUDED_PART_PREFIXES) for p in parts)
        or rel.endswith(EXCLUDED_SUFFIXES)
    )


def is_vendored(rel: str) -> bool:
    """rel is relative to the bundle root (posix). Vendored bytes are copied unchanged and exempt from the em-dash check."""
    return rel.startswith(VENDORED_PREFIXES) or rel.endswith(VENDORED_SUFFIXES)


def _git_files(root: Path, paths: Sequence[str]) -> Optional[List[str]]:
    try:
        r = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *paths],
            capture_output=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return [p for p in r.stdout.decode("utf-8").split("\0") if p]


def _walk_files(root: Path, paths: Sequence[str]) -> List[str]:
    out: List[str] = []
    for p in paths:
        base = root / p
        if base.is_file():
            out.append(p)
        elif base.is_dir():
            out += [f.relative_to(root).as_posix() for f in base.rglob("*") if f.is_file()]
    return out


def select_source_files(root: Path = ROOT) -> List[str]:
    """Sorted posix paths (relative to root) of every file that goes into the bundle."""
    wanted_tests = list(TEST_FILES)
    for g in TEST_GLOBS:
        wanted_tests += [p.relative_to(root).as_posix() for p in sorted(root.glob(g))]
    paths = list(SOURCE_DIRS) + wanted_tests
    found = _git_files(root, paths)
    if found is None:
        found = _walk_files(root, paths)
    keep = set()
    for rel in found:
        rel = rel.replace("\\", "/")
        if is_excluded(rel) or not (root / rel).is_file():
            continue
        if rel.startswith(tuple(d + "/" for d in SOURCE_DIRS)) or rel in wanted_tests:
            keep.add(rel)
    missing = [t for t in TEST_FILES if t not in keep]
    if missing:
        raise BundleError(f"required bundle files are missing from the source tree: {missing}")
    if not any(r.startswith("cgrpo-repro/upstream/") for r in keep):
        raise BundleError("cgrpo-repro/upstream/ is empty: the vendored upstream is part of the bundle")
    return sorted(keep)


def source_bytes(root: Path, rel: str) -> bytes:
    data = (root / rel).read_bytes()
    return data if is_vendored(rel) else data.replace(b"\r\n", b"\n")


# ---------------------------------------------------------------------------------------
# generated files
# ---------------------------------------------------------------------------------------
BUNDLE_README = """# C-GRPO reproduction: runnable code

This folder is the code behind the results page of this Space (the project's GitHub repository is private). It is
copied from the repository by `tools/bundle_code.py`; every file is listed with its sha256 in `MANIFEST.sha256`.

| Path | What it is |
|---|---|
| `cgrpo-repro/repro_cgrpo.py` | the runner: one Modal app and one CLI (`--stage none` is the $0 dry-run) |
| `cgrpo-repro/cgrpo_*.py`, `verdict.py`, `falsify_cgrpo.py` | our modules: protocol pins, ledger, run state, loops, reward, verdict rule |
| `cgrpo-repro/upstream/` | vendored upstream C-GRPO (MIT, `LICENSE` kept, commit in `UPSTREAM_SHA.txt`), copied byte for byte |
| `cgrpo-repro/patches/` | the two patches we apply to upstream (binary reward; evaluation sampling at T=1) |
| `cgrpo-repro/requirements.lock` | the pinned container environment (`uv pip compile`, Linux, CUDA 12.1) |
| `cgrpo-repro/README.md`, `cgrpo-repro/STATUS.md` | runner documentation and the build status log |
| `tests/` | the runner and protocol tests (no GPU, no network, no Modal calls) |
| `requirements-local.txt` | what the local launcher and the tests need on your machine |

Quick start (from this folder):

```
pip install -r requirements-local.txt
python cgrpo-repro/repro_cgrpo.py --stage none        # $0 dry-run: validates the pins, prints plan and projected cost
python -m pytest tests -q
sha256sum -c MANIFEST.sha256                          # every file is the one the results page was built from
```

The Modal stages spend money and are documented in `cgrpo-repro/README.md` and in the "Re-run it" section of the
results page.

Vendored text: files under `cgrpo-repro/upstream/` and the `.patch` files are third-party or derived from third-party
text and are shipped unchanged. The project's rule against the em dash applies to our own files only; the check skips
exactly those paths.
"""


BUNDLE_RUFF = """# Lint config for the code bundle (ruff 0.9.3). Without it ruff would pick up the results page's ruff.toml in the
# parent folder, which is meant for verdict.py and holds the tests to a line length they were never written for.
# The tests get ruff's defaults, as in the repository; cgrpo-repro/ has its own ruff.toml and excludes the vendored
# upstream, which is third-party code and never linted or edited here.
target-version = "py310"
extend-exclude = ["cgrpo-repro/upstream"]
"""


def generated_files(root: Path = ROOT) -> Dict[str, bytes]:
    dev = root / "requirements-dev.txt"
    if not dev.is_file():
        raise BundleError("requirements-dev.txt is missing: needed to derive requirements-local.txt")
    keep: List[str] = []
    for line in dev.read_text(encoding="utf-8").splitlines():
        name = re.split(r"[<>=!~\s\[]", line.strip(), maxsplit=1)[0].lower()
        if name in LOCAL_REQUIREMENTS:
            keep.append(line.strip())
    missing = [n for n in LOCAL_REQUIREMENTS if not any(k.lower().startswith(n) for k in keep)]
    if missing:
        raise BundleError(f"requirements-dev.txt does not list {missing}")
    req = ("# Local launcher and tests only (generated from the repository's requirements-dev.txt).\n"
           "# The Modal container environment is cgrpo-repro/requirements.lock.\n" + "\n".join(keep) + "\n")
    return {"README.md": BUNDLE_README.encode("utf-8"), "requirements-local.txt": req.encode("utf-8"),
            "ruff.toml": BUNDLE_RUFF.encode("utf-8")}


def expected_entries(root: Path = ROOT) -> Dict[str, bytes]:
    """bundle-relative path -> the bytes that belong there (source files and generated files)."""
    out = {rel: source_bytes(root, rel) for rel in select_source_files(root)}
    for rel, data in generated_files(root).items():
        if rel in out:
            raise BundleError(f"generated file {rel} collides with a source file")
        out[rel] = data
    return out


# ---------------------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------------------
def scan_text(rel: str, text: str, denylist: Iterable[str]) -> List[str]:
    """Findings for one file (bundle-relative path). Never prints a denylist entry, only its number."""
    found: List[str] = []
    deny = list(denylist)
    vendored = is_vendored(rel)
    for ln, line in enumerate(text.split("\n"), 1):
        if EM_DASH in line and not vendored:
            found.append(f"{rel}:{ln}: em dash in a file that is ours (only vendored paths are exempt)")
        low = line.lower()
        if "modal.com/apps" in low:
            found.append(f"{rel}:{ln}: modal.com/apps URL")
        for i, entry in enumerate(deny, 1):
            if entry in low:
                found.append(f"{rel}:{ln}: denylist entry #{i}")
        if HOME_PATH_RE.search(line):
            found.append(f"{rel}:{ln}: home directory path")
        if EMAIL_RE.search(line):
            found.append(f"{rel}:{ln}: email address")
        if any(t.search(line) for t in TOKEN_RES):
            found.append(f"{rel}:{ln}: token-like string")
    return found


def scan_entries(entries: Dict[str, bytes], denylist: Iterable[str]) -> List[str]:
    found: List[str] = []
    deny = list(denylist)
    for rel in sorted(entries):
        try:
            text = entries[rel].decode("utf-8")
        except UnicodeDecodeError:
            found.append(f"{rel}: not valid UTF-8 text")
            continue
        found += scan_text(rel, text, deny)
    return found


# ---------------------------------------------------------------------------------------
# manifest, build, verify
# ---------------------------------------------------------------------------------------
def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def manifest_text(entries: Dict[str, bytes]) -> str:
    return "".join(f"{sha256_hex(entries[rel])}  {rel}\n" for rel in sorted(entries))


def parse_manifest(text: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for n, line in enumerate(text.split("\n"), 1):
        if not line:
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line)
        if not m:
            raise BundleError(f"{MANIFEST_NAME}:{n}: malformed line")
        out[m.group(2)] = m.group(1)
    return out


def build_bundle(out_dir: Path, denylist: Iterable[str] = (), root: Path = ROOT) -> Dict[str, str]:
    """Write the bundle into out_dir (deleted first). Returns {relpath: sha256}. Raises BundleError on any finding."""
    entries = expected_entries(root)
    findings = scan_entries(entries, denylist)
    if findings:
        raise BundleError("hygiene findings in the code bundle:\n  " + "\n  ".join(findings[:40]))
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    for rel, data in entries.items():
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    (out_dir / MANIFEST_NAME).write_bytes(manifest_text(entries).encode("utf-8"))
    return {rel: sha256_hex(data) for rel, data in entries.items()}


def verify_bundle(bundle_dir: Path, denylist: Iterable[str] = (), root: Path = ROOT) -> List[str]:
    """Problems (empty list = the bundle is exactly what the source tree produces now, and is clean)."""
    bundle_dir = Path(bundle_dir)
    if not bundle_dir.is_dir():
        return [f"{bundle_dir.name}/: the code bundle is missing (run tools/build_results.py)"]
    problems: List[str] = []
    mpath = bundle_dir / MANIFEST_NAME
    if not mpath.is_file():
        return [f"{BUNDLE_DIRNAME}/{MANIFEST_NAME}: missing"]
    try:
        manifest = parse_manifest(mpath.read_bytes().decode("utf-8"))
    except (BundleError, UnicodeDecodeError) as exc:
        return [f"{BUNDLE_DIRNAME}/{MANIFEST_NAME}: {exc}"]
    # tool caches (a ruff or pytest run inside the Space folder) are local noise, never part of the bundle
    present = {f.relative_to(bundle_dir).as_posix(): f for f in bundle_dir.rglob("*") if f.is_file()}
    present = {r: f for r, f in present.items() if not CACHE_PARTS.intersection(r.split("/"))}
    present.pop(MANIFEST_NAME, None)
    for rel in sorted(set(manifest) - set(present)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: listed in the manifest but missing from the bundle")
    for rel in sorted(set(present) - set(manifest)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: in the bundle but not in the manifest")
    data: Dict[str, bytes] = {}
    for rel in sorted(set(manifest) & set(present)):
        data[rel] = present[rel].read_bytes()
        if sha256_hex(data[rel]) != manifest[rel]:
            problems.append(f"{BUNDLE_DIRNAME}/{rel}: content differs from its manifest sha256")
    try:
        want = expected_entries(root)
    except BundleError as exc:
        return problems + [f"source tree: {exc}"]
    for rel in sorted(set(want) - set(manifest)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: in the source tree but not in the bundle (re-run build_results)")
    for rel in sorted(set(manifest) - set(want)):
        problems.append(f"{BUNDLE_DIRNAME}/{rel}: in the bundle but no longer selected from the source tree")
    for rel in sorted(set(want) & set(manifest)):
        if sha256_hex(want[rel]) != manifest[rel]:
            problems.append(f"{BUNDLE_DIRNAME}/{rel}: the source file changed since the bundle was built "
                            "(re-run build_results)")
    problems += [f"{BUNDLE_DIRNAME}/{f}" for f in scan_entries(data, denylist)]
    return problems


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="bundle directory to (re)build, for example spaces/E1-final/code")
    ap.add_argument("--verify", help="verify an existing bundle directory against the source tree")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--denylist", default=str(ROOT / ".local-denylist.txt"))
    args = ap.parse_args(argv)
    if bool(args.out) == bool(args.verify):
        ap.error("give exactly one of --out and --verify")
    sys.path.insert(0, str(ROOT / "tools"))
    import e1_common as C

    deny = C.load_denylist(Path(args.denylist))
    root = Path(args.root)
    if args.out:
        try:
            m = build_bundle(Path(args.out), deny, root)
        except BundleError as exc:
            print(f"bundle_code: refusing: {exc}", file=sys.stderr)
            return 2
        print(f"bundle_code: wrote {len(m)} files + {MANIFEST_NAME} into {args.out}")
        return 0
    probs = verify_bundle(Path(args.verify), deny, root)
    for p in probs:
        print(f"ERROR {p}")
    print("bundle_code: " + (f"FAILED with {len(probs)} problem(s)" if probs else "OK"))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
