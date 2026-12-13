"""Figures for the P2 landing page, drawn only from paper_vs_ours.json.

Three figures, each drawn twice (wide, and "-narrow" for phones, picked by the page with <picture>), as PNG and SVG
plus a `<name>.data.json` sidecar listing every plotted value with its paper_vs_ours.json path so check_p2 can compare
the figure inputs with the source:
  accuracy_vs_c   accuracy against c: our three probe seeds (seed 0 decides), the paper's point, CoT and DEER lines
  tokens_vs_c     mean tokens against c, with the paper's LYNX point and both CoT means
  seeds_spread    per-seed accuracy and savings against c, with the pre-registered 50-60% savings band

Colours: seed 0 (the deciding seed) in blue; seeds 1 and 2 in orange and gray with different markers and dashes so
identity never rests on colour alone. Text stays in neutral inks.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#8c8c8c"
INK, MUTED, GRID, SURFACE = "#191919", "#666666", "#e7e7e7", "#ffffff"
SEED_STYLE = {
    0: {"color": BLUE, "marker": "o", "ls": "-", "lw": 2.2, "label": "probe seed 0 (decides)"},
    1: {"color": ORANGE, "marker": "s", "ls": "--", "lw": 1.3, "label": "seed 1 (reported only)"},
    2: {"color": GRAY, "marker": "^", "ls": ":", "lw": 1.3, "label": "seed 2 (reported only)"},
}
RC = {
    "svg.fonttype": "none", "svg.hashsalt": "p2-figures", "axes.unicode_minus": False, "font.family": "DejaVu Sans",
    "font.size": 11, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "axes.facecolor": SURFACE, "figure.facecolor": SURFACE, "axes.spines.top": False,
    "axes.spines.right": False,
}  # fmt: skip


class Src:
    """paper_vs_ours.json accessor that records every raw value it hands to a figure."""

    def __init__(self, paper: dict[str, Any]):
        self.paper = paper
        self.used: dict[str, Any] = {}

    def raw(self, path: str) -> Any:
        node: Any = self.paper
        for p in path.split("."):
            node = node[p]
        self.used[path] = node
        return node

    def disp(self, path: str) -> str:
        return self.paper["display"][path]


BASES = ("accuracy_vs_c", "tokens_vs_c", "seeds_spread")
SUFFIX = {False: "", True: "-narrow"}
FIGURES = tuple(f"{b}{SUFFIX[n]}" for b in BASES for n in (False, True))  # each figure once wide, once for phones
PAD_IN = 0.12
# Point sizes. Narrow variants are drawn 4.8 in wide so a 375 px phone shows their text at about 10 px; the wide
# ones are 8 in wide and show it at about 15 px in the page's 860 px column.
FS = {"title": 11.0, "note": 9.5, "tick": 10.0}


def _save(fig: plt.Figure, fig_dir: Path, name: str, src: Src) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    kw = {"bbox_inches": "tight", "pad_inches": PAD_IN}
    with plt.rc_context(RC):  # the rc context of build_* has ended; the SVG hash salt must still apply
        fig.savefig(fig_dir / f"{name}.png", dpi=160, metadata={"Software": None}, **kw)
        fig.savefig(fig_dir / f"{name}.svg", metadata={"Date": None}, **kw)
    plt.close(fig)
    (fig_dir / f"{name}.data.json").write_text(json.dumps({"figure": name, "values": src.used}, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def _style_axes(ax: plt.Axes, grid: list[float], narrow: bool) -> None:
    """The grid values are discrete operating points, so they are drawn evenly spaced."""
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xticks(range(len(grid)))
    ax.set_xticklabels([f"{c:.2f}" for c in grid])
    ax.set_xlim(-0.3, len(grid) - 0.7)
    ax.set_xlabel("confidence level c (evenly spaced)" if narrow else "confidence level c (grid points, evenly spaced)")


def _seed_lines(ax: plt.Axes, src: Src, grid: list[float], key: str, seeds: list[int]) -> None:
    xs = list(range(len(grid)))
    for s in seeds:
        st = SEED_STYLE[s]
        ys = src.raw(f"series.seed{s}.{key}")
        ax.plot(xs, ys, color=st["color"], ls=st["ls"], lw=st["lw"], marker=st["marker"], ms=5, label=st["label"], zorder=4)


def _ref_lines(ax: plt.Axes, src: Src, ours_cot: str, paper_cot: str, deer: str, fmt: str) -> None:
    for key, lab, ls in ((ours_cot, "our CoT", "-."), (paper_cot, "paper CoT", ":"), (deer, "our DEER, cap-matched", "--")):
        v = src.raw(key)
        ax.axhline(v, color=MUTED, ls=ls, lw=1.1, zorder=1, label=f"{lab} {v:{fmt}}")


def _paper_star(ax: plt.Axes, src: Src, grid: list[float], c_head: float, key: str) -> None:
    """The paper's point. It is drawn big on the plot and, via a smaller proxy, in the legend."""
    x = grid.index(c_head)
    ax.plot([x], [src.raw(key)], marker="*", ms=18, mfc="none", mec=INK, mew=1.6, ls="none", zorder=5)
    ax.plot([], [], marker="*", ms=11, mfc="none", mec=INK, mew=1.3, ls="none", label="paper LYNX (full probe scale)")


