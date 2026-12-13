"""Grading used for labels and for all three systems (`zst` grader, PLAN s3.2).

pred = content of the LAST `\\boxed{...}` of the saved text (no last-number fallback);
equivalence = DEER's math_equal (vendored, patched) after DEER's strip_string.
`strict` is a $0 ablation grader: string equality after strip_string.
"""

from __future__ import annotations

import re

from cues import last_boxed


def _grader():
    # imported lazily: the vendored grader needs sympy + latex2sympy2 + antlr4==4.7.2
    from grader import math_equal, strip_string

    return math_equal, strip_string


def gsm8k_gold(answer_field: str) -> str:
    """GSM8K gold = text after the final '####', thousands separators removed."""
    tail = answer_field.split("####")[-1].strip()
    return tail.replace(",", "")


def math_gold(solution: str) -> str | None:
    """MATH gold = last \\boxed{} of the reference solution."""
    return last_boxed(solution)


def answer_scope(text: str) -> str:
    """The text a system's answer is read from, the SAME for CoT, DEER and forced exits: everything after the
    last `</think>` (the final answer part); the whole text if there is no `</think>`. Boxed expressions inside
    the thinking part never count."""
    return text.rsplit("</think>", 1)[1] if "</think>" in text else text


def has_boxed(text: str) -> bool:
    return last_boxed(answer_scope(text)) is not None


def grade_response(text: str, gold: str, *, mode: str = "deer", timeout: bool = False) -> tuple[bool, bool]:
    """(correct, has_boxed) for a saved full response (thinking + inserted </think> + answer) under one scope rule."""
    scoped = answer_scope(text)
    return is_correct(scoped, gold, mode=mode, timeout=timeout), last_boxed(scoped) is not None


def is_correct(text: str, gold: str, *, mode: str = "deer", timeout: bool = False) -> bool:
    """mode 'deer' = vendored grader; 'strict' = string equality after strip_string.
    `timeout=True` (DEER default, multiprocessing) is used on the Linux images; tests use False."""
    pred = last_boxed(text)
    if pred is None or gold is None:
        return False
    math_equal, strip_string = _grader()
    p, g = strip_string(pred), strip_string(gold)
    if mode == "strict":
        return re.sub(r"\s+", "", p) == re.sub(r"\s+", "", g)
    try:
        return bool(math_equal(p, g, timeout=timeout))
    except Exception:
        return False
