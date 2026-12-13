"""Export Claude Code session transcripts and run logs to a clean, scrubbed trace dataset (T8).

Pipeline (everything is written under the gitignored ``staging/`` directory only):

1. read Claude Code JSONL transcripts (main sessions and ``subagents/agent-*.jsonl``) and
   ``logs/*.log`` read-only, convert them to the flat schema documented in the dataset card
   into ``staging/raw`` (unscrubbed, transient);
2. scrub every file with ``scrub.py`` into ``--out`` (default ``staging/traces``), which also
   writes ``MANIFEST.csv`` and ``REDACTIONS.md``;
3. delete ``staging/raw`` (use ``--keep-raw`` to keep it for debugging).

``--raw`` instead copies the native session files line by line with only redactions applied (see
``export_raw``); nothing is flattened, truncated or summarised, and no unscrubbed copy is written.

Run ``verify.py`` afterwards (``verify.py --raw`` for a raw export); it fails if anything sensitive remains or if a file outside
staging changed. Only aggregate counts are printed, never trace content.

Usage::

    python tools/traces/export_traces.py --out staging/traces
    python tools/traces/export_traces.py --raw --out staging/traces-raw
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import scrub
import verify
from trace_sources import DEFAULT_SRC_NAMES, default_sources, find_sources, raw_sources

__all__ = ["DEFAULT_SRC_NAMES", "default_sources", "find_sources", "raw_sources"]

REPO_ROOT = scrub.REPO_ROOT
STAGING_ROOT = scrub.STAGING_ROOT

# Per-file snapshot of the source at export time (verify.py compares against exactly these lines).
RAW_EXTRA_COLUMNS = ("source_lines", "source_mtime")
TITLE_DEFAULT = "Claude Code agent traces: NeurIPS 2026 reproduction"
RAW_TITLE_DEFAULT = "Raw Claude Code agent traces: NeurIPS 2026 reproduction"
RESULT_MAX_DEFAULT = 4000
INPUT_VALUE_MAX = 500
INPUT_TOTAL_MAX = 2000

SCHEMA = (
    "session_id",
    "agent_id",
    "agent_role",
    "agent_type",
    "seq",
    "timestamp",
    "model",
    "role",
    "kind",
    "text",
    "tool_name",
    "tool_use_id",
    "tool_input",
    "tool_result",
    "tool_result_chars",
    "truncated",
    "is_error",
)

_REMINDER_RE = re.compile(r"<system-reminder>[\s\S]*?</system-reminder>\s*")
_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
_TOOL_RESULT_TYPES = {"tool_result"}


def truncate(text: str, limit: int) -> tuple[str, bool]:
    """Cut ``text`` to about ``limit`` chars at a whitespace boundary and mark the cut.

    Cutting at whitespace keeps secrets whole, so the scrubber still recognises them.
    """
    if len(text) <= limit:
        return text, False
    cut = text[:limit]
    ws = max(cut.rfind(" "), cut.rfind("\n"), cut.rfind("\t"))
    if ws > 0:
        cut = cut[:ws]
    return f"{cut}\n[TRUNCATED {len(text) - len(cut)} chars]", True


def summarize_input(value) -> str:
    """Compact JSON of a tool input with long strings truncated (a summary, not the payload)."""

    def shrink(v):
        if isinstance(v, str):
            return truncate(v, INPUT_VALUE_MAX)[0]
        if isinstance(v, list):
            return [shrink(x) for x in v[:20]]
        if isinstance(v, dict):
            return {k: shrink(x) for k, x in v.items()}
        return v

    s = json.dumps(shrink(value), ensure_ascii=False, sort_keys=True)
    return truncate(s, INPUT_TOTAL_MAX)[0]


def extract_text(content, stats: Counter) -> str:
    """Visible text of a tool result or message content; images become ``[IMAGE]``."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(t for t in (extract_text(c, stats) for c in content) if t)
    if isinstance(content, dict):
        t = content.get("type")
        if t == "image":
            stats["images replaced"] += 1
            return "[IMAGE]"
        if isinstance(content.get("text"), str):
            return content["text"]
        if "content" in content:
            return extract_text(content["content"], stats)
        stats["opaque result blocks omitted"] += 1
        return f"[{t or 'block'} omitted]"
    return str(content)


