"""Opt-in fixes for bugs in the pinned upstream checkers.

The pinned checkers under baselines/analogcoder_pro/upstream/problem_check stay
byte-identical; they are the benchmark every earlier run was scored with. A patch is
applied only to a run's own copy (work/problem_check) and recorded in its manifest.

filter-fallback: the four filter checkers (tasks 10-13) add their own input source
when no element name contains "vin", with
    circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)
`ac_value` is not an argument in PySpice 1.5, so this line raises ValueError every
time it runs and the answer fails whatever the circuit is. The patch keeps the
author's intent (DC 0 V, AC magnitude 1) in a form PySpice accepts.

filter-fallback-dc2v5: sensitivity variant. The same checkers set an existing "vin"
source to "dc 2.5 ac 1"; this variant uses that bias in the fallback too.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

FILTER_CHECKERS = ("LowPass", "HighPass", "BandPass", "BandStop")
BROKEN_FALLBACK = "circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)"

PATCHES = {
    "filter-fallback": {
        "files": FILTER_CHECKERS,
        "old": BROKEN_FALLBACK,
        "new": "circuit.V('in', 'Vin', circuit.gnd, 'dc 0 ac 1')",
    },
    "filter-fallback-dc2v5": {
        "files": FILTER_CHECKERS,
        "old": BROKEN_FALLBACK,
        "new": "circuit.V('in', 'Vin', circuit.gnd, 'dc 2.5 ac 1')",
    },
}


def apply_checker_patches(work_dir, names):
    """Patch work_dir/problem_check in place; returns provenance for the manifest."""
    provenance = []
    for name in names:
        patch = PATCHES[name]
        for checker in patch["files"]:
            path = Path(work_dir) / "problem_check" / f"{checker}.py"
            text = path.read_text()
            if text.count(patch["old"]) != 1:
                raise RuntimeError(f"{name}: expected exactly one broken line in {path}")
            before = hashlib.sha256(text.encode()).hexdigest()
            text = text.replace(patch["old"], patch["new"])
            path.write_text(text)
            provenance.append({"patch": name, "file": f"problem_check/{checker}.py", "sha256_before": before,
                               "sha256_after": hashlib.sha256(text.encode()).hexdigest()})
    return provenance
