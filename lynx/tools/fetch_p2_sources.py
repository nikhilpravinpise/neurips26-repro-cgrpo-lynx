#!/usr/bin/env python3
"""Read-only fetch of the two public sources the P2 page quotes: the paper's HTML text and the pre-registration README at
its Hub commit. Writes data/paper_text_check.json, which build_p2.py reads. No upload, no token, no Modal call.

    python tools/fetch_p2_sources.py --out spaces/P2-final/data/paper_text_check.json

Every quote is checked by exact string match against the paper's text with markup removed (typographic apostrophes are
normalised to straight ones and the space that markup removal leaves before punctuation is closed);
build_p2.py refuses a quote that was not found. The Hub README is compared with spaces/P2-prereg/README.md
after normalising CRLF to LF (the published file uses CRLF line endings).
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_common as C  # noqa: E402

PAPER_URL = f"https://arxiv.org/html/{C.ARXIV_ID}"
HUB_RAW = f"https://huggingface.co/spaces/{C.SPACE_REPO}/raw/{C.PREREG_COMMIT}/README.md"
HUB_COMMITS = f"https://huggingface.co/api/spaces/{C.SPACE_REPO}/commits/main"
QUOTES = (
    ("Sec. 4.2", "For all methods we count total generated tokens by the base model, including any speculative branches or trial answers that do not appear in the final output."),  # noqa: E501
    ("Sec. 4.2", "For LYNX and DEER this coincides with visible tokens, as our policy never induces extra generations."),
    ("App. E.1", "Baseline: Total tokens in CoT + final answer."),
    ("App. E.1", "DEER: Total tokens in CoT + final answer, using authors' implementation."),
    ("App. E.1", "LYNX: Total tokens including pre-exit CoT + short answer-only rollout at the exit cue."),
    ("Qualitative example", "Baseline enters circular reasoning loops, exceeding the 16k token context window without an answer."),
)  # fmt: skip


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "p2-source-check"})
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 (fixed https URLs)
        return r.read()


def paper_text(raw: bytes) -> str:
    t = re.sub(r"<[^>]+>", " ", raw.decode("utf-8", errors="replace"))
    t = html.unescape(t).replace("’", "'").replace("‘", "'")
    t = re.sub(r"\s+", " ", t)
    return re.sub(r" ([:.,;])", r"\1", t)  # markup removal leaves a space before punctuation that follows a tag


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prereg", default=str(C.PREREG_README))
    args = ap.parse_args(argv)
    text = paper_text(get(PAPER_URL))
    quotes = [{"where": w, "text": q, "found_exact": q in text} for w, q in QUOTES]
    hub = get(HUB_RAW)
    local = Path(args.prereg).read_bytes()
    commits = json.loads(get(HUB_COMMITS))
    mine = next((c for c in commits if c["id"] == C.PREREG_COMMIT), None)
    out = {
        "retrieved": date.today().isoformat(),
        "paper": {"url": PAPER_URL, "quotes": quotes},
        "hub_prereg": {
            "url": HUB_RAW,
            "commit": C.PREREG_COMMIT,
            "hub_bytes": len(hub),
            "hub_crlf_lines": hub.count(b"\r\n"),
            "hub_sha256_lf": hashlib.sha256(hub.replace(b"\r\n", b"\n")).hexdigest(),
            "equal_after_lf": hub.replace(b"\r\n", b"\n") == local.replace(b"\r\n", b"\n"),
            "commit_date_utc": mine["date"] if mine else None,
            "commit_title": mine["title"] if mine else None,
        },
    }
    C.dump_json(Path(args.out), out)
    print(json.dumps({"quotes_found": [q["found_exact"] for q in quotes], **out["hub_prereg"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
