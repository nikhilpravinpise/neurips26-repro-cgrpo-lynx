"""tools/bundle_code.py: what goes into the public code bundle, byte rules, hygiene, manifest, and the Re-run section.

Synthetic source trees live in tmp_path (no git repository there, so the directory-walk fallback is exercised);
the real tree is bundled once to prove the actual selection is clean and complete. Uses fixture denylists only."""
import hashlib
import re
import shlex
import shutil
from pathlib import Path

import pytest

import build_results as B
import bundle_code as BC
import check_consistency as CC
import e1_common as C
import e1_fixtures as FX

ROOT = Path(__file__).resolve().parents[1]
EM = chr(0x2014)
DENY = "zq-fixture-secret-term"


def make_tree(root: Path) -> Path:
    def w(rel: str, text: str | bytes) -> None:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))

    w("cgrpo-repro/repro_cgrpo.py", "print('hi')\r\nprint('there')\r\n")  # CRLF in the working tree (Windows)
    w("cgrpo-repro/README.md", "# readme\n")
    w("cgrpo-repro/requirements.lock", "torch==1\n")
    w("cgrpo-repro/upstream/LICENSE", "MIT License\n")
    w("cgrpo-repro/upstream/train.py", f"# upstream text {EM} with an em dash and CRLF\r\nx = 1\r\n")
    w("cgrpo-repro/patches/01-x.patch", f"--- a\r\n+++ b\r\n+# {EM}\r\n")
    w("tests/conftest.py", "# conftest\n")
    w("tests/cgrpo_smoke_worker.py", "# worker\n")
    w("tests/cgrpo_tiny.py", "# tiny\n")
    w("tests/test_cgrpo_one.py", "def test_one():\n    pass\n")
    w("tests/test_build_results.py", "# not part of the bundle\n")
    w("requirements-dev.txt", "modal>=1.5.5,<1.7\nnumpy\npytest\nruff==0.9.3\ntrackio==0.46.0\ngradio==6.33.0\n")
    # excluded noise
    w("cgrpo-repro/__pycache__/x.cpython-312.pyc", b"\x00\x01")
    w("cgrpo-repro/.venv-x/lib.py", "x = 1\n")
    w("cgrpo-repro/results/run/train.json", "{}")
    w("cgrpo-repro/logs/a.log", "log")
    w("cgrpo-repro/.local-notes.txt", "private")
    return root


@pytest.fixture()
def tree(tmp_path):
    return make_tree(tmp_path / "src")


def build(tree: Path, out: Path, deny=(DENY,)):
    return BC.build_bundle(out, deny, tree)


def test_selection_excludes_caches_venvs_results_logs_local_and_unrelated_tests(tree):
    sel = BC.select_source_files(tree)
    assert "cgrpo-repro/repro_cgrpo.py" in sel and "tests/test_cgrpo_one.py" in sel
    assert "tests/test_build_results.py" not in sel
    for bad in ("__pycache__", ".venv", "results", "logs", ".local-"):
        assert not [s for s in sel if bad in s], bad
    assert sel == sorted(sel)


def test_vendored_bytes_are_exact_and_ours_are_lf_normalised(tree, tmp_path):
    out = tmp_path / "code"
    build(tree, out)
    for rel in ("cgrpo-repro/upstream/train.py", "cgrpo-repro/patches/01-x.patch", "cgrpo-repro/upstream/LICENSE"):
        assert (out / rel).read_bytes() == (tree / rel).read_bytes(), rel
    assert b"\r" in (out / "cgrpo-repro/upstream/train.py").read_bytes()
    assert (out / "cgrpo-repro/repro_cgrpo.py").read_bytes() == b"print('hi')\nprint('there')\n"
    assert BC.is_vendored("cgrpo-repro/upstream/a/b.py") and BC.is_vendored("cgrpo-repro/patches/x.patch")
    assert not BC.is_vendored("cgrpo-repro/repro_cgrpo.py")


