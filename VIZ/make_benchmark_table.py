"""Benchmark table: the 28 AnalogCoder-Pro tasks used in every experiment.

Reads baselines/analogcoder_pro/upstream/problem_set.tsv (Id, Level, Type, prompt)
and writes
  VIZ/data/benchmark_tasks.csv        Id, Level, Type, Circuit Description, Upstream Prompt
  VIZ/figures/benchmark_table.png     paper-style two-block table, black and white

The short descriptions are condensed by hand from the upstream prompt (kept in the
CSV next to them). Difficulty is a "Level" column instead of background color.

    .venv/bin/python VIZ/make_benchmark_table.py [--copy-to ~/Downloads]
"""
from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TSV = ROOT / "baselines" / "analogcoder_pro" / "upstream" / "problem_set.tsv"
CSV_OUT = Path(__file__).resolve().parent / "data" / "benchmark_tasks.csv"
PNG_OUT = Path(__file__).resolve().parent / "figures" / "benchmark_table.png"

TASKS = range(1, 29)  # the task ids every experiment in EXPERIMENT_LOG.md uses

TYPE_NAME = {
    "CurrentMirror": "Current Mirror",
    "LowPass": "Low-pass Filter",
    "HighPass": "High-pass Filter",
    "BandPass": "Band-pass Filter",
    "BandStop": "Band-stop Filter",
    "Schmitt": "Schmitt Trigger",
}

SHORT = {
    1: "Common-source amp. with R load",
    2: "3-stage common-source amp. with R loads",
    3: "Common-drain amp. (follower) with R load",
    4: "Common-gate amp. with R load",
    5: "Cascode amp. with R load",
    6: "NMOS inverter with R load",
    7: "Logical inverter with NMOS and PMOS",
    8: "NMOS constant current source with R load",
    9: "Op-amp comparator (Vin vs. Vref)",
    10: "Passive low-pass filter",
    11: "Passive high-pass filter",
    12: "Passive band-pass filter",
    13: "Passive band-stop filter",
    14: "2-stage amp. with Miller compensation C",
    15: "Common-source amp. with PMOS diode load",
    16: "Diff. op-amp, mirror load, 2 outputs",
    17: "Cascode current mirror with R load",
    18: "Diff. common-source op-amp with R loads",
    19: "Gilbert cell mixer",
    20: "2-stage diff. op-amp with active loads",
    21: "Telescopic cascode op-amp, 2 outputs",
    22: "RC phase-shift oscillator",
    23: "Wien bridge oscillator",
    24: "Op-amp integrator",
    25: "Op-amp differentiator",
    26: "Op-amp adder",
    27: "Op-amp subtractor",
    28: "Non-inverting Schmitt trigger",
}


def load_rows():
    with TSV.open(newline="") as f:
        src = {int(r["Id"]): r for r in csv.DictReader(f, delimiter="\t")}
    rows = []
    for i in TASKS:
        r = src[i]
        rows.append({
            "Id": i,
            "Level": r["Level"],
            "Type": TYPE_NAME.get(r["Type"], r["Type"]),
            "Circuit Description": SHORT[i],
            "Upstream Prompt": r["Circuit"].strip(),
        })
    return rows


def write_csv(rows):
    CSV_OUT.parent.mkdir(parents=True, exist_ok=True)
    with CSV_OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def draw(rows):
    plt.rcParams.update({"font.family": "serif",
                         "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                         "mathtext.fontset": "stix"})
    half = (len(rows) + 1) // 2
    blocks = [rows[:half], rows[half:]]

    fs = 11.5                  # body font size (pt)
    row_h = 0.215              # inches per row
    # column x-offsets inside one block (inches): Id | Level | Type | Description
    cols = [0.0, 0.42, 1.12, 2.42]
    seps = [0.33, 1.03, 2.32]  # vertical separators (header only, like the reference)
    block_w = 5.55
    gap = 0.12
    W = 2 * block_w + gap
    n = half
    cap_h, head_h, pad = 0.62, 0.30, 0.10
    H = cap_h + head_h + n * row_h + 2 * pad

    fig = plt.figure(figsize=(W + 0.2, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-0.1, W + 0.1)
    ax.set_ylim(H, 0)
    ax.axis("off")

    # caption: "Table 1:" normal, title bold, rest normal, placed by measured width
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()

    def run(x, y, txt, **kw):
        t = ax.text(x, y, txt, fontsize=fs + 1.5, va="top", **kw)
        bb = t.get_window_extent(renderer=r)
        return inv.transform((bb.x1, bb.y1))[0]

    x = run(0, 0.05, "Table 1: ")
    x = run(x, 0.05, "Benchmark Descriptions.", weight="bold")
    run(x, 0.05, " The 28 AnalogCoder-Pro circuit design tasks used in all of our experiments, "
        "with their types.")
    run(0, 0.30, "Difficulty is given in the Level column (8 Easy, 5 Medium, 15 Hard); "
        "descriptions are condensed from the upstream prompts.")

    y_top = cap_h
    y_head = y_top + head_h
    y_bot = y_head + n * row_h + pad
    ax.plot([0, W], [y_top, y_top], color="black", lw=1.6)
    ax.plot([0, W], [y_bot, y_bot], color="black", lw=1.6)
    ax.plot([0, W], [y_bot + 0.03, y_bot + 0.03], color="black", lw=0.6)  # double bottom rule

    for b, block in enumerate(blocks):
        x0 = b * (block_w + gap)
        # header
        for x, h in zip(cols, ["Id", "Level", "Type", "Circuit Description"]):
            ax.text(x0 + x + (0.08 if h == "Id" else 0), y_top + head_h / 2, h,
                    fontsize=fs, weight="bold", va="center")
        for s in seps:
            ax.plot([x0 + s, x0 + s], [y_top + 0.06, y_head - 0.06], color="black", lw=0.6)
        ax.plot([x0, x0 + block_w], [y_head, y_head], color="black", lw=0.8)
        # body; a thin rule where the level changes
        prev = None
        for i, r in enumerate(block):
            y = y_head + pad / 2 + (i + 0.5) * row_h
            if prev is not None and r["Level"] != prev:
                yl = y - row_h / 2
                ax.plot([x0, x0 + block_w], [yl, yl], color="black", lw=0.4, ls=(0, (2, 2)))
            prev = r["Level"]
            ax.text(x0 + cols[0] + 0.24, y, str(r["Id"]), fontsize=fs, va="center", ha="right")
            ax.text(x0 + cols[1], y, r["Level"], fontsize=fs, va="center")
            ax.text(x0 + cols[2], y, r["Type"], fontsize=fs, va="center")
            ax.text(x0 + cols[3], y, r["Circuit Description"], fontsize=fs, va="center")

    PNG_OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(PNG_OUT, dpi=300, facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--copy-to", type=Path, help="also copy the CSV and PNG into this folder")
    args = ap.parse_args()
    rows = load_rows()
    write_csv(rows)
    draw(rows)
    print(CSV_OUT)
    print(PNG_OUT)
    if args.copy_to:
        dest = args.copy_to.expanduser()
        for p in (CSV_OUT, PNG_OUT):
            shutil.copy2(p, dest / p.name)
            print(dest / p.name)


if __name__ == "__main__":
    main()