def _legend_below(ax: plt.Axes, narrow: bool, anchor: float = -0.2) -> None:
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, anchor), ncol=1 if narrow else 2, frameon=False, fontsize=FS["note"], handlelength=2.6, columnspacing=1.6)


def build_accuracy(paper: dict[str, Any], narrow: bool = False) -> tuple[plt.Figure, Src]:
    src = Src(paper)
    grid = src.raw("series.c_grid")
    seeds = src.raw("series.seeds")
    with plt.rc_context(RC):
        fig, ax = plt.subplots(figsize=(4.8, 5.2) if narrow else (8.0, 4.8))
        _seed_lines(ax, src, grid, "acc_pp", seeds)
        _paper_star(ax, src, grid, src.raw("series.c_headline"), "paper.lynx_acc_pp")
        _ref_lines(ax, src, "ours.cot.acc_pp", "paper.cot_acc_pp", "ours.deer_cm.acc_pp", ".1f")
        ax.set_ylabel("GSM8K accuracy (%)")
        ax.set_ylim(30, 90)
        _style_axes(ax, grid, narrow)
        _legend_below(ax, narrow, -0.17)
        ax.set_title("Accuracy against c (reduced probe scale)", loc="left", fontsize=FS["title"])
        fig.subplots_adjust(left=0.16 if narrow else 0.09, right=0.97, top=0.93)
    return fig, src


def build_tokens(paper: dict[str, Any], narrow: bool = False) -> tuple[plt.Figure, Src]:
    src = Src(paper)
    grid = src.raw("series.c_grid")
    seeds = src.raw("series.seeds")
    with plt.rc_context(RC):
        fig, ax = plt.subplots(figsize=(4.8, 5.2) if narrow else (8.0, 4.8))
        _seed_lines(ax, src, grid, "mean_tokens", seeds)
        _paper_star(ax, src, grid, src.raw("series.c_headline"), "paper.lynx_tokens")
        _ref_lines(ax, src, "ours.cot.mean_tokens", "paper.cot_tokens", "ours.deer_cm.mean_tokens", ",.0f")
        ax.set_ylabel("mean tokens per question")
        ax.set_ylim(0, 4200)
        _style_axes(ax, grid, narrow)
        _legend_below(ax, narrow, -0.17)
        ax.set_title("Mean tokens against c" if narrow else "Mean tokens against c, with both CoT baselines", loc="left", fontsize=FS["title"])
        fig.subplots_adjust(left=0.2 if narrow else 0.1, right=0.97, top=0.93)
    return fig, src


