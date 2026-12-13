"""What-if recompute of the conformal stopping rule over the saved EVALUATION samples (no model call).

The visitor sets the conformal miscoverage alpha. The quantile qhat for every k in the grid is then recalibrated at
that alpha from the APS nonconformity scores of the saved eval samples (the final C-GRPO policy, 32 samples per item,
T=1.0) against the gold answers, and the training stopping rule is rerun on the current item with those qhats.

This is a faithful, numpy-free port of the upstream functions the reproduction uses
(`cgrpo-repro/upstream/conformal.py`: `answer_freqs`, `_empirical_probs`, `score_true_answer`, `conformal_quantile`,
`conformal_set_from_freqs`, `calibrate_qhats`, and the rule in `cgrpo_loops.train_arm` + `train.choose_k_and_sets`).
`tests/test_whatif.py` checks it against the upstream module on a fixture and against the saved replay budgets.

What it is not: the training rollouts (T=0.7), where conformal stopping really happened, are not replayed, and the run's
own qhats came from a separate calibration split during training. Nothing here is a verdict number.
"""
from __future__ import annotations

import bisect
import math
import random
from collections import Counter
from typing import Any, Dict, List, Sequence, Tuple

SEED = 0  # upstream pins set_conformal_seed(0): the APS randomisation (tie order, U) is reproducible


def answer_freqs(answers: Sequence[str]) -> Counter:
    """Count non-empty answers (upstream `answer_freqs`)."""
    return Counter([a for a in answers if a != ""])


def _empirical_probs(freqs: Counter, k: int, rng: random.Random) -> List[Tuple[str, float]]:
    """(answer, freq / k) sorted by decreasing probability, ties broken uniformly at random (upstream)."""
    if k <= 0:
        return []
    probs = [(ans, count / k) for ans, count in freqs.items()]
    probs.sort(key=lambda x: (-x[1], rng.random()))
    return probs


def score_true_answer(true_answer: str, freqs: Counter, k: int, rng: random.Random) -> float:
    """APS nonconformity score: cumulative probability up to the true answer plus U * its own mass (upstream)."""
    if true_answer == "" or k <= 0:
        return 1.0
    probs = _empirical_probs(freqs, k, rng)
    true_prob = 0.0
    for ans, p in probs:
        if ans == true_answer:
            true_prob = p
            break
    if true_prob == 0.0:
        return 1.0
    cum_prob = 0.0
    for ans, p in probs:
        if ans == true_answer:
            break
        cum_prob += p
    u = rng.random()
    return min(cum_prob + u * true_prob, 1.0)


def conformal_quantile(scores: Sequence[float], alpha: float) -> float:
    """Split-conformal quantile with the finite-sample correction: the ceil((n+1)(1-alpha))-th smallest of n scores.

    `scores` need not be sorted. Upstream returns 1.0 for no scores and clamps the rank to 1..n.
    """
    n = len(scores)
    if n == 0:
        return 1.0
    rank = min(max(int(math.ceil((n + 1) * (1.0 - alpha))), 1), n)
    return float(sorted(scores)[rank - 1])


def conformal_set_size(freqs: Counter, k: int, qhat: float) -> int:
    """Size of the APS prediction set: answers in decreasing probability until the cumulative mass reaches qhat.

    Upstream breaks ties at random; the size does not depend on that order (tied answers have equal mass), so no
    random draw is needed here.
    """
    if k <= 0 or not freqs:
        return 0
    cum, size = 0.0, 0
    for _ans, p in sorted(((a, c / k) for a, c in freqs.items()), key=lambda x: -x[1]):
        size += 1
        cum += p
        if cum >= qhat:
            break
    return size


def stop_rule(answers: Sequence[str], qhats: Dict[int, float], k_values: Sequence[int]) -> Dict[str, Any]:
    """The training stopping rule (same as build_replay.stop_rule): sample 2; if the k=2 set is a single answer stop
    there, else generate all k_max and use the smallest k in the grid whose set over the first k answers is a single
    answer, else k_max."""
    ks = sorted(int(k) for k in k_values)
    k_max = max(ks)
    if len(answers) < k_max:
        raise ValueError(f"the stopping rule needs {k_max} samples, got {len(answers)}")
    k_generated = 2 if conformal_set_size(answer_freqs(answers[:2]), 2, qhats[2]) == 1 else k_max
    avail = list(answers[:k_generated])
    trace: List[Dict[str, Any]] = []
    k_consumed = k_max
    for k in ks:
        if k > len(avail):
            break
        freqs = answer_freqs(avail[:k])
        size = conformal_set_size(freqs, k, qhats[k])
        stop = size == 1
        trace.append({"k": k, "qhat": qhats[k], "distinct": len(freqs), "set_size": size, "stop": stop})
        if stop:
            k_consumed = k
            break
    return {"k_generated": k_generated, "k_consumed": k_consumed, "trace": trace}


class Calibration:
    """APS scores of the saved eval samples, per k, computed once (scores do not depend on alpha).

    Order of the random draws matches upstream `calibrate_qhats`: k outer, items inner, one RNG seeded with 0.
    """

    def __init__(self, golds: Sequence[str], samples: Sequence[Sequence[str]], k_values: Sequence[int]):
        self.k_values = sorted(int(k) for k in k_values)
        self.n = len(golds)
        rng = random.Random(SEED)
        self.scores: Dict[int, List[float]] = {}
        for k in self.k_values:
            self.scores[k] = [score_true_answer(g, answer_freqs(s[:k]), k, rng) for g, s in zip(golds, samples)]
        self.sorted_scores = {k: sorted(v) for k, v in self.scores.items()}

    def qhats(self, alpha: float, exclude: int | None = None) -> Dict[int, float]:
        """qhat per k at miscoverage alpha, from all items or from all items except `exclude` (leave one out)."""
        out: Dict[int, float] = {}
        for k in self.k_values:
            ordered = self.sorted_scores[k]
            if exclude is not None:
                j = bisect.bisect_left(ordered, self.scores[k][exclude])
                ordered = ordered[:j] + ordered[j + 1:]
            out[k] = conformal_quantile(ordered, alpha)
        return out


def parse_alpha(value: Any) -> float:
    """The visitor's alpha as a float strictly between 0 and 1, else a ValueError with a plain message."""
    try:
        alpha = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("alpha must be a number strictly between 0 and 1, for example 0.065") from exc
    if not math.isfinite(alpha) or not 0.0 < alpha < 1.0:
        raise ValueError(f"alpha must be strictly between 0 and 1, got {value}")
    return alpha


def whatif(cal: Calibration, samples: Sequence[Sequence[str]], i: int, alpha: float) -> Dict[str, Any]:
    """Stopping rule on item i with qhats recalibrated at alpha on the other items, plus the stop-k counts over every
    saved eval item (each leave-one-out)."""
    k_max = max(cal.k_values)
    q_i = cal.qhats(alpha, exclude=i)
    here = stop_rule(samples[i], q_i, cal.k_values)
    counts = {k: 0 for k in cal.k_values}
    for j in range(cal.n):
        counts[stop_rule(samples[j], cal.qhats(alpha, exclude=j), cal.k_values)["k_consumed"]] += 1
    here["qhats"] = q_i
    here["k_max"] = k_max
    here["stopped"] = bool(here["trace"]) and here["trace"][-1]["stop"]
    here["counts"] = counts
    here["n_items"] = cal.n
    return here
