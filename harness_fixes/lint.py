"""AST lint for generated PySpice code, run after auto-fix and before simulation.

Each finding has a stable rule ID, a line number, and a one-line message. All
current rules are error level: each describes code that would fail at run time.

- LINT-SYNTAX: the code does not parse (with a hint for Python keywords).
- LINT-DUP-ELEMENT: an element name defined twice (PySpice name = PREFIX + name).
- LINT-UNKNOWN-API: a method called on a Circuit that `Circuit` does not have.
- LINT-UNDEFINED-UNIT: an undefined unit-like name that AF-UNIT did not rewrite.
- LINT-SUBCIRCUIT: an X element whose subcircuit is never registered.
- LINT-MUL-UNIT: a bare unit shortcut multiplied with `*` (`u_V * 5`, or
  `5 * u_V` left after auto-fix); PySpice 1.5 raises TypeError for both.

Rules are conservative: when a fact cannot be resolved statically (a computed
element name, an unknown star import, a subcircuit built at run time), the rule
stays silent rather than guess.
"""
from __future__ import annotations

import ast
import builtins
from dataclasses import dataclass, asdict
from functools import lru_cache
import keyword
import re

from .autofix import known_star_import
from .units import BARE_FIXES, CASE_FIXES, AMBIGUOUS_BARE, case_insensitive_matches, unit_fixes, valid_units

RULES = ("LINT-SYNTAX", "LINT-DUP-ELEMENT", "LINT-UNKNOWN-API", "LINT-UNDEFINED-UNIT", "LINT-SUBCIRCUIT",
         "LINT-MUL-UNIT")
_KEYWORD_PARAM = re.compile(r"(?<![\w.])(" + "|".join(keyword.kwlist) + r")\s*=(?!=)")


@dataclass
class Finding:
    rule: str
    line: int
    message: str
    severity: str = "error"

    def to_dict(self):
        return asdict(self)

    def render(self):
        return f"[{self.rule}] line {self.line}: {self.message}"


@lru_cache(maxsize=1)
def element_prefixes() -> dict:
    """Circuit method name -> SPICE element prefix, introspected from PySpice.

    PySpice adds one method per element class under its class name, and for
    basic elements also under ALIAS and LONG_ALIAS (PySpice/Spice/__init__.py).
    The element's SPICE name is PREFIX + str(name) (Netlist.py, Element.name).
    """
    import PySpice.Spice as spice
    table = {}
    for cls in spice.spice_elements + spice.high_level_elements:
        names = [cls.__name__]
        if cls in spice.spice_elements:
            names += [getattr(cls, attr) for attr in ("ALIAS", "LONG_ALIAS") if hasattr(cls, attr)]
        for name in names:
            table[name] = cls.PREFIX
    return table


@lru_cache(maxsize=1)
def circuit_attributes() -> frozenset:
    from PySpice.Spice.Netlist import Circuit
    return frozenset(dir(Circuit))


def library_subcircuits(paths) -> dict:
    """{module name: {class name: subcircuit NAME}} from subcircuit library files."""
    from pathlib import Path
    libraries = {}
    for path in paths:
        path = Path(path)
        try:
            tree = ast.parse(path.read_text())
        except (OSError, SyntaxError):
            continue
        libraries[path.stem] = _subcircuit_classes(tree)
    return libraries


def _subcircuit_classes(tree) -> dict:
    """Classes in a module that assign a string NAME attribute."""
    classes = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for statement in node.body:
                if (isinstance(statement, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "NAME" for t in statement.targets)
                        and isinstance(statement.value, ast.Constant) and isinstance(statement.value.value, str)):
                    classes[node.name] = statement.value.value
    return classes


def _bound_names(tree) -> set:
    bound = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if alias.name != "*":
                    bound.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
    return bound