def test_manifest_lists_every_file_sorted_in_sha256sum_format(tree, tmp_path):
    out = tmp_path / "code"
    files = build(tree, out)
    lines = (out / BC.MANIFEST_NAME).read_text(encoding="utf-8").splitlines()
    assert [ln.split("  ", 1)[1] for ln in lines] == sorted(files)
    on_disk = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file() and p.name != BC.MANIFEST_NAME)
    assert on_disk == sorted(files)
    for ln in lines:
        h, rel = ln.split("  ", 1)
        assert hashlib.sha256((out / rel).read_bytes()).hexdigest() == h
    assert b"\r" not in (out / BC.MANIFEST_NAME).read_bytes()
    assert "requirements-local.txt" in files and "README.md" in files
    local = (out / "requirements-local.txt").read_text(encoding="utf-8")
    assert "modal>=1.5.5,<1.7" in local and "numpy" in local and "pytest" in local and "ruff==0.9.3" in local
    assert "gradio" not in local and "trackio" not in local


def test_build_replaces_a_stale_bundle(tree, tmp_path):
    out = tmp_path / "code"
    out.mkdir()
    (out / "stale.py").write_text("x", encoding="utf-8")
    build(tree, out)
    assert not (out / "stale.py").exists()


@pytest.mark.parametrize("rel,text,needle", [
    ("cgrpo-repro/mine.py", f"# ours {EM} dash\n", "em dash"),
    ("cgrpo-repro/mine.py", f"# {DENY} here\n", "denylist entry #1"),
    ("cgrpo-repro/mine.py", "p = 'C:\\\\Users\\\\someone\\\\x'\n", "home directory path"),
    ("cgrpo-repro/mine.py", "p = '/home/someone/x'\n", "home directory path"),
    ("cgrpo-repro/mine.py", "mail = 'someone@example.org'\n", "email address"),
    ("cgrpo-repro/mine.py", "t = 'hf_" + "a" * 30 + "'\n", "token-like string"),
    ("cgrpo-repro/mine.py", "t = 'ak-" + "B" * 20 + "'\n", "token-like string"),
    ("cgrpo-repro/mine.py", "u = 'https://modal.com/apps/x/y'\n", "modal.com/apps"),
    ("cgrpo-repro/upstream/other.py", f"# {DENY}\n", "denylist entry #1"),  # vendored: denylist still applies
    ("cgrpo-repro/upstream/other.py", "mail = 'a.b@example.org'\n", "email address"),
    ("cgrpo-repro/upstream/other.py", "t = 'sk-" + "c" * 30 + "'\n", "token-like string"),
])
def test_hygiene_findings_refuse_the_build(tree, tmp_path, rel, text, needle):
    (tree / rel).write_text(text, encoding="utf-8")
    with pytest.raises(BC.BundleError) as e:
        build(tree, tmp_path / "code")
    assert needle in str(e.value) and rel in str(e.value)
    assert DENY not in str(e.value), "a denylist entry must never be printed"
    assert not (tmp_path / "code").exists(), "nothing is written when the scan fails"


def test_em_dash_is_exempt_for_vendored_paths_only(tree, tmp_path):
    build(tree, tmp_path / "code")  # upstream/train.py and the patch contain an em dash: fine
    (tree / "cgrpo-repro" / "STATUS.md").write_text(f"x {EM} y\n", encoding="utf-8")
    with pytest.raises(BC.BundleError, match="STATUS.md:1: em dash"):
        build(tree, tmp_path / "code2")


def test_missing_upstream_or_required_test_file_fails_closed(tree, tmp_path):
    shutil.rmtree(tree / "cgrpo-repro" / "upstream")
    with pytest.raises(BC.BundleError, match="upstream"):
        build(tree, tmp_path / "a")
    make_tree(tree)
    (tree / "tests" / "cgrpo_tiny.py").unlink()
    with pytest.raises(BC.BundleError, match="cgrpo_tiny"):
        build(tree, tmp_path / "b")


