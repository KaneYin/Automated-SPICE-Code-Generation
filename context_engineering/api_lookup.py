"""Harness-side lookup for repair feedback: grep and exact symbol match, no embeddings.

Given the checker feedback and the failing code, find the one piece of reference
text that explains the failure and format it as a short card for the repair state:

- CONTRACT: the exception was raised by a line that is not in the model's code
  but in the testbench the upstream harness appends (``problem_check/*.py``).
  The card is the grepped checker snippet that leads to the failing line.
- API: a PySpice API misuse in the model's own code (unknown keyword argument,
  unknown method, wrong argument count). The card is the introspected entry from
  ``pyspice_api_index.json`` plus the closest valid names (difflib).

Everything is deterministic and uses no model call. ``lookup`` returns None when
the gate is closed (nothing specific to retrieve), following the advice to
retrieve only when needed [Jain et al., ICSE 2025].
"""
from __future__ import annotations

import ast
from dataclasses import dataclass, field
import difflib
import functools
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
INDEX_PATH = HERE / "pyspice_api_index.json"
CHECKER_DIR = HERE.parent / "baselines" / "analogcoder_pro" / "upstream" / "problem_check"
VERSION = "api-lookup-v1"

MAX_SNIPPET_LINES = 16
SNIPPET_CONTEXT = 8

# Innermost-to-outermost frames are listed outermost first in a Python traceback.
_FRAME = re.compile(r'File "([^"]+)", line (\d+), in [^\n]*\n[ \t]+([^\n]+)')
# The generated file the upstream runner executes: p<task>_<trial>_<gen>[...].py
_GENERATED = re.compile(r"(?:^|/)p\d+_\d+_\d+[^/]*\.py$")
_EXCEPTION = re.compile(r"^(\w+(?:Error|Exception)): (.*)$", re.MULTILINE)
_UNKNOWN_KWARG = re.compile(r"ValueError: Unknown argument (\w+)=")
_TYPE_ERROR_CALL = re.compile(
    r"TypeError: (?:(\w+)\.)?(\w+)\(\) (takes .*|got an unexpected keyword argument '(\w+)'|missing .*)")
_ATTRIBUTE = re.compile(r"AttributeError: (?:'(\w+)' object has no attribute '(\w+)'|(\w+)(?:\. Did you mean.*)?$)",
                        re.MULTILINE)
_LINT_API = re.compile(r"\[LINT-UNKNOWN-API\] line (\d+): `(\w+)\.(\w+)\(\.\.\.\)`")
_ARGS_MISMATCH = "NameError: Number of args mismatch"
_IDENT = re.compile(r"[A-Za-z_]\w*")


@dataclass
class Card:
    kind: str                     # "CONTRACT" or "API"
    target: str                   # what was looked up (checker file:line, or a symbol)
    text: str                     # the card shown to the model
    error_class: str | None = None  # a corrected failure class, if the lookup implies one
    source: str = ""              # where the text came from
    suggestions: list = field(default_factory=list)

    def to_dict(self):
        return {"kind": self.kind, "target": self.target, "error_class": self.error_class,
                "source": self.source, "suggestions": self.suggestions, "chars": len(self.text)}


@functools.lru_cache(maxsize=1)
def task_types(problem_set=str(CHECKER_DIR.parent / "problem_set.tsv")):
    """{task id: checker type} from the upstream problem set (column `Type`)."""
    lines = Path(problem_set).read_text().splitlines()
    header = lines[0].split("\t")
    column = header.index("Type")
    return {int(row.split("\t")[0]): row.split("\t")[column] for row in lines[1:] if row.strip()}


@functools.lru_cache(maxsize=1)
def api_index():
    return json.loads(INDEX_PATH.read_text())


@functools.lru_cache(maxsize=4)
def checker_sources(directory=str(CHECKER_DIR)):
    return {path.name: path.read_text() for path in sorted(Path(directory).glob("*.py"))}


def generated_frames(feedback):
    """[(line number, source line)] for traceback frames inside the generated file, outermost first."""
    return [(int(line), source.strip()) for path, line, source in _FRAME.findall(feedback or "")
            if _GENERATED.search(path)]


def _norm(line):
    return re.sub(r"\s+", "", line.split("#")[0])


def _in_code(source_line, code):
    target = _norm(source_line)
    return bool(target) and any(_norm(line) == target for line in (code or "").splitlines())


# ---------------------------------------------------------------- contract lookup

def _checker_hit(source_line, sources, prefer=None):
    target = _norm(source_line)
    order = sorted(sources, key=lambda name: name != f"{prefer}.py")  # the task's own checker first
    for name in order:
        text = sources[name]
        for number, line in enumerate(text.splitlines(), 1):
            if target and _norm(line) == target:
                return name, number
    return None


