#!/usr/bin/env python3
"""Figures for the harness-lookup study. Reads committed CSV/JSONL in research/api_lookup/data
and the Stage 3 run directories. Writes PNGs to research/api_lookup/to_human/figures/.

Usage: .venv/bin/python research/api_lookup/src/make_figures.py
"""
from __future__ import annotations

import collections
import csv
import json
from pathlib import Path
import random
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
DATA = BASE / "data"
OUT = BASE / "to_human" / "figures"
RUNS = BASE.parents[1] / "runs" / "analogcoder_pro"
STAMP = "20261205-0002"
# Reference categorical palette, first three slots (validated all-pairs, light mode).
COLORS = {"structured_state": "#2a78d6", "structured_locate": "#eb6834", "structured_lookup": "#1baf7a",
          "full_history": "#2a78d6", "structured_lookup_v2": "#eda100"}
LABELS = {"structured_state": "structured state", "structured_locate": "+ location only",
          "structured_lookup": "+ lookup card", "full_history": "full history",
          "structured_lookup_v2": "+ lookup card v2"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def style():
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
                         "figure.dpi": 150, "savefig.bbox": "tight", "font.family": "sans-serif"})


def item_bootstrap(values, reps=10000, seed=0):
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choice(values) for _ in values) for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def per_item_rates(records, set_name, arm, outcome):
    values = collections.defaultdict(list)
    for r in records:
        if r["set"] == set_name and r["arm"] == arm and r.get("error") is None:
            values[r["item_id"]].append(1.0 if r[outcome] else 0.0)
    return [statistics.mean(v) for v in values.values()]


def bars(ax, groups, arms, values, cis, ylabel):
    width = 0.8 / len(arms)
    for j, arm in enumerate(arms):
        xs = [i + (j - (len(arms) - 1) / 2) * width for i in range(len(groups))]
        heights = [values[(g, arm)] for g in groups]
        lows = [values[(g, arm)] - cis[(g, arm)][0] for g in groups]
        highs = [cis[(g, arm)][1] - values[(g, arm)] for g in groups]
        ax.bar(xs, heights, width * 0.92, color=COLORS[arm], label=LABELS[arm], zorder=2)
        ax.errorbar(xs, heights, yerr=[lows, highs], fmt="none", ecolor=INK, elinewidth=1, capsize=3, zorder=3)
        for x, h in zip(xs, heights):
            ax.text(x + width * 0.08, h + 0.015, f"{h:.0%}", ha="left", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups)
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(arms), fontsize=8)


def stage1():
    rows = list(csv.DictReader((DATA / "stage1_coverage.csv").open()))
    order = [("checker", "raised in appended checker code"), ("model", "raised in the model's code"),
             ("lint", "found by lint (no traceback)")]
    fig, ax = plt.subplots(figsize=(6.4, 2.4))
    for i, (origin, label) in enumerate(order):
        subset = [r for r in rows if r["origin"] == origin]
        card = sum(r["card"] != "NONE" for r in subset)
        ax.barh(i, card, color="#1baf7a", height=0.6, zorder=2, label="lookup card found" if i == 0 else None)
        ax.barh(i, len(subset) - card, left=card, color="#c3c2b7", height=0.6, zorder=2,
                label="no card (auto-fix / lint already handle it, or generic Python)" if i == 0 else None)
        ax.text(len(subset) + 3, i, f"{card}/{len(subset)}", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([label for _, label in order])
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("PYTHON_API-layer failing generations (saved runs)")
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.4, -0.32), ncol=2)
    fig.savefig(OUT / "fig1_stage1_coverage.png")
    plt.close(fig)


def stage2(tag="ds"):
    records = [json.loads(line) for line in (DATA / f"stage2_results_{tag}.jsonl").open()]
    arms = ["structured_state", "structured_locate", "structured_lookup"]
    groups = ["cleared the error", "passed the checker"]
    values, cis = {}, {}
    for g, outcome in zip(groups, ("cleared", "passed")):
        for arm in arms:
            rates = per_item_rates(records, "CONTRACT", arm, outcome)
            values[(g, arm)] = statistics.mean(rates)
            cis[(g, arm)] = item_bootstrap(rates)
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    bars(ax, groups, arms, values, cis, "share of replies")
    fig.savefig(OUT / "fig2_stage2_contract.png")
    plt.close(fig)