def strip_reminders(text: str, stats: Counter) -> str:
    out, n = _REMINDER_RE.subn("", text)
    stats["system-reminder spans stripped"] += n
    return out.strip()


def convert_file(
    path: Path,
    session_id: str,
    role: str,
    agent_id: str | None,
    result_max: int,
    stats: Counter,
) -> Iterator[dict]:
    """Yield schema rows for one transcript file (whitelist: nothing is passed through)."""
    seq = 0
    tools: dict[str, str] = {}
    agent_type: str | None = None
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                stats["unparseable lines dropped"] += 1
                continue
            rtype = rec.get("type")
            if rtype not in ("user", "assistant"):
                stats[f"records dropped: {rtype}"] += 1
                continue
            if rec.get("isMeta"):
                stats["meta rows dropped"] += 1
                continue
            if rec.get("isApiErrorMessage"):
                stats["api error rows dropped"] += 1
                continue
            msg = rec.get("message")
            if not isinstance(msg, dict):
                continue
            if agent_type is None and isinstance(rec.get("attributionAgent"), str):
                agent_type = rec["attributionAgent"]
            base = {
                "session_id": session_id,
                "agent_id": agent_id,
                "agent_role": role,
                "agent_type": agent_type,
                "timestamp": rec.get("timestamp"),
                "model": msg.get("model") if rtype == "assistant" else None,
            }
            content = msg.get("content")
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else (content or [])
            for b in blocks:
                if not isinstance(b, dict):
                    continue
                bt = b.get("type")
                row = dict.fromkeys(SCHEMA)
                row.update(base)
                row.update(role=rtype, truncated=False, is_error=False)
                if bt == "text":
                    text = strip_reminders(b.get("text") or "", stats)
                    if not text:
                        continue
                    row.update(kind="text", text=text)
                elif bt in ("tool_use", "server_tool_use"):
                    name = b.get("name") or "unknown"
                    if b.get("id"):
                        tools[b["id"]] = name
                    row.update(
                        kind="tool_call",
                        tool_name=name,
                        tool_use_id=b.get("id"),
                        tool_input=summarize_input(b.get("input", {})),
                    )
                elif bt in _TOOL_RESULT_TYPES or (isinstance(bt, str) and bt.endswith("_tool_result")):
                    raw = strip_reminders(extract_text(b.get("content"), stats), stats)
                    shown, cut = truncate(raw, result_max)
                    stats["tool results truncated"] += int(cut)
                    row.update(
                        role="tool",
                        kind="tool_result",
                        tool_name=tools.get(b.get("tool_use_id") or b.get("id") or "", None),
                        tool_use_id=b.get("tool_use_id") or b.get("id"),
                        tool_result=shown,
                        tool_result_chars=len(raw),
                        truncated=cut,
                        is_error=bool(b.get("is_error")),
                    )
                elif bt in ("thinking", "redacted_thinking"):
                    stats["thinking blocks dropped"] += 1
                    continue
                elif bt == "image":
                    row.update(kind="text", text="[IMAGE]")
                    stats["images replaced"] += 1
                else:
                    stats[f"unknown blocks dropped: {bt}"] += 1
                    continue
                row["seq"] = seq
                seq += 1
                yield row


