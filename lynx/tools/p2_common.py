"""Shared helpers for the P2 results-to-landing-page pipeline (build_p2, check_p2, p2_figures, p2_bundle).

Design (same idea as the C-GRPO E1 pipeline, re-implemented here): `paper_vs_ours.json` is the single source of
numbers. Every number a page shows is a display string stored in its `display` map, next to the raw value and a
status. Templates only reference paths; nothing numeric is typed into prose. $0, local, no network, no Modal.
"""

from __future__ import annotations

import html
import json
import re
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
REPRO = ROOT / "lynx-repro"
for _p in (str(REPRO), str(TOOLS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import protocol as P  # noqa: E402

EM_DASH = chr(0x2014)  # spelled out so no source file contains the character
SCHEMA_VERSION = 1
TEMPLATES_DIR = TOOLS / "templates"
PREREG_README = ROOT / "spaces" / "P2-prereg" / "README.md"
P2_FINAL = ROOT / "spaces" / "P2-final"

ARXIV_ID = P.ARXIV_ID
HF_USER = "T0X1N"
SPACE_REPO = f"{HF_USER}/repro-{ARXIV_ID}-lynx"
PREREG_COMMIT = "43ad5eba85f212f8d2ff902a211d5d14c43bbbb6"
PREREG_COMMIT_TIME_UTC = "2026-12-09 00:10:13"  # as given by the Hub for the upload commit
RUN_CODE_SHA = "b662d28f103a9bcf74de84133cac2a6994a2cd45"  # code commit recorded in results.json (checked by build_p2)
# The official claim card (papers Space, data file of this paper), pinned at the Space revision it was read at.
CARD_SOURCE_URL = f"https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/blob/7f8d16cd29c94c37103bc2b27519541e60d62792/data/p/{ARXIV_ID}.json"
# An independent public reproduction of the same claim (username only), read on 10 Dec 2026 at this Space revision.
KT_USER = "kimteyley"
KT_SPACE_REPO = f"{KT_USER}/neurips26-lynx-{ARXIV_ID.replace('.', '-')}-repro"
KT_SPACE_SHA = "6c18223e16ed9ce0c044ec6740c60e546be0bab4"
KT_COT_MEAN_TOKENS = 3804.9  # results.json "measured.vanilla_tok" (all 1,319 GSM8K problems, vanilla CoT)
LINKS = {
    "arxiv_url": f"https://arxiv.org/abs/{ARXIV_ID}",
    "space_url": f"https://huggingface.co/spaces/{SPACE_REPO}",
    "prereg_commit": PREREG_COMMIT,
    "prereg_commit_short": PREREG_COMMIT[:8],
    "prereg_commit_url": f"https://huggingface.co/spaces/{SPACE_REPO}/commit/{PREREG_COMMIT}",
    "prereg_commit_time_utc": PREREG_COMMIT_TIME_UTC,
    "code_url": f"https://huggingface.co/spaces/{SPACE_REPO}/tree/main/code",
    "card_source_url": CARD_SOURCE_URL,
    "kt_space_url": f"https://huggingface.co/spaces/{KT_SPACE_REPO}/tree/{KT_SPACE_SHA}",
    "kt_results_url": f"https://huggingface.co/spaces/{KT_SPACE_REPO}/blob/{KT_SPACE_SHA}/results.json",
}


def ckey(c: float | str) -> str:
    """Path-safe key for a confidence level: 0.97 -> c097, 0.9 -> c090."""
    return f"c{int(round(float(c) * 100)):03d}"


# ---------------------------------------------------------------------------------------
# formatting and the Doc builder
# ---------------------------------------------------------------------------------------
FORMATS: dict[str, Callable[[Any], str]] = {
    "f1": lambda v: f"{v:.1f}",
    "f2": lambda v: f"{v:.2f}",
    "f1c": lambda v: f"{v:,.1f}",
    "f2c": lambda v: f"{v:,.2f}",
    "f3": lambda v: f"{v:.3f}",
    "int": lambda v: f"{int(round(v)):,}",
    "s1": lambda v: f"{v:+.1f}",
    "s2": lambda v: f"{v:+.2f}",
    "g": lambda v: f"{v:g}",
    "yn": lambda v: "yes" if v else "no",
    "str": str,
}


class Doc:
    """paper_vs_ours.json under construction: raw nested values plus flat display and status maps."""

    def __init__(self) -> None:
        self.data: dict[str, Any] = {}
        self.display: dict[str, str] = {}
        self.status: dict[str, str] = {}

    def _set(self, path: str, value: Any) -> None:
        node = self.data
        parts = path.split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = value

    def put(self, path: str, value: Any, fmt: str = "str", missing: str = "not recorded") -> None:
        self._set(path, value)
        if value is None:
            self.status[path] = missing
            self.display[path] = missing
        else:
            self.status[path] = "ok"
            self.display[path] = FORMATS[fmt](value)

    def put_raw(self, path: str, value: Any) -> None:
        """Data with no display (series, lists)."""
        self._set(path, value)

    def get(self, path: str) -> Any:
        return get_path(self.data, path)

    def to_json(self) -> dict[str, Any]:
        out = dict(self.data)
        out["display"] = dict(sorted(self.display.items()))
        out["status"] = dict(sorted(self.status.items()))
        return out


def get_path(data: dict[str, Any], path: str) -> Any:
    node: Any = data
    for p in path.split("."):
        if not isinstance(node, dict) or p not in node:
            raise KeyError(path)
        node = node[p]
    return node


def dump_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------------------
# templates, HUMAN slots, pre-registration regions
# ---------------------------------------------------------------------------------------
PLACEHOLDER_RE = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")
HUMAN_RE = re.compile(r"<!-- HUMAN: ([A-Za-z0-9_-]+) -->\n?(.*?)\n?<!-- /HUMAN: \1 -->", re.S)
PREREG_BEGIN = "<!-- PREREG:BEGIN {name} -->"
PREREG_END = "<!-- PREREG:END {name} -->"
PREREG_RE = re.compile(r"<!-- PREREG:BEGIN (\S+) -->\n(.*?)\n<!-- PREREG:END \1 -->", re.S)


def render_template(text: str, paper: dict[str, Any], blocks: dict[str, Callable[[], str]] | None = None) -> str:
    blocks = blocks or {}
    display = paper["display"]

    def sub(m: re.Match[str]) -> str:
        key = m.group(1)
        if key.startswith("@"):
            if key[1:] not in blocks:
                raise KeyError(f"unknown block placeholder {key}")
            return blocks[key[1:]]()
        if key not in display:
            raise KeyError(f"template placeholder {key!r} is not in paper_vs_ours.json display")
        return display[key]

    return PLACEHOLDER_RE.sub(sub, text)


def _mask_prereg(text: str) -> tuple[str, list[str]]:
    """Replace each PREREG region by a marker so no HUMAN matching can reach inside it."""
    regions: list[str] = []

    def sub(m: re.Match[str]) -> str:
        regions.append(m.group(0))
        return f"\x00PREREG{len(regions) - 1}\x00"

    return PREREG_RE.sub(sub, text), regions


def _unmask_prereg(text: str, regions: list[str]) -> str:
    for i, r in enumerate(regions):
        text = text.replace(f"\x00PREREG{i}\x00", r)
    return text


def human_blocks(text: str) -> dict[str, str]:
    """HUMAN slots outside the pre-registration regions (the pre-registration body carries two unclosed openers)."""
    masked, _ = _mask_prereg(text)
    return {m.group(1): m.group(2) for m in HUMAN_RE.finditer(masked)}


def merge_human_blocks(new_text: str, old_text: str | None) -> str:
    """A re-render must never destroy human prose: keep the content of every HUMAN slot already filled."""
    if not old_text:
        return new_text
    old = human_blocks(old_text)
    masked, regions = _mask_prereg(new_text)

    def sub(m: re.Match[str]) -> str:
        name = m.group(1)
        return f"<!-- HUMAN: {name} -->\n{old.get(name, m.group(2))}\n<!-- /HUMAN: {name} -->"

    return _unmask_prereg(HUMAN_RE.sub(sub, masked), regions)


def mask_human_blocks(text: str) -> str:
    masked, regions = _mask_prereg(text)
    masked = HUMAN_RE.sub(lambda m: f"<!-- HUMAN: {m.group(1)} --><!-- /HUMAN: {m.group(1)} -->", masked)
    return _unmask_prereg(masked, regions)


def _norm_nl(s: str) -> str:
    return s.replace("\r\n", "\n")


def prereg_body(prereg_path: Path = PREREG_README) -> str:
    text = _norm_nl(prereg_path.read_bytes().decode("utf-8"))
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    return (text[m.end() :] if m else text).strip("\n")


def wrap_prereg(name: str = "full", prereg_path: Path = PREREG_README) -> str:
    """'full' = the whole pre-registration body; a number = that numbered section."""
    body = prereg_body(prereg_path)
    inner = body if name == "full" else prereg_section(body, int(name))
    return "\n".join([PREREG_BEGIN.format(name=name), inner, PREREG_END.format(name=name)])


def prereg_regions(text: str) -> dict[str, str]:
    return {m.group(1): m.group(2) for m in PREREG_RE.finditer(text)}


def prereg_section(body: str, number: int) -> str:
    """Text of one numbered section ('## N. ...') of the pre-registration body, heading line included."""
    pos = [(m.start(), int(m.group(1))) for m in re.finditer(r"^## (\d+)\. ", body, re.M)]
    for i, (start, num) in enumerate(pos):
        if num == number:
            end = pos[i + 1][0] if i + 1 < len(pos) else len(body)
            return body[start:end].rstrip("\n")
    raise KeyError(number)


# ---------------------------------------------------------------------------------------
# numeric tokens (the "no hand-typed number" check)
# ---------------------------------------------------------------------------------------
NUM_RE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
_HEXISH_RE = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,64}\b")
_URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
_LINK_TARGET_RE = re.compile(r"\]\([^)]*\)")
_FENCE_RE = re.compile(r"^```.*?^```[ \t]*$", re.S | re.M)
_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_HTML_TAG_RE = re.compile(r"<[^>\n]+>")
_LABEL_RE = re.compile(r"2512\.05325|GSM8K|MATH-500|Qwen2\.5|R1-Distill-Qwen-1\.5B|W[1-4]\b|E[1-7]\b|P2\b|MIT\b|Table 2|Sec\. \d+\.\d+|\$0\b|1 - c")


def strip_non_prose(text: str) -> str:
    """Remove regions whose numbers are not page claims: front matter, fenced code, URLs and link targets,
    commit-like hex ids, HTML comments and tags, and a few fixed names that contain digits."""
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    if m:
        text = text[m.end() :]
    text = _FENCE_RE.sub(" ", text)
    text = _COMMENT_RE.sub(" ", text)
    text = _HTML_TAG_RE.sub(" ", text)
    text = _LINK_TARGET_RE.sub("]", text)
    text = _URL_RE.sub(" ", text)
    text = _HEXISH_RE.sub(" ", text)
    text = _LABEL_RE.sub(" ", text)
    return text


def normalise_token(tok: str) -> str:
    return tok.replace(",", "")


def numeric_tokens(text: str) -> list[tuple[int, str]]:
    """(line_no, normalised token) for every number a reader sees as a number. Tokens glued to letters, underscores,
    '@' or '#' (seed0, k_max, s3.1) are names, not claims."""
    out: list[tuple[int, str]] = []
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


def allowed_tokens(paper: dict[str, Any]) -> set[str]:
    toks: set[str] = set()
    for s in paper.get("display", {}).values():
        for _, t in numeric_tokens(str(s)):
            toks.add(t)
    return toks


def template_number_findings(template_text: str) -> list[str]:
    """Numbers typed directly into a template (outside placeholders, fences, comments, URLs): there must be none."""
    body = PLACEHOLDER_RE.sub(" ", template_text)
    return [f"template line {ln}: typed number {tok}" for ln, tok in numeric_tokens(strip_non_prose(body))]


# ---------------------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------------------
HOME_PATH_RE = re.compile(r"(?i)(?:\b[a-z]:[\\/]+users[\\/]|/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+)")
EMAIL_RE = re.compile(r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
TOKEN_RES = (
    re.compile(r"\bhf_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:ak|as)-[A-Za-z0-9]{10,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


def load_denylist(path: Path | None) -> list[str]:
    """Lower-cased entries. The file is read by the caller-supplied path only; entries are never printed."""
    if path is None or not Path(path).is_file():
        return []
    out = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            out.append(s.lower())
    return out


def hygiene_findings(rel: str, text: str, denylist: Iterable[str], *, check_em_dash: bool = True) -> list[str]:
    """Findings for one file: em dash, denylisted strings (reported by number only), modal.com/apps, home path,
    email address, token-like string."""
    found: list[str] = []
    deny = list(denylist)
    for ln, line in enumerate(text.split("\n"), 1):
        if check_em_dash and EM_DASH in line:
            found.append(f"{rel}:{ln}: em dash")
        low = line.lower()
        if "modal.com/apps" in low:
            found.append(f"{rel}:{ln}: modal.com/apps URL")
        for i, entry in enumerate(deny, 1):
            if entry in low:
                found.append(f"{rel}:{ln}: denylist entry #{i}")
        if HOME_PATH_RE.search(line):
            found.append(f"{rel}:{ln}: home directory path")
        if EMAIL_RE.search(line):
            found.append(f"{rel}:{ln}: email address")
        if any(t.search(line) for t in TOKEN_RES):
            found.append(f"{rel}:{ln}: token-like string")
    return found


LOCAL_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]+[^\s\"'<>|]"  # drive-letter path
    r"|[\\/][Uu][Ss][Ee][Rr][Ss][\\/][A-Za-z0-9._-]+"  # a Users folder (either slash)
    r"|/home/(?!user\b|runner\b|ubuntu\b)[A-Za-z0-9._-]+"
)


def local_path_findings(rel: str, text: str) -> list[str]:
    """Drive-letter paths, Users folders and /home/<name> in published text (file:line only, never the text)."""
    return [f"{rel}:{ln}: local path" for ln, line in enumerate(text.split("\n"), 1) if LOCAL_PATH_RE.search(line)]


TEXT_SUFFIXES = {
    ".md",
    ".html",
    ".json",
    ".txt",
    ".py",
    ".svg",
    ".patch",
    ".jsonl",
    ".toml",
    ".tmpl",
    ".sha256",
    ".ini",
    ".cfg",
    ".log",
    ".sh",
    ".lock",
    "",
}
CACHE_DIRS = {".ruff_cache", "__pycache__", ".pytest_cache"}


def iter_files(root: Path) -> Iterable[Path]:
    for p in sorted(root.rglob("*")):
        if p.is_file() and ".git" not in p.parts and not CACHE_DIRS.intersection(p.parts):
            yield p


# ---------------------------------------------------------------------------------------
# HTML (README.md -> index.html, self-contained: one inline stylesheet, no script, no external request)
# ---------------------------------------------------------------------------------------
CSS = """
:root{color-scheme:light dark;--bg:#fff;--fg:#1b1f24;--muted:#57606a;--line:#d0d7de;--accent:#2457c5;--code:#f3f5f7;--box:#f6f8fa}
@media (prefers-color-scheme:dark){:root{--bg:#0f1318;--fg:#e6e9ee;--muted:#9aa4b0;--line:#2d343c;--accent:#7aa2f7;--code:#1a2028;--box:#151b22}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px;overflow-wrap:anywhere}
h1{font-size:1.7rem;line-height:1.25;margin:0 0 .6em}
h2{font-size:1.3rem;margin:1.8em 0 .5em;padding-bottom:.25em;border-bottom:1px solid var(--line)}
h3{font-size:1.1rem;margin:1.4em 0 .4em}
p,ul,ol,blockquote,.tw{margin:.7em 0}
li{margin:.25em 0}
a{color:var(--accent)}
code{font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--code);padding:.1em .35em;border-radius:4px;overflow-wrap:anywhere}
pre{background:var(--code);padding:12px;border-radius:6px;overflow-x:auto;max-width:100%}
pre code{background:none;padding:0;overflow-wrap:normal}
blockquote{border-left:4px solid var(--accent);background:var(--box);padding:.5em 1em;margin-left:0;margin-right:0}
blockquote p{margin:.3em 0}
.tw{overflow-x:auto;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top;overflow-wrap:normal;word-break:normal;max-width:30em}
th{background:var(--box)}
td:first-child,th:first-child{min-width:7em}
img{max-width:100%;height:auto}
.badge{display:inline-block;padding:.2em .8em;border-radius:999px;font-weight:700;letter-spacing:.02em;border:2px solid var(--line);background:var(--box)}
.badge-verified{border-color:#1a7f37;color:#1a7f37}
.badge-falsified{border-color:#cf222e;color:#cf222e}
.badge-inconclusive{border-color:#9a6700;color:#9a6700}
.badge-pending{border-color:var(--muted);color:var(--muted)}
.found{border-left:4px solid var(--accent);background:var(--box);padding:.2em 1em;border-radius:0 6px 6px 0;margin:1em 0}
.found p{margin:.5em 0}
details.prereg{border:1px solid var(--line);background:var(--box);border-radius:8px;padding:.2em 1em;margin:1em 0}
details.prereg>summary{cursor:pointer;font-weight:700;padding:.5em 0;color:var(--accent)}
details.prereg[open]>summary{border-bottom:1px solid var(--line);margin-bottom:.6em}
picture{display:block}
@media (max-width:600px){main{padding:16px 12px 48px}h1{font-size:1.4rem}table{font-size:.85rem}th,td{padding:5px 6px}}
"""


def render_html_text(text: str, rewrite_md_links: bool = False) -> str:
    from markdown_it import MarkdownIt

    text = _norm_nl(text)
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:
        front, body = m.group(1), text[m.end() :]
        title = re.search(r"^title:\s*(.+)$", front, re.M).group(1).strip()
    else:
        body = text
        title = next((ln[2:].strip() for ln in text.split("\n") if ln.startswith("# ")), "page")
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    rendered = md.render(body)
    rendered = rendered.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    if rewrite_md_links:  # only the two pages that have an html twin: README.md is index.html, REPORT.md is REPORT.html
        rendered = re.sub(r'href="(?:\./)?README\.md(#[^"]*)?"', r'href="index.html\1"', rendered)
        rendered = re.sub(r'href="(?:\./)?REPORT\.md(#[^"]*)?"', r'href="REPORT.html\1"', rendered)
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(title)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<main>\n"
        f"{rendered}</main>\n</body>\n</html>\n"
    )