def stage3():
    arms = ["full_history", "structured_state", "structured_lookup"]
    groups = ["filter tasks 10-13 (×10)", "other 10 hard tasks (×5)"]
    values, cis = {}, {}
    for g, block in zip(groups, "AB"):
        for arm in arms:
            path = next(RUNS.glob(f"api-{arm}-h3{block}-x*-af-gate-dsv4flash-deepinfra-{STAMP}"))
            results = json.loads((path / "results.json").read_text())["results"]
            passes = [1.0 if r["status"] == "passed" else 0.0 for r in results]
            values[(g, arm)] = statistics.mean(passes)
            cis[(g, arm)] = item_bootstrap(passes)
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    COLORS["full_history"] = "#6250d6"
    bars(ax, groups, arms, values, cis, "attempts passed")
    fig.savefig(OUT / "fig3_stage3_full_runs.png")
    plt.close(fig)


def stage2c(tag="h2c"):
    path = DATA / f"stage2_results_{tag}.jsonl"
    if not path.exists():
        return
    records = [json.loads(line) for line in path.open()]
    filters = ("LowPass.py:9", "HighPass.py:9", "BandPass.py:9", "BandStop.py:9")
    records = [r for r in records if r["target"] in filters]
    arms = ["structured_state", "structured_lookup", "structured_lookup_v2"]
    groups = ["cleared the error", "passed the checker"]
    values, cis = {}, {}
    for g, outcome in zip(groups, ("cleared", "passed")):
        for arm in arms:
            rates = per_item_rates(records, "CONTRACT", arm, outcome)
            if rates:
                values[(g, arm)] = statistics.mean(rates)
                cis[(g, arm)] = item_bootstrap(rates)
    if len(values) < 6:
        return
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    bars(ax, groups, arms, values, cis, "share of replies")
    fig.savefig(OUT / "fig4_stage2c_v2.png")
    plt.close(fig)


def qwen(tag="qwenapi"):
    path = DATA / f"stage2_results_{tag}.jsonl"
    records = [json.loads(line) for line in path.open()]
    arms = ["structured_state", "structured_locate", "structured_lookup"]
    groups = ["cleared the error", "passed the checker"]
    values, cis = {}, {}
    for g, outcome in zip(groups, ("cleared", "passed")):
        for arm in arms:
            rates = per_item_rates(records, "CONTRACT", arm, outcome)
            values[(g, arm)] = statistics.mean(rates)
            cis[(g, arm)] = item_bootstrap(rates)
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    bars(ax, groups, arms, values, cis, "share of replies")
    fig.savefig(OUT / "fig5_stage2_qwen.png")
    plt.close(fig)


def stage4():
    """Full runs on the filter tasks, four models (DeepSeek from Stage 3), plus qwen on tasks 19 and 27."""
    arms = ["full_history", "structured_state", "structured_lookup"]
    groups = [("DeepSeek-V4-Flash\nfilters", "h3A-x10", "dsv4flash-deepinfra", STAMP),
              ("qwen3.5-9B\nfilters", "h4A-x10", "qwen35-9b-deepinfra", "20261205-h4"),
              ("qwen3.5-9B\nMixer + Subtractor", "h4B-x10", "qwen35-9b-deepinfra", "20261205-h4"),
              ("Llama-3.3-70B\nfilters", "h4A-x10", "llama33-70b", "20261205-h4"),
              ("GPT-6 Luna\nfilters", "h4A-x10", "gpt6luna", "20261205-h4")]
    values, cis = {}, {}
    for label, kind, tag, stamp in groups:
        for arm in arms:
            path = RUNS / f"api-{arm}-{kind}-af-gate-{tag}-{stamp}"
            results = json.loads((path / "results.json").read_text())["results"]
            passes = [1.0 if r["status"] == "passed" else 0.0 for r in results]
            values[(label, arm)] = statistics.mean(passes)
            cis[(label, arm)] = item_bootstrap(passes)
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    COLORS["full_history"] = "#6250d6"
    bars(ax, [g[0] for g in groups], arms, values, cis, "attempts passed")
    ax.tick_params(axis="x", labelsize=8)
    fig.savefig(OUT / "fig6_stage4_models.png")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    style()
    stage1()
    stage2()
    stage3()
    stage2c()
    qwen()
    stage4()
    print("figures ->", OUT)


if __name__ == "__main__":
    main()
