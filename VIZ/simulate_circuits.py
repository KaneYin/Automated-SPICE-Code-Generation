"""Re-simulate a few model-generated circuits for the circuit figures (no model calls).

Each circuit is rebuilt in PySpice with the element values of a saved generation
(source file named above each builder) and simulated with ngspice. Results go to
VIZ/data/circuit_*.csv; VIZ/make_circuit_figures.py draws schematics and plots.

Run with the project interpreter (needs PySpice and ngspice):
    .venv/bin/python VIZ/simulate_circuits.py
"""
from __future__ import annotations

import csv
import io
import logging
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import numpy as np

# Same lookup as the launcher (run_local.py): Homebrew's shared ngspice library.
for _lib in (os.environ.get("NGSPICE_LIBRARY_PATH", ""), "/opt/homebrew/opt/libngspice/lib/libngspice.dylib",
             "/opt/homebrew/lib/libngspice.dylib", "/usr/local/lib/libngspice.dylib"):
    if _lib and os.path.exists(_lib):
        os.environ["NGSPICE_LIBRARY_PATH"] = _lib
        break
from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import u_Ohm, u_kOhm, u_H, u_mH, u_F, u_nF, u_uF, u_V, u_Hz, u_GHz

logging.getLogger("PySpice").setLevel(logging.CRITICAL)
DATA = Path(__file__).resolve().parent / "data"
QWEN = "runs/analogcoder_pro/api-{mode}-all-x5-{shard}-af-gate-qwen35-9b-deepinfra-20261119-0148/work/qwen-qwen3.5-9b"
SOURCES = {
    "follower_bad": QWEN.format(mode="structured_ledger", shard="s2") + "/p3/2/p3_2_0_netlist.sp",
    "follower_good": QWEN.format(mode="structured_ledger", shard="s2") + "/p3/2/p3_2_2_netlist.sp",
    "lowpass_bad": QWEN.format(mode="structured_state", shard="s0") + "/p10/1/p10_1_0.py",
    "lowpass_good": QWEN.format(mode="structured_state", shard="s0") + "/p10/0/p10_0_1_success.py",
    "bandpass_bad": QWEN.format(mode="structured_ledger", shard="s2") + "/p12/4/p12_4_0.py",
    "bandpass_good": QWEN.format(mode="structured_ledger", shard="s2") + "/p12/0/p12_0_1_success.py",
}


