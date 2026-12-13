"""Shared helpers for the E1 results-to-landing-page pipeline (build_results, check_consistency,
log_trackio, package_e3). Pure Python plus numpy through verdict.py. $0, local, no network.

Design (PLAN s6.6 item 2): `paper_vs_ours.json` is the single source. Every number a page shows is a
display string stored in its `display` map (raw value next to it, plus a `status` of ok, pending,
not recorded, smoke-refused ...). Templates only reference paths; nothing numeric is hand-typed.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
CGRPO = ROOT / "cgrpo-repro"
for _p in (str(CGRPO), str(TOOLS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cgrpo_ledger as L  # noqa: E402,F401  (re-exported to the tools)
import cgrpo_protocol as P  # noqa: E402
import verdict as V  # noqa: E402

EM_DASH = chr(0x2014)  # spelled out so no source file contains the character
SCHEMA_VERSION = 1
TRACKIO_PROJECT = "cgrpo-repro-results"
PREREG_README = ROOT / "spaces" / "E1-prereg" / "README.md"
TEMPLATES_DIR = TOOLS / "templates"
E1_FINAL = ROOT / "spaces" / "E1-final"
DENYLIST_FILE = ROOT / ".local-denylist.txt"

# Claim card (PLAN s3.1, docs/08). The verdict module owns 10.4, +2.4, 16, -3.0 and the window.
PAPER = {
    "k_bar_rollouts": V.PAPER_K_BAR,
    "g32_rollouts": 32,
    "reduction_pct": 68,
    "pass1_cgrpo_pct": 57.2,
    "pass1_g32_pct": 54.8,
    "d_pp": V.PAPER_D_PP,
    "train_h100_h_cgrpo": P.PAPER_GPU_HOURS["train-cgrpo"],
    "train_h100_h_g32": P.PAPER_GPU_HOURS["train-g32"],
}
CLAIM_TEXT = (
    "On GSM8K with Qwen2.5-7B-Instruct (LoRA, 300 steps), C-GRPO uses 10.4 training rollouts per prompt "
    "vs 32 for static GRPO (G=32), a 68% reduction, reaching pass@1 57.2% vs 54.8%."
)
ARXIV_ID = "2611.05591"
HF_USER = "T0X1N"
SPACE_REPO = f"{HF_USER}/repro-2611.05591-cgrpo"
E3_MODEL_REPO = f"{HF_USER}/repro-2611.05591-cgrpo-qwen2.5-7b-lora"
E3_DATA_REPO = f"{HF_USER}/repro-2611.05591-cgrpo-outputs"
PREREG_COMMIT = "7ed29e31"
PREREG_CLEANUP_COMMIT = "0f5f3d5d"
# Agent traces. The Claude Code session export dataset is published by the authors; the ML Intern re-check session
# (raw export, public) is hf-chat-traces. The checker asserts these exact strings and rejects the old repo id.
TRACE_CC_URL = "https://huggingface.co/datasets/T0X1N/neurips26-claude-code-traces"
TRACE_CHAT_URL = "https://huggingface.co/datasets/T0X1N/hf-chat-traces"
RETIRED_TRACE_ID = "repro-2611.05591-cgrpo-traces"  # never existed on the Hub; must not appear on any page
# The official claim card (papers Space, data file of this paper) pinned at the Space revision it was read at.
CARD_SOURCE_URL = ("https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/blob/"
                   "7f8d16cd29c94c37103bc2b27519541e60d62792/data/p/2611.05591.json")
LINKS = {
    "arxiv_url": f"https://arxiv.org/abs/{ARXIV_ID}",
    "space_url": f"https://huggingface.co/spaces/{SPACE_REPO}",
    "prereg_commit": PREREG_COMMIT,
    "prereg_commit_url": f"https://huggingface.co/spaces/{SPACE_REPO}/commit/{PREREG_COMMIT}",
    "prereg_cleanup_commit": PREREG_CLEANUP_COMMIT,
    "prereg_cleanup_commit_url": f"https://huggingface.co/spaces/{SPACE_REPO}/commit/{PREREG_CLEANUP_COMMIT}",
    "e3_model_repo": E3_MODEL_REPO,
    "e3_model_url": f"https://huggingface.co/{E3_MODEL_REPO}",
    "e3_dataset_repo": E3_DATA_REPO,
    "e3_dataset_url": f"https://huggingface.co/datasets/{E3_DATA_REPO}",
    "upstream_repo": P.UPSTREAM_REPO,
    "upstream_url": f"https://github.com/{P.UPSTREAM_REPO}",
    "upstream_sha": P.UPSTREAM_SHA,
    "trace_cc_url": TRACE_CC_URL,
    "trace_chat_url": TRACE_CHAT_URL,
    "card_source_url": CARD_SOURCE_URL,
    "code_url": f"https://huggingface.co/spaces/{SPACE_REPO}/tree/main/code",
}


# ---------------------------------------------------------------------------------------
# formatting and the Doc builder
# ---------------------------------------------------------------------------------------
def _sign(v: float, nd: int) -> str:
    s = f"{v:+.{nd}f}"
    return s


FORMATS: Dict[str, Callable[[Any], str]] = {
    "f1": lambda v: f"{v:.1f}",
    "f2": lambda v: f"{v:.2f}",
    "f3": lambda v: f"{v:.3f}",
    "int": lambda v: f"{int(round(v)):,}",
    "p3": lambda v: "<0.001" if v < 0.001 else f"{v:.3f}",
    "s1": lambda v: _sign(v, 1),
    "s2": lambda v: _sign(v, 2),
    "g": lambda v: f"{v:g}",
    "yn": lambda v: "yes" if v else "no",
    "str": str,
    "sci": lambda v: f"{v:.0e}".replace("e-0", "e-").replace("e+0", "e+"),
}


class Doc:
    """paper_vs_ours.json under construction: raw nested values + flat display and status maps."""

    def __init__(self) -> None:
        self.data: Dict[str, Any] = {}
        self.display: Dict[str, str] = {}
        self.status: Dict[str, str] = {}

    def _set(self, path: str, value: Any) -> None:
        node = self.data
        parts = path.split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = value

    def put(self, path: str, value: Any, fmt: str = "str", missing: str = "pending",
            status: str = "ok") -> None:
        """value None -> display and status are the `missing` kind (pending, not recorded, smoke-refused ...).
        `status` overrides the status of a non-None value (for example a placeholder string)."""
        self._set(path, value)
        if value is None:
            self.status[path] = missing
            self.display[path] = missing
        else:
            self.status[path] = status
            self.display[path] = FORMATS[fmt](value)

    def put_raw(self, path: str, value: Any) -> None:
        """Data with no display (series, reason lists)."""
        self._set(path, value)

    def get(self, path: str) -> Any:
        return get_path(self.data, path)

    def to_json(self) -> Dict[str, Any]:
        out = dict(self.data)
        out["display"] = dict(sorted(self.display.items()))
        out["status"] = dict(sorted(self.status.items()))
        return out


def get_path(data: Dict[str, Any], path: str) -> Any:
    node: Any = data
    for p in path.split("."):
        if not isinstance(node, dict) or p not in node:
            raise KeyError(path)
        node = node[p]
    return node


def flatten_numbers(obj: Any, prefix: str = "") -> Dict[str, float]:
    """Numeric (non-bool) leaves by dotted path. Series, display and status are not summary values."""
    out: Dict[str, float] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not prefix and k in ("display", "status"):
                continue
            if k == "series":
                continue
            out.update(flatten_numbers(v, f"{prefix}.{k}" if prefix else k))
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        out[prefix] = obj
    return out


def collect_series(paper: Dict[str, Any]) -> Dict[str, Dict[str, List[List[float]]]]:
    """{run_id: {metric: [[step, value], ...]}} from runs.<id>.series.<arm>.<metric>."""
    out: Dict[str, Dict[str, List[List[float]]]] = {}
    for rid, run in paper.get("runs", {}).items():
        ser = run.get("series") or {}
        for arm, cols in ser.items():
            steps = cols.get("steps") or []
            for name, vals in cols.items():
                if name == "steps":
                    continue
                pts = [[s, v] for s, v in zip(steps, vals) if v is not None]
                if pts:
                    out.setdefault(rid, {})[f"{arm}/{name}"] = pts
    return out


def build_trackio_metrics(paper: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "project": TRACKIO_PROJECT,
        "source": "paper_vs_ours.json (summary = every numeric leaf; series = per-step training metrics)",
        "summary": flatten_numbers({k: v for k, v in paper.items() if k not in ("display", "status")}),
        "series": collect_series(paper),
    }


def dump_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                    encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------------------
# templates
# ---------------------------------------------------------------------------------------
PLACEHOLDER_RE = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")
HUMAN_RE = re.compile(r"<!-- HUMAN: ([A-Za-z0-9_-]+) -->\n?(.*?)\n?<!-- /HUMAN: \1 -->", re.S)
PREREG_BEGIN = "<!-- PREREG:BEGIN {name} -->"
PREREG_END = "<!-- PREREG:END {name} -->"


def resolve(path: str, aliases: Dict[str, str]) -> str:
    head, _, rest = path.partition(".")
    if head in aliases and rest:
        return f"{aliases[head]}.{rest}"
    return path


def render_template(text: str, paper: Dict[str, Any], aliases: Optional[Dict[str, str]] = None,
                    blocks: Optional[Dict[str, Callable[[], str]]] = None) -> str:
    aliases = aliases or {}
    blocks = blocks or {}
    display = paper["display"]

    def sub(m: "re.Match[str]") -> str:
        key = m.group(1)
        if key.startswith("@"):
            name = key[1:]
            if name not in blocks:
                raise KeyError(f"unknown block placeholder {key}")
            return blocks[name]()
        path = resolve(key, aliases)
        if path not in display:
            raise KeyError(f"template placeholder {key!r} -> {path!r} is not in paper_vs_ours.json display")
        return display[path]

    return PLACEHOLDER_RE.sub(sub, text)


def human_blocks(text: str) -> Dict[str, str]:
    return {m.group(1): m.group(2) for m in HUMAN_RE.finditer(text)}


def merge_human_blocks(new_text: str, old_text: Optional[str]) -> str:
    """Re-render must never destroy human prose: keep the content of every HUMAN block already filled."""
    if not old_text:
        return new_text
    old = human_blocks(old_text)

    def sub(m: "re.Match[str]") -> str:
        name = m.group(1)
        content = old.get(name, m.group(2))
        return f"<!-- HUMAN: {name} -->\n{content}\n<!-- /HUMAN: {name} -->"

    return HUMAN_RE.sub(sub, new_text)


def mask_human_blocks(text: str) -> str:
    return HUMAN_RE.sub(lambda m: f"<!-- HUMAN: {m.group(1)} --><!-- /HUMAN: {m.group(1)} -->", text)


# ---------------------------------------------------------------------------------------
# pre-registration text (kept verbatim)
# ---------------------------------------------------------------------------------------
def _norm_nl(s: str) -> str:
    return s.replace("\r\n", "\n")


def prereg_body(prereg_path: Path = PREREG_README) -> str:
    text = _norm_nl(prereg_path.read_text(encoding="utf-8"))
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    return (text[m.end():] if m else text).strip("\n")


def prereg_split(body: str) -> Dict[str, str]:
    """{'head': text before '## 1.', '1': section text, ...}; every part keeps its own heading line."""
    parts: Dict[str, str] = {}
    pos = [(m.start(), m.group(1)) for m in re.finditer(r"^## (\d+)\. ", body, re.M)]
    parts["head"] = body[: pos[0][0]].rstrip("\n") if pos else body
    for i, (start, num) in enumerate(pos):
        end = pos[i + 1][0] if i + 1 < len(pos) else len(body)
        parts[num] = body[start:end].rstrip("\n")
    return parts


def prereg_block(name: str, prereg_path: Path = PREREG_README) -> str:
    """'full' = the whole pre-registration body, section 9 included. '7' (or any number) = that numbered section."""
    body = prereg_body(prereg_path)
    if name == "full":
        return body
    return prereg_split(body)[name]


def wrap_prereg(name: str, prereg_path: Path = PREREG_README) -> str:
    return (PREREG_BEGIN.format(name=name) + "\n" + prereg_block(name, prereg_path) + "\n"
            + PREREG_END.format(name=name))


def prereg_regions(text: str) -> Dict[str, str]:
    out = {}
    for m in re.finditer(r"<!-- PREREG:BEGIN (\S+) -->\n(.*?)\n<!-- PREREG:END \1 -->", text, re.S):
        out[m.group(1)] = m.group(2)
    return out


# ---------------------------------------------------------------------------------------
# numeric tokens (the T7 check)
# ---------------------------------------------------------------------------------------
NUM_RE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
_HEXISH_RE = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,64}\b")
_URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
_LINK_TARGET_RE = re.compile(r"\]\([^)]*\)")
_FENCE_RE = re.compile(r"^```.*?^```[ \t]*$", re.S | re.M)
_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_HTML_TAG_RE = re.compile(r"<[^>\n]+>")
# Names that contain digits but are not claims: arm and metric names, the two decoding modes, a licence name.
_LABEL_RE = re.compile(r"G=32|Ave@32|pass@1|T=[01](?![\d.])|Apache-2\.0")


def strip_non_prose(text: str) -> str:
    """Remove regions whose numbers are not page claims: front matter, fenced code, URLs and link targets,
    commit-like hex ids, HTML comments and tags. Inline code is NOT stripped (numbers there are checked)."""
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    if m:
        text = text[m.end():]
    text = _FENCE_RE.sub(" ", text)
    text = _COMMENT_RE.sub(" ", text)
    text = _HTML_TAG_RE.sub(" ", text)
    text = _LINK_TARGET_RE.sub("]", text)
    text = _URL_RE.sub(" ", text)
    text = _HEXISH_RE.sub(" ", text)
    text = _LABEL_RE.sub(" ", text)
    return text


def numeric_tokens(text: str) -> List[Tuple[int, str]]:
    """(line_no, normalised token) for every number a reader sees as a number. Tokens glued to letters,
    underscores, '@', '#' or a digit-letter identifier (E1, T7, seed0, s3.1, k_max) are names, not claims."""
    out: List[Tuple[int, str]] = []
    for ln, line in enumerate(text.split("\n"), 1):
        for m in NUM_RE.finditer(line):
            before = line[m.start() - 1] if m.start() > 0 else ""
            after = line[m.end()] if m.end() < len(line) else ""
            if before.isalpha() or (before and before in "_@#") or after.isalpha() or after == "_":
                continue
            if before == ".":
                continue
            out.append((ln, normalise_token(m.group(0))))
    return out


def normalise_token(tok: str) -> str:
    return tok.replace(",", "")


def allowed_tokens(paper: Dict[str, Any]) -> set:
    toks = set()
    for s in paper.get("display", {}).values():
        for _, t in numeric_tokens(str(s)):
            toks.add(t)
    for sect in ("claim", "links"):
        for v in (paper.get(sect) or {}).values():
            if isinstance(v, str):
                for m in NUM_RE.finditer(v):
                    toks.add(normalise_token(m.group(0)))
    return toks


# ---------------------------------------------------------------------------------------
# denylist and hygiene
# ---------------------------------------------------------------------------------------
def load_denylist(path: Path = DENYLIST_FILE) -> List[str]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            out.append(s.lower())
    return out


def hygiene_findings(path: Path, text: str, denylist: Iterable[str], first_line: int = 1) -> List[str]:
    """em dash, denylisted strings (reported by file:line and entry index only), modal.com/apps."""
    found: List[str] = []
    deny = list(denylist)
    for ln, line in enumerate(text.split("\n"), first_line):
        if EM_DASH in line:
            found.append(f"{path}:{ln}: em dash")
        low = line.lower()
        if "modal.com/apps" in low:
            found.append(f"{path}:{ln}: modal.com/apps URL")
        for i, entry in enumerate(deny, 1):
            if entry in low:
                found.append(f"{path}:{ln}: denylist entry #{i}")
    return found


LOCAL_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]+[^\s\"'<>|]"  # drive-letter path
    r"|[\\/][Uu][Ss][Ee][Rr][Ss][\\/][A-Za-z0-9._-]+"  # a Users folder (either slash)
    r"|/home/(?!user\b|runner\b|ubuntu\b)[A-Za-z0-9._-]+"
)


def local_path_findings(path: Path, text: str) -> List[str]:
    """Drive-letter paths, Users folders and /home/<name> in published text (file:line only, never the text)."""
    return [f"{path}:{ln}: local path" for ln, line in enumerate(text.split("\n"), 1) if LOCAL_PATH_RE.search(line)]



TEXT_SUFFIXES = {".md", ".html", ".json", ".txt", ".py", ".svg", ".patch", ".jsonl", ".toml", ".tmpl", ".log", ".sh", ".lock", ""}


CACHE_DIRS = {".ruff_cache", "__pycache__", ".pytest_cache"}  # local tool caches, gitignored, never published


def iter_text_files(root: Path) -> Iterable[Path]:
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES and ".git" not in p.parts                 and not CACHE_DIRS.intersection(p.parts):
            yield p
