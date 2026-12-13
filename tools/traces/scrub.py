"""Deterministic scrubber for agent traces (T8).

Replaces PII, secrets and local identifiers with typed placeholders, then writes
``MANIFEST.csv`` (file, sha256, rows, redaction counts) and ``REDACTIONS.md`` (counts per
rule, never the redacted values).

Rule order (first match wins, later rules never see the replaced text):
tokens, emails, home paths, workspace/profile names, denylist.

Local-only inputs (never committed, never printed): a denylist (one literal per line, ``#``
comments) and a workspaces file (lines ``W<n> = ... profile <p>, workspace <w> ...``).

Usage::

    python tools/traces/scrub.py --in staging/raw --out staging/traces
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import ipaddress
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path

from trace_sources import find_sources

REPO_ROOT = Path(__file__).resolve().parents[2]
STAGING_ROOT = REPO_ROOT / "staging"

# Top-level rule keys, in application order (also the MANIFEST.csv column order).
RULES = ("TOKEN", "EMAIL", "HOME", "WORKSPACE", "DENYLIST")

PLACEHOLDER = {
    "TOKEN": "[TOKEN]",
    "EMAIL": "[EMAIL]",
    "HOME": "[HOME]",
    "WORKSPACE": "[WORKSPACE:Wn]",
    "DENYLIST": "[PII]",
    "IP": "[IP]",
    "ACCOUNT": "[ACCOUNT]",
    "ORG": "[ORG]",
}

RULE_DOC = {
    "TOKEN": "API keys and tokens: Hugging Face (`hf_`), Modal (`ak-`/`as-`), GitHub, "
    "OpenAI/Anthropic style (`sk-`), AWS, Google, Slack, JWTs, PEM private keys, bearer "
    "credentials, URL credentials and `key=value` secret assignments",
    "EMAIL": "e-mail addresses (regex)",
    "HOME": "user home folders: Windows (`X:\\Users\\<name>` in single, doubled and slash "
    "forms), MSYS (`/c/Users/<name>`), macOS (`/Users/<name>`), Linux (`/home/<name>`) and the "
    "dash-encoded Claude project folder form, plus the URL-encoded forms (`%5C`, `%2F`, `%3A`)",
    "WORKSPACE": "Modal workspace and profile names from the local workspaces file, mapped to "
    "their `W1`-`W4` labels",
    "DENYLIST": "every literal in the local denylist (case-insensitive, longest first)",
}

_NAME = r"[^\\/\s\"'`<>|:*?\[\],;(){}]+"
_SEP = r"(?:\\{1,4}|/)"
# URL-encoded forms (``C%3A%5CUsers%5Cname``, ``%2Fc%2FUsers%2Fname``): a separator is a slash, a
# backslash run or ``%5C`` / ``%2F``; a name stops at ``%`` so the following encoded separator stays.
_USEP = r"(?:\\{1,4}|/|%5[Cc]|%2[Ff])"
_UNAME = r"[^\\/\s\"'`<>|:*?\[\],;(){}%]+"

# (sub-rule, compiled regex, group to replace; 0 = whole match). Order matters.
_KEY_WORDS = r"(?:api[_-]?key|apikey|secret(?:[_-]?key)?|token|passw(?:or)?d|credential|access[_-]?key|private[_-]?key)s?"
TOKEN_RULES: list[tuple[str, re.Pattern[str], int]] = [
    (
        "pem",
        re.compile(
            r"-----BEGIN[ A-Z]*PRIVATE KEY-----(?:[\s\S]*?-----END[ A-Z]*PRIVATE KEY-----|[\s\S]*\Z)"
        ),
        0,
    ),
    ("hf", re.compile(r"(?<![A-Za-z0-9])hf_[A-Za-z0-9]{20,}"), 0),
    ("modal", re.compile(r"(?<![A-Za-z0-9])(?:ak|as)-(?=[A-Za-z0-9]*\d)[A-Za-z0-9]{16,}(?![A-Za-z0-9])"), 0),
    ("github", re.compile(r"(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})"), 0),
    ("sk", re.compile(r"(?<![A-Za-z0-9])sk-(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{20,}"), 0),
    ("aws", re.compile(r"(?<![A-Za-z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Za-z0-9])"), 0),
    ("google", re.compile(r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}"), 0),
    ("slack", re.compile(r"(?<![A-Za-z0-9])xox[abposr]-[A-Za-z0-9-]{10,}"), 0),
    ("jwt", re.compile(r"(?<![A-Za-z0-9])eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"), 0),
    ("bearer", re.compile(r"(?i)\b(?:bearer|basic)\s+([A-Za-z0-9._~+/=-]{20,})"), 1),
    ("url-credentials", re.compile(r"(?<=://)[^/\s:@\[\]<>]+:[^/\s@\[\]<>]{3,}(?=@)"), 0),
    (
        "assignment",
        re.compile(
            r"(?i)(?<![A-Za-z0-9])[A-Za-z0-9_.-]*?" + _KEY_WORDS + r"[\"']?[ \t]*[:=][ \t]*[\"']?"
            r"((?=[A-Za-z0-9_\-./+=~]*[A-Za-z])(?=[A-Za-z0-9_\-./+=~]*\d)[A-Za-z0-9_\-./+=~]{16,})"
        ),
        1,
    ),
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")

# Group 1 is the user-name part: flat mode replaces the whole match, raw mode keeps the prefix
# and replaces only the name (``C:\Users\<redacted:user>``).
HOME_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("windows", re.compile(rf"(?<![A-Za-z0-9])[A-Za-z]:{_SEP}(?i:Users){_SEP}({_NAME})")),
    ("msys", re.compile(rf"(?<![A-Za-z0-9_.])(?:/mnt)?/[A-Za-z]/(?i:Users)/({_NAME})")),
    ("macos", re.compile(rf"(?<![A-Za-z0-9_.~])/Users/({_NAME})")),
    ("linux", re.compile(rf"(?<![A-Za-z0-9_.~])/home/({_NAME})")),
    ("dash-encoded", re.compile(r"(?<![A-Za-z0-9])[A-Za-z]--Users-([^-\s/\\\"'.<>]+)")),
    (
        "url-windows",
        re.compile(rf"(?<![A-Za-z0-9])[A-Za-z](?::|%3[Aa]){_USEP}{{1,4}}(?i:Users){_USEP}{{1,4}}({_UNAME})"),
    ),
    (
        "url-msys",
        re.compile(rf"(?<![A-Za-z0-9_.])(?:(?:/|%2[Ff])mnt)?(?:/|%2[Ff])[A-Za-z](?:/|%2[Ff])(?i:Users)(?:/|%2[Ff])({_UNAME})"),
    ),
    ("url-posix", re.compile(rf"(?<![A-Za-z0-9_.~%])(?:/|%2[Ff])(?:Users|home)(?:/|%2[Ff])({_UNAME})")),
]

# Modal workspace names that are not in the local workspaces file (group 1 is the workspace).
MODAL_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("modal-url", re.compile(r"(?<![A-Za-z0-9])modal\.com/apps/([A-Za-z0-9][A-Za-z0-9_-]*)(?=/)")),
    ("modal-run", re.compile(r"(?<![A-Za-z0-9.-])([A-Za-z0-9][A-Za-z0-9-]*?)--[A-Za-z0-9-]+\.modal\.run")),
]

# Raw (``--raw``) mode: placeholders are ``<redacted:...>`` and the structure is left alone.
RULES_RAW = (*RULES, "IDENTITY", "IMAGE", "IP", "ACCOUNT", "ORG")
PLACEHOLDER_RAW = {
    "TOKEN": "<redacted:token>",
    "EMAIL": "<redacted:email>",
    "HOME": "<redacted:user>",
    "WORKSPACE": "<redacted:workspace>",
    "DENYLIST": "<redacted:denylist>",
    "IDENTITY": "<redacted:name>",
    "IMAGE": "<redacted:image>",
    "BINARY": "<redacted:binary>",
    "IP": "<redacted:ip>",
    "ACCOUNT": "<redacted:account>",
    "ORG": "<redacted:org>",
}
RULE_DOC_RAW = {
    **RULE_DOC,
    "HOME": RULE_DOC["HOME"] + "; only the user-name part is replaced",
    "WORKSPACE": RULE_DOC["WORKSPACE"] + "; also workspace names inside `modal.com/apps/` URLs and "
    "`*.modal.run` host names (labels kept as `<redacted:workspace:Wn>`)",
    "IDENTITY": "the user's real name (and its parts) and the local part of the git e-mail, read from "
    "`git config` at run time; plus whole tokens that contain a 5-character prefix or suffix of any name "
    "part or a known e-mail local part, or that are glued to a redaction placeholder (UUIDs, hex digests "
    "and long base64-like blobs are never touched by this token rule)",
    "IMAGE": "base64 image/binary payloads (the block, its type and media type stay)",
    "IP": "IP addresses: every IPv6 address (valid, with at least 3 colons, full or compressed) and every "
    "global IPv4 address that appears in an address context (the words IP/address/host/client/remote/ssh/ping/"
    "curl, `://`, `@`, or a trailing port); four-part version strings and private or loopback "
    "addresses are left alone",
    "ACCOUNT": "the Anthropic account id (`accountUuid`) and the per-credential `account` hashes of the "
    "api-request records, and the logged-in Hub user's id, replaced wherever the exact value occurs, "
    "and any hex run holding a 12-character piece of one of them (a printed prefix or suffix)",
    "ORG": "the Anthropic organisation id (`organizationUuid`), replaced wherever the exact value occurs, "
    "and any hex run holding a 12-character piece of it",
}

# Fields whose string value is opaque base64 (thinking-block signatures, encrypted reasoning): kept verbatim in raw mode.
OPAQUE_FIELDS = frozenset({"signature", "encrypted_content"})

# -- IP addresses -----------------------------------------------------------------------------
_IPV4_RE = re.compile(r"(?<![\w.-])(?:\d{1,3}\.){3}\d{1,3}(?!\w|\.\d)")
_IPV6_RE = re.compile(r"(?<![0-9A-Za-z:.])(?:[0-9A-Fa-f]{0,4}:){2,}[0-9A-Fa-f:.]*(?![0-9A-Za-z])")
_IP_CONTEXT_RE = re.compile(
    r"(?:\bip(?:v4)?\b|\bip[ _-]?addr|\baddress|://|@|\binet\b|nameserver|\bssh\b|\bping\b|\bcurl\b|\bwget\b"
    r"|\bremote\b|\bclient\b|\bhost(?:name)?\b)",
    re.IGNORECASE,
)
_PLACEHOLDER_IN_TEXT_RE = re.compile(r"<redacted:[A-Za-z0-9:_-]*>|\[[A-Z]+(?::[A-Za-z0-9]+)?\]")
_PORT_RE = re.compile(r":\d{2,5}\b")


def ip_spans(text: str) -> list[tuple[int, int, str]]:
    """(start, end, kind) of every IP address to redact in ``text``; kind is ``ipv4`` or ``ipv6``.

    IPv6: a valid address with at least 3 colons (so ``12:34:56``, MAC addresses and hashes do not
    match). IPv4: four octets 0-255, a global address (not private, loopback, link-local or documentation)
    and either an address-like word within 48 characters before it, or a port right after it. That keeps
    version strings (``9.1.0.70``, ``torch==2.1.0.1``) out.
    """
    out: list[tuple[int, int, str]] = []
    if ":" in text:
        for m in _IPV6_RE.finditer(text):
            cand = m.group(0)
            for _ in range(3):
                if cand.count(":") >= 3:
                    try:
                        ipaddress.IPv6Address(cand)
                    except ValueError:
                        pass
                    else:
                        out.append((m.start(), m.start() + len(cand), "ipv6"))
                        break
                if cand and cand[-1] in ".:":
                    cand = cand[:-1]
                else:
                    break
    if "." in text:
        for m in _IPV4_RE.finditer(text):
            try:
                addr = ipaddress.IPv4Address(m.group(0))
            except ValueError:
                continue
            if not addr.is_global:
                continue
            # context window: 48 characters before, with placeholders removed first (the "ip" in `<redacted:ip>`
            # is no context, and a window must not start in the middle of one)
            before = _PLACEHOLDER_IN_TEXT_RE.sub(" ", text[max(0, m.start() - 160) : m.start()])[-48:]
            if _IP_CONTEXT_RE.search(before) or _PORT_RE.match(text, m.end()):
                out.append((m.start(), m.end(), "ipv4"))
    return sorted(out)


class IpPattern:
    """A ``finditer`` look-alike over ``ip_spans`` so verify.py can scan with it like with a regex."""

    class _Hit:
        def __init__(self, start: int, end: int):
            self._s, self._e = start, end

        def start(self, group: int = 0) -> int:
            return self._s

        def end(self, group: int = 0) -> int:
            return self._e

    def finditer(self, text: str):
        return (self._Hit(a, b) for a, b, _ in ip_spans(text))


_UUID_FULL_RE = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
_HASH64_RE = re.compile(r"[0-9a-fA-F]{64}")


def collect_account_values(sources: Iterable[Path]) -> dict[str, str]:
    """Exact account and organisation ids found in the given JSONL files, lower-cased, mapped to ACCOUNT / ORG.

    Reads ``accountUuid`` and ``organizationUuid`` (UUID-shaped string values, in any record) and the
    ``account`` field of api-request records (a 64-hex per-credential hash). The values are for in-memory
    use only; callers must never print or store them.
    """
    found: dict[str, str] = {}
    for path in sources:
        with open(path, encoding="utf-8", errors="replace", newline="\n") as f:
            for line in f:
                if "accountUuid" not in line and "organizationUuid" not in line and '"account"' not in line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                stack = [obj]
                while stack:
                    o = stack.pop()
                    if isinstance(o, list):
                        stack.extend(o)
                    elif isinstance(o, dict):
                        for k, v in o.items():
                            if isinstance(v, str):
                                if k == "accountUuid" and _UUID_FULL_RE.fullmatch(v):
                                    found[v.lower()] = "ACCOUNT"
                                elif k == "organizationUuid" and _UUID_FULL_RE.fullmatch(v):
                                    found[v.lower()] = "ORG"
                                elif k == "account" and _HASH64_RE.fullmatch(v):
                                    found[v.lower()] = "ACCOUNT"
                            else:
                                stack.append(v)
    return found


_B64_RE = re.compile(r"[A-Za-z0-9+/=\r\n]+")
B64_MIN = 4096

# Reviewed gitleaks false positives. Single source of truth: verify.py turns these into a gitleaks
# allowlist (generic-api-key only, matched against the flagged value) and write_redactions()
# lists them under "justifications". (regex over the flagged value, justification)
GITLEAKS_ALLOW: list[tuple[str, str]] = [
    (
        r"^[a-z][a-z0-9]*(-[a-z0-9]+)*-20[0-9]{2}-?[0-9]{2}-?[0-9]{2}$",
        "public Anthropic API beta flag names (the `betas` array in request metadata, e.g. "
        "`oauth-2025-04-20`): a lower-case kebab-case name ending in a date and nothing else, so any "
        "other value next to it (a key, a longer or differently shaped token) is still reported",
    ),
    (
        r"^[a-z][0-9]+[a-z]*-w[0-9]-[0-9]{1,2}(-[a-z0-9]+)*$",
        "run_key values are our own run identifiers (task, workspace label, ordinal, stage), not credentials",
    ),
    (
        r"^[A-Za-z]+-[0-9]+(\.[0-9]+)?B-Instruct(-v[0-9]+(\.[0-9]+)*)?$",
        "public model names quoted in prose (same reviewed false positive as .gitleaksignore)",
    ),
]

# Like GITLEAKS_ALLOW but matched against the whole flagged match (``regexTarget = "match"``). The scanner
# keys on the word "oauth" in a beta flag name and may end its value in the middle of the next flag
# (``oauth-2025-04-20","interleaved-thinking-2``), so the value alone is not a flag name.
_BETA_FLAG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*-20[0-9]{2}-?[0-9]{2}-?[0-9]{2}"
_BETA_JOIN = r'\\*",\\*"'
_BETA_CUT = r"[a-z]+(?:-[a-z]+)*-?(?:[0-9]{1,4}(?:-[0-9]{0,2}){0,2})?"
GITLEAKS_ALLOW_MATCH: list[tuple[str, str]] = [
    (
        rf"^{_BETA_FLAG}(?:{_BETA_JOIN}{_BETA_FLAG})*(?:{_BETA_JOIN}{_BETA_CUT})?$",
        "beta flag names side by side in the JSON `betas` array, the last one possibly cut short by the scanner: "
        "the whole match is one or more names of the exact shape of the first pattern joined only by a quote, "
        "comma and quote, then optionally lower-case letters and hyphens with at most a partial date",
    ),
]

_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")


def fix_surrogates(text: str) -> str:
    """Replace lone surrogates with U+FFFD, as ``Scrubber.scrub`` does."""
    if _SURROGATE_RE.search(text):
        return text.encode("utf-16", "surrogatepass").decode("utf-16", "replace")
    return text
_STOP_NAMES = {"name", "pending", "tbd", "none", "unknown", "todo"}


def load_denylist(path: Path | None) -> list[str]:
    """Literals from the local denylist; blank lines and ``#`` comments are skipped."""
    if path is None or not path.is_file():
        return []
    out: list[str] = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def load_workspaces(path: Path | None) -> dict[str, str]:
    """Map lower-cased workspace/profile name -> ``W<n>`` label.

    Only lines of the form ``W<n> = ...`` are read; the tokens after the words ``profile``
    and ``workspace`` are the names. Placeholder words (``name``, ``pending``) are skipped so
    a not-yet-created account (W4) is tolerated.
    """
    if path is None or not path.is_file():
        return {}
    out: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*(W\d+)\s*=\s*(.*)$", raw)
        if not m:
            continue
        label, rest = m.group(1), m.group(2)
        for name in re.findall(r"\b(?:profile|workspace)\s+([A-Za-z0-9][A-Za-z0-9_-]*)", rest):
            if name.lower() not in _STOP_NAMES:
                out.setdefault(name.lower(), label)
    return out


