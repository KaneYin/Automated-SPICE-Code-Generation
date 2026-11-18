"""In-process hook used by the patched runtime copy of the upstream runner.

The patch (see patch.py) rebinds two upstream functions:

- `extract_code(answer)`: after the upstream extraction, apply auto-fix and lint
  to the model's code, record the attempt, and return the code to execute.
- `run_code(file)`: when `--lint gate` found an error-level problem in the
  current generation, skip simulation and return the lint message as an
  execution error. Upstream then builds its usual feedback and spends one
  generation, exactly as for a failed run.

Without `configure(...)` both wrappers pass calls through unchanged.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .autofix import autofix as _autofix
from .lint import gate_message, lint as _lint

_STATE = {"autofix": "off", "lint": "off", "record_dir": None, "libraries": {}}
_GENERATIONS = []
_PENDING_GATE = None


def configure(autofix="off", lint="off", record_dir=None, libraries=None):
    global _PENDING_GATE
    if autofix not in ("off", "on") or lint not in ("off", "report", "gate"):
        raise ValueError(f"invalid harness modes autofix={autofix!r} lint={lint!r}")
    _STATE.update(autofix=autofix, lint=lint, record_dir=Path(record_dir) if record_dir else None,
                  libraries=libraries or {})
    _GENERATIONS.clear()
    _PENDING_GATE = None


def enabled():
    return _STATE["autofix"] != "off" or _STATE["lint"] != "off"


def generations():
    """Records of the generations evaluated so far in this worker, in order."""
    return list(_GENERATIONS)


def _persist(record):
    directory = _STATE["record_dir"]
    if directory is None:
        return
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"gen_{record['generation_index']}.json"
    temporary = path.with_name(path.name + f".{os.getpid()}.tmp")
    temporary.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def process(code, empty_code_error):
    """Auto-fix and lint one extracted candidate; returns (record, code to execute)."""
    global _PENDING_GATE
    record = {"generation_index": len(_GENERATIONS), "autofix_mode": _STATE["autofix"],
              "lint_mode": _STATE["lint"], "empty_code": bool(empty_code_error),
              "raw_code": code, "executed_code": code, "rewrites": [], "autofix_error": None,
              "lint_findings": [], "lint_gated": False}
    if not empty_code_error and code.strip():
        if _STATE["autofix"] == "on":
            result = _autofix(code)
            record.update(executed_code=result.code, rewrites=[r.to_dict() for r in result.rewrites],
                          autofix_error=result.error)
        if _STATE["lint"] != "off":
            findings = _lint(record["executed_code"], _STATE["libraries"])
            record["lint_findings"] = [f.to_dict() for f in findings]
            errors = [f for f in findings if f.severity == "error"]
            if _STATE["lint"] == "gate" and errors:
                _PENDING_GATE = gate_message(errors)
    _GENERATIONS.append(record)
    _persist(record)
    return record, record["executed_code"]


def wrap_extract(original):
    def extract_code(generated_content):
        empty_code_error, code = original(generated_content)
        if not enabled():
            return empty_code_error, code
        _, executed = process(code, empty_code_error)
        return empty_code_error, executed
    extract_code.__wrapped__ = original
    return extract_code


def wrap_run_code(original):
    def run_code(file):
        global _PENDING_GATE
        if _PENDING_GATE is not None:
            message, _PENDING_GATE = _PENDING_GATE, None
            if _GENERATIONS:
                _GENERATIONS[-1]["lint_gated"] = True
                _persist(_GENERATIONS[-1])
            # Same tuple shape as upstream run_code: execution error, no simulation error.
            return 1, 0, message, ""
        return original(file)
    run_code.__wrapped__ = original
    return run_code


def read_records(record_dir):
    """Load saved generation records from a run's harness/task_N/trial_M directory."""
    directory = Path(record_dir)
    if not directory.is_dir():
        return []
    records = [json.loads(p.read_text()) for p in directory.glob("gen_*.json")]
    return sorted(records, key=lambda r: r["generation_index"])