def _snippet(text, hit, failing_line):
    """Lines leading to the failing checker line: a fixed window, widened to where its names are assigned."""
    lines = text.splitlines()
    start = max(1, hit - SNIPPET_CONTEXT)
    for name in set(_IDENT.findall(failing_line)):
        pattern = re.compile(rf"^\s*(?:for\s+)?{re.escape(name)}\s*(?:=|in\b)")
        for number in range(hit - 1, 0, -1):
            if pattern.match(lines[number - 1]):
                start = min(start, number)
                break
    start = max(start, hit - MAX_SNIPPET_LINES + 1)
    width = len(str(hit))
    body = []
    for number in range(start, hit + 1):
        marker = "   <-- raised the error" if number == hit else ""
        body.append(f"{number:>{width}} | {lines[number - 1]}{marker}")
    return "\n".join(body)


def contract_card(feedback, code, sources=None, prefer=None, version=1):
    """Grepped checker snippet for an error raised in appended checker code.

    version 2 also says when the checker line itself is invalid PySpice (it then
    fails whenever it runs), using the API card for that line, so the model does
    not copy it into its own code.
    """
    sources = sources if sources is not None else checker_sources()
    for _, source_line in reversed(generated_frames(feedback)):  # innermost generated frame first
        if _in_code(source_line, code):
            return None  # raised in the model's own code
        hit = _checker_hit(source_line, sources, prefer)
        if hit is None:
            continue
        name, number = hit
        exception = _EXCEPTION.findall(feedback or "")
        headline = f"{exception[-1][0]}: {exception[-1][1]}" if exception else "an exception"
        missing = re.search(r"NameError: name '(\w+)' is not defined", feedback or "")
        reads = ""
        earlier = "\n".join(sources[name].splitlines()[:number - 1])
        if (missing and missing.group(1) in _IDENT.findall(source_line)
                and not re.search(rf"^\s*{re.escape(missing.group(1))}\s*=", earlier, re.MULTILINE)):
            reads = (f" The checker reads the variable `{missing.group(1)}` from your code, so your code must define "
                     "it under exactly that name.")
        text = (f"LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness "
                f"appends after your code (problem_check/{name}), which raised {headline}. The checker lines leading "
                f"to it:\n{_snippet(sources[name], number, source_line)}\n"
                "Change your circuit so that this checker code finds what it expects; do not copy the checker code."
                + reads)
        if version >= 2:
            invalid = api_card(feedback, source_line)
            if invalid is not None:
                detail = "\n".join(invalid.text.replace("LOOKUP (PySpice API): ", "", 1).splitlines()[:2])
                text += ("\nThe marked checker line is itself not valid PySpice, so it fails every time it runs:\n"
                         f"{detail}\nDo not copy it. The only way past it is to make the condition above it true, "
                         "so the checker never runs that line.")
        return Card("CONTRACT", f"{name}:{number}", text, error_class="CHECKER_CONTRACT",
                    source=f"problem_check/{name}")
    return None


# ---------------------------------------------------------------- API lookup

def _element_signature(shortcut, entry):
    pins = ", ".join(entry["pins"]) if entry["pins"] else "nodes..."
    positional = ", ".join(entry["positional_parameters"])
    head = f"circuit.{shortcut}(name, {pins}{', ' + positional if positional else ''})"
    kwargs = entry["waveform_kwargs"] or entry["valid_kwargs"]
    return f"{head}  [{entry['class']}; keyword arguments: {', '.join(kwargs) if kwargs else 'none'}]"


def _calls(code):
    try:
        tree = ast.parse(code or "")
    except SyntaxError:
        return []
    return [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)]


def _kwarg_card(kwarg, code, index):
    elements = index["elements"]
    shortcut = None
    for call in _calls(code):
        if call.func.attr in elements and any(k.arg == kwarg for k in call.keywords):
            shortcut = call.func.attr
            break
    lines = []
    suggestions = []
    if shortcut is not None:
        entry = elements[shortcut]
        lines.append(f"`{kwarg}` is not an argument of circuit.{shortcut}. Its signature is:")
        lines.append("  " + _element_signature(shortcut, entry))
        suggestions = difflib.get_close_matches(kwarg, entry["valid_kwargs"], n=2, cutoff=0.5)
        prefix = entry["prefix"]
    else:
        lines.append(f"`{kwarg}` is not an argument of the element call that raised the error.")
        prefix = None
    # Elements with the same SPICE prefix that do accept a similar keyword (e.g. V -> SinusoidalVoltageSource).
    others = []
    for name, entry in sorted(elements.items()):
        if name == shortcut or (prefix and entry["prefix"] != prefix) or len(name) == 1:
            continue
        close = difflib.get_close_matches(kwarg, entry["valid_kwargs"], n=1, cutoff=0.6)
        if close:
            others.append((name, entry, close[0]))
    for name, entry, close in others[:2]:
        lines.append(f"`{close}` is accepted by:\n  " + _element_signature(name, entry))
        suggestions.append(f"{name}.{close}")
    if suggestions and shortcut is not None and difflib.get_close_matches(kwarg, elements[shortcut]["valid_kwargs"],
                                                                          n=1, cutoff=0.5):
        lines.append(f"Closest valid keyword for circuit.{shortcut}: {suggestions[0]}.")
    return Card("API", f"kwarg:{kwarg}" + (f"@{shortcut}" if shortcut else ""), "LOOKUP (PySpice API): "
                + "\n".join(lines), source="pyspice_api_index.json", suggestions=suggestions)