def test_non_utf8_file_is_refused(tree, tmp_path):
    (tree / "cgrpo-repro" / "blob.bin").write_bytes(b"\xff\xfe\x00bad")
    with pytest.raises(BC.BundleError, match="not valid UTF-8"):
        build(tree, tmp_path / "code")


# --- verify_bundle: the bundle must equal what the source tree produces now --------------------
@pytest.fixture()
def built(tree, tmp_path):
    out = tmp_path / "code"
    build(tree, out)
    assert BC.verify_bundle(out, [DENY], tree) == []
    return out


def test_verify_detects_changed_missing_extra_and_stale_files(tree, built):
    (built / "cgrpo-repro/README.md").write_text("tampered\n", encoding="utf-8")
    assert any("README.md: content differs" in p for p in BC.verify_bundle(built, [DENY], tree))
    (built / "cgrpo-repro/README.md").write_text("# readme\n", encoding="utf-8")
    (built / "cgrpo-repro/extra.py").write_text("x = 1\n", encoding="utf-8")
    assert any("extra.py: in the bundle but not in the manifest" in p for p in BC.verify_bundle(built, [DENY], tree))
    (built / "cgrpo-repro/extra.py").unlink()
    (built / "tests/cgrpo_tiny.py").unlink()
    assert any("cgrpo_tiny.py: listed in the manifest but missing" in p for p in BC.verify_bundle(built, [DENY], tree))


def test_verify_detects_a_source_change_after_the_bundle_was_built(tree, built):
    (tree / "cgrpo-repro" / "README.md").write_text("# changed after the build\n", encoding="utf-8")
    probs = BC.verify_bundle(built, [DENY], tree)
    assert any("README.md: the source file changed since the bundle was built" in p for p in probs)
    (tree / "cgrpo-repro" / "README.md").write_text("# readme\n", encoding="utf-8")
    (tree / "cgrpo-repro" / "new_module.py").write_text("x = 1\n", encoding="utf-8")
    assert any("new_module.py: in the source tree but not in the bundle" in p for p in BC.verify_bundle(built, [DENY], tree))


def test_verify_rescans_the_written_bundle_and_a_missing_manifest(tree, built):
    # a consistent manifest cannot launder a bad file: tamper with file AND manifest
    f = built / "cgrpo-repro" / "README.md"
    f.write_text(f"bad {EM} dash\n", encoding="utf-8")
    lines = []
    for ln in (built / BC.MANIFEST_NAME).read_text(encoding="utf-8").splitlines():
        h, rel = ln.split("  ", 1)
        lines.append(f"{BC.sha256_hex((built / rel).read_bytes())}  {rel}")
    manifest = chr(10).join(lines) + chr(10)
    (built / BC.MANIFEST_NAME).write_bytes(manifest.encode("utf-8"))
    probs = BC.verify_bundle(built, [DENY], tree)
    assert any("em dash" in p for p in probs), probs
    assert any("source file changed" in p for p in probs), probs
    (built / BC.MANIFEST_NAME).unlink()
    assert BC.verify_bundle(built, [DENY], tree) == [f"code/{BC.MANIFEST_NAME}: missing"]
    assert "missing" in BC.verify_bundle(built.parent / "nope", [DENY], tree)[0]


# --- the real tree ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def real_bundle(tmp_path_factory):
    out = tmp_path_factory.mktemp("real") / "code"
    BC.build_bundle(out, C.load_denylist(), ROOT)
    return out


def test_real_bundle_has_the_runnable_pieces_and_is_clean(real_bundle):
    rels = {p.relative_to(real_bundle).as_posix() for p in real_bundle.rglob("*") if p.is_file()}
    for need in ("cgrpo-repro/repro_cgrpo.py", "cgrpo-repro/cgrpo_protocol.py", "cgrpo-repro/verdict.py",
                 "cgrpo-repro/requirements.lock", "cgrpo-repro/README.md", "cgrpo-repro/STATUS.md",
                 "cgrpo-repro/upstream/LICENSE", "cgrpo-repro/upstream/UPSTREAM_SHA.txt",
                 "cgrpo-repro/patches/01-binary-reward.patch", "cgrpo-repro/patches/02-eval-sampling-t1.patch",
                 "tests/conftest.py", "tests/test_cgrpo_cli.py", "tests/test_cgrpo_protocol.py", "MANIFEST.sha256"):
        assert need in rels, need
    assert not [r for r in rels if "__pycache__" in r or ".venv" in r or r.startswith("results/")]
    assert BC.verify_bundle(real_bundle, C.load_denylist(), ROOT) == []
    # vendored upstream is byte for byte what is in the tree
    for rel in rels:
        if BC.is_vendored(rel):
            assert (real_bundle / rel).read_bytes() == (ROOT / rel).read_bytes(), rel


