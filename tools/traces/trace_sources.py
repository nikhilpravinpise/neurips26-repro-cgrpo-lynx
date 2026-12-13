"""Where Claude Code transcripts live: shared by export_traces.py and verify.py (no other deps)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

DEFAULT_SRC_NAMES = (
    "C--Dev-NeuripsXMLIntern",
    "C--Dev-NeuripsXMLIntern--claude-worktrees-hackathon-research",
)


# Subagents left out of the export: independent privacy audits of the export itself. Their output
# quotes masked identifier fragments and test strings by design, so they are not published.
EXCLUDED_AGENT_IDS = frozenset({"a6a5be8a0fa8e9453"})


def default_sources() -> list[Path]:
    root = Path.home() / ".claude" / "projects"
    return [root / n for n in DEFAULT_SRC_NAMES]


def find_sources(src_dirs: list[Path]) -> Iterator[tuple[Path, str, str, str | None]]:
    """Yield (file, session_id, role, agent_id); only main ``*.jsonl`` and ``agent-*.jsonl``.

    ``subagents/model-calls`` (raw API requests, including system prompts) is never read.
    """
    for d in src_dirs:
        if not d.is_dir():
            continue
        session_ids = sorted({p.stem for p in d.glob("*.jsonl")} | {p.name for p in d.iterdir() if p.is_dir()})
        for sid in session_ids:
            main = d / f"{sid}.jsonl"
            if main.is_file():
                yield main, sid, "main", None
            for sub in sorted((d / sid / "subagents").glob("agent-*.jsonl")):
                agent_id = sub.stem.removeprefix("agent-")
                if agent_id in EXCLUDED_AGENT_IDS:
                    continue
                yield sub, sid, "subagent", agent_id


def raw_sources(src_dirs: list[Path], clean: Callable[[str], str] = str) -> Iterator[tuple[Path, str]]:
    """Yield (source file, relative output path) for raw mode.

    The layout mirrors Claude Code's own: ``<project>/<session>.jsonl`` and
    ``<project>/<session>/subagents/agent-<id>.jsonl``. ``clean`` is applied to every path part.
    """
    for d in src_dirs:
        project = clean(d.name)
        for path, sid, role, agent_id in find_sources([d]):
            sid = clean(sid)
            if role == "main":
                yield path, f"{project}/{sid}.jsonl"
            else:
                yield path, f"{project}/{sid}/subagents/agent-{clean(agent_id or '')}.jsonl"