def denylist_pattern(entry: str) -> re.Pattern[str]:
    """Case-insensitive pattern for one literal; words may be joined by space, ``_``, ``.``, ``-``."""
    words = entry.split()
    return re.compile(r"[\s_.\-]*".join(re.escape(w) for w in words), re.IGNORECASE)


def workspace_pattern(names: list[str]) -> re.Pattern[str] | None:
    if not names:
        return None
    parts = []
    for n in sorted(names, key=len, reverse=True):
        e = re.escape(n)
        parts.append(e if len(n) >= 8 else rf"(?<![A-Za-z0-9]){e}(?![A-Za-z0-9])")
    return re.compile("|".join(parts), re.IGNORECASE)


def identity_literals(name: str | None, email: str | None) -> list[str]:
    """Literals that identify the user, from a git identity: full name, name parts, e-mail local part."""
    out: list[str] = []
    name = (name or "").strip()
    if name:
        out.append(name)
        out += [w for w in name.split() if len(w) >= 4]
    local = (email or "").strip().split("@")[0]
    if len(local) >= 5:
        out.append(local)
    return list(dict.fromkeys(out))


def git_identity() -> list[str]:
    """Identity literals from ``git config user.name`` / ``user.email`` (read at run time, never stored)."""

    def get(key: str) -> str:
        try:
            r = subprocess.run(["git", "config", key], capture_output=True, text=True, check=False)
        except OSError:
            return ""
        return r.stdout.strip() if r.returncode == 0 else ""

    return identity_literals(get("user.name"), get("user.email"))


