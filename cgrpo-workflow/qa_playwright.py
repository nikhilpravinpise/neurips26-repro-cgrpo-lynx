#!/usr/bin/env python3
"""Playwright QA for the running Space (PLAN s8 T6 subset): run the workflow on 3 items, check the page shows the
replay's own values, screenshot at 1440x900 and 375x812, fail on console errors or horizontal scroll.

    python app.py            # in another shell (set GRADIO_SERVER_PORT to choose the port)
    python qa_playwright.py --url http://127.0.0.1:7860 --replay replay.sample.json --out shots

Also checks the App-view layout: the one-line explanation (the page title) is above the fold before Run, from 1100px
wide the output cards fill both columns (no empty left column under Run), at phone width they stack in one column
with no horizontal scroll, and a viewport shot scrolled to the bottom shows the fixed App/Workflow pill. Start the
server with the same replay: CGRPO_REPLAY=<replay.json> python app.py.

Canvas checks: all 20 node cards are on screen at the default zoom (the canvas fits the graph when it loads) and no two
cards overlap, before and after Run. App checks: model text wraps (no horizontal scroll inside a code box), text
after the scored answer is marked and dimmed, and the fixed App/Workflow pill never covers a card.

Never opens the write-token URL, so the canvas cannot save over workflow.json (its hash is checked).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import whatif as WI
from replay_view import AFTER_LABEL, AFTER_NOTE, WHATIF_HEAD, Replay, split_scored

HERE = Path(__file__).resolve().parent
VIEWPORTS = {"1440x900": (1440, 900), "375x812": (375, 812)}
ITEMS = (0, 1, 2)
WHATIF_ALPHA = 0.5  # second visitor input: the what-if card must follow it
N_CARDS = 9
N_NODES = 20
# Console errors that are not ours: for an org-owned Space the Gradio/HF header requests the owning org's avatar from
# huggingface.co, which answers 404 when the org has none. Only that one request is ignored (a 404 for exactly this
# URL); every other console error, and every other 404, still fails the run.
IGNORED_404 = re.compile(r"^https://huggingface\.co/api/users/Neurips-2026-MLIntern-Repro/avatar$")


def expectations(replay: dict, i: int) -> list[str]:
    it = replay["items"][i]
    out = [
        f"GSM8K test item {i} of {replay['meta']['n_items'] - 1}", f"Gold answer: {it['gold']}",
        f"Side by side on item {i}", f"over replay items 0 to {i}",
    ]
    b = it.get("budget")
    if b:
        out += [f"used {b['k_consumed']} of 32 rollouts" if b["trace"][-1]["stop"] else "used all 32 of 32 rollouts"]
    for arm, rec in it["arms"].items():
        if rec.get("answer") is not None:
            out.append(rec["answer"])
        if rec.get("ave") is not None:
            out.append(f"{rec['ave']:.3f}")
    if n_after(it):
        out += [AFTER_LABEL, AFTER_NOTE]
    for sd in replay["meta"].get("seeds") or []:
        out += [sd["label"], sd["verdict"], f"${sd['cost_usd']:.2f}"]
    tot = replay["meta"].get("cost_seeds")
    if tot:
        out.append(f"${tot['usd_per_verdict']:.2f} per verdict")
    return out


def whatif_expectations(replay: dict, i: int, alpha: float) -> list[str]:
    """What the what-if card must show for item i at this alpha, recomputed here from the replay with the same port."""
    rp = Replay(replay)
    out = [WHATIF_HEAD, f"Alpha you set: {alpha:g}"]
    samples = rp.whatif_samples()
    if samples is None:
        return out + ["Not available: per-sample answers are not in this export"]
    r = WI.whatif(rp.calibration(), samples, i, alpha)
    k_max = r["k_max"]
    out.append(f"the rule would stop at k = {r['k_consumed']} (of {k_max}) on this prompt." if r["stopped"]
               else f"the rule would use all {k_max}.")
    out.append("eval items\t" + "\t".join(str(n) for n in r["counts"].values()))  # inner_text joins cells with tabs
    return out


def n_after(item: dict) -> int:
    """How many of the item's completions run on after the scored answer (those get the dimmed block and label)."""
    return sum(1 for rec in item["arms"].values()
               if rec.get("completion") and split_scored(rec["completion"])[1].strip())


def is_ignored_console_error(text: str, url: str) -> bool:
    """True only for the known 404 of the org avatar request (see IGNORED_404)."""
    return "status of 404" in text and bool(IGNORED_404.match(url or ""))


CARDS_JS = """() => [...document.querySelectorAll('#workflow-app .row .block')]
  .filter(b => b.querySelector('span.md') && b.getBoundingClientRect().height > 0)
  .map(b => {
    const r = b.getBoundingClientRect();
    return {x: r.x, right: r.right, y: r.y, w: r.width, h: r.height};
  })"""


