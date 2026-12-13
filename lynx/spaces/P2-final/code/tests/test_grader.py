"""Vendored DEER grader: patches are consistent and the 20-item fixture never falls back to string equality."""

import json
import shutil
import subprocess
import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GRADER = ROOT / "lynx-repro" / "grader"
PATCHES = ROOT / "lynx-repro" / "patches"

BS = chr(92)


def L(s: str) -> str:
    """'@' stands for a backslash in the fixture below (keeps it readable)."""
    return s.replace("@", BS)


# (prediction, reference, expected math_equal)
FIXTURE = [
    ("@frac{1}{2}", "0.5", True),
    ("@frac{3}{4}", "0.75", True),
    ("18", "18", True),
    ("2x+1", "1+2x", True),
    ("@frac{2}{4}", "@frac{1}{2}", True),
    ("@sqrt{4}", "2", True),
    ("@frac{10}{5}", "2", True),
    ("x^2-1", "(x-1)(x+1)", True),
    ("3@pi", "3@pi", True),
    ("@frac{@sqrt{2}}{2}", "@frac{1}{@sqrt{2}}", True),
    ("2^3", "8", True),
    ("0.25", "@frac{1}{4}", True),
    ("@frac{1}{3}", "@frac{1}{2}", False),
    ("5", "6", False),
    ("x+1", "x+2", False),
    ("@sqrt{2}", "@sqrt{3}", False),
    ("2@pi", "3@pi", False),
    ("@frac{1}{3}", "0.33", False),
    ("x^2", "x^3", False),
    ("7", "@frac{7}{2}", False),
]


def test_fixture_has_20_items_both_polarities():
    assert len(FIXTURE) == 20
    assert {e for *_, e in FIXTURE} == {True, False}


def test_notice_and_license_kept():
    text = (GRADER / "LICENSE-DEER").read_text(encoding="utf-8")
    assert "MIT License" in text and "chenxuYang" in text
    up = json.loads((GRADER / "UPSTREAM.json").read_text(encoding="utf-8"))
    assert up["commit"] == "c9dd19fbffa27f841cfe47502d015b63811b4d1b"


def test_published_patch_drops_exactly_the_two_parsers():
    patch = (PATCHES / "grader-published.patch").read_bytes().decode("utf-8")
    removed = [ln for ln in patch.splitlines() if ln.startswith("-") and not ln.startswith("---")]
    added = [ln for ln in patch.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    assert len(removed) == 1 and len(added) == 1
    assert "parse_latex, parse_expr, latex2sympy" in removed[0]
    assert "[latex2sympy]" in added[0]
    src = (GRADER / "grader.py").read_text(encoding="utf-8")
    assert "for f in [latex2sympy]:" in src and "parse_latex, parse_expr" not in src


@pytest.mark.skipif(shutil.which("git") is None, reason="git not available to reverse-apply patches")
def test_reverse_applying_patches_restores_upstream_hashes(tmp_path):
    work = tmp_path / "grader"
    work.mkdir()
    for name in ("grader.py", "parser.py", "math_normalization.py"):
        shutil.copyfile(GRADER / name, work / name)
    for patch in ("grader-published.patch", "grader-vendoring.patch"):
        subprocess.run(
            ["git", "-c", "core.autocrlf=false", "apply", "-R", "-p1", str(PATCHES / patch)],
            cwd=tmp_path,
            check=True,
            capture_output=True,
        )
    up = json.loads((GRADER / "UPSTREAM.json").read_text(encoding="utf-8"))["files_git_blob_sha1"]
    for name, sha in up.items():
        got = subprocess.run(
            ["git", "hash-object", "--no-filters", str(work / name)], check=True, capture_output=True, text=True
        ).stdout.strip()
        assert got == sha, name


def test_vendored_files_and_patches_are_lf_like_upstream():
    for f in [*GRADER.glob("*.py"), *PATCHES.glob("*.patch")]:
        assert b"\r" not in f.read_bytes(), f"{f.name} has CR bytes (upstream blobs are LF)"
    up = json.loads((GRADER / "UPSTREAM.json").read_text(encoding="utf-8"))
    assert set(up["files_git_blob_sha1"]) == {"grader.py", "parser.py", "math_normalization.py"}


def _have_latex2sympy():
    try:
        import latex2sympy2  # noqa: F401
        import regex  # noqa: F401
        import word2number  # noqa: F401
    except Exception:
        return False
    return True


@pytest.mark.skipif(
    not _have_latex2sympy(),
    reason="latex2sympy2 / antlr4-python3-runtime==4.7.2 not installed locally (Windows install failed); "
    "the Linux images install it and T2 runs this test there",
)
def test_fixture_parses_through_latex2sympy_and_never_uses_string_fallback():
    """Fails closed: every item must parse on BOTH sides to a non-str sympy object, and the verdict must match."""
    from importlib.metadata import version

    assert version("antlr4-python3-runtime") == "4.7.2"

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from grader import math_equal, strip_string
        from latex2sympy2 import latex2sympy

    for pred, ref, expected in FIXTURE:
        p, r = strip_string(L(pred)), strip_string(L(ref))
        for side in (p, r):
            try:
                parsed = latex2sympy(side)
            except Exception as exc:  # parse failure means the grader would fall back to string equality
                pytest.fail(f"string-equality fallback for {side!r}: {exc}")
            assert not isinstance(parsed, str), f"string fallback for {side!r}"
        assert math_equal(p, r, timeout=False) is expected, (pred, ref)


def test_grading_wrapper_modes():
    pytest.importorskip("latex2sympy2")
    import grading as G

    assert G.is_correct("so " + L("@boxed{@frac{1}{2}}"), "0.5")
    assert not G.is_correct("so " + L("@boxed{@frac{1}{2}}"), "0.5", mode="strict")
    assert not G.is_correct("no box 5", "5")  # no last-number fallback
    assert G.gsm8k_gold("blah #### 1,234") == "1234"
    assert G.math_gold("x " + L("@boxed{7}")) == "7"


def test_one_answer_scope_for_cot_and_deer_shaped_rows():
    """A boxed expression inside the thinking part must never be graded, for CoT-shaped and DEER-shaped rows alike."""
    pytest.importorskip("latex2sympy2")
    import grading as G

    think = "try " + L("@boxed{5}") + " hmm, maybe"
    cot_row = think + "\n</think>\n\n" + L("The answer is @boxed{7}.")  # think + inserted text + answer
    deer_row = think + "Wait" + "\n</think>\n\n" + L("@boxed{7}")  # DEER-shaped: history + appended Wait + answer
    for text in (cot_row, deer_row):
        assert G.grade_response(text, "7") == (True, True)
        assert G.grade_response(text, "5") == (False, True)  # the thinking-part box is ignored
    no_answer = think + "\n</think>\n\ncut off"
    assert G.grade_response(no_answer, "5") == (False, False)  # too_long even though thinking has a box
    assert G.has_boxed(no_answer) is False
    assert G.grade_response(L("@boxed{7}"), "7") == (True, True)  # forced-exit text has no </think>