def identity_pattern(entry: str) -> re.Pattern[str]:
    """Like ``denylist_pattern`` but only on word boundaries (name parts are short common strings)."""
    return re.compile(rf"(?<![A-Za-z0-9]){denylist_pattern(entry).pattern}(?![A-Za-z0-9])", re.IGNORECASE)


# -- token-level identity redaction (stems, e-mail local parts, glued placeholders) -----------------
STEM_LEN = 5
_CONN = "._%+-"  # characters allowed inside a token besides letters and digits
_TOKEN_CHAR = r"[A-Za-z0-9._%+-]"
# Local parts that are role words, not people: never treated as an identity (too common as words).
ROLE_LOCALS = frozenset(
    "noreply no-reply donotreply do-not-reply support admin administrator info hello contact team git root "
    "user users test testing example sales security press help mail email postmaster webmaster notifications "
    "notification billing feedback privacy abuse service services account accounts office hostmaster bounce "
    "bounces newsletter updates alerts review reviews reviewer copilot claude anthropic".split()
)
_ALLOW_BEFORE = r"(?<![A-Za-z0-9_.-])"
_ALLOW_AFTER = r"(?![A-Za-z0-9_-])"
_SENTINEL_RE = re.compile("(\\d+)")

# Opaque identifiers: UUIDs, long hex digests and long mixed-case base64-like blobs. A short identity
# stem can occur in them by chance, and replacing a whole id would break links such as ``parentUuid``
# or ``tool_use_id``, so the residue pass (and the verify scan) look past them. A real name inside one
# is still caught by the literal rules.
_HEX = "[0-9A-Fa-f]"
OPAQUE_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    rf"{_HEX}{{8}}-{_HEX}{{4}}-{_HEX}{{4}}-{_HEX}{{4}}-{_HEX}{{12}}"
    rf"|{_HEX}{{16,}}"
    r"|(?=[A-Za-z0-9+]*[A-Z])(?=[A-Za-z0-9+]*[a-z])(?=[A-Za-z0-9+]*\d)[A-Za-z0-9+]{40,}"
    r")(?![A-Za-z0-9])"
)


