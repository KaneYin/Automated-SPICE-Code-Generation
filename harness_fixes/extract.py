"""Replica of the pinned upstream `extract_code` (PySpice branch) for offline use.

The upstream runner cannot be imported (it parses command-line arguments at
import), so the replay script uses this copy. A test checks that it returns
exactly what the upstream function returns.
"""
from __future__ import annotations

import re

_BLOCK = re.compile(r"```.*?\n(.*?)```", re.DOTALL)


def upstream_extract(generated_content: str) -> tuple:
    """(empty_code_error, code) exactly as upstream run.py `extract_code` returns."""
    matches = list(_BLOCK.finditer(generated_content))
    if not matches:
        return 1, ""
    code = matches[-1].group(1)
    code = "\n".join(line for line in code.split("\n") if len(line.strip()) > 0)
    if "from PySpice.Spice.Netlist import Circuit" not in code:
        code = "from PySpice.Spice.Netlist import Circuit\n" + code
    if "from PySpice.Unit import *" not in code:
        code = "from PySpice.Unit import *\n" + code
    new_code = ""
    for line in code.split("\n"):
        new_code += line + "\n"
        if "circuit.simulator()" in line:
            break
    return 0, new_code
