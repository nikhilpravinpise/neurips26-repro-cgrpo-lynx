"""Figures for the E1 landing page, drawn only from paper_vs_ours.json (PLAN s6.6 item 2).

Three figures, each drawn twice (wide, and "-narrow" for phones, picked by the page with <picture>), each as PNG and
SVG plus a `<name>.data.json` sidecar listing every plotted value with its
paper_vs_ours.json path, so tools/check_consistency.py can compare the figure inputs with the source:
  kbar_steps   mean generated rollouts per prompt over training steps, the paper's k-bar line and the threshold
  accuracy     pass@1 (Ave@32, T=1) and greedy with 95% CIs, paper markers
  cost         $ per arm (train + eval) and the $ per verdict
Missing data is drawn as a labelled "pending" panel, never as a number. Colours follow the dataviz skill's
validated categorical slots (blue, orange) plus a neutral gray for the base model.
"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#8c8c8c"
INK, MUTED, GRID, SURFACE = "#191919", "#666666", "#e7e7e7", "#ffffff"
RC = {
    "svg.fonttype": "none", "svg.hashsalt": "e1-figures", "axes.unicode_minus": False,
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.facecolor": SURFACE,
    "figure.facecolor": SURFACE, "axes.spines.top": False, "axes.spines.right": False,
}


class Src:
    """paper_vs_ours.json accessor that records every raw value it hands to a figure."""

    def __init__(self, paper: Dict[str, Any]):
        self.paper = paper
        self.used: Dict[str, Any] = {}

    def raw(self, path: str) -> Any:
        node: Any = self.paper
        for p in path.split("."):
            node = node[p]
        self.used[path] = node
        return node

    def disp(self, path: str) -> str:
        return self.paper["display"][path]

    def has(self, path: str) -> bool:
        return self.paper["status"].get(path) == "ok"

    def has_series(self, rid: str, arm: str) -> bool:
        return arm in (self.paper["runs"][rid].get("series") or {})


VARIANTS = ("wide", "narrow")
SUFFIX = {"wide": "", "narrow": "-narrow"}
PAD_IN = 0.12


def fig_names() -> List[str]:
    """Every figure file stem a complete page needs: each figure once for wide screens and once narrow."""
    return [f"{n}{SUFFIX[v]}" for n in ("kbar_steps", "accuracy", "cost") for v in VARIANTS]


# Point sizes. The narrow variants are drawn 4.8 in wide so that a 375 px phone shows their text at about 10 px;
# the wide variants are 8 to 9 in wide and show it at about 13 px in the page's 860 px column.
FS = {"title": 11.0, "note": 9.5}


def _save(fig: "plt.Figure", fig_dir: Path, name: str, src: Src) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    kw = {"bbox_inches": "tight", "pad_inches": PAD_IN}
    with plt.rc_context(RC):  # the rc context of build_* has ended; the SVG hash salt must still apply
        fig.savefig(fig_dir / f"{name}.png", dpi=160, metadata={"Software": None}, **kw)
        fig.savefig(fig_dir / f"{name}.svg", metadata={"Date": None}, **kw)
    plt.close(fig)
    side = {"figure": name, "values": src.used}
    (fig_dir / f"{name}.data.json").write_text(
        json.dumps(side, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def _pending(ax: "plt.Axes", text: str, y: float = 0.5) -> None:
    ax.text(0.5, y, textwrap.fill(text, 24), transform=ax.transAxes, ha="center", va="center", color=MUTED,
            fontsize=10, linespacing=1.2)


def _margin_label(ax: "plt.Axes", y: float, text: str, color: str, size: float) -> None:
    """Text in the right margin, level with a horizontal reference line, on a white box so no line shows through."""
    ax.annotate(text, xy=(1.0, y), xycoords=ax.get_yaxis_transform(), xytext=(6, 0), textcoords="offset points",
                ha="left", va="center", color=color, fontsize=size, annotation_clip=False, linespacing=1.15,
                bbox={"boxstyle": "round,pad=0.25", "fc": SURFACE, "ec": "none"})


def build_kbar(paper: Dict[str, Any], narrow: bool = False) -> Tuple["plt.Figure", "Src"]:
    src = Src(paper)
    head = paper["headline_run"]
    ref = "reference"
    fs = FS
    k_paper, k_max = src.raw(f"{ref}.paper.k_bar_rollouts"), src.raw(f"{ref}.thresholds.k_max")
    w0, w1 = src.raw(f"{ref}.thresholds.window_start"), src.raw(f"{ref}.thresholds.window_end")
    k_g32 = src.raw(f"{ref}.paper.g32_rollouts")
    with plt.rc_context(RC):
        fig, ax = plt.subplots(figsize=(4.8, 5.2) if narrow else (8.0, 4.6))
        fig.subplots_adjust(left=0.17 if narrow else 0.085, right=0.72 if narrow else 0.80,
                            top=0.93 if narrow else 0.92, bottom=0.30 if narrow else 0.30)
        span = ax.axvspan(w0, w1, color="#e3e3e3", zorder=0)
        ax.axhline(k_max, color=MUTED, ls=":", lw=1.5, zorder=1)
        _margin_label(ax, k_max, f"falsification\nthreshold {src.disp(f'{ref}.thresholds.k_max')}", MUTED, fs["note"])
        ax.axhline(k_paper, color=INK, ls="--", lw=1.5, zorder=1)
        _margin_label(ax, k_paper, f"paper k-bar\n{src.disp(f'{ref}.paper.k_bar_rollouts')}", INK, fs["note"])
        handles = []
        drawn = False
        for rid in paper["run_ids"]:
            for arm, color, label in (("cgrpo", BLUE, "C-GRPO"), ("g32", ORANGE, "static G=32")):
                if not src.has_series(rid, arm):
                    continue
                base = f"runs.{rid}.series.{arm}"
                steps = src.raw(f"{base}.steps")
                raw = src.raw(f"{base}.k_generated_mean")
                ma = src.raw(f"{base}.k_generated_ma10")
                is_head = rid == head
                if is_head:
                    ax.plot(steps, raw, color=color, lw=0.8, alpha=0.22, zorder=2)
                (line,) = ax.plot(steps, ma, color=color, lw=2.6 if is_head else 1.3, alpha=1.0 if is_head else 0.55,
                                  zorder=3)
                handles.append((line, f"{label}, {rid}, 10-step mean" if is_head else f"{label}, {rid} (other run)"))
                if is_head and arm == "g32":
                    _margin_label(ax, k_g32, f"static G=32\n{src.disp(f'{ref}.paper.g32_rollouts')}", INK, fs["note"])
                drawn = True
        ax.set_xlabel("training step")
        ax.set_ylabel("generated rollouts per prompt")
        ax.set_ylim(0, 36)
        ax.set_xlim(0, w1)
        ax.set_xticks([0, 50, 100, 150, 200, 250, 300])
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        if drawn:
            faint = ax.plot([], [], color=INK, lw=0.8, alpha=0.3)[0]
            handles.append((faint, "per-step value, headline run (faint)"))
            handles.append((span, f"k-bar window, steps {w0} to {w1}"))
            ax.legend([h for h, _ in handles], [t for _, t in handles], loc="upper center",
                      bbox_to_anchor=(0.5, -0.17), frameon=False, fontsize=fs["note"], ncol=1 if narrow else 2,
                      handlelength=2.2, columnspacing=1.5)
        else:
            _pending(ax, "pending: no non-smoke training metrics for this run")
        ax.set_title("Training rollouts per prompt over steps", loc="left", fontsize=fs["title"])
    return fig, src


def fig_kbar(paper: Dict[str, Any], fig_dir: Path, narrow: bool = False) -> None:
    fig, src = build_kbar(paper, narrow)
    _save(fig, fig_dir, f"kbar_steps{SUFFIX['narrow' if narrow else 'wide']}", src)


def build_accuracy(paper: Dict[str, Any], narrow: bool = False) -> Tuple["plt.Figure", "Src"]:
    src = Src(paper)
    head = paper["headline_run"]
    fs = FS
    cats = (("base", "base", GRAY), ("g32", "static G=32", ORANGE), ("cgrpo", "C-GRPO", BLUE))
    panels = (("ave32", "pass@1 = Ave@32 (T=1), primary", True), ("greedy", "greedy (T=0), secondary", False))
    with plt.rc_context(RC):
        if narrow:
            fig, axes = plt.subplots(2, 1, figsize=(4.8, 6.6))
        else:
            fig, axes = plt.subplots(1, 2, figsize=(8, 4.0), sharey=True)
        for ax, (key, title, primary) in zip(axes, panels):
            for i, (arm, label, color) in enumerate(cats):
                b = f"runs.{head}.arms.{arm}.eval"
                if src.has(f"{b}.{key}_pct"):
                    v, lo, hi = src.raw(f"{b}.{key}_pct"), src.raw(f"{b}.{key}_lo"), src.raw(f"{b}.{key}_hi")
                    ax.bar(i, v, width=0.55, color=color, edgecolor=SURFACE, linewidth=2, zorder=2)
                    ax.errorbar(i, v, yerr=[[v - lo], [hi - v]], color=INK, capsize=4, lw=1.2, zorder=3)
                    ax.text(i + 0.32, v, src.disp(f"{b}.{key}_pct"), va="center", ha="left", fontsize=fs["note"],
                            color=INK, bbox={"boxstyle": "round,pad=0.15", "fc": SURFACE, "ec": "none"}, zorder=5)
                else:
                    ax.bar(i, 4, width=0.55, color="none", edgecolor=MUTED, hatch="//", linewidth=1, zorder=2)
                    ax.text(i, 6, src.disp(f"{b}.{key}_pct"), ha="center", va="bottom", fontsize=fs["note"],
                            color=MUTED)
            if primary:
                for i, (arm, _, _) in enumerate(cats):
                    if arm == "base":
                        continue
                    pk = "pass1_cgrpo_pct" if arm == "cgrpo" else "pass1_g32_pct"
                    v = src.raw(f"reference.paper.{pk}")
                    ax.scatter([i], [v], marker="D", s=40, color=SURFACE, edgecolor=INK, linewidth=1.5, zorder=4)
                ax.scatter([], [], marker="D", s=40, color=SURFACE, edgecolor=INK, linewidth=1.5,
                           label="paper (claim card)")
                ax.legend(loc="upper left", frameon=False, fontsize=fs["note"])
            ax.set_xticks(range(len(cats)), [c[1] for c in cats])
            ax.set_xlim(-0.6, len(cats) - 0.1)
            ax.set_ylim(0, 100)
            ax.grid(axis="y", color=GRID, lw=0.8)
            ax.set_axisbelow(True)
            ax.set_title(title, loc="left", fontsize=fs["note"] + 0.5)
        ylabel = "accuracy (%), 95% CI over items"
        if narrow:
            for ax in axes:
                ax.set_ylabel("accuracy (%)")
            axes[1].set_xlabel("error bars: 95% CI over items", fontsize=fs["note"])
        else:
            axes[0].set_ylabel(ylabel)
        fig.suptitle(f"GSM8K test accuracy (run {head})", x=0.02, ha="left", fontsize=fs["title"])
        fig.tight_layout()
    return fig, src


def fig_accuracy(paper: Dict[str, Any], fig_dir: Path, narrow: bool = False) -> None:
    fig, src = build_accuracy(paper, narrow)
    _save(fig, fig_dir, f"accuracy{SUFFIX['narrow' if narrow else 'wide']}", src)


def build_cost(paper: Dict[str, Any], narrow: bool = False) -> Tuple["plt.Figure", "Src"]:
    src = Src(paper)
    head = paper["headline_run"]
    fs = FS
    rows = (("cgrpo", "C-GRPO" if narrow else "C-GRPO arm", BLUE),
            ("g32", "static\nG=32" if narrow else "static G=32 arm", ORANGE))
    sep = "\n" if narrow else " "
    with plt.rc_context(RC):
        fig, ax = plt.subplots(figsize=(4.8, 3.4) if narrow else (8, 3.4))
        any_data = False
        for i, (arm, label, color) in enumerate(rows):
            b = f"runs.{head}.arms.{arm}"
            tr, ev = f"{b}.train.ledger_usd", f"{b}.eval.ledger_usd"
            left = 0.0
            for path, tint, name in ((tr, color, "train"), (ev, color, "eval")):
                if src.has(path):
                    v = src.raw(path)
                    ax.barh(i, v, left=left, height=0.5, color=tint, alpha=1.0 if name == "train" else 0.55,
                            edgecolor=SURFACE, linewidth=2, zorder=2)
                    ax.text(left + v / 2, i, f"{name}{sep}{src.disp(path)}", ha="center", va="center",
                            fontsize=fs["note"], color="#ffffff" if name == "train" else INK, linespacing=1.1)
                    left += v
                    any_data = True
                else:
                    ax.text(left + 0.5, i, f"{name}: {src.disp(path)}", ha="left", va="center", fontsize=fs["note"],
                            color=MUTED)
                    left += 16
        ax.set_yticks(range(len(rows)), [r[1] for r in rows])
        ax.set_ylim(len(rows) - 0.4, -0.6)
        ax.set_xlabel("ledger USD (all-in rate)")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        pv = f"runs.{head}.cost.per_verdict_usd"
        shown = f"\\${src.disp(pv)}" if src.has(pv) else src.disp(pv)  # "$" must be escaped or matplotlib reads math
        src.raw(pv)
        ax.set_title(f"\\$ per verdict: {shown}\n(train + eval, both arms)", loc="left", fontsize=fs["title"],
                     linespacing=1.2)
        ax.set_xlim(0, None if any_data else 60)
        fig.subplots_adjust(left=0.2 if narrow else 0.17, right=0.96, top=0.74 if narrow else 0.78, bottom=0.22)
    return fig, src


def fig_cost(paper: Dict[str, Any], fig_dir: Path, narrow: bool = False) -> None:
    fig, src = build_cost(paper, narrow)
    _save(fig, fig_dir, f"cost{SUFFIX['narrow' if narrow else 'wide']}", src)


def make_all(paper: Dict[str, Any], fig_dir: Path) -> List[Path]:
    for narrow in (False, True):
        fig_kbar(paper, fig_dir, narrow)
        fig_accuracy(paper, fig_dir, narrow)
        fig_cost(paper, fig_dir, narrow)
    return sorted(fig_dir.glob("*"))


def sidecar_paths(fig_dir: Path) -> List[Path]:
    return sorted(fig_dir.glob("*.data.json"))


def check_sidecar(paper: Dict[str, Any], path: Path) -> Optional[str]:
    """None when every recorded value equals paper_vs_ours.json at its path, else a message."""
    side = json.loads(path.read_text(encoding="utf-8"))
    for p, v in side["values"].items():
        node: Any = paper
        try:
            for part in p.split("."):
                node = node[part]
        except (KeyError, TypeError):
            return f"{path.name}: path {p} missing in paper_vs_ours.json"
        if node != v:
            return f"{path.name}: value at {p} differs from paper_vs_ours.json"
    return None
