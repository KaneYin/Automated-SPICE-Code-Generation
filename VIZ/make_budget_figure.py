"""Pass rate at equal per-attempt token budgets (pre-registered Analysis 1).

Reads VIZ/data/budget_curves.csv and budget_reference.csv, written by
    .venv/bin/python experiments/analyze_repair_dynamics.py --csv-dir VIZ/data
and draws one panel per model: pass@1 if every attempt must stop before the call that would
push its cumulative input + output tokens above the budget.
    VIZ_THEME=academic .venv/bin/python VIZ/make_budget_figure.py
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from common import COLOR, DATA_OUT, INK2, MUTED, OUT, plt  # noqa: E402

common.style()
PANELS = [("qwen3.5-9B", "qwen3.5-9B, 3 generations"), ("Llama-3.3-70B", "Llama-3.3-70B, 3 generations"),
          ("GPT-6 Luna", "GPT-6 Luna, 3 generations"), ("DeepSeek-V4-Flash", "DeepSeek, 14 hard tasks, 3 gen."),
          ("DeepSeek-V4-Flash g5", "DeepSeek, 14 hard tasks, 5 gen.")]


def main():
    curves = defaultdict(list)
    for r in csv.DictReader(open(DATA_OUT / "budget_curves.csv")):
        curves[r["model"]].append((int(r["budget"]), float(r["full_history"]), float(r["structured_state"])))
    ref = {r["model"]: float(r["b_star"]) for r in csv.DictReader(open(DATA_OUT / "budget_reference.csv"))}
    ref["DeepSeek-V4-Flash g5"] = ref["DeepSeek-V4-Flash"]
    fig, axes = plt.subplots(1, len(PANELS), figsize=(17, 3.9), sharey=True)
    for ax, (model, title) in zip(axes, PANELS):
        pts = sorted(curves[model])
        x = [p[0] / 1000 for p in pts]
        for i, mode, label in ((1, "full_history", "Full history"), (2, "structured_state", "Structured state")):
            ax.plot(x, [p[i] for p in pts], drawstyle="steps-post", color=COLOR[mode], lw=2, label=label)
        ax.axvline(ref[model] / 1000, color=MUTED, ls="--", lw=1)
        ax.text(ref[model] / 1000, 2, " B*", color=INK2, fontsize=9, va="bottom")
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("Token budget per attempt (k)")
        ax.set_xlim(0, x[-1])
    axes[0].set_ylabel("pass@1 within budget (%)")
    axes[0].legend(loc="lower right", fontsize=9, frameon=False)
    fig.tight_layout()
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "fig12_budget_curves.png", dpi=220, bbox_inches="tight", facecolor="white")
    print("wrote", OUT / "fig12_budget_curves.png")


if __name__ == "__main__":
    main()