def _imports(tree):
    """(star-imported modules, {imported name: module})"""
    stars, names = [], {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                if alias.name == "*":
                    stars.append(node.module)
                else:
                    names[alias.asname or alias.name] = node.module
    return stars, names


def _circuit_variables(tree) -> set:
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            func = node.value.func
            called = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
            if called == "Circuit":
                names.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return names


def _circuit_call(node, circuits):
    """(method name, call) if node is `<circuit>.<method>(...)`."""
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name) and node.func.value.id in circuits):
        return node.func.attr
    return None


def _literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, int, float)):
        return str(node.value)
    return None


def lint(code: str, libraries: dict | None = None) -> list:
    """Return findings for the code, sorted by line."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [_syntax_finding(code, exc)]
    findings = []
    circuits = _circuit_variables(tree)
    findings += _duplicates(tree, circuits)
    findings += _unknown_api(tree, circuits)
    findings += _undefined_units(tree)
    findings += _subcircuits(tree, circuits, libraries or {})
    findings += _mul_units(tree)
    return sorted(findings, key=lambda f: (f.line, f.rule))


def _syntax_finding(code, exc):
    line = exc.lineno or 1
    text = code.splitlines()[line - 1] if 0 < line <= len(code.splitlines()) else (exc.text or "")
    match = _KEYWORD_PARAM.search(text)
    if match:
        word = match.group(1)
        message = (f"syntax error: `{word}` is a Python keyword and cannot be a parameter name; "
                   f"write it in upper case, for example {word.upper()}=...")
    else:
        message = f"syntax error: {exc.msg}"
    return Finding("LINT-SYNTAX", line, message)


def _duplicates(tree, circuits):
    """Top-level element definitions only; stop at the first detach/remove."""
    prefixes = element_prefixes()
    seen, findings = {}, []
    for statement in tree.body:
        if any(isinstance(n, ast.Attribute) and n.attr in ("detach", "_remove_element") for n in ast.walk(statement)):
            break
        call = statement.value if isinstance(statement, (ast.Expr, ast.Assign)) else None
        method = _circuit_call(call, circuits) if call is not None else None
        if method not in prefixes or not call.args:
            continue
        name = _literal(call.args[0])
        if name is None:
            continue
        spice_name = prefixes[method] + name
        key = (call.func.value.id, spice_name)  # names are per circuit
        if key in seen:
            findings.append(Finding("LINT-DUP-ELEMENT", statement.lineno,
                                    f"element {spice_name} is defined again (first defined at line {seen[key]}); "
                                    "define each element exactly once"))
        else:
            seen[key] = statement.lineno
    return findings


# Methods models invent to create or join nodes (seen in qwen3.5-9B output: connect,
# new_node, NODE, create_net, declare_node, ...). PySpice has no node objects to create.
_NODE_INVENTION = re.compile(r"^(connect|wire|join|n|node|net|new_?(node|net)|create_?(node|net)|declare_?node|add_?node|"
                             r"make_?node|nodal_?name|empty_?node|node_?create)$", re.IGNORECASE)
_REMOVAL = {"delete", "remove", "pop", "clear", "remove_element", "delete_element"}


def _api_hint(method, allowed):
    """A specific next step for a common invented method, or None."""
    if method in _REMOVAL:
        return "elements cannot be removed once created; define each element exactly once"
    if _NODE_INVENTION.match(method):
        return ("PySpice has no node objects to create or connect: a node is just a name string used in element "
                "calls, for example circuit.R('1', 'n1', 'n2', 1@u_kOhm)")
    matches = sorted(a for a in allowed if a.lower() == method.lower())
    if matches:
        return f"did you mean `{matches[0]}`?"
    return None


def _unknown_api(tree, circuits):
    allowed = circuit_attributes()
    findings = []
    for node in ast.walk(tree):
        method = _circuit_call(node, circuits)
        if method is not None and method not in allowed:
            hint = _api_hint(method, allowed)
            findings.append(Finding("LINT-UNKNOWN-API", node.lineno,
                                    f"`{node.func.value.id}.{method}(...)`: PySpice Circuit has no method `{method}`"
                                    + (f"; {hint}" if hint else "")))
    return findings


def _undefined_units(tree):
    stars, _ = _imports(tree)
    if any(not known_star_import(module) for module in stars):
        return []  # an unknown star import could define anything
    bound = _bound_names(tree)
    valid = valid_units()
    table = unit_fixes()
    findings, reported = [], set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)):
            continue
        name = node.id
        if name in bound or name in valid or hasattr(builtins, name) or (name, node.lineno) in reported:
            continue
        if name in table:
            hint = f"use the PySpice unit {table[name]}, for example 5@{table[name]}"
        elif name in AMBIGUOUS_BARE or name in BARE_FIXES or name in CASE_FIXES:
            matches = case_insensitive_matches("u_" + name if not name.startswith("u_") else name)
            hint = ("the intended unit is unclear" + (f"; candidates: {', '.join(matches)}" if matches else "")
                    + "; write a PySpice unit after @ or a plain number")
        elif name.startswith("u_"):
            matches = case_insensitive_matches(name)
            hint = (f"did you mean {' or '.join(matches)}?" if matches else "no PySpice unit has this name") \
                + " Units are used as 5@u_V or u_V(5)"
        else:
            continue
        reported.add((name, node.lineno))
        findings.append(Finding("LINT-UNDEFINED-UNIT", node.lineno, f"`{name}` is not defined; {hint}"))
    return findings


def _mul_units(tree):
    """`*` with a bare PySpice unit shortcut as either operand."""
    bound = _bound_names(tree)
    valid = valid_units()
    findings = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult)):
            continue
        for side in (node.left, node.right):
            if isinstance(side, ast.Name) and side.id in valid and side.id not in bound:
                findings.append(Finding("LINT-MUL-UNIT", node.lineno,
                                        f"`{side.id}` cannot be multiplied with *; write the value as 5@{side.id} "
                                        f"or {side.id}(5)"))
                break
    return findings


def _subcircuits(tree, circuits, libraries):
    prefixes = element_prefixes()
    x_methods = {name for name, prefix in prefixes.items() if prefix == "X"}
    stars, imported = _imports(tree)
    local_classes = _subcircuit_classes(tree)
    known = dict(local_classes)
    for module, classes in libraries.items():
        for cls, subcircuit_name in classes.items():
            if module in stars or imported.get(cls) == module:
                known.setdefault(cls, subcircuit_name)
    registered, uses = set(), []
    variables = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    variables[target.id] = node.value.func.id
    for node in ast.walk(tree):
        method = _circuit_call(node, circuits)
        if method in ("include", "lib", "raw_spice"):
            return []  # subcircuits may come from a SPICE file
        if method == "subcircuit":
            if not node.args:
                return []
            arg = node.args[0]
            cls = arg.func.id if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Name) else \
                variables.get(arg.id) if isinstance(arg, ast.Name) else None
            if cls not in known:
                return []  # cannot resolve what was registered; stay silent
            registered.add(known[cls].lower())
        elif method in x_methods and len(node.args) >= 2:
            subcircuit_name = _literal(node.args[1])
            if subcircuit_name is not None:
                uses.append((node.lineno, _literal(node.args[0]), subcircuit_name))
    findings = []
    for line, instance, subcircuit_name in uses:
        if subcircuit_name.lower() in registered:
            continue
        library_hint = next((f"; add `circuit.subcircuit({cls}())` (from {module} import *)"
                             for module, classes in libraries.items() for cls, name in classes.items()
                             if name.lower() == subcircuit_name.lower()), "")
        findings.append(Finding("LINT-SUBCIRCUIT", line,
                                f"X element {instance!s} uses subcircuit `{subcircuit_name}`, which is never registered "
                                f"with circuit.subcircuit(...){library_hint}"))
    return findings


def gate_message(findings) -> str:
    """Short feedback used when --lint gate skips simulation."""
    lines = ["The code was checked before simulation and was not simulated, because of these problems:"]
    lines += ["- " + finding.render() for finding in findings]
    lines.append("Fix these lines and rewrite the complete code.")
    return "\n".join(lines)
