"""tools/e1_figures.py: both variants of every figure render from paper_vs_ours.json without clipped, overlapping or
mis-parsed text (the $ in the cost title once switched matplotlib to math mode)."""
import json
import re
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

import build_results as B
import e1_figures as F
import e1_fixtures as FX

VARIANTS = (False, True)  # narrow?


@pytest.fixture(scope="module")
def paper(tmp_path_factory):
    base = tmp_path_factory.mktemp("figs")
    FX.make_run(base / "results", "v", "low", 0.02)
    FX.make_run(base / "results", "w", "low", 0.02, seed=1)
    out = base / "out"
    assert B.main(["--run-id", "v", "--run-id", "w", "--results-dir", str(base / "results"), "--out", str(out),
                   "--no-code", "--no-html", "--no-figures"]) == 0
    return json.loads((out / "paper_vs_ours.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def pending_paper(tmp_path_factory):
    base = tmp_path_factory.mktemp("figs-pending")
    (base / "empty").mkdir()
    out = base / "out"
    assert B.main(["--run-id", "seed0", "--results-dir", str(base / "empty"), "--out", str(out),
                   "--no-code", "--no-html", "--no-figures"]) == 0
    return json.loads((out / "paper_vs_ours.json").read_text(encoding="utf-8"))


def label_artists(fig):
    """Every drawn piece of text that must stay readable: texts, titles, axis labels, tick labels, legend entries."""
    fig.canvas.draw()
    items = []
    for ax in fig.axes:
        items += [(f"text {t.get_text()!r}", t) for t in ax.texts]
        items += [(f"title {t.get_text()!r}", t) for t in (ax.title, ax._left_title, ax._right_title) if t.get_text()]
        items += [(f"label {lab.get_text()!r}", lab) for lab in (ax.xaxis.label, ax.yaxis.label) if lab.get_text()]
        items += [(f"tick {t.get_text()!r}", t) for t in ax.get_xticklabels() + ax.get_yticklabels() if t.get_text()]
        leg = ax.get_legend()
        if leg is not None:
            items += [(f"legend {t.get_text()!r}", t) for t in leg.get_texts()]
    items += [(f"suptitle {fig._suptitle.get_text()!r}", fig._suptitle)] if fig._suptitle else []
    return [(n, t) for n, t in items if t.get_visible() and t.get_text().strip()]


def overlap(a, b):
    w = min(a.x1, b.x1) - max(a.x0, b.x0)
    h = min(a.y1, b.y1) - max(a.y0, b.y0)
    return w > 1 and h > 1  # pixels; touching edges are not an overlap


def assert_no_overlapping_text(fig):
    boxes = [(n, t.get_window_extent()) for n, t in label_artists(fig)]
    bad = [(a, b) for (a, ba), (b, bb) in combinations(boxes, 2) if overlap(ba, bb)]
    assert bad == [], bad


@pytest.mark.parametrize("narrow", VARIANTS)
@pytest.mark.parametrize("build", [F.build_kbar, F.build_accuracy, F.build_cost])
def test_no_overlapping_text(paper, build, narrow):
    fig, _ = build(paper, narrow)
    try:
        assert_no_overlapping_text(fig)
    finally:
        plt.close(fig)


@pytest.mark.parametrize("narrow", VARIANTS)
@pytest.mark.parametrize("build", [F.build_kbar, F.build_accuracy, F.build_cost])
def test_pending_data_still_renders_clean(pending_paper, build, narrow):
    fig, _ = build(pending_paper, narrow)
    try:
        assert_no_overlapping_text(fig)
    finally:
        plt.close(fig)


@pytest.mark.parametrize("narrow", VARIANTS)
def test_kbar_reference_labels_sit_in_the_right_margin_not_on_the_data(paper, narrow):
    fig, _ = F.build_kbar(paper, narrow)
    try:
        fig.canvas.draw()
        ax = fig.axes[0]
        edge = ax.get_window_extent().x1
        refs = [t for t in ax.texts if re.search(r"threshold|paper k-bar|static G=32", t.get_text())]
        assert len(refs) == 3
        for t in refs:  # outside the axes, so no data line can run through them
            assert t.get_window_extent().x0 >= edge - 1, t.get_text()
            assert t.get_bbox_patch() is not None and t.get_bbox_patch().get_facecolor()[:3] == (1.0, 1.0, 1.0)
        # the raw per-step series is faint and the 10-step mean is the prominent line
        head = [ln for ln in ax.get_lines() if len(ln.get_xdata()) > 100]
        widths = sorted((ln.get_linewidth(), ln.get_alpha() or 1.0) for ln in head)
        assert widths[0][1] < 0.3 and widths[-1][0] >= 2.0
        # the legend sits below the axes, never over the data
        leg = ax.get_legend()
        assert leg.get_window_extent().y1 <= ax.get_window_extent().y0 + 1
    finally:
        plt.close(fig)


def test_kbar_legend_names_every_drawn_series(paper):
    fig, _ = F.build_kbar(paper, False)
    try:
        names = [t.get_text() for t in fig.axes[0].get_legend().get_texts()]
        assert any("C-GRPO, v" in n for n in names) and any("C-GRPO, w" in n for n in names)
        assert any("faint" in n for n in names) and any("k-bar window" in n for n in names)
    finally:
        plt.close(fig)


def test_cost_title_is_not_parsed_as_math(paper, tmp_path):
    F.fig_cost(paper, tmp_path, narrow=False)
    svg = (tmp_path / "cost.svg").read_text(encoding="utf-8")
    shown = paper["display"]["runs.v.cost.per_verdict_usd"]
    assert f"$ per verdict: ${shown}" in svg
    assert "perverdict" not in svg


def test_make_all_writes_wide_and_narrow_files_with_sidecars(paper, tmp_path):
    F.make_all(paper, tmp_path)
    for stem in F.fig_names():
        for ext in ("png", "svg", "data.json"):
            assert (tmp_path / f"{stem}.{ext}").is_file(), (stem, ext)
    assert len(F.fig_names()) == 6 and any(n.endswith("-narrow") for n in F.fig_names())
    for p in F.sidecar_paths(tmp_path):
        assert F.check_sidecar(paper, p) is None
    # wide and narrow plot exactly the same values
    for n in ("kbar_steps", "accuracy", "cost"):
        a = json.loads((tmp_path / f"{n}.data.json").read_text(encoding="utf-8"))["values"]
        b = json.loads((tmp_path / f"{n}-narrow.data.json").read_text(encoding="utf-8"))["values"]
        assert a == b


def test_svgs_are_deterministic(paper, tmp_path):
    F.make_all(paper, tmp_path / "a")
    F.make_all(paper, tmp_path / "b")
    for stem in F.fig_names():
        assert (tmp_path / "a" / f"{stem}.svg").read_bytes() == (tmp_path / "b" / f"{stem}.svg").read_bytes()
        assert Path(tmp_path / "a" / f"{stem}.png").stat().st_size > 1000
