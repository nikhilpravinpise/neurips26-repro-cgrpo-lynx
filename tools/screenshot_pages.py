#!/usr/bin/env python3
"""Render the Space pages in headless Chromium and screenshot them. Local, no server, no network.

    <python with playwright> tools/screenshot_pages.py --dir spaces/E1-final --out results/e1-screens [--open-details]

Every request goes through `page.route` on a fake origin: files of --dir are fulfilled from disk and anything else is
aborted and listed (which also shows the page is self-contained). For each page and viewport it reports the horizontal
overflow (scrollWidth against clientWidth), images that failed to load, the image file the browser actually picked
(`<picture>` serves the "-narrow" figures to phones) and the widest element, then writes a full-page PNG. With
--open-details every <details> is opened first (the pre-registration block is collapsed by default) and the files get
an "-open" suffix. Exit code 1 if any page scrolls horizontally, an image is broken or an outside request was attempted.
"""

from __future__ import annotations

import argparse
import mimetypes
import sys
from pathlib import Path

ORIGIN = "https://space.invalid"
VIEWPORTS = ((1440, 900), (375, 812))
PAGES = ("index.html", "REPORT.html")

MEASURE_JS = """() => {
  const de = document.documentElement;
  let widest = {w: 0, tag: ''};
  for (const el of document.body.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.right > widest.w) widest = {w: Math.round(r.right), tag: el.tagName + '.' + (el.className || '')};
  }
  const imgs = [...document.images].map(i => ({
    src: i.getAttribute('src'), shown: (i.currentSrc || '').split('/').pop(),
    ok: i.complete && i.naturalWidth > 0, w: Math.round(i.getBoundingClientRect().width), nw: i.naturalWidth,
  }));
  return {sw: de.scrollWidth, cw: de.clientWidth, widest, imgs, details: document.querySelectorAll('details').length};
}"""


def make_handler(root: Path, blocked: list[str]):
    """Route handler: serve files of `root` on the fake origin, abort (and list) everything else.
    One parameter only: Playwright passes (route, request) to handlers that take two."""
    root = root.resolve()

    def handle(route) -> None:
        url = route.request.url
        if url.startswith(ORIGIN + "/"):
            rel = url[len(ORIGIN) + 1 :].split("#")[0].split("?")[0] or "index.html"
            f = (root / rel).resolve()
            if f.is_file() and root in f.parents:
                ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
                route.fulfill(status=200, body=f.read_bytes(), content_type=ctype)
                return
        blocked.append(url)
        route.abort()

    return handle


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="spaces/E1-final")
    ap.add_argument("--out", default="results/e1-screens")
    ap.add_argument("--open-details", action="store_true", help="open every <details> before measuring and shooting")
    args = ap.parse_args(argv)
    root = Path(args.dir).resolve()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright

    bad = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w, h in VIEWPORTS:
            for page_name in PAGES:
                blocked: list[str] = []
                ctx = browser.new_context(viewport={"width": w, "height": h})
                page = ctx.new_page()
                page.route("**/*", make_handler(root, blocked))
                page.goto(f"{ORIGIN}/{page_name}", wait_until="load")
                if args.open_details:
                    page.evaluate("document.querySelectorAll('details').forEach(d => { d.open = true; })")
                page.wait_for_timeout(300)
                m = page.evaluate(MEASURE_JS)
                broken = [i["src"] for i in m["imgs"] if not i["ok"]]
                overflow = m["sw"] > m["cw"]
                suffix = "-open" if args.open_details else ""
                shot = out / f"{Path(page_name).stem}-{w}x{h}{suffix}.png"
                page.screenshot(path=str(shot), full_page=True)
                shown = [f"{i['shown']}@{i['w']}px" for i in m["imgs"]]
                print(
                    f"{page_name} {w}x{h}: scrollWidth={m['sw']} clientWidth={m['cw']} overflow={overflow} "
                    f"images={len(m['imgs'])} broken={broken} shown={shown} details={m['details']} "
                    f"blocked={blocked} widest={m['widest']} -> {shot}"
                )
                bad += int(overflow) + len(broken) + len(blocked)
                ctx.close()
        browser.close()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