CARD = """---
license: mit
pretty_name: {title_yaml}
tags:
- agent-traces
- traces
- claude-code
- reproducibility
- neurips-2026
configs:
- config_name: sessions
  data_files: "sessions/**/*.jsonl"
dataset_info:
- config_name: sessions
  features:
{features}
---

# {title}

Scrubbed agent traces for a NeurIPS 2026 reproduction hackathon submission: Claude Code
sessions (main agent and subagents) plus the run logs of the Modal jobs, exported in a flat
JSONL schema. Personal data was removed before upload; see `REDACTIONS.md` for the rules and
counts and `MANIFEST.csv` for per-file hashes, row counts and redaction counts.

This is a custom flat schema, not the native Claude Code transcript format. Whether the Hub
trace viewer renders it has not been verified.

## Contents

- `sessions/<session_id>/main.jsonl`: the main agent of one session.
- `sessions/<session_id>/subagent-<agent_id>.jsonl`: one subagent spawned by that session.
- `logs/*.log`: stdout of the Modal and training runs (ANSI colour codes removed).
- `MANIFEST.csv`, `REDACTIONS.md`: audit files for the scrub.

## Schema (one JSON object per line, one row per content block)

| Field | Meaning |
|---|---|
| `session_id` | session identifier (shared by a main agent and its subagents) |
| `agent_id` | subagent identifier, `null` for the main agent |
| `agent_role` | `main` or `subagent` |
| `agent_type` | subagent type label when the transcript records one |
| `seq` | row index within the file |
| `timestamp` | ISO 8601 time of the underlying record |
| `model` | model that produced an assistant row, otherwise `null` |
| `role` | `user`, `assistant` or `tool` (tool results) |
| `kind` | `text`, `tool_call` or `tool_result` |
| `text` | visible user or assistant text |
| `tool_name` | tool called (also filled on the matching result) |
| `tool_use_id` | links a call to its result |
| `tool_input` | compact JSON of the call arguments, each long string cut to {value_max} characters and the whole cut to {input_max} |
| `tool_result` | tool output, cut to {result_max} characters at a whitespace boundary with a `[TRUNCATED n chars]` marker |
| `tool_result_chars` | length of the full tool output before cutting |
| `truncated` | whether `tool_result` was cut |
| `is_error` | whether the tool reported an error |

## Included

Visible user and assistant text, tool calls with a summary of their arguments, and tool
results (truncated), in order.

## Excluded, and why

- Hidden reasoning (`thinking` blocks): not part of the visible conversation.
- System prompts, injected `<system-reminder>` blocks, hook and attachment records, raw API
  requests and per-model-call dumps: harness boilerplate that can carry private configuration.
- Account, organisation and credential metadata, working directories and git state.
- Images (replaced by `[IMAGE]`) and persisted tool-output side files.
- Content that the scrub removes: e-mail addresses (`[EMAIL]`), home folders (`[HOME]`), API
  keys and tokens (`[TOKEN]`), Modal workspace and profile names (`[WORKSPACE:W1]` to
  `[WORKSPACE:W4]`) and a local denylist of personal strings (`[PII]`). The scientific
  content (code, commands, metrics, reasoning, verdicts) is left intact.

## Caveats

- Redaction is regex and denylist based; a verification pass (`tools/traces/verify.py`) and
  `gitleaks` ran over the published files, but a regex scrub cannot prove absence.
- Run logs are snapshots taken at export time.
"""


DTYPES = {"seq": "int64", "tool_result_chars": "int64", "truncated": "bool", "is_error": "bool"}


def card_features() -> str:
    """Explicit column types so nullable columns (null in the first file) are not inferred as null."""
    return "\n".join(f"  - name: {f}\n    dtype: {DTYPES.get(f, 'string')}" for f in SCHEMA)


def write_card(raw_dir: Path, title: str, result_max: int) -> None:
    text = CARD.format(
        title=title,
        title_yaml=json.dumps(title),
        features=card_features(),
        result_max=result_max,
        value_max=INPUT_VALUE_MAX,
        input_max=INPUT_TOTAL_MAX,
    )
    (raw_dir / "README.md").write_text(text, encoding="utf-8", newline="\n")


