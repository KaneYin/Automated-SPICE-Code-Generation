#!/usr/bin/env python3
"""Introspect the installed PySpice and write a JSON API index for api_lookup.py.

Run with the project venv (PySpice 1.5):
    .venv/bin/python context_engineering/build_api_index.py

The index is a pure data table, so the harness can look up API facts without
importing PySpice. Nothing here is hand-written except the list of Netlist and
simulator methods worth indexing; every name, signature and parameter list is
read from the installed package.
"""
from __future__ import annotations

import inspect
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "pyspice_api_index.json"

# Public methods a generated testbench actually calls. Signatures are introspected.
NETLIST_METHODS = ("model", "subcircuit", "include", "lib", "parameter", "raw_spice", "simulator",
                   "element", "node", "nodes", "elements", "str", "copy_to")
SIMULATOR_METHODS = ("operating_point", "dc", "ac", "transient", "dc_sensitivity", "ac_sensitivity",
                     "noise", "tf", "distortion", "polezero", "initial_condition", "node_set",
                     "options", "save", "save_currents", "measure", "temperature", "nominal_temperature")


def _doc_line(obj):
    doc = inspect.getdoc(obj) or ""
    for line in doc.splitlines():
        line = line.strip()
        if line:
            return line[:200]
    return ""


def _signature(obj, drop_self=True):
    try:
        signature = inspect.signature(obj)
    except (TypeError, ValueError):
        return None
    parameters = list(signature.parameters.values())
    if drop_self and parameters and parameters[0].name == "self":
        parameters = parameters[1:]
    return str(signature.replace(parameters=parameters))


def _element_entry(cls):
    """Pins and accepted parameters of one element class, as PySpice checks them."""
    pins = []
    for attribute in ("_pins_", "PINS"):
        value = getattr(cls, attribute, None)
        if value:
            pins = [p if isinstance(p, str) else getattr(p, "name", str(p)) for p in value]
            break
    if not pins and getattr(cls, "_number_of_pins_", None):
        pins = [f"node{i + 1}" for i in range(cls._number_of_pins_)]
    positional = list(getattr(cls, "_positional_parameters", {}) or [])
    optional = list(getattr(cls, "_optional_parameters", {}) or [])
    spice_aliases = sorted(getattr(cls, "_spice_to_parameters", {}) or {})
    # High-level sources (SinusoidalVoltageSource, PulseVoltageSource, ...) take their
    # waveform arguments through a mixin __init__ rather than parameter descriptors.
    mixin_kwargs = []
    for base in cls.__mro__[1:]:
        if base.__name__.endswith("Mixin") and "__init__" in base.__dict__:
            for name, parameter in inspect.signature(base.__init__).parameters.items():
                if name != "self" and parameter.kind in (parameter.POSITIONAL_OR_KEYWORD, parameter.KEYWORD_ONLY):
                    default = parameter.default
                    mixin_kwargs.append(name if default is inspect._empty else f"{name}={default!r}")
    valid_kwargs = sorted(set(positional) | set(optional) | set(spice_aliases)
                          | {k.split("=")[0] for k in mixin_kwargs} | set(getattr(cls, "VALID_KWARGS", ()) or ()))
    return {
        "class": cls.__name__,
        "module": cls.__module__.rsplit(".", 1)[-1],
        "prefix": getattr(cls, "PREFIX", None),
        "pins": pins,
        "positional_parameters": positional,
        "optional_parameters": optional,
        "spice_aliases": spice_aliases,
        "waveform_kwargs": mixin_kwargs,
        "valid_kwargs": valid_kwargs,
        "doc": _doc_line(cls),
    }


def build():
    import PySpice
    from PySpice.Spice.Netlist import Circuit, Netlist
    from PySpice.Spice.NgSpice.Simulation import NgSpiceSharedCircuitSimulator
    from PySpice.Spice.Simulation import CircuitSimulator

    elements = {}
    for name in dir(Circuit):
        if name.startswith("_"):
            continue
        function = getattr(Circuit, name)
        closure = getattr(function, "__closure__", None)
        if not closure:
            continue
        cls = next((c.cell_contents for c in closure if inspect.isclass(c.cell_contents)), None)
        if cls is None:
            continue
        elements[name] = _element_entry(cls)

    def methods(owner, names):
        table = {}
        for name in names:
            obj = getattr(owner, name, None)
            if obj is None or not callable(obj):
                continue
            table[name] = {"signature": _signature(obj), "doc": _doc_line(obj)}
        return table

    from PySpice.Spice.Simulation import CircuitSimulation

    simulator_owner = NgSpiceSharedCircuitSimulator
    simulator_methods = methods(simulator_owner, SIMULATOR_METHODS)
    for name in SIMULATOR_METHODS:
        # CircuitSimulator wraps each analysis as (*args, **kwargs); the real
        # parameter list lives on CircuitSimulation.
        entry = simulator_methods.get(name)
        real = methods(CircuitSimulation, [name]).get(name)
        if real and (entry is None or entry["signature"] == "(*args, **kwargs)"):
            simulator_methods[name] = {"signature": real["signature"], "doc": (entry or real)["doc"] or real["doc"]}
    simulator_methods["__init__"] = {"signature": _signature(CircuitSimulation.__init__),
                                     "doc": "circuit.simulator(temperature=25, nominal_temperature=25) creates it"}
    all_simulator = sorted(n for n in dir(simulator_owner) if not n.startswith("_"))
    all_netlist = sorted(n for n in dir(Circuit) if not n.startswith("_"))
    return {
        "pyspice_version": PySpice.__version__,
        "elements": elements,
        "netlist_methods": methods(Circuit, NETLIST_METHODS),
        "simulator_methods": simulator_methods,
        "circuit_attributes": all_netlist,
        "simulator_attributes": all_simulator,
    }


def main():
    index = build()
    OUT.write_text(json.dumps(index, indent=1, sort_keys=True) + "\n")
    print(f"wrote {OUT} ({len(index['elements'])} element shortcuts, "
          f"{len(index['netlist_methods'])} netlist methods, {len(index['simulator_methods'])} simulator methods)")


if __name__ == "__main__":
    main()
