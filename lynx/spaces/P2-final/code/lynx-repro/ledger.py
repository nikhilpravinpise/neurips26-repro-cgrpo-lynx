"""GPU-seconds ledger arithmetic (pure). The runner persists `Ledger.to_dict()` on a Modal Volume.

Cost model (PLAN s7): the A100-80GB cap rate of $2.69/h plus Modal's CPU and memory metering.
CPU and memory unit prices are our conservative constants (ours); the gates compare
`modal billing report` against this ledger and re-set caps if the gap exceeds $2.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

A100_80GB_USD_PER_H = 2.69
CPU_USD_PER_CORE_S = 0.0000131
MEM_USD_PER_GIB_S = 0.00000222


class CapExceeded(RuntimeError):  # noqa: N818 - public name used by the runner
    """Raised when the recorded spend reaches the cap."""


class TooManyAttempts(RuntimeError):
    """Raised when a run id has used all its attempts."""


@dataclass(frozen=True)
class Resources:
    gpu_usd_per_h: float = A100_80GB_USD_PER_H
    cpu_cores: float = 0.0
    mem_gib: float = 0.0

    def usd_per_second(self) -> float:
        return self.gpu_usd_per_h / 3600.0 + self.cpu_cores * CPU_USD_PER_CORE_S + self.mem_gib * MEM_USD_PER_GIB_S


GPU_STAGE = Resources(A100_80GB_USD_PER_H, cpu_cores=4.0, mem_gib=32.0)
CPU_STAGE = Resources(0.0, cpu_cores=4.0, mem_gib=16.0)


def cost_usd(seconds: float, res: Resources) -> float:
    if seconds < 0:
        raise ValueError("seconds must be >= 0")
    return seconds * res.usd_per_second()


def seconds_affordable(remaining_usd: float, res: Resources) -> float:
    """Whole seconds that fit in the remaining budget (0 when nothing remains)."""
    if remaining_usd <= 0:
        return 0.0
    return float(int(remaining_usd / res.usd_per_second()))


STATIC_TIMEOUT_S = 24 * 3600  # Modal's maximum function timeout; the dynamic backstop below only ever lowers it
TIMEOUT_MARGIN_S = 600


def timeout_for_cap(cap_usd: float, static_s: float, margin_s: float = TIMEOUT_MARGIN_S, *, res: Resources = GPU_STAGE) -> int:
    """Wall-clock backstop for one Modal call: the time the cap buys at the all-in rate, plus a margin, never above `static_s`.

    The in-container Budget stops work at the cap; this timeout bounds spend even if that code hangs or never runs.
    Worst-case overshoot is `margin_s` of billing (about $0.52 at 600 s on the GPU stage)."""
    if not cap_usd > 0:
        raise ValueError(f"cap must be positive, got {cap_usd}")
    return int(min(static_s, cap_usd / res.usd_per_second() + margin_s))


def per_call_cap(remaining_usd: float, calls_in_parallel: int = 1) -> float:
    """Share of the remaining budget one call may spend when `calls_in_parallel` calls run at once (sharded map)."""
    if calls_in_parallel < 1:
        raise ValueError("calls_in_parallel must be >= 1")
    return remaining_usd / calls_in_parallel


@dataclass
class Ledger:
    run_id: str
    cap_usd: float
    entries: list[dict[str, Any]] = field(default_factory=list)
    attempts: list[dict[str, Any]] = field(default_factory=list)

    @property
    def spent_usd(self) -> float:
        return sum(e["usd"] for e in self.entries)

    @property
    def spent_gpu_seconds(self) -> float:
        return sum(e["seconds"] for e in self.entries if e["gpu"])

    @property
    def remaining_usd(self) -> float:
        return self.cap_usd - self.spent_usd

    def can_afford(self, seconds: float, res: Resources) -> bool:
        return cost_usd(seconds, res) <= self.remaining_usd + 1e-12

    def charge(self, stage: str, seconds: float, res: Resources, attempt: int) -> float:
        usd = cost_usd(seconds, res)
        self.entries.append(
            {"stage": stage, "seconds": float(seconds), "usd": usd, "gpu": res.gpu_usd_per_h > 0,
             "attempt": attempt}
        )  # fmt: skip
        return usd

    def assert_under_cap(self) -> None:
        if self.spent_usd >= self.cap_usd:
            raise CapExceeded(f"run {self.run_id}: spent ${self.spent_usd:.2f} >= cap ${self.cap_usd:.2f}")

    def start_attempt(self, max_attempts: int, now_iso: str) -> int:
        """Attempt marker. Returns the attempt number (1-based); the cap is shared across attempts."""
        if len(self.attempts) >= max_attempts:
            raise TooManyAttempts(f"run {self.run_id} already used {len(self.attempts)} attempts")
        self.assert_under_cap()
        n = len(self.attempts) + 1
        self.attempts.append({"attempt": n, "started": now_iso, "finished": None})
        return n

    def finish_attempt(self, attempt: int, now_iso: str, status: str) -> None:
        self.attempts[attempt - 1].update(finished=now_iso, status=status)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "cap_usd": self.cap_usd,
            "entries": self.entries,
            "attempts": self.attempts,
            "spent_usd": self.spent_usd,
            "remaining_usd": self.remaining_usd,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Ledger:
        return cls(d["run_id"], float(d["cap_usd"]), list(d.get("entries", [])), list(d.get("attempts", [])))

    def dumps(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)

    @classmethod
    def loads(cls, text: str) -> Ledger:
        return cls.from_dict(json.loads(text))
