"""Mechanism ablation on DeepSeek-V4-Flash (Runs 039-046): which part of full history matters?

Reads results.json of the 2026-12-03 runs (14 hard tasks x 5 trials, same settings) and plots,
per mode, pass@1 and repair success, each as a paired difference from full_history with a
task-bootstrap 95% CI (10,000 draws, seed 0). Writes VIZ/data/fig11_mechanism.csv.
    VIZ_THEME=academic .venv/bin/python VIZ/make_ablation_figure.py
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from common import DATA_OUT, GRID, INK, INK2, MUTED, OUT, RUNS, plt  # noqa: E402

common.style()
STAMPS = ("20261203-ablate", "20261203-ablate2", "20261203-turn")
# (mode, label, what it sends on a repair)
MODES = [
    ("full_history", "Full history", "all earlier answers + verbatim feedback, as turns"),
    ("latest_feedback", "Latest feedback", "latest answer + verbatim feedback, as turns"),
    ("latest_feedback_flat", "Latest feedback, flat", "same content in one user message"),
    ("state_raw_feedback", "State + verbatim feedback", "code-only state, checker feedback verbatim"),
    ("structured_plan", "State + plan", "state + design plan + explain-each-change"),
    ("structured_state", "Structured state", "code-only state, trimmed evidence + layer instruction"),
    ("structured_turn", "State after own answer*", "previous answer as assistant turn, then state"),
    ("structured_turn_code", "State after own code*", "previous code as assistant turn, then state"),
]


def load(mode):
    for stamp in STAMPS:
        path = RUNS / f"api-{mode}-fail14-x5-af-gate-dsv4flash-deepinfra-{stamp}" / "results.json"
        if path.exists():
            per = {}
            for x in json.loads(path.read_text())["results"]:
                g = re.search(r"_(\d+)_success\.py$", x.get("success_file") or "")
                passed = x["status"] == "passed"
                first = passed and bool(g and g.group(1) == "0")
                t = per.setdefault(x["task_id"], [0, 0, 0, 0])  # n, pass, failed first answer, repaired
                t[0] += 1; t[1] += passed; t[2] += not first; t[3] += passed and not first
            return per
    return None


def p1(per, tasks):
    return sum(per[t][1] / per[t][0] for t in tasks) / len(tasks)


def rs(per, tasks):
    f = sum(per[t][2] for t in tasks)
    return sum(per[t][3] for t in tasks) / f if f else 0.0


def main():
    data = {m: load(m) for m, _, _ in MODES}
    base = data["full_history"]
    tasks = sorted(base)
    rng = random.Random(0)
    draws = [[rng.choice(tasks) for _ in tasks] for _ in range(10000)]
    ci = lambda xs: (sorted(xs)[249], sorted(xs)[9749])
    rows = []
    for mode, label, sends in MODES:
        per = data[mode]
        if per is None:
            continue
        row = dict(mode=mode, label=label, sends=sends, pass1=p1(per, tasks), repair=rs(per, tasks),
                   repaired=sum(v[3] for v in per.values()), failed_first=sum(v[2] for v in per.values()))
        if mode != "full_history":
            dp = [p1(per, s) - p1(base, s) for s in draws]
            dr = [rs(per, s) - rs(base, s) for s in draws]
            row.update(d_pass1=row["pass1"] - p1(base, tasks), d_pass1_lo=ci(dp)[0], d_pass1_hi=ci(dp)[1],
                       d_repair=row["repair"] - rs(base, tasks), d_repair_lo=ci(dr)[0], d_repair_hi=ci(dr)[1])
        rows.append(row)
    DATA_OUT.mkdir(exist_ok=True)
    with open(DATA_OUT / "fig11_mechanism.csv", "w", newline="") as f:
        keys = ["mode", "label", "sends", "pass1", "repair", "repaired", "failed_first", "d_pass1", "d_pass1_lo",
                "d_pass1_hi", "d_repair", "d_repair_lo", "d_repair_hi"]
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})

    # (b) first repair, pooled by request format. At repair 1, full_history and latest_feedback send
    # the same request type (task, first answer as an assistant turn, verbatim feedback).
    def gen1(mode, stamp):
        path = RUNS / f"api-{mode}-fail14-x5-af-gate-dsv4flash-deepinfra-{stamp}" / "results.json"
        per = {}
        for x in json.loads(path.read_text())["results"]:
            g = re.search(r"_(\d+)_success\.py$", x.get("success_file") or "")
            gen = int(g.group(1)) if g else None
            if gen == 0:
                continue
            t = per.setdefault(x["task_id"], [0, 0])
            t[0] += 1; t[1] += gen == 1
        return per
    groups = [
        ("Answer as own turn\n(full history, latest feedback;\nboth days, 4 runs)",
         [("full_history", "20261203-ablate"), ("latest_feedback", "20261203-ablate2"),
          ("full_history", "20261118-1103"), ("latest_feedback", "20261118-1103")]),
        ("Same content, one user message\n(latest feedback, flat)", [("latest_feedback_flat", "20261203-ablate2")]),
        ("Structured state family\n(state ×2, + verbatim feedback,\n+ plan)",
         [("structured_state", "20261203-ablate"), ("structured_state", "20261118-1103"),
          ("state_raw_feedback", "20261203-ablate2"), ("structured_plan", "20261203-ablate")]),
        ("Pre-registered test*:\nown answer or code as a turn,\nthen the state (2 runs)",
         [("structured_turn", "20261203-turn"), ("structured_turn_code", "20261203-turn")]),
    ]
    pooled = [(label, [gen1(m, st) for m, st in runs]) for label, runs in groups]

    def rate(runs, ts):
        a = sum(p[t][0] for p in runs for t in ts if t in p)
        return (sum(p[t][1] for p in runs for t in ts if t in p) / a) if a else 0.0
    with open(DATA_OUT / "fig11_mechanism_first_repair.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "repaired_at_gen1", "reached_repair1", "rate", "ci_lo", "ci_hi"])
        stats = []
        for label, runs in pooled:
            reached = sum(v[0] for p in runs for v in p.values())
            repaired = sum(v[1] for p in runs for v in p.values())
            boot = sorted(rate(runs, s) for s in draws)
            stats.append((label, repaired, reached, repaired / reached, boot[249], boot[9749]))
            w.writerow([label.replace("\n", " "), repaired, reached, round(repaired / reached, 4),
                        round(boot[249], 4), round(boot[9749], 4)])

    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        color = INK if r["mode"] == "full_history" else common.ACCENT2 if r["mode"].startswith("latest") \
            else MUTED if r["mode"].startswith("structured_turn") else common.ACCENT
        a.plot(100 * r["pass1"], y, "o", color=color, ms=7, zorder=3)
        if r["mode"] != "full_history":
            shift = r["pass1"] - r["d_pass1"]
            a.plot([100 * (r["d_pass1_lo"] + shift), 100 * (r["d_pass1_hi"] + shift)], [y, y], color=color, lw=2,
                   alpha=0.55)
        a.text(100 * r["pass1"], y + 0.24, f"{100 * r['pass1']:.0f}%", ha="center", fontsize=9, color=INK2)
    a.axvline(100 * rows[0]["pass1"], color=MUTED, lw=0.8, ls="--")
    a.set_yticks(ys)
    a.set_yticklabels([f"{r['label']}\n({r['sends']})" for r in rows], fontsize=8.5)
    a.set_xlim(10, 75)
    a.set_xlabel("pass@1 (%); bar: 95% CI of the paired difference from full history")
    a.set_title("(a) pass@1 by repair context, 2026-12-03 (* pre-registered)", loc="left", fontsize=11.5,
                fontweight="bold")
    a.grid(True, axis="x", color=GRID, lw=0.6)
    yb = list(range(len(stats)))[::-1]
    for y, (label, repaired, reached, r, lo, hi) in zip(yb, stats):
        color = INK if y == yb[0] else common.ACCENT2 if "flat" in label else MUTED if "Pre-reg" in label \
            else common.ACCENT
        b.barh(y, 100 * r, color=color, alpha=0.85, height=0.55)
        b.plot([100 * lo, 100 * hi], [y, y], color=INK, lw=1.4)
        b.text(100 * hi + 0.8, y, f"{100 * r:.1f}%  ({repaired}/{reached})", va="center", fontsize=9.5, color=INK2)
    b.set_yticks(yb)
    b.set_yticklabels([s[0] for s in stats], fontsize=8.5)
    b.set_xlim(0, 36)
    b.set_xlabel("Failed first answers repaired at the first repair (%); bar: 95% CI")
    b.set_title("(b) First repair, pooled by request format", loc="left", fontsize=11.5, fontweight="bold")
    b.grid(True, axis="x", color=GRID, lw=0.6)
    fig.tight_layout()
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "fig11_mechanism.png", dpi=220, bbox_inches="tight", facecolor="white")
    print("wrote", OUT / "fig11_mechanism.png")
    for r in rows:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k not in ("sends",)})


if __name__ == "__main__":
    main()