def _method_entry(owner, method, index):
    if owner in ("Circuit", "Netlist", "SubCircuit", "SubCircuitFactory") and method in index["netlist_methods"]:
        return f"circuit.{method}{index['netlist_methods'][method]['signature']}"
    if method in index["simulator_methods"]:
        return f"simulator.{method}{index['simulator_methods'][method]['signature']}"
    if method in index["netlist_methods"]:
        return f"circuit.{method}{index['netlist_methods'][method]['signature']}"
    return None


def _attribute_card(owner, attribute, index):
    simulator = owner is not None and "Simulator" in owner
    pool = index["simulator_attributes"] if simulator else index["circuit_attributes"]
    exact = [name for name in pool if name.lower() == attribute.lower()]
    # Short names (AC, G, IC) match almost anything by edit distance; only accept case-insensitive equality.
    close = list(exact or ([] if len(attribute) <= 3 else difflib.get_close_matches(attribute, pool, n=3, cutoff=0.6)))
    what = "simulator" if simulator else "circuit"
    lines = [f"PySpice {what} objects have no attribute `{attribute}`."]

    for name in close:
        if not simulator and name in index["elements"]:
            lines.append("  " + _element_signature(name, index["elements"][name]))
        else:
            signature = _method_entry("Circuit" if not simulator else owner, name, index)
            lines.append("  " + (signature or f"{what}.{name}"))
    if not close:
        # Acronyms of snake_case methods on either object: IC -> simulator.initial_condition.
        for other, names in (("simulator", index["simulator_attributes"]), ("circuit", index["circuit_attributes"])):
            for name in names:
                parts = [part for part in name.split("_") if part]
                if len(parts) > 1 and "".join(part[0] for part in parts) == attribute.lower():
                    signature = _method_entry("Circuit" if other == "circuit" else "Simulator", name, index)
                    lines.append(f"  did you mean {signature or other + '.' + name}? (on the {other} object)")
                    close.append(f"{other}.{name}")
    if not close:
        lines.append(f"No {what} attribute has a similar name; do not call `{attribute}`.")
    return Card("API", f"attribute:{attribute}", "LOOKUP (PySpice API): " + "\n".join(lines),
                source="pyspice_api_index.json", suggestions=close)


def _signature_card(owner, method, index):
    elements = index["elements"]
    by_class = {entry["class"]: (name, entry) for name, entry in elements.items() if len(name) > 1}
    if method == "__init__" and owner in by_class:
        name, entry = by_class[owner]
        text = "  " + _element_signature(name, entry)
    else:
        signature = _method_entry(owner, method, index)
        if signature is None:
            return None
        text = "  " + signature
    return Card("API", f"signature:{owner}.{method}", "LOOKUP (PySpice API): the call does not match the "
                f"signature:\n{text}", source="pyspice_api_index.json")


def _args_mismatch_card(feedback, code, index):
    frames = [f for f in generated_frames(feedback) if _in_code(f[1], code)]
    if not frames:
        return None
    source_line = frames[-1][1]
    try:
        tree = ast.parse(source_line.strip())
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in index["elements"]:
            name = node.func.attr
            return Card("API", f"args:{name}", "LOOKUP (PySpice API): wrong number of positional arguments for "
                        f"circuit.{name}. Its signature is:\n  " + _element_signature(name, index["elements"][name]),
                        source="pyspice_api_index.json")
    return None


def api_card(feedback, code, index=None):
    index = index or api_index()
    text = feedback or ""
    match = _UNKNOWN_KWARG.search(text)
    if match:
        return _kwarg_card(match.group(1), code, index)
    lint = _LINT_API.search(text)
    if lint:
        return _attribute_card("Circuit", lint.group(3), index)
    match = _TYPE_ERROR_CALL.search(text)
    if match:
        owner, method = match.group(1), match.group(2)
        card = _signature_card(owner, method, index)
        if card is not None:
            return card
    if _ARGS_MISMATCH in text:
        return _args_mismatch_card(feedback, code, index)
    for owner, attribute, bare in _ATTRIBUTE.findall(text):
        if attribute:
            return _attribute_card(owner, attribute, index)
        if bare and bare not in ("can",):
            return _attribute_card("Circuit", bare, index)
    return None


def lookup(feedback, code, sources=None, index=None, prefer=None, version=1):
    """The card for this failure, or None when the gate is closed.

    `prefer` is the task type (e.g. "LowPass"), so an identical line in several
    checkers is attributed to the task's own checker.
    """
    card = contract_card(feedback, code, sources, prefer, version)
    if card is not None:
        return card
    frames = generated_frames(feedback)
    if frames and not any(_in_code(source, code) for _, source in frames) and "[LINT-" not in (feedback or ""):
        return None  # raised outside the model's code in a place we cannot locate
    return api_card(feedback, code, index)
