"""Attempt marker, per-step metrics file and checkpoint directory bookkeeping. Pure Python.

Layout on the Volume (root = /vol in the container):
    attempts/<run_id>.json                 attempt marker
    ledger/<run_id>/<container>.json       GPU-seconds ledger (cgrpo_ledger)
    ckpt/<run_id>/step_000005/...          LoRA + AdamW + thresholds + counters + RNG, then COMPLETE
    runs/<run_id>/metrics.jsonl            one JSON line per training step (source of truth)
    runs/<run_id>/...                      final adapter, results JSON
"""
from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

STATUS_RUNNING = "running"
STATUS_COMPLETE = "complete"
STATUS_PREEMPTED = "INCONCLUSIVE (preempted)"
STATUS_CAP = "CAP_REACHED"
STATUS_FAILED = "FAILED"

DECISION_FRESH = "fresh"
DECISION_RESUME = "resume"
DECISION_PREEMPTED = "inconclusive_preempted"


class RunAlreadyFinished(RuntimeError):
    """The run id already has a terminal marker; use a new --run-id."""


def _atomic_write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
    os.replace(tmp, path)


class AttemptMarker:
    def __init__(self, root: os.PathLike, run_id: str, commit: Optional[Callable[[], None]] = None):
        self.root = Path(root)
        self.run_id = run_id
        self.path = self.root / "attempts" / f"{run_id}.json"
        self._commit = commit

    def read(self) -> Optional[dict]:
        if not self.path.is_file():
            return None
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, obj: dict) -> None:
        _atomic_write_json(self.path, obj)
        if self._commit is not None:
            self._commit()

    def begin(
        self,
        container_id: str,
        resume_enabled: bool,
        has_checkpoint: bool,
        input_id: Optional[str] = None,
    ) -> str:
        """Called once at function entry, before any GPU work. Returns a DECISION_* value."""
        now = time.time()
        marker = self.read()
        entry = {"container": container_id, "input_id": input_id, "started_unix": now}
        if marker is None:
            self._write({"run_id": self.run_id, "status": STATUS_RUNNING, "attempts": [entry]})
            return DECISION_FRESH
        if marker.get("status") != STATUS_RUNNING:
            raise RunAlreadyFinished(
                f"run id {self.run_id!r} already finished with status {marker.get('status')!r}; "
                "use a new --run-id"
            )
        # A marker still 'running' means a previous container died: this is a restart.
        marker["attempts"].append(entry)
        if resume_enabled and has_checkpoint:
            entry["decision"] = DECISION_RESUME
            self._write(marker)
            return DECISION_RESUME
        entry["decision"] = DECISION_PREEMPTED
        marker["status"] = STATUS_PREEMPTED
        self._write(marker)
        return DECISION_PREEMPTED

    def finish(self, status: str, **extra) -> None:
        marker = self.read() or {"run_id": self.run_id, "attempts": []}
        marker["status"] = status
        marker["finished_unix"] = time.time()
        marker.update(extra)
        self._write(marker)

    def n_attempts(self) -> int:
        m = self.read()
        return len(m["attempts"]) if m else 0


# ---------------------------------------------------------------------------------------
# metrics.jsonl
# ---------------------------------------------------------------------------------------
def append_metric(path: os.PathLike, rec: dict) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


def read_metrics(path: os.PathLike) -> List[dict]:
    p = Path(path)
    if not p.is_file():
        return []
    out = []
    with open(p, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    for i, line in enumerate(lines):
        try:
            out.append(json.loads(line))
        except ValueError:
            if i == len(lines) - 1:
                break  # truncated trailing line left by a kill or background commit
            raise
    return out


def truncate_metrics(path: os.PathLike, keep_through_step: int) -> int:
    """Drop lines for steps after the resumed checkpoint (a restart re-logs them). Returns kept count."""
    recs = [r for r in read_metrics(path) if int(r["step"]) <= keep_through_step]
    p = Path(path)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    os.replace(tmp, p)
    return len(recs)


# ---------------------------------------------------------------------------------------
# checkpoint directories
# ---------------------------------------------------------------------------------------
def ckpt_root(root: os.PathLike, run_id: str) -> Path:
    return Path(root) / "ckpt" / run_id


def ckpt_dir(root: os.PathLike, run_id: str, step: int) -> Path:
    return ckpt_root(root, run_id) / f"step_{step:06d}"


def mark_complete(d: Path) -> None:
    (d / "COMPLETE").write_text("ok\n", encoding="utf-8")


def latest_complete_checkpoint(root: os.PathLike, run_id: str) -> Optional[Tuple[int, Path]]:
    base = ckpt_root(root, run_id)
    if not base.is_dir():
        return None
    best: Optional[Tuple[int, Path]] = None
    for d in base.iterdir():
        if d.is_dir() and d.name.startswith("step_") and (d / "COMPLETE").is_file():
            step = int(d.name.split("_", 1)[1])
            if best is None or step > best[0]:
                best = (step, d)
    return best


def prune_checkpoints(root: os.PathLike, run_id: str, keep: int = 2) -> List[int]:
    """Keep the newest `keep` complete checkpoints; remove the rest and any incomplete dirs."""
    base = ckpt_root(root, run_id)
    if not base.is_dir():
        return []
    complete: Dict[int, Path] = {}
    removed: List[int] = []
    for d in sorted(base.iterdir()):
        if not (d.is_dir() and d.name.startswith("step_")):
            continue
        step = int(d.name.split("_", 1)[1])
        if (d / "COMPLETE").is_file():
            complete[step] = d
        else:
            shutil.rmtree(d, ignore_errors=True)
    for step in sorted(complete)[:-keep] if keep > 0 else sorted(complete):
        shutil.rmtree(complete[step], ignore_errors=True)
        removed.append(step)
    return removed


def write_json(path: os.PathLike, obj: dict) -> None:
    _atomic_write_json(Path(path), obj)