def build_seeds(paper: dict[str, Any], narrow: bool = False) -> tuple[plt.Figure, Src]:
    src = Src(paper)
    grid = src.raw("series.c_grid")
    seeds = src.raw("series.seeds")
    lo, hi = src.raw("thresholds.band_lo_pp"), src.raw("thresholds.band_hi_pp")
    with plt.rc_context(RC):
        fig, (a, b) = plt.subplots(2, 1, figsize=(4.8, 8.2) if narrow else (8.0, 7.6))
        _seed_lines(a, src, grid, "acc_pp", seeds)
        a.set_ylabel("accuracy (%)")
        a.set_title("Accuracy by probe seed", loc="left", fontsize=FS["title"])
        a.set_ylim(30, 90)
        _seed_lines(b, src, grid, "savings_pp", seeds)
        b.axhspan(lo, hi, color="#efefef", zorder=0)
        box = {"boxstyle": "round,pad=0.2", "fc": "#efefef", "ec": "none"}
        b.text(
            0.02,
            hi - 0.8,
            f"pre-registered band, {src.disp('thresholds.band_lo_pp')} to {src.disp('thresholds.band_hi_pp')}%",
            transform=b.get_yaxis_transform(),
            color=MUTED,
            fontsize=FS["note"],
            va="top",
            ha="left",
            bbox=box,
            zorder=3,
        )
        target = src.raw("paper.savings_pp")
        b.axhline(target, color=INK, ls=":", lw=1.0, zorder=1)
        b.text(0.98, target - 0.8, f"paper {target:.1f}", transform=b.get_yaxis_transform(), color=INK, fontsize=FS["note"], va="top", ha="right", bbox=box, zorder=3)
        b.set_ylabel("savings vs our CoT (%)")
        b.set_title("Savings by probe seed", loc="left", fontsize=FS["title"])
        b.set_ylim(40, 100)
        for ax in (a, b):
            _style_axes(ax, grid, narrow)
        handles, labels = a.get_legend_handles_labels()
        b.legend(
            handles,
            labels,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.2 if narrow else -0.22),
            ncol=1 if narrow else 3,
            frameon=False,
            fontsize=FS["note"],
            handlelength=2.6,
            columnspacing=1.4,
        )
        fig.subplots_adjust(hspace=0.45 if narrow else 0.4, left=0.16 if narrow else 0.09, right=0.97, top=0.95)
    return fig, src


def _make(build, base: str, paper: dict[str, Any], fig_dir: Path, narrow: bool) -> None:
    fig, src = build(paper, narrow)
    _save(fig, fig_dir, f"{base}{SUFFIX[narrow]}", src)


def fig_accuracy(paper: dict[str, Any], fig_dir: Path, narrow: bool = False) -> None:
    _make(build_accuracy, "accuracy_vs_c", paper, fig_dir, narrow)


def fig_tokens(paper: dict[str, Any], fig_dir: Path, narrow: bool = False) -> None:
    _make(build_tokens, "tokens_vs_c", paper, fig_dir, narrow)


def fig_seeds(paper: dict[str, Any], fig_dir: Path, narrow: bool = False) -> None:
    _make(build_seeds, "seeds_spread", paper, fig_dir, narrow)


def make_all(paper: dict[str, Any], fig_dir: Path) -> None:
    for narrow in (False, True):
        fig_accuracy(paper, fig_dir, narrow)
        fig_tokens(paper, fig_dir, narrow)
        fig_seeds(paper, fig_dir, narrow)


def sidecar_paths(fig_dir: Path) -> list[Path]:
    return sorted(Path(fig_dir).glob("*.data.json"))


def check_sidecar(paper: dict[str, Any], path: Path) -> str | None:
    """None when every value in the sidecar equals paper_vs_ours.json at its path; else a message."""
    side = json.loads(path.read_text(encoding="utf-8"))
    for p, v in side["values"].items():
        node: Any = paper
        try:
            for part in p.split("."):
                node = node[part]
        except (KeyError, TypeError):
            return f"{path.name}: path {p} not in paper_vs_ours.json"
        if node != v:
            return f"{path.name}: value at {p} differs from paper_vs_ours.json"
    return None
