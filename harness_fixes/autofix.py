"""Token-level auto-fix for mechanical PySpice/Python slips.

Works on the code string with `tokenize`, before execution, so it also handles
code that `ast` cannot parse (for example `is=1e-14`, a SyntaxError). Strings and
comments are never touched. Every rewrite is recorded with rule ID, line, and
column. Rules:

- AF-KWPARAM: a keyword argument whose name is a Python keyword (`is=`,
  `lambda=`) is written in upper case (`IS=`, `LAMBDA=`). Verified: PySpice 1.5
  passes upper-case model parameters to ngspice unchanged, and ngspice reads them
  case-insensitively (see docs/AUTOFIX.md).
- AF-UNIT: an undefined unit name used as the right operand of `@`, or called as
  `u_xxx(...)`, is replaced by the PySpice unit from the explicit table in
  `units.py`. A name that is defined or imported anywhere in the code is left
  alone, as is any name the table does not cover.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
import io
import keyword
import tokenize

from .units import unit_fixes

RULE_UNIT = "AF-UNIT"
RULE_KWPARAM = "AF-KWPARAM"
_SKIP = {tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.INDENT,
         tokenize.DEDENT, tokenize.ENCODING, tokenize.ENDMARKER}
_OPERAND_END = {")", "]", "}"}
_BINDING_KEYWORDS = {"def", "class", "import", "as", "for", "global", "nonlocal"}


@dataclass
class Rewrite:
    rule: str
    line: int
    col: int
    before: str
    after: str

    def to_dict(self):
        return asdict(self)


@dataclass
class FixResult:
    code: str
    rewrites: list = field(default_factory=list)
    error: str | None = None  # set when the code cannot be tokenized

    @property
    def changed(self):
        return bool(self.rewrites)


def _tokens(code):
    return list(tokenize.generate_tokens(io.StringIO(code).readline))


def _bound_names(tokens):
    """Names that the code defines or imports anywhere (conservative, token-based).

    Any NAME directly followed by `=` counts, including keyword-argument names;
    over-counting only prevents rewrites, it never causes one.
    """
    significant = [t for t in tokens if t.type not in _SKIP]
    bound = set()
    for index, token in enumerate(significant):
        if token.type != tokenize.NAME:
            continue
        following = significant[index + 1] if index + 1 < len(significant) else None
        previous = significant[index - 1] if index > 0 else None
        if following is not None and following.type == tokenize.OP and following.string in ("=", ":="):
            bound.add(token.string)
        elif previous is not None and previous.type == tokenize.NAME and previous.string in _BINDING_KEYWORDS:
            bound.add(token.string)
        elif previous is not None and previous.type == tokenize.OP and previous.string == "," and _in_import(significant, index):
            bound.add(token.string)
        elif following is not None and following.type == tokenize.OP and following.string == "," and _in_for_target(significant, index):
            bound.add(token.string)
    return bound


def _in_import(significant, index):
    """True when the token at index is in the name list of an import statement."""
    line = significant[index].start[0]
    for token in reversed(significant[:index]):
        if token.start[0] != line:
            return False
        if token.type == tokenize.NAME and token.string == "import":
            return True
    return False


def _in_for_target(significant, index):
    line = significant[index].start[0]
    for token in reversed(significant[:index]):
        if token.start[0] != line:
            return False
        if token.type == tokenize.NAME and token.string == "for":
            return True
        if token.type == tokenize.NAME and token.string == "in":
            return False
    return False


def _star_imports(tokens):
    """Modules star-imported by the code (`from X import *`)."""
    significant = [t for t in tokens if t.type not in _SKIP]
    modules = []
    for index, token in enumerate(significant):
        if token.type == tokenize.NAME and token.string == "from":
            parts, cursor = [], index + 1
            while cursor < len(significant) and not (significant[cursor].type == tokenize.NAME and significant[cursor].string == "import"):
                parts.append(significant[cursor].string)
                cursor += 1
            if cursor + 1 < len(significant) and significant[cursor + 1].string == "*":
                modules.append("".join(parts))
    return modules


def known_star_import(module):
    """Star imports that cannot define unit-like names such as `volt` or `pF`."""
    return module == "opamp" or module.startswith("PySpice")


def autofix(code: str) -> FixResult:
    """Apply AF-KWPARAM and AF-UNIT. Returns the possibly rewritten code."""
    try:
        tokens = _tokens(code)
    except (tokenize.TokenError, IndentationError, SyntaxError) as exc:
        return FixResult(code, [], f"tokenize failed: {exc}")
    table = unit_fixes()
    bound = _bound_names(tokens)
    unknown_star = any(not known_star_import(m) for m in _star_imports(tokens))
    significant = [t for t in tokens if t.type not in _SKIP]
    stack = []  # 'call', 'paren', 'bracket', 'brace'
    rewrites = []
    for index, token in enumerate(significant):
        previous = significant[index - 1] if index > 0 else None
        following = significant[index + 1] if index + 1 < len(significant) else None
        if token.type == tokenize.OP:
            if token.string == "(":
                is_call = previous is not None and (
                    (previous.type == tokenize.NAME and not keyword.iskeyword(previous.string))
                    or (previous.type == tokenize.OP and previous.string in _OPERAND_END)
                    or previous.type == tokenize.STRING)
                stack.append("call" if is_call else "paren")
            elif token.string == "[":
                stack.append("bracket")
            elif token.string == "{":
                stack.append("brace")
            elif token.string in (")", "]", "}") and stack:
                stack.pop()
            continue
        if token.type != tokenize.NAME:
            continue
        # AF-KWPARAM: `f(..., is=1e-14)`
        if (keyword.iskeyword(token.string) and stack and stack[-1] == "call"
                and previous is not None and previous.type == tokenize.OP and previous.string in ("(", ",")
                and following is not None and following.type == tokenize.OP and following.string == "="):
            rewrites.append(Rewrite(RULE_KWPARAM, token.start[0], token.start[1], token.string, token.string.upper()))
            continue
        # AF-UNIT: `5@volt` or `u_kohm(5)`
        if token.string not in table or token.string in bound or unknown_star:
            continue
        if previous is not None and previous.type == tokenize.OP and previous.string == ".":
            continue  # attribute access, not a bare name
        after_at = (previous is not None and previous.type == tokenize.OP and previous.string == "@"
                    and _is_binary_at(significant, index - 1))
        called = (token.string.startswith("u_") and following is not None
                  and following.type == tokenize.OP and following.string == "(")
        trailing_attribute = following is not None and following.type == tokenize.OP and following.string == "."
        if (after_at and not trailing_attribute) or called:
            rewrites.append(Rewrite(RULE_UNIT, token.start[0], token.start[1], token.string, table[token.string]))
    if not rewrites:
        return FixResult(code, [])
    return FixResult(_apply(code, rewrites), rewrites)


def _is_binary_at(significant, at_index):
    """`@` is the matrix-multiply operator here, not a decorator."""
    if at_index == 0:
        return False
    before = significant[at_index - 1]
    if before.start[0] != significant[at_index].start[0]:
        return False  # `@` starts a line: decorator
    return before.type in (tokenize.NAME, tokenize.NUMBER, tokenize.STRING) or (
        before.type == tokenize.OP and before.string in _OPERAND_END)


def _apply(code, rewrites):
    lines = code.splitlines(keepends=True)
    for rewrite in sorted(rewrites, key=lambda r: (r.line, r.col), reverse=True):
        line = lines[rewrite.line - 1]
        assert line[rewrite.col:rewrite.col + len(rewrite.before)] == rewrite.before
        lines[rewrite.line - 1] = line[:rewrite.col] + rewrite.after + line[rewrite.col + len(rewrite.before):]
    return "".join(lines)
