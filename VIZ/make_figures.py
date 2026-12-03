"""Build every figure used in the final presentation from saved run artifacts.

Usage (from the repository root):

    .venv/bin/python VIZ/make_figures.py            # all figures
    .venv/bin/python VIZ/make_figures.py fig3 fig5  # selected figures

Outputs: VIZ/figures/*.png and the plotted numbers as VIZ/data/*.csv.
Inputs: runs/analogcoder_pro/<run>/results.json and usage/calls/**.json
(and api_calls/**.json for OpenRouter cost). See VIZ/README.md.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from statistics import mean, median

import matplotlib.pyplot as plt
import numpy as np

from common import (ACCENT, ACCENT2, COLOR, GRID, MARKER, INK, INK2, LABEL, MODES, MUTED, RUNS, SHORT, bootstrap_mean,
                    load_dir, load_group, paired_diff, per_task, save, style, task_pass_at_k, write_csv)

QWEN_API = "api-*-[ar]*-af-gate-qwen35-9b-deepinfra-20261119-0[12]*"  # Runs 034-038
DSV4_FAIL14 = "api-*-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103"  # Runs 029-033
LOCAL_MH16K = "mh16k-*-af-gate-qwen35-9b-20261118-0223"  # Runs L021-L026 (local)
GEN_PHASES = {"initial_generation", "repair_generation", "context_summary"}

_cache = {}


def group(pattern, with_cost=False, complete=False):
    key = (pattern, with_cost, complete)
    if key not in _cache:
        _cache[key] = load_group(pattern, with_cost=with_cost, complete_only=complete)
    return _cache[key]


def pct(x):
    return f"{x * 100:.0f}%"


# ---------------------------------------------------------------- fig 1
def fig1_baseline_growth():
    """Run 002: input tokens per request grow with each repair (full history)."""
    atts = load_dir(RUNS / "baseline-qwen35-9b-28tasks")
    pts = defaultdict(list)
    for a in atts.values():
        for c in a.calls:
            if c.phase in ("initial_generation", "repair_generation"):
                pts[c.gen].append(c.inp)
    gens = sorted(pts)
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    rng = np.random.default_rng(1)
    for g in gens:
        ys = pts[g]
        xs = g + rng.uniform(-0.12, 0.12, len(ys))
        ax.scatter(xs, ys, s=26, color=COLOR["full_history"], alpha=0.55, edgecolor="white", linewidth=0.8, zorder=3)
    meds = [median(pts[g]) for g in gens]
    ax.plot(gens, meds, color=INK, lw=2, marker="o", ms=8, zorder=4, markeredgecolor="white", markeredgewidth=2)
    for g, m in zip(gens, meds):
        ax.annotate(f"median {m:,.0f}", (g, m), xytext=(14, -2), textcoords="offset points",
                    fontsize=10, color=INK, fontweight="bold", va="center")
    # the worst case in the log: task 13
    t13 = sorted((c.gen, c.inp) for c in atts[(13, 0)].calls if c.phase in ("initial_generation", "repair_generation"))
    ax.plot([g for g, _ in t13], [v for _, v in t13], color=ACCENT, lw=1.6, ls="-", marker="s", ms=6, zorder=5)
    ax.annotate("task 13: " + " → ".join(f"{v:,}" for _, v in t13), (t13[-1][0], t13[-1][1]),
                xytext=(-14, 4), textcoords="offset points", ha="right", va="bottom", fontsize=10, color=ACCENT)
    ax.set_xticks(gens, ["Initial answer", "Repair 1", "Repair 2"])
    ax.set_xlim(-0.4, 2.6)
    ax.set_ylim(0, 11000)
    ax.set_ylabel("Input tokens per request")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}k")
    ax.grid(axis="x", visible=False)
    ax.set_title("Full-history repair resends every earlier reply", pad=12)
    n = sum(len(v) for v in pts.values())
    fig.text(0.01, -0.03, f"Run 002 · qwen3.5:9b (local, Q4_K_M) · 28 tasks × 1 trial · {n} generation requests",
             fontsize=8.5, color=MUTED)
    write_csv("fig1_baseline_growth", ["generation", "n_requests", "median_input", "mean_input"],
              [(g, len(pts[g]), median(pts[g]), round(mean(pts[g]))) for g in gens])
    return save(fig, "fig1_baseline_growth")


# ---------------------------------------------------------------- fig 2
# Manual classification of the 67 failure messages saved in Runs 002, 004 and
# 006-010 (read from work/*/p*/p*_0_input.txt). Source: project notes Q6,
# 2026-11-17. These counts are a hand classification, not computed here.
FAILURES = [
    ("Reply cut off at output cap (no code)", 25, "technical"),
    ("Undefined unit name (pF, volt, TeraOhm)", 13, "technical"),
    ("Element defined twice", 10, "technical"),
    ("Testbench naming contract", 4, "technical"),
    ("Opamp subcircuit not declared", 2, "technical"),
    ("Invented API / syntax typo", 2, "technical"),
    ("Simulation failed, reason hidden", 5, "unknown"),
    ("Real circuit problem", 6, "circuit"),
]


def fig2_failure_taxonomy():
    rows = FAILURES[::-1]
    col = {"technical": ACCENT2, "unknown": "#b9b8b2", "circuit": ACCENT}
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    y = np.arange(len(rows))
    ax.barh(y, [r[1] for r in rows], color=[col[r[2]] for r in rows], height=0.62, zorder=3)
    for yi, r in zip(y, rows):
        ax.text(r[1] + 0.4, yi, str(r[1]), va="center", fontsize=10.5, color=INK, fontweight="bold")
    ax.set_yticks(y, [r[0] for r in rows], fontsize=10)
    ax.set_xlim(0, 29)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Failure messages (of 67)")
    tech = sum(r[1] for r in FAILURES if r[2] == "technical")
    ax.set_title(f"{tech} of 67 failures are coding slips, only 6 are circuit design errors")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=col["technical"], label="Technical / PySpice slip"),
                       Patch(color=col["unknown"], label="Unknown (checker hides reason)"),
                       Patch(color=col["circuit"], label="Wrong circuit")],
              loc="lower right", fontsize=9)
    fig.text(0.01, -0.03, "Hand classification of every repair-feedback message in Runs 002, 004, 006–010 (qwen3.5:9b, local)",
             fontsize=8.5, color=MUTED)
    write_csv("fig2_failure_taxonomy", ["category", "count", "kind"], FAILURES)
    return save(fig, "fig2_failure_taxonomy")


# ---------------------------------------------------------------- fig 3
def _input_by_gen(atts):
    """Input tokens spent per generation index, summary calls added to their repair."""
    per = defaultdict(list)
    for a in atts.values():
        tot = defaultdict(int)
        for c in a.calls:
            if c.phase in GEN_PHASES and c.gen is not None:
                tot[c.gen] += c.inp
        for g, v in tot.items():
            per[g].append(v)
    return per


def _end_labels(ax, ends, gap=520):
    """Right-edge value labels, pushed apart so they never overlap."""
    ends = sorted(ends)
    placed = []
    for v, m in ends:
        y = max(v, placed[-1] + gap) if placed else v
        placed.append(y)
        ax.annotate(f"{v / 1000:.1f}k", (2, v), xytext=(2.1, y), textcoords="data",
                    fontsize=9.5, color=COLOR[m], fontweight="bold", va="center")


def fig3_repair_input():
    panels = [
        (group(QWEN_API), "qwen3.5-9B via API (bf16) · 28 tasks × 5 trials"),
        (group(LOCAL_MH16K), "qwen3.5:9b local (Q4) · 20 Medium/Hard tasks × 1"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.9), sharey=True)
    rows = []
    for ax, (g, title) in zip(axes, panels):
        ends = []
        for m in MODES:
            per = _input_by_gen(g[m])
            xs = [0, 1, 2]
            ys = [mean(per[x]) if per[x] else np.nan for x in xs]
            ax.plot(xs, ys, color=COLOR[m], lw=2.2, marker=MARKER[m], ms=7, markeredgecolor="white",
                    markeredgewidth=1.5, zorder=3, label=LABEL[m])
            rows.append((title.split(" ·")[0], m, *[round(v) for v in ys], *[len(per[x]) for x in xs]))
            ends.append((ys[2], m))
        _end_labels(ax, ends)
        ax.set_xticks([0, 1, 2], ["Initial", "Repair 1", "Repair 2"])
        ax.set_xlim(-0.2, 2.45)
        ax.grid(axis="x", visible=False)
        ax.set_title(title, fontsize=10.5)
        ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}k")
    axes[0].set_ylabel("Mean input tokens per generation")
    axes[1].legend(loc="upper left", fontsize=9, ncol=1)
    fig.text(0.01, -0.04, "LLM summary includes its extra summary call. Waveform-analysis calls excluded. "
             "Averages over attempts that reached each generation.", fontsize=8.5, color=MUTED)
    write_csv("fig3_repair_input", ["experiment", "mode", "gen0_mean_input", "gen1_mean_input", "gen2_mean_input",
                                     "n_gen0", "n_gen1", "n_gen2"], rows)
    return save(fig, "fig3_repair_input")


# ---------------------------------------------------------------- fig 4
def fig4_tokens_cost():
    g = group(QWEN_API, with_cost=True)
    vals = {m: dict(inp=sum(a.inp for a in g[m].values()), out=sum(a.out for a in g[m].values()),
                    cost=sum(a.cost for a in g[m].values())) for m in MODES}
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    specs = [("inp", "Input tokens", lambda v: f"{v / 1e6:.2f}M"),
             ("out", "Output tokens", lambda v: f"{v / 1e6:.2f}M"),
             ("cost", "API cost (USD)", lambda v: f"${v:.3f}")]
    y = np.arange(len(MODES))[::-1]
    for ax, (k, title, fmt) in zip(axes, specs):
        base = vals["full_history"][k]
        xs = [vals[m][k] for m in MODES]
        ax.barh(y, xs, color=[COLOR[m] for m in MODES], height=0.62, zorder=3)
        for yi, m, v in zip(y, MODES, xs):
            d = "" if m == "full_history" else f"  ({(v / base - 1) * 100:+.0f}%)"
            ax.text(v, yi, " " + fmt(v) + d, va="center", fontsize=9.5, color=INK)
        ax.set_xlim(0, max(xs) * 1.62)
        ax.set_title(title, fontsize=11)
        ax.grid(axis="y", visible=False)
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
    axes[0].set_yticks(y, [LABEL[m] for m in MODES])
    fig.text(0.01, -0.04, "qwen3.5-9B via OpenRouter (DeepInfra bf16) · 28 tasks × 5 trials = 140 attempts per mode · "
             "cost = sum of returned usage.cost", fontsize=8.5, color=MUTED)
    write_csv("fig4_tokens_cost", ["mode", "input_tokens", "output_tokens", "cost_usd"],
              [(m, vals[m]["inp"], vals[m]["out"], round(vals[m]["cost"], 4)) for m in MODES])
    return save(fig, "fig4_tokens_cost")


# ---------------------------------------------------------------- fig 5
def fig5_pass_rates():
    g = group(QWEN_API)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.5), sharey=True)
    y = np.arange(len(MODES))[::-1]
    rows = []
    for ax, k in zip(axes, (1, 5)):
        for yi, m in zip(y, MODES):
            per = list(task_pass_at_k(g[m], k).values())
            mu, lo, hi = bootstrap_mean(per)
            ax.plot([lo, hi], [yi, yi], color=COLOR[m], lw=2.4, solid_capstyle="round", zorder=3)
            ax.plot(mu, yi, MARKER[m], color=COLOR[m], ms=10, markeredgecolor="white", markeredgewidth=2, zorder=4)
            ax.text(hi + 0.015, yi, f"{mu * 100:.1f}%", va="center", fontsize=10, color=INK, fontweight="bold")
            rows.append((k, m, round(mu, 4), round(lo, 4), round(hi, 4), len(per)))
        base = np.mean(list(task_pass_at_k(g["full_history"], k).values()))
        ax.axvline(base, color=GRID, lw=1.5, zorder=1)
        ax.set_xlim(0.25, 1.05)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
        ax.grid(axis="y", visible=False)
        ax.set_title(f"pass@{k}", fontsize=12)
    axes[0].set_yticks(y, [LABEL[m] for m in MODES])
    fig.text(0.01, -0.05, "pass@k = mean over tasks of 1 − C(n−c,k)/C(n,k), n = 5 trials · whiskers: 95% bootstrap CI over the 28 tasks · "
             "qwen3.5-9B API (Runs 034–038)", fontsize=8.5, color=MUTED)
    write_csv("fig5_pass_rates", ["k", "mode", "pass_at_k", "ci_lo", "ci_hi", "n_tasks"], rows)
    return save(fig, "fig5_pass_rates")


# ---------------------------------------------------------------- fig 6
def fig6_paired_forest():
    exps = [
        ("qwen3.5-9B · all 28 tasks", group(QWEN_API), None),
        ("qwen3.5-9B · Medium/Hard 9–28", group(QWEN_API), set(range(9, 29))),
        ("DeepSeek-V4-Flash · 14 hard tasks", group(DSV4_FAIL14), None),
    ]
    alt = [m for m in MODES if m != "full_history"]
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    yt, yl, rows = [], [], []
    ypos = 0
    f = lambda v: f"{v * 100:+.1f}".replace("-0.0", "0.0").replace("+0.0", "0.0")
    for name, g, tasks in exps:
        base = task_pass_at_k(g["full_history"], 1, tasks)
        ax.text(-0.43, ypos + 0.15, name, fontsize=10.5, fontweight="bold", color=INK, va="bottom")
        ypos -= 0.7
        for m in alt:
            mu, lo, hi = paired_diff(task_pass_at_k(g[m], 1, tasks), base)
            ax.plot([lo, hi], [ypos, ypos], color=COLOR[m], lw=2.4, solid_capstyle="round", zorder=3)
            ax.plot(mu, ypos, MARKER[m], color=COLOR[m], ms=9, markeredgecolor="white", markeredgewidth=2, zorder=4)
            ax.text(0.34, ypos, f"{f(mu)} pp  [{f(lo)}, {f(hi)}]", va="center", fontsize=9, color=INK2)
            yt.append(ypos)
            yl.append(SHORT[m])
            rows.append((name, m, round(mu, 4), round(lo, 4), round(hi, 4)))
            ypos -= 0.62
        ypos -= 0.55
    ax.axvline(0, color=INK2, lw=1.2, zorder=2)
    ax.set_yticks(yt, yl, fontsize=9.5)
    ax.set_xlim(-0.43, 0.6)
    ax.set_xticks([-0.3, -0.2, -0.1, 0, 0.1, 0.2])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:+.0f}" if v else "0")
    ax.set_xlabel("pass@1 difference vs full history (percentage points)")
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_ylim(ypos + 0.3, 0.75)
    ax.set_title("Paired per-task pass@1 change vs. baseline, with 95% CI", pad=10)
    fig.text(0.01, -0.03, "Mean over tasks of (mode − full history); CI from 10,000 task-bootstrap resamples. "
             "Interval crossing 0 = no detectable difference.", fontsize=8.5, color=MUTED)
    write_csv("fig6_paired_forest", ["experiment", "mode", "diff_pass1", "ci_lo", "ci_hi"], rows)
    return save(fig, "fig6_paired_forest")


# ---------------------------------------------------------------- fig 7
def fig7_tradeoff():
    exps = [
        ("qwen3.5-9B API\n28 tasks × 5 trials", group(QWEN_API)),
        ("qwen3.5:9b local (16k cap)\n20 Medium/Hard tasks × 1", group(LOCAL_MH16K)),
        ("DeepSeek-V4-Flash API\n14 hard tasks × 5 trials", group(DSV4_FAIL14)),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.7))
    rows = []
    for ax, (name, g) in zip(axes, exps):
        tot = {m: sum(a.inp + a.out for a in g[m].values()) for m in MODES}
        p1 = {m: mean(task_pass_at_k(g[m], 1).values()) for m in MODES}
        for m in MODES:
            x = tot[m] / tot["full_history"] * 100
            ax.scatter(x, p1[m] * 100, s=110, marker=MARKER[m], color=COLOR[m], edgecolor="white", linewidth=1.8, zorder=4)
            rows.append((name.replace("\n", " "), m, tot[m], round(x, 1), round(p1[m], 4)))
        ax.axvline(100, color=GRID, lw=1.4, zorder=1)
        ax.axhline(p1["full_history"] * 100, color=GRID, lw=1.4, zorder=1)
        ax.set_title(name, fontsize=10)
        ax.set_xlim(45, 112)
        lo, hi = min(p1.values()) * 100, max(p1.values()) * 100
        ax.set_ylim(lo - 6, hi + 6)
        ax.set_xlabel("Total tokens, % of full history")
        ax.yaxis.set_major_locator(plt.MultipleLocator(5))
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    axes[0].set_ylabel("pass@1")
    handles = [plt.Line2D([], [], marker=MARKER[m], ls="", color=COLOR[m], ms=9, label=LABEL[m]) for m in MODES]
    fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=9, bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    fig.text(0.01, -0.15, "Left of the vertical line = cheaper than baseline; above the horizontal line = more passes. "
             "Single-trial local panel has ±20 pp uncertainty.", fontsize=8.5, color=MUTED)
    write_csv("fig7_tradeoff", ["experiment", "mode", "total_tokens", "tokens_pct_of_fh", "pass1"], rows)
    return save(fig, "fig7_tradeoff")


# ---------------------------------------------------------------- fig 8
def fig8_autofix():
    conds = [("off", "off"), ("off", "report"), ("off", "gate"), ("on", "off"), ("on", "report"), ("on", "gate")]
    rows = []
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    for i, (af, lint) in enumerate(conds):
        atts = load_dir(RUNS / f"hf-af{af}-lint{lint}-qwen35-9b-20261117-2003")
        tot = sum(a.inp + a.out for a in atts.values())
        npass = sum(a.passed for a in atts.values())
        t14 = atts[(14, 0)]
        t14_calls = len([c for c in t14.calls if c.phase in ("initial_generation", "repair_generation")])
        ax.bar(i, tot, color=ACCENT2 if af == "on" else COLOR["full_history"], width=0.62, zorder=3)
        ax.text(i, tot + 600, f"{tot / 1000:.1f}k", ha="center", fontsize=10, color=INK, fontweight="bold")
        ax.text(i, 1200, f"{npass}/3\npass", ha="center", fontsize=9, color="white", fontweight="bold")
        rows.append((af, lint, tot, npass, t14.passed, t14_calls))
    ax.set_xticks(range(6), [f"AF {a}\nlint {l}" for a, l in conds], fontsize=9.5)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}k")
    ax.set_ylabel("Total tokens (3 tasks)")
    ax.grid(axis="x", visible=False)
    ax.set_title("Zero-token auto-fix: −36 to −41% tokens at equal passes")
    fig.text(0.01, -0.06, "Runs 013–018 · qwen3.5:9b local · tasks 7, 14, 24 · byte-identical first answers in all six runs",
             fontsize=8.5, color=MUTED)
    write_csv("fig8_autofix", ["autofix", "lint", "total_tokens", "passes_of_3", "task14_passed", "task14_generations"], rows)
    return save(fig, "fig8_autofix")


# ---------------------------------------------------------------- fig 9
CHEAP_DSV4 = "api-*-all-af-gate-dsv4flash-20261118-0257"   # Runs 019-023 (1 trial)
CHEAP_LUNA = "api-*-all-af-gate-gpt6luna-20261118-0307"    # Runs 024-028 (1 trial)
QWEN36 = "api-*-all-x1-af-gate-qwen36-35b-20261123"        # 2026-11-23 sweep (1 trial)
LLAMA33 = "api-*-all-x1-af-gate-llama33-70b-20261123"      # 2026-11-23 sweep (1 trial)

# ordered by parameter count; GPT-6 Luna's size is not published
MODELS = [
    ("qwen3.5-9B", "9B dense", "5 trials", QWEN_API),
    ("Qwen3.6-35B-A3B", "35B MoE, 3B active", "1 trial", QWEN36),
    ("Llama-3.3-70B", "70B dense", "1 trial", LLAMA33),
    ("DeepSeek-V4-Flash", "284B MoE, 13B active", "1 trial", CHEAP_DSV4),
    ("GPT-6 Luna", "size not published", "1 trial", CHEAP_LUNA),
]


def fig9_models():
    """Five models, five modes: pass rate split into first answer / after repair, tokens per attempt."""
    fig, axes = plt.subplots(2, 5, figsize=(10.4, 6.0), sharey="row")
    y = np.arange(len(MODES))[::-1]
    rows = []
    for j, (name, size, trials, pat) in enumerate(MODELS):
        g = group(pat, with_cost=True, complete=True)
        ax, bx = axes[0, j], axes[1, j]
        for yi, m in zip(y, MODES):
            if m not in g:
                for a in (ax, bx):
                    a.text(1, yi, "not run", va="center", fontsize=9, color=MUTED, style="italic")
                continue
            atts = list(g[m].values())
            n = len(atts)
            first = sum(a.first for a in atts) / n
            rep = sum(a.passed and not a.first for a in atts) / n
            tok = sum(a.inp + a.out for a in atts) / n
            ax.barh(yi, first * 100, color=COLOR[m], height=0.62, zorder=3)
            ax.barh(yi, rep * 100, left=first * 100, color=COLOR[m], alpha=0.35, height=0.62, zorder=3)
            ax.text((first + rep) * 100 + 2, yi, f"{(first + rep) * 100:.0f}%", va="center", fontsize=9, color=INK)
            bx.barh(yi, tok / 1000, color=COLOR[m], height=0.62, zorder=3)
            bx.text(tok / 1000 + 0.4, yi, f"{tok / 1000:.1f}k", va="center", fontsize=9, color=INK)
            rows.append((name, m, n, sum(a.first for a in atts), sum(a.passed for a in atts),
                         round(first + rep, 4), round(tok), sum(a.inp for a in atts), sum(a.out for a in atts),
                         round(sum(a.cost for a in atts), 4)))
        ax.set_title(f"{name}\n{size}\n{trials}", fontsize=10)
        ax.set_xlim(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100], ["0", "", "50", "", ""])
        ax.grid(axis="y", visible=False)
        bx.set_xlim(0, 19)
        bx.set_xticks([0, 5, 10, 15])
        bx.grid(axis="y", visible=False)
    for r in (0, 1):
        axes[r, 0].set_yticks(y, [SHORT[m] for m in MODES])
    axes[0, 2].set_xlabel("Attempts passed (%): solid = first answer, light = after repair")
    axes[1, 2].set_xlabel("Tokens per attempt (input + output, thousands)")
    fig.tight_layout()
    write_csv("fig9_models", ["model", "mode", "attempts", "first_answer_passes", "passes", "pass_rate",
                              "tokens_per_attempt", "input_tokens", "output_tokens", "cost_usd"], rows)
    return save(fig, "fig9_models")


# ---------------------------------------------------------------- fig 10
def _fh_ss_stats(g):
    fh, ss = list(g["full_history"].values()), list(g["structured_state"].values())
    def rep(atts):
        xs = [c.inp for a in atts for c in a.calls if c.phase == "repair_generation"]
        return sum(xs), len(xs)
    f_in, s_in = sum(a.inp for a in fh), sum(a.inp for a in ss)
    (f_rep, f_n), (s_rep, s_n) = rep(fh), rep(ss)
    answers = [c.out for a in fh for c in a.calls if c.phase in ("initial_generation", "repair_generation")]
    return dict(first=sum(a.first for a in fh) / len(fh), rep_share=f_rep / f_in,
                cut=1 - (s_rep / s_n) / (f_rep / f_n), saved=1 - s_in / f_in, answer=mean(answers),
                cost=sum(a.cost for a in ss) / sum(a.cost for a in fh) - 1)


def fig10_expect():
    """Why the input saving differs by model: repair share x cut per repair request."""
    stats = [(name, _fh_ss_stats(group(pat, with_cost=True, complete=True))) for name, _, _, pat in MODELS]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.0))
    # label positions (x, y, ha, va) in data units, placed clear of points and guide lines
    lab_a = {"qwen3.5-9B": (83.3, 53, "right", "center"), "Qwen3.6-35B-A3B": (72.3, 37.3, "right", "bottom"),
             "Llama-3.3-70B": (75.6, 28.6, "left", "bottom"), "DeepSeek-V4-Flash": (63.6, 22.2, "left", "center"),
             "GPT-6 Luna": (47.5, 9.5, "left", "top")}
    lab_b = {"qwen3.5-9B": (2360, 60.7, "right", "center"), "Qwen3.6-35B-A3B": (1630, 50.3, "right", "center"),
             "DeepSeek-V4-Flash": (905, 36, "left", "center"), "Llama-3.3-70B": (800, 31.5, "left", "top"),
             "GPT-6 Luna": (760, 25.5, "left", "top")}
    for c in (0.25, 0.5, 0.75):
        xs = np.array([30, 100])
        ax.plot(xs, xs * c, color=GRID, lw=1.2, ls="--", zorder=1)
        xe = min(99, 68 / c)
        ax.text(xe, xe * c - 1.2, f"{c * 100:.0f}%", fontsize=9, color=MUTED, ha="right", va="top")
    ax.text(31.5, 66, "Dashed lines: cut per repair request", fontsize=9, color=MUTED, va="center")
    rows = []
    for name, st in stats:
        x, yv = st["rep_share"] * 100, st["saved"] * 100
        ax.scatter(x, yv, s=70, color=INK, zorder=4)
        lx, ly, ha, va = lab_a[name]
        ax.text(lx, ly, f"{name}  {yv:.0f}%", fontsize=9.5, color=INK, ha=ha, va=va)
        bx.scatter(st["answer"], st["cut"] * 100, s=70, color=INK, zorder=4)
        lx, ly, ha, va = lab_b[name]
        bx.text(lx, ly, f"{name}  {st['cut'] * 100:.0f}%", fontsize=9.5, color=INK, ha=ha, va=va)
        rows.append((name, round(st["first"], 4), round(st["rep_share"], 4), round(st["cut"], 4),
                     round(st["saved"], 4), round(st["answer"]), round(st["cost"], 4)))
    ax.set_xlim(30, 100)
    ax.set_ylim(0, 70)
    ax.set_xlabel("Share of input spent on repair requests (full history)")
    ax.set_ylabel("Input saved by structured state")
    ax.set_title("(a) Models that repair more save more", fontsize=10.5)
    bx.set_xlim(500, 2700)
    bx.set_ylim(0, 70)
    bx.set_xlabel("Mean tokens per answer (full history)")
    bx.set_ylabel("Cut per repair request")
    bx.set_title("(b) Longer answers leave more history to cut", fontsize=10.5)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    for a in (ax, bx):
        a.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    fig.tight_layout()
    write_csv("fig10_expect", ["model", "first_answer_rate_fh", "repair_share_of_input_fh", "cut_per_repair_request",
                               "input_saved_ss", "mean_answer_tokens_fh", "cost_change_ss"], rows)
    return save(fig, "fig10_expect")


FIGS = {f.__name__.split("_")[0]: f for f in
        [fig1_baseline_growth, fig2_failure_taxonomy, fig3_repair_input, fig4_tokens_cost,
         fig5_pass_rates, fig6_paired_forest, fig7_tradeoff, fig8_autofix, fig9_models, fig10_expect]}

if __name__ == "__main__":
    style()
    want = sys.argv[1:] or list(FIGS)
    for k in want:
        print(FIGS[k]())
