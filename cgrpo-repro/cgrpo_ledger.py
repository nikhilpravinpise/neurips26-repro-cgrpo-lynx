"""GPU-seconds ledger and cost arithmetic (PLAN s3.1). Pure Python, no Modal.

Every container writes `ledger/<run_id>/<container>.json` on the Volume. The run total is the
sum of all container files, so a preempted container's spend still counts after a restart.
`commit` (Volume.commit) is injected so tests can run without Modal.

Rates are the plan's CAP rates, not Modal's live rates: H100 $4.29/h, cpu $0.0473/core-h,
memory $0.008/GiB-h, with the pinned cpu=4 and memory=32 GiB.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Callable, Dict, Optional

GPU_USD_PER_H = 4.29
CPU_USD_PER_CORE_H = 0.0473
MEM_USD_PER_GIB_H = 0.008
CPU_CORES = 4
MEMORY_GIB = 32


def rate_usd_per_hour() -> float:
    return GPU_USD_PER_H + CPU_CORES * CPU_USD_PER_CORE_H + MEMORY_GIB * MEM_USD_PER_GIB_H


def rate_usd_per_second() -> float:
    return rate_usd_per_hour() / 3600.0


TIMEOUT_MARGIN_S = 600  # container start + model load before the ledger's first tick


def timeout_for_cap(cap_usd: float, static_timeout_s: int, margin_s: int = TIMEOUT_MARGIN_S) -> int:
    """Per-attempt Modal timeout that backstops the ledger: wall time the cap buys at the all-in
    rate, plus a start-up margin, never above the function's static timeout. If the in-container
    ledger fails, Modal still stops the attempt at most ~margin_s of billing past the cap."""
    if not cap_usd > 0:
        raise ValueError("cap_usd must be > 0")
    return int(min(static_timeout_s, cap_usd / rate_usd_per_second() + margin_s))


def cost_breakdown(seconds: float) -> Dict[str, float]:
    h = max(seconds, 0.0) / 3600.0
    gpu = h * GPU_USD_PER_H
    cpu = h * CPU_CORES * CPU_USD_PER_CORE_H
    mem = h * MEMORY_GIB * MEM_USD_PER_GIB_H
    return {"gpu_usd": gpu, "cpu_usd": cpu, "mem_usd": mem, "total_usd": gpu + cpu + mem}


def cost_usd(seconds: float) -> float:
    return cost_breakdown(seconds)["total_usd"]


def seconds_for_cost(usd: float) -> float:
    return usd / rate_usd_per_second()


class CapReached(Exception):
    """The run's summed ledger reached its cap; the arm must stop now."""

    def __init__(self, total_usd: float, cap_usd: float, where: str = ""):
        super().__init__(f"ledger cap reached: ${total_usd:.4f} >= ${cap_usd:.2f} {where}".strip())
        self.total_usd = total_usd
        self.cap_usd = cap_usd
        self.where = where


def _atomic_write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
    os.replace(tmp, path)


def sum_ledger_dir(ledger_dir: Path) -> float:
    """Sum cost_usd over every container file in a run's ledger directory."""
    total = 0.0
    if not ledger_dir.is_dir():
        return total
    for p in sorted(ledger_dir.glob("*.json")):
        try:
            with open(p, "r", encoding="utf-8") as f:
                total += float(json.load(f)["cost_usd"])
        except (OSError, ValueError, KeyError):
            continue
    return total


class Ledger:
    """Per-container ledger. Wall-clock is billed from construction (function entry)."""

    def __init__(
        self,
        root: os.PathLike,
        run_id: str,
        cap_usd: float,
        container_id: Optional[str] = None,
        commit: Optional[Callable[[], None]] = None,
        clock: Callable[[], float] = time.monotonic,
        wall: Callable[[], float] = time.time,
    ):
        self.root = Path(root)
        self.run_id = run_id
        self.cap_usd = float(cap_usd)
        self.container_id = container_id or uuid.uuid4().hex
        self._commit = commit
        self._clock = clock
        self._wall = wall
        self._t0 = clock()
        self._started_unix = wall()
        self.dir = self.root / "ledger" / run_id
        self.path = self.dir / f"{self.container_id}.json"

    def elapsed_s(self) -> float:
        return self._clock() - self._t0

    def own_cost_usd(self) -> float:
        return cost_usd(self.elapsed_s())

    def total_usd(self) -> float:
        """Sum of all OTHER containers' files plus this container's live cost."""
        other = 0.0
        if self.dir.is_dir():
            for p in sorted(self.dir.glob("*.json")):
                if p.name == self.path.name:
                    continue
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        other += float(json.load(f)["cost_usd"])
                except (OSError, ValueError, KeyError):
                    continue
        return other + self.own_cost_usd()

    def record(self, step: Optional[int] = None, phase: str = "") -> float:
        """Write this container's file, commit the Volume, return the run total."""
        el = self.elapsed_s()
        _atomic_write_json(
            self.path,
            {
                "run_id": self.run_id,
                "container": self.container_id,
                "started_unix": self._started_unix,
                "updated_unix": self._wall(),
                "elapsed_s": el,
                "cost_usd": cost_usd(el),
                "rate_usd_per_s": rate_usd_per_second(),
                "step": step,
                "phase": phase,
            },
        )
        if self._commit is not None:
            self._commit()
        return self.total_usd()

    def check_cap(self, projected_usd: float = 0.0, where: str = "") -> float:
        """Raise CapReached if total + projected has reached the cap. Returns the run total."""
        total = self.total_usd()
        if total + projected_usd >= self.cap_usd:
            raise CapReached(total + projected_usd, self.cap_usd, where)
        return total

    def step_done(self, step: int, phase: str = "step") -> float:
        """Per-step hook: record + commit, then stop if the cap is reached (overshoot <= one step)."""
        total = self.record(step=step, phase=phase)
        if total >= self.cap_usd:
            raise CapReached(total, self.cap_usd, f"after step {step}")
        return total