RAW_CARD = """---
license: mit
pretty_name: {title_yaml}
tags:
- "format:agent-traces"
- agent-traces
- claude-code
- traces
- raw-traces
- reproducibility
- neurips-2026
---

# {title}

Raw agent traces for a NeurIPS 2026 reproduction hackathon submission: the session files that
Claude Code saved (`~/.claude/projects/<project>/<session-id>.jsonl`, plus the
`subagents/agent-*.jsonl` files of each session), with their tool calls, in the native Claude Code
session format.

**Keys and personal data were removed; nothing else was changed.** The sessions are not
summarised, rewritten, reordered or truncated. Every source line is one line here.

## Contents

- `raw/<project>/<session-id>.jsonl`: the main agent of one session.
- `raw/<project>/<session-id>/subagents/agent-<agent-id>.jsonl`: one subagent spawned by that session.
- `MANIFEST.csv`: per file the number of lines, the sha256 of the published file, the number of
  redactions by rule and, as a snapshot, the number of source lines and the modification time of the
  source file when it was exported.
- `REDACTIONS.md`: redaction counts by rule (counts only, never the redacted values).

Summary: {files} session files ({main_files} main, {sub_files} subagent), {lines} lines.

Not included: the subagents that ran the independent privacy audit of this export (their output quotes
masked identifier fragments and synthetic test strings by design). Every other session file of the
two project folders is here.

## What was removed

Inside every string value (and every key) of each JSON line, recursively:

| Placeholder | Replaces |
|---|---|
| `<redacted:token>` | API keys and tokens (Hugging Face, Modal, GitHub, OpenAI/Anthropic style, AWS, Google, Slack, JWTs, PEM private keys, bearer credentials, URL credentials, `key=value` secret assignments) |
| `<redacted:email>` | e-mail addresses |
| `<redacted:user>` | the user-name part of home folders (`C:\\Users\\<redacted:user>\\`, `/c/Users/<redacted:user>/`, `/home/<redacted:user>/`, ...) |
| `<redacted:workspace:Wn>`, `<redacted:workspace>` | Modal workspace and profile names, including inside `modal.com/apps/` URLs |
| `<redacted:name>` | the author's real name and git identity |
| `<redacted:denylist>` | a local denylist of personal strings |
| `<redacted:ip>` | IPv6 addresses (valid, at least 3 colons) and global IPv4 addresses that appear in an address context (words such as IP, address, client, remote, ssh, `://`, `@`, or a trailing port); four-part version strings and private or loopback addresses are kept |
| `<redacted:account>` | the Anthropic account id (`accountUuid`), the opaque per-credential `account` hashes of the api-request records, and the logged-in Hub user's id: every occurrence of the exact value, in any string |
| `<redacted:org>` | the Anthropic organisation id (`organizationUuid`): every occurrence of the exact value, in any string |
| `<redacted:image>`, `<redacted:binary>` | the base64 payload of image and binary blocks (the block, its type and its media type are kept) |

The values of `signature` and `encrypted_content` fields (opaque base64 of thinking blocks) are never
altered and are not scanned. A line without any redaction is byte-for-byte the line Claude Code wrote. A line with a redaction
is re-serialised as compact JSON with the same keys in the same order.

## Caveats

- Redaction is regex and list based, with a verification pass (`tools/traces/verify.py --raw`: JSON
  validity, line counts against the source, residual-pattern scan, a structural diff of every line
  against its source that allows only placeholder substitutions) and a `gitleaks` scan, but a scrub
  cannot prove absence.
- Reasoning (`thinking`) blocks, tool results, system reminders and attachments are included as
  the agent saw them.
"""


def raw_card(title: str, files: int, main_files: int, sub_files: int, lines: int) -> str:
    return RAW_CARD.format(
        title=title, title_yaml=json.dumps(title), files=files, main_files=main_files, sub_files=sub_files, lines=lines
    )


def copy_raw_file(sc: scrub.Scrubber, src: Path, dst: Path, stats: Counter) -> tuple[int, Counter[str]]:
    """Redact one JSONL file into ``dst`` line by line; returns (lines written, redaction counts).

    A line that needs no redaction is written exactly as read (minus the line terminator). Otherwise
    it is parsed, redacted in place (``Scrubber.scrub_json``) and re-serialised with the key order
    kept. Blank lines are dropped and a line that is not JSON is redacted as text; both are counted
    in ``stats``.
    """
    before = Counter(sc.counts)
    n = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(src, encoding="utf-8", errors="replace", newline="\n") as fin, open(dst, "w", encoding="utf-8", newline="\n") as fout:
        for raw_line in fin:
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                stats["blank lines dropped"] += 1
                continue
            mark = sc.events
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                if raw_line == line:  # unterminated last line of a live session: it will differ later
                    stats["incomplete trailing lines skipped (live session)"] += 1
                    continue
                stats["lines that are not JSON (redacted as text)"] += 1
                out = sc.scrub(line)
            else:
                new = sc.scrub_json(obj)
                if sc.events == mark:
                    out = line
                else:
                    out = json.dumps(new, ensure_ascii=False, separators=(",", ":"))
                    stats["lines re-serialised after a redaction"] += 1
            fout.write(out + "\n")
            n += 1
    delta = Counter({k: v - before.get(k, 0) for k, v in sc.counts.items() if v != before.get(k, 0)})
    return n, delta


