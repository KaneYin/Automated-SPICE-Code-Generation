"""Figure 1 of the paper: the generate, check, repair loop and where our layer sits.

Plain matplotlib (boxes and arrows at fixed coordinates), academic style. No data, no model calls.
    VIZ_THEME=academic .venv/bin/python VIZ/make_pipeline_figure.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from common import INK, INK2, MUTED, OUT, plt  # noqa: E402

OURS = "#1f3864"  # navy: our additions
common.style()


def box(ax, x, y, w, h, text, color=INK, round_=0.08, size=11):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={round_}",
                                fc="white", ec=color, lw=1.4))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color)


def arrow(ax, points, color=INK, ls="-", rad=0.0):
    for (x0, y0), (x1, y1) in zip(points[:-1], points[1:]):
        last = (x1, y1) == points[-1]
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>" if last else "-", mutation_scale=14,
                                     color=color, lw=1.3, ls=ls, connectionstyle=f"arc3,rad={rad}",
                                     shrinkA=0, shrinkB=0))


def main():
    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.set_xlim(-0.2, 20.4)
    ax.set_ylim(-0.6, 7.6)
    ax.set_axis_off()
    y, h = 5.0, 1.3
    box(ax, 1.3, y, 2.4, h, "Task prompt\n(28 circuits)", round_=0.6)
    box(ax, 4.7, y, 2.6, h, "LLM\ndesign plan +\nPySpice code")
    box(ax, 8.3, y, 2.8, h, "Auto-fix + lint\n(no model call)", OURS)
    box(ax, 12.0, y, 2.9, h, "ngspice via PySpice\nOP, DC, AC,\ntransient")
    ax.add_patch(Polygon([(15.5, y + 0.95), (16.7, y), (15.5, y - 0.95), (14.3, y)], closed=True, fc="white",
                         ec=INK, lw=1.4))
    ax.text(15.5, y, "Checks\npass?", ha="center", va="center", fontsize=11)
    box(ax, 18.9, y, 1.9, 0.9, "PASS", round_=0.4)
    for x0, x1 in ((2.5, 3.4), (6.0, 6.9), (9.7, 10.55), (13.45, 14.3), (16.7, 17.95)):
        arrow(ax, [(x0, y), (x1, y)])
    ax.text(17.3, y + 0.15, "yes", fontsize=10, color=INK2)
    # failure path
    box(ax, 15.5, 1.6, 3.0, 1.1, "Templated feedback\n(first failing check)")
    arrow(ax, [(15.5, y - 0.95), (15.5, 2.15)])
    ax.text(15.65, 3.3, "no", fontsize=10, color=INK2)
    box(ax, 8.3, 1.6, 6.4, 1.5, "Context strategy (repair requests only)\nfull history | latest feedback | LLM summary\n"
        "structured state | structured ledger | structured plan", OURS, size=10.5)
    arrow(ax, [(14.0, 1.6), (11.5, 1.6)])
    arrow(ax, [(5.1, 1.6), (4.7, 1.6), (4.7, y - h / 2)])
    ax.text(3.0, 2.9, "repair:\nat most 2,\n3 generations\nin total", fontsize=9.5, color=INK2, ha="left")
    # lint gate shortcut
    arrow(ax, [(8.3, y + h / 2), (15.5, y + 0.95)], OURS, ls="--", rad=-0.25)
    ax.text(11.9, 7.05, "lint gate: on an error, simulation is skipped and the findings become the feedback",
            fontsize=9.5, color=OURS, ha="center")
    ax.text(10.0, -0.35, "Usage accounting records every call: stage, input / cached / output tokens, cost",
            fontsize=9.5, color=OURS, ha="center")
    ax.text(-0.1, 7.45, "Black: unchanged AnalogCoder-Pro runner, prompts and checkers.  Blue: our additions.",
            fontsize=10, color=MUTED)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "fig0_pipeline.png", dpi=220, bbox_inches="tight", facecolor="white")
    print("wrote", OUT / "fig0_pipeline.png")


if __name__ == "__main__":
    main()
