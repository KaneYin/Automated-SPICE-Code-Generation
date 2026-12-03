"""Zero-token auto-fix and lint layer for the AnalogCoder-Pro harness.

Standard library only, except that PySpice is imported to introspect valid unit
names, element prefixes, and Circuit methods. See docs/AUTOFIX.md.
"""
RULESET_VERSION = "harness-fixes-v2"  # v2 (2026-12-03): AF-MULUNIT, AF-SINUMBER, LINT-MUL-UNIT