def mask_opaque(text: str) -> str:
    """``text`` with every opaque identifier (see ``OPAQUE_RE``) blanked out, same length."""
    return OPAQUE_RE.sub(lambda m: " " * len(m.group(0)), text)



def derive_stems(literals: Iterable[str], length: int = STEM_LEN) -> list[str]:
    """First and last ``length`` characters (lower-cased) of every alphanumeric part of every literal.

    Parts shorter than ``length`` and all-digit stems are skipped (they stay literal-only matches).
    A token that contains a longer prefix or suffix of a part also contains its ``length`` stem, so
    these stems cover every prefix and suffix of ``length`` or more characters.
    """
    stems: set[str] = set()
    for lit in literals:
        for part in re.findall(r"[^\W_]+", lit):
            if len(part) < length:
                continue
            for s in (part[:length].lower(), part[-length:].lower()):
                if not s.isdigit():
                    stems.add(s)
    return sorted(stems)


def derive_short_parts(literals: Iterable[str], length: int = STEM_LEN - 1) -> list[str]:
    """Alphabetic parts of exactly ``length`` characters (lower-cased), e.g. a four-letter surname.

    Too short for a 5-character stem, but still redacted when glued to other letters (``<part>xyz``);
    the whole-word literal rule alone would miss that. Digits-only parts are skipped.
    """
    out = {p.lower() for lit in literals for p in re.findall(r"[^\W_]+", lit) if len(p) == length and not p.isdigit()}
    return sorted(out)


def local_part_variants(local: str, min_len: int = 6) -> set[str]:
    """The local part of an e-mail address and its ``+``/``_`` pieces, minus role words and short pieces."""
    out: set[str] = set()
    for cand in (local, *re.split(r"[+_]", local)):
        c = cand.strip().lower()
        if len(c) >= min_len and c not in ROLE_LOCALS and not c.isdigit() and re.fullmatch(r"[a-z0-9._%+-]+", c):
            out.add(c)
    return out


def collect_email_locals(sources: Iterable[Path]) -> set[str]:
    """Local parts of every e-mail address found in the string values of the given JSONL files.

    Used so that a person's address typed without its ``@part`` elsewhere is redacted too. The values
    are returned for in-memory use only; callers must never print or store them.
    """
    found: set[str] = set()
    for path in sources:
        with open(path, encoding="utf-8", errors="replace", newline="\n") as f:
            for line in f:
                if "@" not in line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                stack = [obj]
                while stack:
                    o = stack.pop()
                    if isinstance(o, str):
                        if "@" in o:
                            for m in EMAIL_RE.finditer(o):
                                found |= local_part_variants(m.group(0).split("@")[0])
                    elif isinstance(o, list):
                        stack.extend(o)
                    elif isinstance(o, dict):
                        stack.extend(o.values())
    return found


