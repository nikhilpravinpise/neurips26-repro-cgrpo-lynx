"""Cue detection and forced-answer parsing (pure text / offset logic, no tokenizer dependency).

Definitions (paper Sec. 3.1-3.2, with the PLAN s3.2 pins, labelled "ours" where the paper is silent):
  - a cue is a whole-word, case-insensitive occurrence of hmm / wait / alternatively in the decoded
    thinking text;
  - the cue's token is the generated token whose character span contains the cue's first character;
  - the forced-exit prefix ends BEFORE that token; the feature is the hidden state AT that token;
  - whole-word confirmation needs the next character, so an online system learns that the cue is a
    cue one token late. The cost rule (ours) charges the token that contains the character right
    after the word ("lookahead"), or all tokens if the word ends the text.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

CUE_RE = re.compile(r"\b(hmm|wait|alternatively)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Cue:
    word: str  # lower-cased
    start: int  # char offset of first character in the thinking text
    end: int  # char offset one past the last character


def find_cues(text: str) -> list[Cue]:
    return [Cue(m.group(1).lower(), m.start(), m.end()) for m in CUE_RE.finditer(text)]


def token_spans(pieces: Sequence[str]) -> list[tuple[int, int]]:
    """Character spans of consecutive per-token decoded pieces; text := "".join(pieces)."""
    spans: list[tuple[int, int]] = []
    pos = 0
    for p in pieces:
        spans.append((pos, pos + len(p)))
        pos += len(p)
    return spans


def char_to_token(spans: Sequence[tuple[int, int]], char_idx: int) -> int:
    """Index of the token whose span contains char_idx (binary search; empty pieces are skipped)."""
    lo, hi = 0, len(spans) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        s, e = spans[mid]
        if char_idx < s:
            hi = mid - 1
        elif char_idx >= e:
            lo = mid + 1
        else:
            return mid
    raise ValueError(f"char index {char_idx} outside the token spans")


@dataclass(frozen=True)
class CueEvent:
    event: int  # 0-based order among the cues of this rollout
    word: str
    token_idx: int  # generated-token index of the cue's first sub-token (prefix = tokens[:token_idx])
    exit_think_tokens: int  # thinking tokens consumed when exiting here (lookahead rule, ours)


def cue_events(pieces: Sequence[str], max_events: int) -> list[CueEvent]:
    """First `max_events` cues (in order) of a thinking trace given per-token decoded pieces."""
    text = "".join(pieces)
    spans = token_spans(pieces)
    out: list[CueEvent] = []
    for cue in find_cues(text):
        if len(out) >= max_events:
            break
        tok = char_to_token(spans, cue.start)
        if cue.end < len(text):
            look = char_to_token(spans, cue.end)
            consumed = max(look, tok) + 1
        else:
            consumed = len(pieces)
        out.append(CueEvent(len(out), cue.word, tok, consumed))
    return out


def forced_answer(continuation: str) -> tuple[str, bool]:
    """Parse the text generated after `\\boxed{`.

    Returns (answer, closed). `closed` is True iff the brace depth returned to 0, i.e. the box was
    closed inside the generated text; the answer is the content before that closing brace.
    """
    depth = 1
    for i, ch in enumerate(continuation):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return continuation[:i], True
    return continuation, False


def forced_answer_token_count(pieces: Sequence[str]) -> tuple[int, str, bool]:
    """(tokens through the closing brace, answer, closed). Unclosed answers cost all pieces."""
    text = "".join(pieces)
    answer, closed = forced_answer(text)
    if not closed:
        return len(pieces), answer, False
    close_idx = len(answer)
    spans = token_spans(pieces)
    return char_to_token(spans, close_idx) + 1, answer, True


def last_boxed(text: str) -> str | None:
    """Content of the last `\\boxed{...}` (brace matched), or None. No last-number fallback."""
    key = "\\boxed{"
    start = text.rfind(key)
    while start != -1:
        content, closed = forced_answer(text[start + len(key) :])
        if closed:
            return content
        start = text.rfind(key, 0, start)
    return None