def export_raw(
    src_dirs: list[Path],
    out_dir: Path,
    sc: scrub.Scrubber,
    title: str,
    staging_root: Path = STAGING_ROOT,
) -> dict:
    """Copy every session file under ``src_dirs`` into ``out_dir/raw`` with redactions only.

    Writes ``MANIFEST.csv`` (file, lines, sha256, redaction counts by rule), ``REDACTIONS.md`` and
    the dataset card ``README.md``. Nothing unscrubbed is ever written to disk.
    """
    if scrub.ensure_under(staging_root, out_dir) == staging_root.resolve():
        raise SystemExit("--out must be a sub-directory of staging, not staging itself")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    stats: Counter = Counter()
    entries: list[dict] = []
    totals: Counter[str] = Counter()
    seen: set[str] = set()
    n_main = n_sub = lines = 0
    for path, rel in raw_sources(src_dirs, sc.scrub):
        if rel in seen:
            raise SystemExit("two source files map to the same output path; use distinct --src directories")
        seen.add(rel)
        dst = scrub.ensure_under(staging_root, out_dir / "raw" / rel)
        mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        n, delta = copy_raw_file(sc, path, dst, stats)
        if n == 0:
            dst.unlink()
            stats["empty files skipped"] += 1
            continue
        totals.update(delta)
        lines += n
        if rel.count("/") == 1:
            n_main += 1
        else:
            n_sub += 1
        entries.append(
            {
                "file": f"raw/{rel}",
                "sha256": scrub.sha256_file(dst),
                "rows": n,
                "counts": delta,
                "source_lines": n,
                "source_mtime": mtime,
            }
        )
    inputs = {"Blank lines dropped": stats["blank lines dropped"], "Lines that are not JSON": stats["lines that are not JSON (redacted as text)"]}
    scrub.write_redactions_raw(out_dir, totals, len(entries), lines, inputs)
    (out_dir / "README.md").write_text(raw_card(title, len(entries), n_main, n_sub, lines), encoding="utf-8", newline="\n")
    for name in ("README.md", "REDACTIONS.md"):
        p = out_dir / name
        entries.append({"file": name, "sha256": scrub.sha256_file(p), "rows": scrub.count_rows(p.read_text(encoding="utf-8")), "counts": Counter()})
    entries.sort(key=lambda e: e["file"])
    scrub.write_manifest(out_dir, entries, scrub.RULES_RAW, "lines", RAW_EXTRA_COLUMNS)
    return {"files": len(entries) - 2, "main_files": n_main, "subagent_files": n_sub, "lines": lines, "totals": dict(totals), "stats": dict(stats)}