def hf_username() -> str | None:
    """The Hub account name of the logged-in user (``HfApi().whoami()``), or None if unavailable.

    That name is public (every published Space lives under it), so the scrubber keeps it.
    """
    try:
        from huggingface_hub import HfApi

        name = HfApi().whoami().get("name")
        return name if isinstance(name, str) and name else None
    except Exception:  # offline, not logged in, library missing: nothing is allowed then
        return None


def hf_user_id() -> str | None:
    """The Hub account id (24 hex characters) of the logged-in user, or None if unavailable."""
    try:
        from huggingface_hub import HfApi

        uid = HfApi().whoami().get("id")
        return uid if isinstance(uid, str) and uid else None
    except Exception:
        return None


class Scrubber:
    """Applies all rules to strings; counts are accumulated per sub-rule in ``counts``.

    ``style="flat"`` (default) writes ``[TOKEN]``-style placeholders and replaces whole home paths;
    ``style="raw"`` writes ``<redacted:...>`` placeholders and replaces only the user-name part of a
    home path. ``identity`` literals (the user's name, see ``git_identity``) are applied last.

    After the literal rules a token-level pass removes what they leave behind: every maximal token
    (``[A-Za-z0-9._%+-]+``, a placeholder counts as part of a token) that contains an identity stem
    (see ``derive_stems``) or a known e-mail local part, or that is glued to an identity placeholder,
    becomes a single placeholder. ``allow`` names (e.g. the public Hub user name) are exempt from
    every identity rule except e-mail and token detection.
    """

    def __init__(
        self,
        denylist: list[str] | None = None,
        workspaces: dict[str, str] | None = None,
        style: str = "flat",
        identity: list[str] | None = None,
        allow: list[str] | None = None,
        email_locals: Iterable[str] | None = None,
        stem_exempt: Iterable[str] | None = None,
        exact: Mapping[str, str] | None = None,
    ):
        if style not in ("flat", "raw"):
            raise ValueError(style)
        self.style = style
        self.ph = PLACEHOLDER_RAW if style == "raw" else PLACEHOLDER
        self.denylist = sorted(set(denylist or []), key=len, reverse=True)
        self.workspaces = dict(workspaces or {})
        self.identity = sorted(set(identity or []), key=len, reverse=True)
        self._deny = [denylist_pattern(e) for e in self.denylist]
        self._ident = [identity_pattern(e) for e in self.identity]
        self._ws = workspace_pattern(list(self.workspaces))
        self.allow = sorted({a for a in (allow or []) if len(a) >= 3}, key=len, reverse=True)
        self._allow_re = (
            re.compile(_ALLOW_BEFORE + "(?:" + "|".join(re.escape(a) for a in self.allow) + ")" + _ALLOW_AFTER, re.IGNORECASE)
            if self.allow
            else None
        )
        exempt = {x.lower() for x in stem_exempt or []}
        self.exempt = frozenset(exempt)
        stems = {*derive_stems([*self.denylist, *self.workspaces, *self.identity]), *derive_short_parts(self.identity)}
        self.stems = sorted(x for x in stems if x not in exempt)
        self.stem_hits: Counter[int] = Counter()  # index into ``stems`` -> tokens redacted for that stem
        self._stem_re = re.compile("|".join(re.escape(s) for s in self.stems), re.IGNORECASE) if self.stems else None
        self.email_locals: set[str] = set()
        self._local_re: re.Pattern[str] | None = None
        self.add_email_locals(email_locals or [])
        if self.style == "raw":
            ws = re.escape("<redacted:workspace") + r"(?::[A-Za-z0-9]+)?" + re.escape(">")
            ident_ph = "|".join(re.escape(self.ph[k]) for k in ("DENYLIST", "IDENTITY")) + "|" + ws
        else:
            ident_ph = re.escape(self.ph["DENYLIST"]) + r"|\[WORKSPACE(?::W[0-9]+)?\]"
        self._ident_ph_re = re.compile(ident_ph)
        self._token_re = re.compile(rf"(?:{_TOKEN_CHAR}|{ident_ph})+")
        # exact values (account / organisation ids), replaced wherever they occur; value -> ACCOUNT | ORG
        self.exact = {k.lower(): v for k, v in (exact or {}).items() if len(k) >= 8}
        self._exact_re = (
            re.compile("|".join(re.escape(k) for k in sorted(self.exact, key=len, reverse=True)), re.IGNORECASE)
            if self.exact
            else None
        )
        # partial copies of those ids (a printed prefix or suffix): any hex run that contains a 12-character
        # window of a known id is replaced whole; value windows are taken with and without hyphens
        wins: dict[str, str] = {}
        for k, kind in self.exact.items():
            for form in {k, k.replace("-", "")}:
                for i in range(len(form) - 11):
                    wins.setdefault(form[i : i + 12], kind)
        self._frag_kind = wins
        self._frag_re = (
            re.compile("[0-9a-f-]*(?:" + "|".join(re.escape(w) for w in sorted(wins)) + ")[0-9a-f-]*", re.IGNORECASE)
            if wins
            else None
        )
        self._frag_win_re = re.compile("|".join(re.escape(w) for w in sorted(wins)), re.IGNORECASE) if wins else None
        glue = "|".join(re.escape(self.ph[k]) for k in ("EMAIL", "TOKEN", "ACCOUNT", "ORG"))
        self._glue_re = re.compile(rf"[A-Za-z0-9]*({glue})[A-Za-z0-9]*")
        self.counts: Counter[str] = Counter()
        self.events = 0  # total number of substitutions so far (lets callers detect "line unchanged")

    def add_email_locals(self, locals_: Iterable[str]) -> None:
        """Add e-mail local parts (as from ``collect_email_locals``) to the token-level pass."""
        for loc in locals_:
            self.email_locals |= local_part_variants(loc) - self.exempt
        self._local_re = (
            re.compile("|".join(re.escape(x) for x in sorted(self.email_locals, key=len, reverse=True)), re.IGNORECASE)
            if self.email_locals
            else None
        )

    # -- string level -------------------------------------------------------------------
    def scrub(self, text: str) -> str:
        if _SURROGATE_RE.search(text):
            text = fix_surrogates(text)
            self._bump("ENCODING", "surrogate", 1)
        text = self._exact(text)
        text = self._tokens(text)
        text, n = EMAIL_RE.subn(self.ph["EMAIL"], text)
        self._bump("EMAIL", "email", n)
        text = self._ips(text)
        kept: list[str] = []
        if self._allow_re is not None and "" not in text:
            text = self._allow_re.sub(lambda m: self._keep(kept, m.group(0)), text)
        text = self._home(text)
        text = self._workspace(text)
        for pat in self._deny:
            text, n = pat.subn(self.ph["DENYLIST"], text)
            self._bump("DENYLIST", "denylist", n)
        for pat in self._ident:
            text, n = pat.subn(self.ph["IDENTITY"] if self.style == "raw" else self.ph["DENYLIST"], text)
            self._bump("IDENTITY", "name", n)
        text = self._residue(text)
        text = self._glued(text)
        if kept:
            text = _SENTINEL_RE.sub(lambda m: kept[int(m.group(1))] if int(m.group(1)) < len(kept) else "", text)
        return text

    @staticmethod
    def _keep(kept: list[str], value: str) -> str:
        kept.append(value)
        return f"{len(kept) - 1}"

    def _residue(self, text: str) -> str:
        """Replace tokens that contain an identity stem/local part or are glued to an identity placeholder."""
        if not (
            (self._stem_re and self._stem_re.search(text))
            or (self._local_re and self._local_re.search(text))
            or self._ident_ph_re.search(text)
        ):
            return text

        def repl(m: re.Match[str]) -> str:
            tok = m.group(0)
            core = tok.lstrip(_CONN)
            lead = tok[: len(tok) - len(core)]
            core = core.rstrip(_CONN)
            tail = tok[len(lead) + len(core) :]
            phs = [p.group(0) for p in self._ident_ph_re.finditer(core)]
            bare = mask_opaque(self._ident_ph_re.sub("", core))
            hit = self._stem_re.search(bare) if self._stem_re else None
            if hit:
                self.stem_hits[self.stems.index(hit.group(0).lower())] += 1
                self._bump("IDENTITY", "stem", 1)
                return lead + (phs[0] if phs else self.ph["IDENTITY"] if self.style == "raw" else self.ph["DENYLIST"]) + tail
            if self._local_re and self._local_re.search(bare):
                self._bump("IDENTITY", "localpart", 1)
                return lead + (phs[0] if phs else self.ph["IDENTITY"] if self.style == "raw" else self.ph["DENYLIST"]) + tail
            if phs and (bare or len(phs) > 1):
                self._bump("IDENTITY", "glued", 1)
                return lead + phs[0] + tail
            return tok

        return self._token_re.sub(repl, text)

    def _exact(self, text: str) -> str:
        """Replace every occurrence of a known account or organisation id (case-insensitive)."""
        if self._exact_re is None:
            return text

        def repl(m: re.Match[str]) -> str:
            kind = self.exact[m.group(0).lower()]
            self._bump(kind, "value", 1)
            return self.ph[kind]

        text = self._exact_re.sub(repl, text)
        if self._frag_re is None:
            return text

        def frag(m: re.Match[str]) -> str:
            w = self._frag_win_re.search(m.group(0))
            kind = self._frag_kind[w.group(0).lower()] if w else "ACCOUNT"
            self._bump(kind, "fragment", 1)
            return self.ph[kind]

        return self._frag_re.sub(frag, text)

    def _ips(self, text: str) -> str:
        # Repeated until nothing is left: replacing an address changes the context window of the next one,
        # and the result must be stable (a second scrub of the output must not find more).
        for _ in range(8):
            spans = ip_spans(text)
            if not spans:
                break
            for a, b, kind in reversed(spans):
                text = text[:a] + self.ph["IP"] + text[b:]
                self._bump("IP", kind, 1)
        return text

    def _glued(self, text: str) -> str:
        """Absorb letters and digits stuck to an e-mail, token, account or organisation placeholder."""
        if not any(self.ph[k] in text for k in ("EMAIL", "TOKEN", "ACCOUNT", "ORG")):
            return text

        def repl(m: re.Match[str]) -> str:
            if m.group(0) != m.group(1):
                self._bump("IDENTITY", "glued", 1)
            return m.group(1)

        return self._glue_re.sub(repl, text)

    def _bump(self, rule: str, sub: str, n: int) -> None:
        if n:
            self.events += n
            self.counts[rule] += n
            self.counts[f"{rule}:{sub}"] += n

    def _tokens(self, text: str) -> str:
        for sub, pat, group in TOKEN_RULES:
            n = 0

            def repl(m: re.Match[str], group: int = group) -> str:
                nonlocal n
                n += 1
                if group == 0:
                    return self.ph["TOKEN"]
                s, e = m.span(0)
                gs, ge = m.span(group)
                return m.group(0)[: gs - s] + self.ph["TOKEN"] + m.group(0)[ge - s :]

            text = pat.sub(repl, text)
            self._bump("TOKEN", sub, n)
        return text

    def _home(self, text: str) -> str:
        for sub, pat in HOME_RULES:
            if self.style == "raw":
                n = 0

                def repl(m: re.Match[str]) -> str:
                    nonlocal n
                    n += 1
                    s = m.start()
                    return m.group(0)[: m.start(1) - s] + self.ph["HOME"] + m.group(0)[m.end(1) - s :]

                text = pat.sub(repl, text)
            else:
                text, n = pat.subn(self.ph["HOME"], text)
            self._bump("HOME", sub, n)
        return text

    def _ws_label(self, label: str | None) -> str:
        if self.style == "raw":
            return f"<redacted:workspace:{label}>" if label else self.ph["WORKSPACE"]
        return f"[WORKSPACE:{label}]" if label else "[WORKSPACE]"

    def _workspace(self, text: str) -> str:
        if self._ws is not None:
            n = 0

            def repl(m: re.Match[str]) -> str:
                nonlocal n
                n += 1
                return self._ws_label(self.workspaces[m.group(0).lower()])

            text = self._ws.sub(repl, text)
            self._bump("WORKSPACE", "workspace", n)
        for sub, pat in MODAL_RULES:
            n = 0

            def repl2(m: re.Match[str]) -> str:
                nonlocal n
                n += 1
                s = m.start()
                return m.group(0)[: m.start(1) - s] + self._ws_label(None) + m.group(0)[m.end(1) - s :]

            text = pat.sub(repl2, text)
            self._bump("WORKSPACE", sub, n)
        return text

    # -- tree level ---------------------------------------------------------------------
    def scrub_tree(self, obj):
        """Scrub every string value of a JSON-like object (keys are fixed schema names)."""
        if isinstance(obj, str):
            return self.scrub(obj)
        if isinstance(obj, list):
            return [self.scrub_tree(v) for v in obj]
        if isinstance(obj, dict):
            return {k: self.scrub_tree(v) for k, v in obj.items()}
        return obj

    def scrub_json(self, obj):
        """Raw mode: like ``scrub_tree`` but keys are scrubbed too and base64 payloads are replaced.

        The structure (key order, types, list lengths) is never changed. A dict that is a base64
        block (``type`` is ``base64`` or ``image`` and ``data`` is a string) keeps every field but
        its ``data``; any other pure-base64 string of at least ``B64_MIN`` characters is replaced
        as well.
        """
        if isinstance(obj, str):
            if len(obj) >= B64_MIN and _B64_RE.fullmatch(obj):
                self._bump("IMAGE", "binary", 1)
                return self.ph["BINARY"]
            return self.scrub(obj)
        if isinstance(obj, list):
            return [self.scrub_json(v) for v in obj]
        if isinstance(obj, dict):
            blob = obj.get("type") in ("base64", "image") and isinstance(obj.get("data"), str)
            out = {}
            for k, v in obj.items():
                if blob and k == "data":
                    media = str(obj.get("media_type") or obj.get("mimeType") or "")
                    is_img = obj.get("type") == "image" or media.startswith("image/")
                    self._bump("IMAGE", "image" if is_img else "binary", 1)
                    out[self.scrub(k)] = self.ph["IMAGE" if is_img else "BINARY"]
                elif k in OPAQUE_FIELDS and isinstance(v, str):
                    out[self.scrub(k)] = v  # opaque base64 (signature, encrypted reasoning): never altered
                else:
                    out[self.scrub(k)] = self.scrub_json(v)
            return out
        return obj


