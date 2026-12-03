"""Schematics and simulated responses of model-generated circuits (no model calls).

Reads VIZ/data/circuit_*.csv written by VIZ/simulate_circuits.py and draws four figures:

    circ1_regular_lowpass       a passing circuit: RC low-pass (task 10) and its frequency response
    circ2_bias_error_follower   wrong connection: source follower (task 3) before and after repair
    circ3_function_error_bandpass  simulates but wrong function: band-pass (task 12), failed vs passed
    circ4_errors_before_waveform   errors that stop before any waveform: shorted source, PySpice unit slip

schemdraw is not in the pinned project environment, so run in a throwaway one:
    VIZ_THEME=academic UV_CACHE_DIR=.cache/uv uv run --no-project --python 3.12 \\
        --with schemdraw==0.19 --with matplotlib==3.9.2 --with numpy python VIZ/make_circuit_figures.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402  (sets the Agg backend and the theme)
from common import INK, INK2, MUTED, GRID, OUT, DATA_OUT, plt  # noqa: E402

import schemdraw  # noqa: E402
import schemdraw.elements as elm  # noqa: E402

BAD = "#a50021"   # dark red: the faulty part
GOOD = "#1f3864"  # navy: the passing design
common.style()
schemdraw.config(fontsize=11, font="Times New Roman" if common.THEME == "academic" else "Arial", lw=1.3)


def load(name):
    with open(DATA_OUT / f"circuit_{name}.csv") as f:
        rows = list(csv.reader(f))
    return rows[0], np.array([[float(v) for v in r] for r in rows[1:]])


def axis_off(ax):
    ax.set_axis_off()
    ax.set_aspect("equal")


def caption(ax, text, color=INK):
    ax.set_title(text, loc="left", fontsize=12, color=color, fontweight="bold", pad=22)


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", OUT / f"{name}.png")


def ground_source(d, label, at, color=INK):
    """Voltage source from `at` down to ground."""
    d += elm.SourceV().down().reverse().at(at).label(label, loc="top", ofst=0.15).color(color)
    d += elm.Ground().color(color)


# ------------------------------------------------------------------ schematics
def draw_lowpass(ax, r="10 kΩ", c="10 nF"):
    with schemdraw.Drawing(canvas=ax, show=False) as d:
        d += (vin := elm.Dot().label("Vin", loc="top"))
        d += elm.Resistor().right().label(f"R1  {r}", loc="top")
        d += (out := elm.Dot().label("Vout", loc="top"))
        d += elm.Capacitor().down().label(f"C1\n{c}", loc="bottom", ofst=0.2)
        d += elm.Ground()
        ground_source(d, "AC 1 V", vin.center)


def draw_follower(ax, bad):
    col = BAD if bad else GOOD
    with schemdraw.Drawing(canvas=ax, show=False) as d:
        d += (m := elm.NFet().reverse().anchor("drain").at((0, 0))
              .label("M1\n(body tied\nto source)", loc="right", ofst=(0.1, 0.0), fontsize=9))
        # gate drive from the left
        d += elm.Line().left().at(m.gate).length(1.0)
        d += (g := elm.Dot().label("Vin", loc="top"))
        ground_source(d, "Vin\nswept", g.center)
        # source -> Vout -> load
        d += elm.Line().down().at(m.source).length(0.6)
        d += (out := elm.Dot().label("Vout", loc="left"))
        d += elm.Resistor().down().label("Rload 1 kΩ", loc="bottom", ofst=0.2)
        d += elm.Ground()
        if bad:
            # drain also wired to Vout; the Vdd source drives nothing
            d += elm.Line().up().at(m.drain).length(0.5).color(BAD)
            d += elm.Line().right().length(1.5).color(BAD)
            d += elm.Line().down().toy(out.center).color(BAD)
            d += elm.Line().left().tox(out.center).color(BAD)
            d += elm.Vdd().at((2.6, 0.9)).label("Vdd 5 V\n(drives nothing)", loc="right", ofst=0.1).color(BAD)
        else:
            d += elm.Line().up().at(m.drain).length(0.5).color(GOOD)
            d += elm.Vdd().label("Vdd 5 V", loc="right").color(GOOD)


def draw_bandpass(ax, bad):
    with schemdraw.Drawing(canvas=ax, show=False) as d:
        d += (vin := elm.Dot().label("Vin", loc="top"))
        if bad:
            d += elm.Capacitor().right().label("C1  25.4 nF", loc="top").color(BAD)
            d += elm.Resistor().right().label("R1  62 Ω", loc="top")
            d += (out := elm.Dot().label("Vout", loc="top"))
            d += elm.Inductor2().down().label("L1\n1 mH", loc="bottom", ofst=0.2).color(BAD)
            d += elm.Ground()
        else:
            d += elm.Resistor().right().label("R1  1 kΩ", loc="top")
            d += (out := elm.Dot().label("Vout", loc="top"))
            d += elm.Inductor2().down().label("L1\n10 mH", loc="bottom", ofst=0.2).color(GOOD)
            d += elm.Ground()
            d += elm.Line().right().at(out.center).length(2.3)
            d += elm.Capacitor().down().label("C1\n2.53 µF", loc="bottom", ofst=0.2).color(GOOD)
            d += elm.Ground()
        ground_source(d, "AC 1 V", vin.center)


def draw_shorted(ax):
    with schemdraw.Drawing(canvas=ax, show=False) as d:
        d += (vin := elm.Dot(open=True).label("Vin\n(nothing drives it)", loc="top").color(BAD))
        d += elm.Resistor().right().label("R1 10 kΩ", loc="top")
        d += (out := elm.Dot().label("Vout", loc="top"))
        d += elm.Resistor().down().label("R2\n10 kΩ", loc="bottom", ofst=0.2)
        d += elm.Ground()
        d += elm.Line().right().at(out.center).length(2.3)
        d += elm.Capacitor().down().label("C1\n10 pF", loc="bottom", ofst=0.2)
        d += elm.Ground()
        # V('gnd', 'GND', gnd, 0): node 'GND' is ground in ngspice, so both terminals are node 0
        d += (v := elm.SourceV().down().reverse().at((-3.2, -0.6))
              .label("Vgnd 0 V", loc="top", ofst=0.15).color(BAD))
        d += elm.Ground().color(BAD)
        d += elm.Line().up().at(v.start).length(0.5).color(BAD)
        d += elm.Line().right().length(0.9).color(BAD).label("node 'GND'", loc="top", fontsize=9)
        d += elm.Ground().color(BAD)


# ------------------------------------------------------------------ plots
def bode(ax):
    ax.set_xscale("log")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Gain |Vout/Vin| (dB)")
    ax.grid(True, color=GRID, lw=0.6)


def fig_regular():
    _, lp = load("lowpass_good")
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1, 1.3]})
    axis_off(a)
    draw_lowpass(a)
    caption(a, "(a) Generated RC low-pass (task 10, passed)")
    fc = 1 / (2 * np.pi * 10e3 * 10e-9)
    b.plot(lp[:, 0], lp[:, 1], color=GOOD, lw=2)
    b.axhline(-3, color=MUTED, lw=0.8, ls="--")
    b.axvline(fc, color=MUTED, lw=0.8, ls="--")
    b.annotate(f"−3 dB at $f_c = 1/(2\\pi RC)$ ≈ {fc/1e3:.2f} kHz", (fc, -3), (1.5, -30), fontsize=10, color=INK2,
               arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    b.text(2, -70, "passes low frequencies,\nattenuates high ones:\nthe checker accepts it", fontsize=10, color=INK2)
    bode(b)
    b.set_ylim(-125, 8)
    caption(b, "(b) Simulated frequency response (ngspice AC sweep)")
    fig.tight_layout()
    save(fig, "circ1_regular_lowpass")


def fig_follower():
    _, bad = load("follower_bad")
    _, good = load("follower_good")
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.4), gridspec_kw={"width_ratios": [1, 1, 1.2]})
    for ax, is_bad, title, color in ((axs[0], True, "(a) Gen. 0: drain on Vout (failed)", BAD),
                                     (axs[1], False, "(b) Gen. 2: drain on Vdd (passed)", GOOD)):
        axis_off(ax)
        draw_follower(ax, is_bad)
        caption(ax, title, color)
    c = axs[2]
    c.plot(good[:, 0], good[:, 1], color=GOOD, lw=2, label="Generation 2 (passed)")
    c.plot(bad[:, 0], bad[:, 1], color=BAD, lw=2, ls="--", label="Generation 0 (failed)")
    c.plot([0, 5], [0, 5], color=MUTED, lw=0.7, ls=":")
    c.text(3.3, 4.3, "Vout = Vin", color=MUTED, fontsize=9)
    c.annotate("follows Vin, about 1 V lower\n(gate-source drop)", (4, good[200, 1]), (0.3, 3.2), fontsize=10,
               color=GOOD, arrowprops=dict(arrowstyle="-", color=GOOD, lw=0.8))
    c.annotate("stuck at 0 V: no path from Vdd", (3, 0), (2.4, 0.25), fontsize=10, color=BAD)
    c.set_xlabel("Vin (V)")
    c.set_ylabel("Vout (V)")
    c.grid(True, color=GRID, lw=0.6)
    c.legend(frameon=False, loc="upper left", fontsize=9)
    c.set_xlim(0, 5); c.set_ylim(-0.2, 5)
    caption(c, "(c) Simulated DC transfer")
    fig.tight_layout()
    save(fig, "circ2_bias_error_follower")


def fig_bandpass():
    _, bad = load("bandpass_bad")
    _, good = load("bandpass_good")
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.9), gridspec_kw={"width_ratios": [1, 1, 1.25]})
    for ax, is_bad, title, color in ((axs[0], True, "(a) Trial 4: series C, shunt L (failed)", BAD),
                                     (axs[1], False, "(b) Trial 0: shunt L ∥ C tank (passed)", GOOD)):
        axis_off(ax)
        draw_bandpass(ax, is_bad)
        caption(ax, title, color)
    c = axs[2]
    c.plot(good[:, 0], good[:, 1], color=GOOD, lw=2, label="passed: peak at 1.0 kHz, falls on both sides")
    c.plot(bad[:, 0], bad[:, 1], color=BAD, lw=2, ls="--", label="failed: peak at 32 kHz, then stays at 0 dB")
    bode(c)
    c.set_ylim(-120, 38)
    c.legend(frameon=False, loc="upper left", fontsize=9)
    caption(c, "(c) Simulated frequency response")
    fig.tight_layout()
    save(fig, "circ3_function_error_bandpass")


def fig_before_waveform():
    with open(DATA_OUT / "circuit_lowpass_bad.csv") as f:
        rerun = [r[0] for r in list(csv.reader(f))[1:]]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.0), gridspec_kw={"width_ratios": [1.15, 1]})
    axis_off(a)
    draw_shorted(a)
    caption(a, "(a) Netlist error: low-pass, task 10 trial 1, generation 0", BAD)
    a.text(0.0, -0.08, "ngspice: \"Fatal error: instance vgnd is a shorted VSRC\" (run feedback); "
           f"rerun: \"{rerun[0] if rerun else 'failed'}\"", transform=a.transAxes, fontsize=9, color=INK2)
    b.set_axis_off()
    caption(b, "(b) Code slip: band-pass, task 12 trial 0, generation 0", BAD)
    code = [("17", "circuit.C('1', 'Vin', 'Vout', 2.53*u_uF)", "latent"),
            ("20", "circuit.L('1', 'Vout', circuit.gnd, 10*mH)", "mH"),
            ("23", "circuit.R('1', 'Vout', circuit.gnd, 1*kOhm)", "kOhm")]
    y = 0.86
    for ln, text, bad in code:
        b.text(0.0, y, f"{ln}  {text}", family="monospace", fontsize=10,
               color={"latent": MUTED, None: INK}.get(bad, BAD), transform=b.transAxes)
        y -= 0.1
    b.text(0.0, 0.5, "Lint gate (before simulation, no model call):", fontsize=10.5, color=INK, fontweight="bold",
           transform=b.transAxes)
    b.text(0.0, 0.38, "[LINT-UNDEFINED-UNIT] line 20: `mH` is not defined; use u_mH\n"
           "[LINT-UNDEFINED-UNIT] line 23: `kOhm` is not defined; use u_kOhm", family="monospace", fontsize=9,
           color=INK2, transform=b.transAxes, va="top")
    b.text(0.0, 0.2, "Line 17 would also fail: PySpice 1.5 raises TypeError for float * unit.\n"
           "Ruleset v1 (this run) missed it; v3 rewrites it to 2.53@u_uF before simulation (AF-MULUNIT).", fontsize=9.5, color=MUTED, transform=b.transAxes,
           va="top")
    b.text(0.0, 0.04, "The next generation wrote 10@u_mH, 1@u_kOhm, 2.53@u_uF, swapped R1 and C1\n"
           "(R1 in series, C1 to ground), and passed (Figure 6, panel b).", fontsize=10, color=GOOD, transform=b.transAxes, va="top")
    fig.tight_layout()
    save(fig, "circ4_errors_before_waveform")


if __name__ == "__main__":
    fig_regular()
    fig_follower()
    fig_bandpass()
    fig_before_waveform()
