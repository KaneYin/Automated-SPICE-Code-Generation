"""Checksum-guarded patch that adds the harness hook to the runtime copy.

Applied only when `--autofix` or `--lint` is enabled, and only to the copy in
the run's `work/` directory after the usage instrumentation. The pinned upstream
file is never modified. With both flags off the patch is not applied at all, so
the runtime copy is byte-identical to the unpatched one.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

PATCH_VERSION = "harness-hook-v1"
ANCHOR = '\n\nif __name__ == "__main__":\n    main()\n'
HOOK = '''

# --- harness_fixes hook: runtime copy only; see docs/AUTOFIX.md ---
from harness_fixes.runtime import wrap_extract as _harness_wrap_extract, wrap_run_code as _harness_wrap_run_code
extract_code = _harness_wrap_extract(extract_code)
run_code = _harness_wrap_run_code(run_code)
'''


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def patch_source(source: str, expected_sha256: str) -> tuple:
    """Insert the hook before the main guard. Refuses unknown source."""
    actual = sha256(source)
    if actual != expected_sha256:
        raise RuntimeError("Runtime run.py checksum does not match the instrumented copy; refusing harness patch")
    if source.count(ANCHOR) != 1 or not source.endswith(ANCHOR):
        raise RuntimeError("Expected exactly one main guard at the end of run.py")
    patched = source[:-len(ANCHOR)] + HOOK + ANCHOR
    compile(patched, "harness_patched_run.py", "exec")
    return patched, {"version": PATCH_VERSION, "source_sha256": actual, "runtime_sha256": sha256(patched)}


def patch_runtime(path, expected_sha256: str) -> dict:
    path = Path(path)
    patched, provenance = patch_source(path.read_text(), expected_sha256)
    path.write_text(patched)
    return provenance


def module_hashes() -> dict:
    """SHA-256 of the fixer, linter, and unit-table modules, for the manifest."""
    here = Path(__file__).resolve().parent
    return {name: hashlib.sha256((here / name).read_bytes()).hexdigest()
            for name in ("autofix.py", "lint.py", "units.py", "runtime.py", "patch.py")}