NODES_JS = """() => [...document.querySelectorAll('.node-pos-wrap')].map(e => {
  const r = e.getBoundingClientRect();
  const l = e.querySelector('.node-label');
  return {label: l ? l.textContent.trim() : '?', x: r.x, y: r.y, right: r.right, bottom: r.bottom};
})"""

PILL_JS = """() => {
  const p = document.querySelector('.view-toggle');
  if (!p) return null;
  const r = p.getBoundingClientRect();
  return {x: r.x, y: r.y, right: r.right, bottom: r.bottom};
}"""

WRAP_JS = """() => [...document.querySelectorAll('#workflow-app pre')].map(p => ({
  ws: getComputedStyle(p).whiteSpace, over: p.scrollWidth - p.clientWidth,
  hidden: p.getBoundingClientRect().height === 0}))"""

AFTER_JS = """() => [...document.querySelectorAll('#workflow-app .cgrpo-after')].map(e => ({
  opacity: parseFloat(getComputedStyle(e).opacity)}))"""


def overlapping_pairs(nodes: list[dict], gap: float = 0.0) -> list[tuple[str, str]]:
    """Labels of every pair of boxes (x, y, right, bottom) that overlap by more than `gap` pixels on both axes."""
    out = []
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if a["x"] + gap < b["right"] and b["x"] + gap < a["right"] and a["y"] + gap < b["bottom"] \
                    and b["y"] + gap < a["bottom"]:
                out.append((a["label"], b["label"]))
    return out


def canvas_problems(tag: str, width: int, height: int, nodes: list[dict], n_nodes: int = N_NODES) -> list[str]:
    """No overlapping node cards; from 1100px wide every card is fully inside the viewport (the default view shows
    the whole graph). The canvas never zooms out below 15%, so a phone-width view cannot hold the graph and only the
    overlap check applies there."""
    out = []
    if len(nodes) != n_nodes:
        out.append(f"{tag}: expected {n_nodes} node cards on the canvas, found {len(nodes)}")
    out += [f"{tag}: canvas nodes overlap: {a!r} and {b!r}" for a, b in overlapping_pairs(nodes)]
    off = [n["label"] for n in nodes if n["x"] < 0 or n["y"] < 0 or n["right"] > width or n["bottom"] > height]
    if off and width >= 1100:
        out.append(f"{tag}: {len(off)} canvas nodes are outside the default view: {off[:4]}")
    return out


def pill_problems(tag: str, pill: dict | None, cards: list[dict]) -> list[str]:
    """The fixed App/Workflow pill must not sit on top of an output card."""
    if pill is None:
        return [f"{tag}: the App/Workflow pill (.view-toggle) was not found"]
    return [f"{tag}: the App/Workflow pill covers the card at y={c['y']:.0f}"
            for c in cards if pill["x"] < c["right"] and c["x"] < pill["right"]
            and pill["y"] < c["y"] + c["h"] and c["y"] < pill["bottom"]]