def export(
    src_dirs: list[Path],
    logs_dir: Path | None,
    raw_dir: Path,
    result_max: int,
    title: str,
    staging_root: Path = STAGING_ROOT,
) -> tuple[dict, Counter]:
    """Convert transcripts and logs into ``raw_dir``; returns (summary, structural stats)."""
    scrub.ensure_under(staging_root, raw_dir)
    if raw_dir.exists():
        shutil.rmtree(raw_dir)
    raw_dir.mkdir(parents=True)
    stats: Counter = Counter()
    seen: set[str] = set()
    sessions: set[str] = set()
    n_main = n_sub = n_logs = rows = 0
    for path, sid, role, agent_id in find_sources(src_dirs):
        digest = scrub.sha256_file(path)
        if digest in seen:
            stats["duplicate transcript files skipped"] += 1
            continue
        seen.add(digest)
        name = "main.jsonl" if role == "main" else f"subagent-{agent_id}.jsonl"
        dst = scrub.ensure_under(staging_root, raw_dir / "sessions" / sid / name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            scrub.dump_row(r) for r in convert_file(path, sid, role, agent_id, result_max, stats)
        ]
        if not lines:
            stats["empty transcripts skipped"] += 1
            continue
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        sessions.add(sid)
        rows += len(lines)
        n_main += role == "main"
        n_sub += role == "subagent"
    if logs_dir is not None and logs_dir.is_dir():
        for log in sorted(logs_dir.glob("*.log")):
            text = log.read_text(encoding="utf-8", errors="replace")
            text, n = _ANSI_RE.subn("", text)
            stats["ANSI sequences removed from logs"] += n
            text = text.replace("\r\n", "\n").replace("\r", "\n")
            dst = scrub.ensure_under(staging_root, raw_dir / "logs" / log.name)
            dst.parent.mkdir(parents=True, exist_ok=True)
            with open(dst, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            n_logs += 1
    write_card(raw_dir, title, result_max)
    summary = {
        "sessions": len(sessions),
        "main_files": n_main,
        "subagent_files": n_sub,
        "log_files": n_logs,
        "session_rows": rows,
    }
    return summary, stats


def main_raw(args: argparse.Namespace, srcs: list[Path], out: Path) -> int:
    sc = scrub.build_scrubber(args.denylist, args.workspaces, "raw", srcs, args.allow, not args.no_hf_whoami, args.stem_allow)
    title = args.title if args.title != TITLE_DEFAULT else RAW_TITLE_DEFAULT
    res = export_raw(srcs, out, sc, title)
    print(f"source_dirs_found={sum(1 for s in srcs if s.is_dir())}/{len(srcs)}")
    print(f"files={res['files']} main={res['main_files']} subagent={res['subagent_files']} lines={res['lines']}")
    print(f"total_bytes={sum(p.stat().st_size for p in out.rglob('*.jsonl'))}")
    print("redactions:")
    for k in sorted(res["totals"]):
        print(f"  {k}={res['totals'][k]}")
    print("notes:")
    for k in sorted(res["stats"]):
        print(f"  {k}={res['stats'][k]}")
    print(
        f"denylist_literals={len(sc.denylist)} workspace_names={len(sc.workspaces)} identity_literals={len(sc.identity)} "
        f"stems={len(sc.stems)} email_local_parts={len(sc.email_locals)} allowed_names={len(sc.allow)}"
    )
    print(f"tokens redacted per derived stem (index into the sorted stems): {sorted(sc.stem_hits.items(), key=lambda kv: -kv[1])[:10]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True, help="output dir, must be inside staging/")
    ap.add_argument("--src", type=Path, action="append", help="transcript dir (repeatable); default: this project's two dirs")
    ap.add_argument("--logs-dir", type=Path, default=REPO_ROOT / "logs")
    ap.add_argument("--denylist", type=Path, default=REPO_ROOT / ".local-denylist.txt")
    ap.add_argument("--workspaces", type=Path, default=REPO_ROOT / ".local-workspaces.txt")
    ap.add_argument("--allow", action="append", default=[], help="public name to keep (repeatable); the Hub user name is added automatically")
    ap.add_argument(
        "--stem-allow",
        type=Path,
        default=REPO_ROOT / ".local-stem-allow.txt",
        help="local file of derived name stems and e-mail local parts that are ordinary words and must not be redacted (one per line)",
    )
    ap.add_argument("--no-hf-whoami", action="store_true", help="do not look up the Hub user name to keep")
    ap.add_argument("--result-max", type=int, default=RESULT_MAX_DEFAULT)
    ap.add_argument("--title", default=TITLE_DEFAULT)
    ap.add_argument("--keep-raw", action="store_true", help="keep the unscrubbed staging/raw (debug only)")
    ap.add_argument(
        "--raw",
        action="store_true",
        help="copy the native session files line by line with redactions only (no flattening, no truncation)",
    )
    args = ap.parse_args(argv)

    out = scrub.ensure_under(STAGING_ROOT, args.out.resolve())
    raw = STAGING_ROOT / "raw"
    snap = verify.take_snapshot(REPO_ROOT, STAGING_ROOT)
    verify.save_snapshot(snap, STAGING_ROOT)

    srcs = args.src or default_sources()
    if args.raw:
        return main_raw(args, srcs, out)
    summary, stats = export(srcs, args.logs_dir, raw, args.result_max, args.title)
    sc = scrub.build_scrubber(args.denylist, args.workspaces, "flat", srcs, args.allow, not args.no_hf_whoami, args.stem_allow)
    res = scrub.scrub_dir(raw, out, sc, dict(stats))
    if not args.keep_raw:
        shutil.rmtree(scrub.ensure_under(STAGING_ROOT, raw))

    print(f"source_dirs_found={sum(1 for s in srcs if s.is_dir())}/{len(srcs)}")
    for k, v in summary.items():
        print(f"{k}={v}")
    print(f"output_files={res['files'] + 2} output_rows={res['rows']}")
    print("redactions:")
    for k in sorted(res["totals"]):
        print(f"  {k}={res['totals'][k]}")
    print("structural:")
    for k in sorted(stats):
        print(f"  {k}={stats[k]}")
    print(f"denylist_literals={len(sc.denylist)} workspace_names={len(sc.workspaces)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