def test_real_bundle_mutation_is_caught_by_check_consistency(tmp_path, real_bundle):
    base = tmp_path
    FX.make_run(base / "results", "v", "low", 0.02)
    out = base / "out"
    assert B.main(["--run-id", "v", "--results-dir", str(base / "results"), "--out", str(out), "--no-figures",
                   "--no-html"]) == 0
    code = out / BC.BUNDLE_DIRNAME
    assert (code / BC.MANIFEST_NAME).is_file()
    (base / "deny.txt").write_text(f"{DENY}\n", encoding="utf-8")

    def check():
        return CC.check_dir(out, denylist_path=base / "deny.txt", rerender=False).errors

    assert not [e for e in check() if e.startswith("code/")]
    shutil.rmtree(code)
    assert any("code bundle is missing" in e for e in check())
    BC.build_bundle(code, [], ROOT)
    victim = code / "cgrpo-repro" / "repro_cgrpo.py"
    victim.write_bytes(victim.read_bytes() + b"# edited\n")
    assert any("repro_cgrpo.py: content differs" in e for e in check())


# --- the Re-run section is tied to the real CLI ------------------------------------------------
def _commands(text: str):
    cmds = []
    for block in re.findall(r"```\n(.*?)```", text, flags=re.S):
        for ln in block.splitlines():
            if ln.startswith(("modal run ", "python cgrpo-repro/repro_cgrpo.py")):
                cmds.append(shlex.split(ln))
    return cmds


def test_rerun_commands_parse_with_the_real_cli_and_pass_its_refusals():
    import cgrpo_protocol as P
    import repro_cgrpo as RC

    section = (C.TEMPLATES_DIR / "E1-README.md.tmpl").read_text(encoding="utf-8").split("## Re-run it", 1)[1]
    section = section.split("\n## ", 1)[0]
    cmds = _commands(section)
    stages = []
    for argv in cmds:
        argv = argv[2:] if argv[:2] == ["modal", "run"] else argv[1:]
        if argv and argv[0] == "--detach":
            argv = argv[1:]
        assert argv[0] == "cgrpo-repro/repro_cgrpo.py", argv
        ns = RC.build_parser().parse_args(argv[1:])  # unknown flag or bad choice -> SystemExit
        run = RC.config_from_args(ns)  # confirm-gpu-cost / run-id / smoke refusals
        stages.append((run.stage, run.run_id))
        if run.stage in P.CONFIRM_STAGES:
            assert ns.confirm_gpu_cost, argv
    names = [s for s, _ in stages]
    for need in ("none", "all", "prefetch", "train-cgrpo", "train-g32", "eval-cgrpo", "eval-g32", "eval-base",
                 "fetch-cgrpo", "fetch-g32", "verdict"):
        assert need in names, need
    # the evaluations share the run id of their training stage
    assert {r for s, r in stages if s in ("train-cgrpo", "eval-cgrpo", "eval-g32", "fetch-cgrpo")} >= {"seed0", "seed1"}
    assert EM not in section


def test_rendered_pages_link_the_code_bundle():
    assert C.LINKS["code_url"].endswith("/tree/main/code") and "pending" not in C.LINKS["code_url"]
    text = (C.TEMPLATES_DIR / "E1-README.md.tmpl").read_text(encoding="utf-8")
    assert "{{links.code_url}}" in text and "## Re-run it" in text and "MANIFEST.sha256" in text