def build_scrubber(
    denylist: Path | None,
    workspaces: Path | None,
    style: str,
    sources: list[Path],
    allow: list[str] | None = None,
    use_hf: bool = True,
    stem_allow: Path | None = None,
) -> Scrubber:
    """The Scrubber every entry point uses: local lists, git identity, public Hub name, e-mail local parts.

    ``stem_allow`` is a local file (same format as the denylist) of derived stems that turned out to be
    ordinary words and must not be redacted. ``sources`` are the transcript directories scanned once for e-mail addresses so that a local part
    typed without its domain is redacted as well. The Hub user name (``hf_username``) and any
    ``allow`` names are kept as they are public.
    """
    names = list(allow or [])
    exact = collect_account_values(p for p, *_ in find_sources(sources))
    if use_hf and (hub := hf_username()):
        names.append(hub)
        if uid := hf_user_id():
            exact.setdefault(uid.lower(), "ACCOUNT")
    sc = Scrubber(
        load_denylist(denylist),
        load_workspaces(workspaces),
        style=style,
        identity=git_identity(),
        allow=names,
        stem_exempt=load_denylist(stem_allow),
        exact=exact,
    )
    sc.add_email_locals(collect_email_locals(p for p, *_ in find_sources(sources)))
    return sc


# -- filesystem helpers -------------------------------------------------------------------
def ensure_under(root: Path, path: Path) -> Path:
    """Resolve ``path`` and fail unless it is ``root`` or below it (guards every write)."""
    r, p = root.resolve(), path.resolve()
    if p != r and r not in p.parents:
        raise SystemExit(f"refusing to write outside staging: {p}")
    return p


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def count_rows(text: str) -> int:
    return text.count("\n") + (1 if text and not text.endswith("\n") else 0)


