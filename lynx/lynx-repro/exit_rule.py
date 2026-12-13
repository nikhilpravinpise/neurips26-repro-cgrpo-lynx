"""Conformal exit rule (pure, no numpy needed). PLAN s3.2 pinned reading (ours).

With m0 incorrect calibration cues and confidence c, let k = ceil((m0 + 1) * c). The exit
threshold is the k-th smallest incorrect-cue logit; exit at a cue iff its probe logit is
strictly greater than the threshold. If k > m0 the threshold is +inf (never exit).

Under exchangeability of a new incorrect cue with the calibration incorrect cues, the number of
calibration logits that are >= the new logit is uniform, so P(exit | incorrect cue) <= 1 - c.
Ties can only remove exits (strict inequality).
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from fractions import Fraction

INF = math.inf


def as_fraction(c: float | str | Fraction) -> Fraction:
    """Exact rational for a confidence level; floats go through their shortest repr (0.97 -> 97/100)."""
    frac = c if isinstance(c, Fraction) else Fraction(str(c))
    if not (0 < frac < 1):
        raise ValueError(f"confidence level c must be in (0, 1), got {c!r}")
    return frac


def exit_k(m0: int, c: float | str | Fraction) -> int:
    """k = ceil((m0 + 1) * c), in exact integer arithmetic."""
    if m0 < 0:
        raise ValueError("m0 must be >= 0")
    frac = as_fraction(c)
    num, den = frac.numerator, frac.denominator
    return -((-(m0 + 1) * num) // den)


def threshold(incorrect_logits: Iterable[float], c: float | str | Fraction) -> float:
    """The k-th smallest incorrect-cue logit, or +inf when k > m0 (including m0 == 0)."""
    ordered = sorted(float(x) for x in incorrect_logits)
    m0 = len(ordered)
    k = exit_k(m0, c)
    if k > m0:
        return INF
    return ordered[k - 1]


def should_exit(logit: float, thr: float) -> bool:
    """Strict: exit iff logit > threshold. +inf threshold never exits."""
    return logit > thr


def first_exit_event(logits: Sequence[float], thr: float) -> int | None:
    """Index of the first event (cue order) whose logit exceeds the threshold, else None."""
    for i, v in enumerate(logits):
        if should_exit(float(v), thr):
            return i
    return None


def thresholds_for_grid(incorrect_logits: Iterable[float], grid: Iterable[float]) -> dict[float, float]:
    ordered = sorted(float(x) for x in incorrect_logits)
    return {float(c): threshold(ordered, c) for c in grid}
