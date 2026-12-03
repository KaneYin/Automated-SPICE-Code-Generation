"""Unit-name knowledge shared by the fixer, the linter, and failure classification.

The tables below are explicit and hand-written. Every replacement target is
checked against the unit names that the installed PySpice actually exports
(`valid_units`), so a table entry that PySpice does not support is dropped
rather than trusted. `is_unit_like` needs no PySpice import, so failure
classification can use it in any environment.
"""
from __future__ import annotations

from functools import lru_cache

# Wrong spelling or case of a real PySpice unit -> the real unit.
# Lower-case forms that match more than one PySpice unit (for example `u_mf`
# could be `u_MF` or `u_mF`, `u_ms` could be `u_ms`, `u_mS`, `u_Ms`, `u_MS`) are
# deliberately absent; the linter reports them instead.
CASE_FIXES = {
    "u_v": "u_V", "u_volt": "u_V", "u_Volt": "u_V", "u_kv": "u_kV",
    "u_a": "u_A", "u_ua": "u_uA", "u_na": "u_nA",
    "u_ohm": "u_Ohm", "u_Ohms": "u_Ohm", "u_ohms": "u_Ohm",
    "u_kohm": "u_kOhm", "u_Kohm": "u_kOhm", "u_kOhms": "u_kOhm", "u_kohms": "u_kOhm",
    "u_megohm": "u_MOhm", "u_Mohm": "u_MOhm",
    "u_kω": "u_kΩ",
    "u_f": "u_F", "u_pf": "u_pF", "u_nf": "u_nF", "u_uf": "u_uF",
    "u_h": "u_H", "u_uh": "u_uH", "u_nh": "u_nH",
    "u_hz": "u_Hz", "u_khz": "u_kHz", "u_ghz": "u_GHz",
    "u_w": "u_W",
    "u_Farad": "u_F", "u_farad": "u_F", "u_OHM": "u_Ohm", "u_kOHM": "u_kOhm",
}

# SPICE-style SI suffixes glued to a number (`10k`, `2.53u`), used by AF-SINUMBER.
# Upper-case `M` is absent on purpose: it is milli in SPICE but mega in everyday use.
SI_EXPONENT = {"k": "e3", "K": "e3", "meg": "e6", "Meg": "e6", "MEG": "e6", "G": "e9",
               "m": "e-3", "u": "e-6", "µ": "e-6", "n": "e-9", "p": "e-12", "f": "e-15"}
# The same prefixes as they appear inside PySpice unit names (u_kOhm, u_MOhm, u_uF).
SI_UNIT_PREFIX = {"k": "k", "K": "k", "meg": "M", "Meg": "M", "MEG": "M", "G": "G",
                  "m": "m", "u": "u", "µ": "u", "n": "n", "p": "p", "f": "f"}

# Bare names that are not PySpice units at all -> the intended unit.
# Bare names whose meaning is unclear are absent: `PF` (peta or pico?), `s` and
# `S` (second or siemens?), `m` (milli or metre?).
BARE_FIXES = {
    "volt": "u_V", "volts": "u_V", "Volt": "u_V", "V": "u_V",
    "mV": "u_mV", "kV": "u_kV",
    "amp": "u_A", "amps": "u_A", "A": "u_A", "mA": "u_mA", "uA": "u_uA", "nA": "u_nA",
    "ohm": "u_Ohm", "ohms": "u_Ohm", "Ohm": "u_Ohm",
    "kohm": "u_kOhm", "kOhm": "u_kOhm", "Kohm": "u_kOhm", "kOhms": "u_kOhm",
    "megohm": "u_MOhm", "MOhm": "u_MOhm", "Mohm": "u_MOhm",
    "KiloOhm": "u_kOhm", "MegaOhm": "u_MOhm", "GigaOhm": "u_GOhm", "TeraOhm": "u_TOhm",
    "Ω": "u_Ω", "kΩ": "u_kΩ", "MΩ": "u_MΩ",
    "F": "u_F", "farad": "u_F", "pf": "u_pF", "pF": "u_pF", "nf": "u_nF", "nF": "u_nF",
    "uf": "u_uF", "uF": "u_uF",
    "H": "u_H", "mH": "u_mH", "uH": "u_uH", "nH": "u_nH",
    "Hz": "u_Hz", "kHz": "u_kHz", "MHz": "u_MHz", "GHz": "u_GHz",
    "ms": "u_ms", "us": "u_us", "ns": "u_ns",
    "W": "u_W", "mW": "u_mW",
}

# Names the model has used for units whose intended meaning is unclear.
# Never rewritten; the linter reports them if they are undefined.
AMBIGUOUS_BARE = {"PF", "s", "S", "m", "M", "k", "K", "p", "n", "u"}


def is_unit_like(name: str) -> bool:
    """True for names that look like an attempted unit. No PySpice import."""
    return (name in CASE_FIXES or name in BARE_FIXES or name in AMBIGUOUS_BARE
            or (name.startswith("u_") and len(name) > 2))


@lru_cache(maxsize=1)
def valid_units() -> frozenset:
    """Unit shortcut names exported by the installed PySpice.Unit."""
    import PySpice.Unit as unit_module
    return frozenset(name for name in dir(unit_module) if name.startswith("u_"))


@lru_cache(maxsize=1)
def unit_fixes() -> dict:
    """The usable replacement table: targets PySpice exports, sources it does not."""
    valid = valid_units()
    table = {}
    for source, target in {**CASE_FIXES, **BARE_FIXES}.items():
        if target in valid and source not in valid:
            table[source] = target
    return table


def rejected_entries() -> dict:
    """Table entries dropped because PySpice does not support them (for tests/docs)."""
    valid = valid_units()
    return {source: target for source, target in {**CASE_FIXES, **BARE_FIXES}.items()
            if target not in valid or source in valid}


def case_insensitive_matches(name: str) -> list:
    """Real units whose lower-case form equals the name's lower-case form."""
    return sorted(unit for unit in valid_units() if unit.lower() == name.lower())