def write(name, header, rows):
    with open(DATA / f"circuit_{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def nmos(circuit):
    circuit.model("nmos_model", "nmos", level=1, kp=1e-4, vto=0.5)


# Task 3 (source follower), trial 2, generation 0: drain, source and bulk all on Vout.
def follower_bad():
    c = Circuit("follower gen 0")
    nmos(c)
    c.V("dd", "Vdd", c.gnd, 5.0 @ u_V)
    c.V("in", "Vin", c.gnd, 2.5 @ u_V)
    c.R("load", "Vout", c.gnd, 1 @ u_kOhm)
    c.MOSFET("1", "Vout", "Vin", "Vout", "Vout", model="nmos_model", l=1e-6, w=2e-5)
    return c


# Same trial, generation 2 (passed): drain moved to Vdd, W = 100 um, bias 2.0 V.
def follower_good():
    c = Circuit("follower gen 2")
    nmos(c)
    c.V("dd", "Vdd", c.gnd, 5.0 @ u_V)
    c.V("in", "Vin", c.gnd, 2.0 @ u_V)
    c.R("load", "Vout", c.gnd, 1 @ u_kOhm)
    c.MOSFET("1", "Vdd", "Vin", "Vout", "Vout", model="nmos_model", l=1e-6, w=1e-4)
    return c


def dc_sweep(c):
    a = c.simulator().dc(Vin=slice(0, 5, 0.02))
    return np.array(a.sweep), np.array(a["Vout"])


def ac(c, node="Vout"):
    a = c.simulator().ac(start_frequency=1 @ u_Hz, stop_frequency=1 @ u_GHz, number_of_points=200,
                         variation="dec")
    return np.array(a.frequency), 20 * np.log10(np.abs(np.array(a[node])) + 1e-30)


def with_ac_source(c):
    c.V("in", "Vin", c.gnd, "dc 0 ac 1")
    return c


# Task 10 (low-pass), trial 0, generation 1 (passed): series R, shunt C.
def lowpass_good():
    c = Circuit("low-pass passed")
    c.R("1", "Vin", "Vout", 10 @ u_kOhm)
    c.C("1", "Vout", c.gnd, 10 @ u_nF)
    return with_ac_source(c)


# Task 10, trial 1, generation 0: a 0 V source from node GND to ground (ngspice reads
# "gnd" as ground, so both ends are node 0) and no source driving Vin.
def lowpass_bad():
    c = Circuit("low-pass gen 0")
    c.V("gnd", "GND", c.gnd, 0.0)
    c.R("R1", "Vin", "Vout", 10 @ u_kOhm)
    c.R("R2", "Vout", c.gnd, 10 @ u_kOhm)
    c.C("C1", "Vout", c.gnd, 10e-12)
    return c


# Task 12 (band-pass), trial 4, generation 0 (function check failed): series C and R, shunt L.
def bandpass_bad():
    c = Circuit("band-pass gen 0")
    c.C("1", "N1", "Vin", 25.4e-9)
    c.R("1", "Vout", "N1", 62)
    c.L("1", "Vout", c.gnd, 1e-3)
    return with_ac_source(c)


# Task 12, trial 0, generation 1 (passed): series R, shunt L parallel to shunt C.
def bandpass_good():
    c = Circuit("band-pass passed")
    c.R("1", "Vin", "Vout", 1 @ u_kOhm)
    c.L("1", "Vout", c.gnd, 10 @ u_mH)
    c.C("1", "Vout", c.gnd, 2.53 @ u_uF)
    return with_ac_source(c)


def main():
    for name, build in (("follower_bad", follower_bad), ("follower_good", follower_good)):
        c = build()
        op = c.simulator().operating_point()
        vout = float(op["Vout"][0])
        x, y = dc_sweep(build())
        write(name, ["vin", "vout"], zip(x.round(4), y.round(6)))
        print(f"{name}: operating point Vout = {vout:.4f} V; DC sweep Vout(5 V) = {y[-1]:.3f} V  [{SOURCES[name]}]")
    for name, build in (("lowpass_good", lowpass_good), ("bandpass_bad", bandpass_bad), ("bandpass_good", bandpass_good)):
        f, g = ac(build())
        write(name, ["freq_hz", "gain_db"], zip(f, g.round(4)))
        peak = f[np.argmax(g)]
        print(f"{name}: max gain {g.max():.2f} dB at {peak:.4g} Hz; gain at 1 Hz {g[0]:.1f} dB, at 1 GHz {g[-1]:.1f} dB"
              f"  [{SOURCES[name]}]")
    # The failing low-pass: capture what ngspice reports.
    buf = io.StringIO()
    try:
        with redirect_stdout(buf), redirect_stderr(buf):
            lowpass_bad().simulator().operating_point()
        message = "no error"
    except Exception as exc:  # noqa: BLE001 - we record whatever ngspice raised
        message = str(exc)
    lines = [ln for ln in (message + "\n" + buf.getvalue()).splitlines()
             if "shorted" in ln.lower() or "fatal" in ln.lower() or "failed" in ln.lower()]
    write("lowpass_bad", ["ngspice_message"], [[ln.strip()] for ln in lines] or [[message.strip()]])
    print("lowpass_bad:", lines or message, f" [{SOURCES['lowpass_bad']}]")
    print("netlist of the failing low-pass:\n" + str(lowpass_bad()))


if __name__ == "__main__":
    main()
