"""tools/p2_env.py: the exact-environment lockfiles are tied to what the Modal images install. $0, offline.

Imports tools/, so it is not part of the public code bundle."""

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import p2_env as E  # noqa: E402

PINS = "# header\nalpha==1.0\nBeta_Pkg==2.1\n    # via alpha\n"
LOCK = """version = 1
[[package]]
name = "demo-env"
version = "0.0.0"
source = { virtual = "." }
dependencies = [{ name = "alpha" }, { name = "beta-pkg" }]

[[package]]
name = "alpha"
version = "1.0"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "pypyonly", marker = "implementation_name == 'pypy'" }]
sdist = { url = "u", hash = "sha256:aa" }

[[package]]
name = "beta-pkg"
version = "2.1"
source = { registry = "https://pypi.org/simple" }
wheels = [{ url = "u", hash = "sha256:bb" }]

[[package]]
name = "pypyonly"
version = "9"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "u" }
"""
PYPROJECT = E.render_pyproject("demo-env", PINS)


def test_parse_pins_normalises_names_and_ignores_comments():
    assert E.parse_pins(PINS) == {"alpha": "1.0", "beta-pkg": "2.1"}


def test_pyproject_lists_exactly_the_pins():
    assert '"alpha==1.0"' in PYPROJECT and '"Beta_Pkg==2.1"' in PYPROJECT
    assert 'requires-python = "==3.11.*"' in PYPROJECT and "platform_python_implementation == 'CPython'" in PYPROJECT


def test_matching_lock_passes_and_pypy_only_extras_are_ignored():
    assert E.verify_lock(LOCK, PYPROJECT, PINS, "demo-env") == []


def test_version_drift_extra_missing_and_unhashed_packages_fail():
    assert any(
        "alpha: lock has 1.0, the Modal lockfile pins 1.1" in p
        for p in E.verify_lock(LOCK, PYPROJECT, PINS.replace("1.0", "1.1"), "demo-env")
    )
    assert any("pinned gamma==3 is not in the lock" in p for p in E.verify_lock(LOCK, PYPROJECT, PINS + "gamma==3\n", "demo-env"))
    assert any(
        "the lock needs beta-pkg==2.1, which the Modal lockfile does not install" in p
        for p in E.verify_lock(LOCK, PYPROJECT, "alpha==1.0\n", "demo-env")
    )
    assert any(
        "beta-pkg: no sha256 hash" in p
        for p in E.verify_lock(LOCK.replace('hash = "sha256:bb"', 'hash = "x"'), PYPROJECT, PINS, "demo-env")
    )
    assert any(
        "pyproject dependencies differ" in p
        for p in E.verify_lock(LOCK, PYPROJECT.replace("alpha==1.0", "alpha==1.5"), PINS, "demo-env")
    )
    assert E.verify_lock("not toml [", PYPROJECT, PINS, "demo-env")[0].startswith("cannot read")


def test_a_package_reachable_only_through_a_normal_edge_counts():
    lock = LOCK.replace("marker = \"implementation_name == 'pypy'\"", "marker = \"python_version >= '3.8'\"")
    assert any("needs pypyonly==9" in p for p in E.verify_lock(lock, PYPROJECT, PINS, "demo-env"))


needs_sources = pytest.mark.skipif(not (E.ENV_DIR / "lynx" / "uv.lock").is_file(), reason="env/ lock sources not generated")


@needs_sources
def test_committed_lock_sources_match_the_modal_lockfiles(tmp_path):
    E.copy_into_space(tmp_path)
    assert E.verify_space(tmp_path, E.REQ_DIR) == []
    # the DEER image keeps the antlr override and the pyarrow cap of its lockfile
    deer = E.parse_pins((E.REQ_DIR / "deer.lock.txt").read_text(encoding="utf-8"))
    assert deer["antlr4-python3-runtime"] == "4.7.2" and deer["numpy"].startswith("1.")


@needs_sources
def test_space_layout_and_missing_pieces(tmp_path):
    done = E.copy_into_space(tmp_path)
    assert done == ["pyproject.toml", "uv.lock", "deer-env/pyproject.toml", "deer-env/uv.lock"]
    shutil.rmtree(tmp_path / "deer-env")
    assert any("deer-env/uv.lock (deer image): missing" in p for p in E.verify_space(tmp_path, E.REQ_DIR))


@needs_sources
def test_lock_files_hold_no_local_path():
    for key in E.ENVS:
        text = (E.ENV_DIR / key / "uv.lock").read_text(encoding="utf-8")
        assert chr(92) not in text.replace("\\n", "")  # no Windows path
        assert "/Users/" not in text and "/home/" not in text