def layout_problems(vname: str, width: int, cards: list[dict], n_cards: int) -> list[str]:
    out = []
    if len(cards) != n_cards:
        out.append(f"{vname}: expected {n_cards} output cards, found {len(cards)}")
        return out
    if any(c["right"] > width + 1 for c in cards):
        out.append(f"{vname}: an output card runs past the right edge of the viewport")
    xs = sorted({round(c["x"]) for c in cards})
    if width >= 1100:
        if len(xs) != 2 or xs[0] >= width / 2 or xs[1] <= width / 2:
            out.append(f"{vname}: output cards are not split over two columns (x positions {xs})")
        left, right = [c for c in cards if c["x"] < width / 2], [c for c in cards if c["x"] >= width / 2]
        gap = abs(sum(c["h"] for c in left) - sum(c["h"] for c in right))
        if gap > 0.6 * max(sum(c["h"] for c in left), sum(c["h"] for c in right)):
            out.append(f"{vname}: the two columns are badly unbalanced ({len(left)} vs {len(right)} cards)")
    elif len(xs) != 1:
        out.append(f"{vname}: cards should stack in one column at {width}px, x positions {xs}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:7860")
    ap.add_argument("--replay", type=Path, default=HERE / "replay.sample.json")
    ap.add_argument("--out", type=Path, default=HERE / "shots")
    ns = ap.parse_args()
    from playwright.sync_api import sync_playwright

    replay = json.loads(ns.replay.read_text(encoding="utf-8"))
    ns.out.mkdir(parents=True, exist_ok=True)
    wf = HERE / "workflow.json"
    before = hashlib.sha256(wf.read_bytes()).hexdigest()
    failures: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for vname, (w, h) in VIEWPORTS.items():
            page = browser.new_page(viewport={"width": w, "height": h})
            errors: list[str] = []
            page.on(
                "console",
                lambda m, e=errors: e.append(f"console {m.type}: {m.text}")
                if m.type == "error" and not is_ignored_console_error(m.text, m.location.get("url", "")) else None,
            )
            page.on("pageerror", lambda x, e=errors: e.append(f"pageerror: {x}"))
            page.goto(f"{ns.url}/?ui=app")
            page.wait_for_selector("input[type=number]")
            page.wait_for_selector("#workflow-app h1")
            title = page.locator("#workflow-app h1").first
            box = title.bounding_box()
            if "one GSM8K item" not in title.inner_text() or box is None or box["y"] + box["height"] > h:
                failures.append(f"{vname}: the one-line explanation is missing or below the fold before Run")
            page.screenshot(path=str(ns.out / f"app-{vname}-before-run.png"))
            for i in ITEMS:
                box = page.locator("input[type=number]").first
                box.fill(str(i))
                page.get_by_role("button", name="Run", exact=True).click()
                page.get_by_text(f"over replay items 0 to {i}").wait_for(timeout=20000)
                body = page.inner_text("body")
                for needle in expectations(replay, i) + whatif_expectations(replay, i, 0.065):
                    if needle not in body:
                        failures.append(f"{vname} item {i}: page lacks {needle!r}")
                page.screenshot(path=str(ns.out / f"app-{vname}-item{i}.png"), full_page=True)
                cards = page.evaluate(CARDS_JS)
                failures += layout_problems(f"{vname} item {i}", w, cards, N_CARDS)
                for k, wr in enumerate(page.evaluate(WRAP_JS)):
                    if wr["ws"] != "pre-wrap" or wr["over"] > 1:
                        failures.append(f"{vname} item {i}: code box {k} does not wrap (white-space {wr['ws']}, "
                                        f"{wr['over']}px of horizontal overflow)")
                marked = page.evaluate(AFTER_JS)
                if len(marked) != n_after(replay["items"][i]) or any(m["opacity"] >= 1 for m in marked):
                    failures.append(f"{vname} item {i}: text after the scored answer is not dimmed and marked "
                                    f"({len(marked)} blocks, expected {n_after(replay['items'][i])})")
                if w >= 1100:  # the pill is fixed, so the left edge of every card must clear it at any scroll position
                    failures += pill_problems(f"{vname} item {i}", page.evaluate(PILL_JS), page.evaluate(CARDS_JS))
                if i == ITEMS[0]:
                    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
                    page.screenshot(path=str(ns.out / f"app-{vname}-item{i}-bottom.png"))
                    failures += pill_problems(f"{vname} item {i} scrolled to the bottom",
                                              page.evaluate(PILL_JS), page.evaluate(CARDS_JS))
                    page.evaluate("window.scrollTo(0, 0)")
            # the visitor-set alpha: change it, Run again, and the what-if card (only) must follow
            page.locator("input[type=number]").nth(1).fill(str(WHATIF_ALPHA))
            page.locator("input[type=number]").first.fill(str(ITEMS[-1]))
            page.get_by_role("button", name="Run", exact=True).click()
            page.get_by_text(f"Alpha you set: {WHATIF_ALPHA:g}").wait_for(timeout=20000)
            body = page.inner_text("body")
            for needle in whatif_expectations(replay, ITEMS[-1], WHATIF_ALPHA):
                if needle not in body:
                    failures.append(f"{vname} alpha {WHATIF_ALPHA}: page lacks {needle!r}")
            page.screenshot(path=str(ns.out / f"app-{vname}-alpha.png"), full_page=True)
            overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            if overflow > 0:
                failures.append(f"{vname}: horizontal scroll of {overflow}px on the page")
            page.goto(f"{ns.url}/?ui=canvas")
            page.wait_for_selector("text=GSM8K item")
            page.wait_for_timeout(1500)  # the canvas arranges and fits the graph once it has rendered
            failures += canvas_problems(f"{vname} canvas before Run", w, h, page.evaluate(NODES_JS))
            page.screenshot(path=str(ns.out / f"canvas-{vname}-before-run.png"))
            page.get_by_role("button", name="Run", exact=True).click()
            page.wait_for_selector("text=Side by side on item", timeout=20000)
            page.wait_for_timeout(500)
            page.screenshot(path=str(ns.out / f"canvas-{vname}.png"))
            failures += canvas_problems(f"{vname} canvas after Run", w, h, page.evaluate(NODES_JS))
            failures += [f"{vname}: {e}" for e in errors]
            page.close()
        browser.close()
    if hashlib.sha256(wf.read_bytes()).hexdigest() != before:
        failures.append("workflow.json changed during QA")
    for f in failures:
        print("FAIL", f)
    print("QA", "FAILED" if failures else "passed", f"({len(failures)} problems); screenshots in {ns.out}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