def dump_row(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def scrub_file(sc: Scrubber, src: Path, dst: Path) -> tuple[int, Counter[str]]:
    """Scrub one file into ``dst``; returns (rows, redaction counts for this file)."""
    before = Counter(sc.counts)
    if src.suffix == ".jsonl":
        lines = []
        with open(src, encoding="utf-8", newline="") as f:
            for line in f:
                line = line.strip()
                if line:
                    lines.append(dump_row(sc.scrub_tree(json.loads(line))))
        out = "\n".join(lines) + ("\n" if lines else "")
        rows = len(lines)
    else:
        out = sc.scrub(src.read_text(encoding="utf-8", errors="replace"))
        rows = count_rows(out)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    delta = Counter({k: v - before.get(k, 0) for k, v in sc.counts.items() if v != before.get(k, 0)})
    return rows, delta


def write_manifest(
    out_dir: Path,
    entries: list[dict],
    rules: tuple[str, ...] = RULES,
    count_col: str = "rows",
    extra: tuple[str, ...] = (),
) -> Path:
    """MANIFEST.csv: ``file, sha256, <count_col>, <one column per rule>``.

    Raw mode (``count_col="lines"``) writes ``file, lines, sha256, <rules>, <extra columns>``; ``extra``
    columns are read from each entry (blank when absent).
    """
    path = out_dir / "MANIFEST.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if count_col == "lines":
            w.writerow(["file", "lines", "sha256", *rules, *extra])
        else:
            w.writerow(["file", "sha256", count_col, *rules])
        for e in entries:
            counts = [e["counts"].get(r, 0) for r in rules]
            if count_col == "lines":
                w.writerow([e["file"], e["rows"], e["sha256"], *counts, *(e.get(x, "") for x in extra)])
            else:
                w.writerow([e["file"], e["sha256"], e["rows"], *counts])
    return path


def write_redactions_raw(out_dir: Path, totals: Counter[str], n_files: int, n_lines: int, inputs: dict[str, int]) -> Path:
    """REDACTIONS.md for raw mode: counts by rule and sub-rule only, never the redacted values."""
    lines = [
        "# REDACTIONS",
        "",
        "Raw agent traces: the session files exactly as Claude Code saved them, with keys and personal "
        "data replaced by `<redacted:...>` placeholders inside string values. Only counts are listed "
        "here, never the redacted values. Per-file counts are in `MANIFEST.csv`. Rules run in the order "
        "shown; text replaced by an earlier rule is not seen by later rules.",
        "",
        "| Rule | Placeholder | Matches | Total |",
        "|---|---|---|---|",
    ]
    for r in RULES_RAW:
        ph = "`<redacted:workspace:Wn>`, `<redacted:workspace>`" if r == "WORKSPACE" else f"`{PLACEHOLDER_RAW[r]}`"
        lines.append(f"| {r} | {ph} | {RULE_DOC_RAW[r]} | {totals.get(r, 0)} |")
    lines += ["", "## Breakdown by sub-rule", "", "| Sub-rule | Count |", "|---|---|"]
    subs = sorted(k for k in totals if ":" in k)
    lines += [f"| `{k}` | {totals[k]} |" for k in subs] or ["| (none) | 0 |"]
    lines += ["", "## Inputs", "", f"- Session files: {n_files}", f"- JSONL lines: {n_lines}"]
    lines += [f"- {k}: {inputs[k]}" for k in sorted(inputs)]
    lines += [
        "",
        "## What was not changed",
        "",
        "Nothing else. Lines, key order, tool calls, tool results (not truncated), reasoning blocks and "
        "all other content are as saved; the base64 values of `signature` and `encrypted_content` fields are "
        "never altered. A line without any redaction is written byte-for-byte as it was "
        "read; a line with a redaction is re-serialised as compact JSON with the same keys in the same "
        "order. Image payloads are replaced but the block stays.",
        "",
        "## Reviewed false positives",
        "",
        "Reviewed `gitleaks` false positives (rule `generic-api-key`, matched on the flagged value only, except the last, which is matched on the whole flagged match):",
        "",
        *[f"- `{rx}`: {why}" for rx, why in [*GITLEAKS_ALLOW, *GITLEAKS_ALLOW_MATCH]],
        "",
    ]
    path = out_dir / "REDACTIONS.md"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return path


def write_redactions(
    out_dir: Path,
    totals: Counter[str],
    n_files: int,
    n_denylist: int,
    n_workspaces: int,
    structural: dict[str, int] | None,
) -> Path:
    lines = [
        "# REDACTIONS",
        "",
        "Deterministic scrub applied by `tools/traces/scrub.py`. Only counts are listed here, "
        "never the redacted values. Per-file counts are in `MANIFEST.csv`. Rules run in the "
        "order shown; text replaced by an earlier rule is not seen by later rules.",
        "",
        "| Rule | Placeholder | Matches | Total |",
        "|---|---|---|---|",
    ]
    for r in RULES:
        lines.append(f"| {r} | `{PLACEHOLDER[r]}` | {RULE_DOC[r]} | {totals.get(r, 0)} |")
    lines += ["", "## Breakdown by sub-rule", "", "| Sub-rule | Count |", "|---|---|"]
    subs = sorted(k for k in totals if ":" in k)
    for k in subs:
        lines.append(f"| `{k}` | {totals[k]} |")
    if not subs:
        lines.append("| (none) | 0 |")
    lines += [
        "",
        "## Inputs",
        "",
        f"- Files scrubbed: {n_files}",
        f"- Denylist literals loaded (local file, not published): {n_denylist}",
        f"- Workspace and profile names mapped to W1-W4 labels (local file, not published): {n_workspaces}",
    ]
    if structural:
        lines += [
            "",
            "## Structural removals (not redactions)",
            "",
            "Content dropped during conversion, before scrubbing. See `README.md` for why.",
            "",
            "| Item | Count |",
            "|---|---|",
        ]
        for k in sorted(structural):
            lines.append(f"| {k} | {structural[k]} |")
    lines += [
        "",
        "## Boilerplate and overlap justifications",
        "",
        "Reviewed `gitleaks` false positives (rule `generic-api-key`, matched on the flagged value "
        "only, except the last, which is matched on the whole flagged match; a real key shaped "
        "differently is still reported):",
        "",
        *[f"- `{rx}`: {why}" for rx, why in [*GITLEAKS_ALLOW, *GITLEAKS_ALLOW_MATCH]],
        "",
        "The upstream-overlap part of gate T8 (shared lines versus upstream code) is a separate "
        "check that `verify.py` does not cover.",
        "",
    ]
    path = out_dir / "REDACTIONS.md"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return path


def scrub_dir(
    in_dir: Path,
    out_dir: Path,
    sc: Scrubber,
    structural: dict[str, int] | None = None,
    staging_root: Path = STAGING_ROOT,
) -> dict:
    """Scrub every file under ``in_dir`` into ``out_dir`` and write MANIFEST.csv + REDACTIONS.md."""
    if ensure_under(staging_root, out_dir) == staging_root.resolve():
        raise SystemExit("--out must be a sub-directory of staging, not staging itself")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    entries: list[dict] = []
    totals: Counter[str] = Counter()
    files = sorted(p for p in in_dir.rglob("*") if p.is_file())
    for src in files:
        rel = src.relative_to(in_dir).as_posix()
        dst = ensure_under(staging_root, out_dir / rel)
        rows, delta = scrub_file(sc, src, dst)
        totals.update(delta)
        entries.append({"file": rel, "sha256": sha256_file(dst), "rows": rows, "counts": delta})
    write_redactions(out_dir, totals, len(files), len(sc.denylist), len(sc.workspaces), structural)
    for name in ("REDACTIONS.md",):
        p = out_dir / name
        entries.append(
            {"file": name, "sha256": sha256_file(p), "rows": count_rows(p.read_text(encoding="utf-8")), "counts": Counter()}
        )
    entries.sort(key=lambda e: e["file"])
    write_manifest(out_dir, entries)
    return {"files": len(files), "totals": dict(totals), "rows": sum(e["rows"] for e in entries)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="src", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--denylist", type=Path, default=REPO_ROOT / ".local-denylist.txt")
    ap.add_argument("--workspaces", type=Path, default=REPO_ROOT / ".local-workspaces.txt")
    ap.add_argument("--structural-json", type=Path, help="optional JSON of structural removal counts")
    args = ap.parse_args(argv)
    sc = Scrubber(load_denylist(args.denylist), load_workspaces(args.workspaces))
    structural = json.loads(args.structural_json.read_text(encoding="utf-8")) if args.structural_json else None
    res = scrub_dir(args.src.resolve(), args.out.resolve(), sc, structural)
    print(f"scrubbed files={res['files']} rows={res['rows']}")
    for k in sorted(res["totals"]):
        print(f"  {k}={res['totals'][k]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
