# Zero-token auto-fix and lint layer

Status on 2026-11-17: implemented and validated offline, plus one small live
comparison (Runs 013–018 in the [experiment log](../EXPERIMENT_LOG.md#auto-fix-and-lint-comparison-runs-013018):
tasks 7, 14, 24, one trial). There, auto-fix turned task 14's identical first answer
from a failure into a pass at generation 0 in all three auto-fix runs; pass-rate
effects beyond that are not established.

With the local model `qwen3.5:9b`, many failures come from mechanical
PySpice/Python slips rather than circuit design (see the failure analysis in the
project notes): undefined unit names (`pF`, `volt`), Python keywords used as
SPICE parameters (`is=1e-14`), duplicate element names, calls to methods
`Circuit` does not have (`connect`), and an opamp instance whose subcircuit was
never registered. This layer catches them before simulation, with no model
call.

**It changes what is measured.** A run with `--autofix on` or `--lint gate` is a
separate experimental condition and never the baseline. Passes on rewritten code
are reported separately as "pass after auto-fix".

Code: [`harness_fixes/`](../harness_fixes/). Launcher flags in
[`run_local.py`](../baselines/analogcoder_pro/run_local.py). Tests in
[`tests/test_harness_fixes.py`](../tests/test_harness_fixes.py).

## Flags

| Flag | Values | Default | Effect |
| --- | --- | --- | --- |
| `--autofix` | `off`, `on` | `off` | Rewrite unit names and keyword parameters in the extracted code before it runs |
| `--lint` | `off`, `report`, `gate` | `off` | `report`: record findings, flow unchanged. `gate`: on any error-level finding, skip simulation and return the findings as feedback; this spends one generation, like a failed simulation |

Example commands (a new output directory each time):

```sh
# Auto-fix only, lint findings recorded but not acted on
.venv/bin/python baselines/analogcoder_pro/run_local.py \
  --model qwen3.5:9b --tasks all --trials 1 --max-generations 3 \
  --temperature 0.5 --seed 42 --context 16384 --max-tokens 4096 \
  --autofix on --lint report --out runs/analogcoder_pro/autofix-report-$(date +%Y%m%d-%H%M%S)

# Auto-fix plus lint gate, with the structured repair context
.venv/bin/python baselines/analogcoder_pro/run_local.py \
  --model qwen3.5:9b --tasks all --trials 1 --max-generations 3 \
  --temperature 0.5 --seed 42 --context 16384 --max-tokens 4096 \
  --autofix on --lint gate --context-mode structured_ledger \
  --out runs/analogcoder_pro/autofix-gate-ledger-$(date +%Y%m%d-%H%M%S)
```

## How it hooks into the harness

The pinned upstream files are not modified; all 77 hashes still match. When a
flag is on, the launcher adds a short hook to the **runtime copy** of
`run.py` in the run's `work/` directory, after the existing usage
instrumentation ([`harness_fixes/patch.py`](../harness_fixes/patch.py)). The
patch refuses to apply unless the copy's SHA-256 equals the instrumented copy's
recorded hash, and it requires exactly one main guard at the end of the file.
The hook rebinds two upstream functions:

- `extract_code(answer)`: after upstream extraction, auto-fix and lint the code,
  record the attempt, and return the code to execute
  ([`runtime.py`](../harness_fixes/runtime.py)).
- `run_code(file)`: in gate mode with an error-level finding, return the lint
  message as an execution error without simulating. Upstream then writes its
  usual execution-error feedback around the message.

**With both flags off nothing is patched.** The runtime copy, requests, executed
code, and result rows are byte-identical to the previous behavior. A test runs
the real worker with flags absent and with flags explicitly `off` and compares
the runtime `run.py`, every request payload, and every generated file
(`DefaultOffEndToEndTests`). The only off-state difference is that the manifest's
`config` lists `"autofix": "off"` and `"lint": "off"`, as it already does for
`context_mode`.

## Rules

### Auto-fix (token level)

Auto-fix works on the extracted code with `tokenize`, so it also handles code
that `ast` cannot parse. Strings and comments are never touched. Every rewrite
records rule ID, line, column, before, and after.

**AF-UNIT: kept.** An undefined unit name is replaced by a real PySpice unit,
but only when it is the right operand of `@` (`5@volt`) or called as
`u_xxx(...)` (`u_kohm(10)`), and only when the name is not defined or imported
anywhere in the code.

- The valid set is introspected from the installed PySpice 1.5: 277 `u_` names
  ([`units.py`](../harness_fixes/units.py), `valid_units`).
- Replacements come from an explicit table: case fixes such as
  `u_pf`→`u_pF` and `u_kohm`→`u_kOhm`, and bare names such as `volt`→`u_V`,
  `pF`→`u_pF`, `TeraOhm`→`u_TOhm`. Every target is checked against the
  introspected set, and an entry is dropped if PySpice lacks the target or
  already defines the source; currently 78 entries are usable and none are
  dropped. `from PySpice.Unit import *` exports none of the table's source names.
- Ambiguous names are not rewritten. PySpice has 36 lower-case collisions,
  for example `u_mf` (could be `u_MF` or `u_mF`) and `u_ms` (`u_ms`, `u_mS`,
  `u_Ms`, `u_MS`). Bare `PF` (peta or pico?), `s`, and `S` are also left alone.
  The linter reports them.
- **`*` forms:** `5*u_V` raises `TypeError` in PySpice 1.5, so a renamed unit
  after `*` would still fail. AF-MULUNIT (below) handles `5.0 * volt` by turning
  the `*` into `@` as well.
- A star import from an unknown module (anything except `PySpice.*` and
  `opamp`) disables the rule, since it could define any name.

**AF-KWPARAM: kept.** A keyword argument whose name is a Python keyword
(`keyword.kwlist`, in practice `is` and `lambda`) is rewritten to upper case
(`IS=`, `LAMBDA=`), at the token level, because the original is a SyntaxError.

Verified with PySpice 1.5 and ngspice 47 before adding the rule:

| Check | Result |
| --- | --- |
| `circuit.model('dm', 'D', IS=...)`, diode at 0.6 V | `IS=1e-14`: 0.119 mA; `IS=1e-10`: 1.19 A (×10⁴), so the value is applied |
| `Is=1e-10` instead of `IS=1e-10` | Same current: ngspice reads parameter names case-insensitively |
| `circuit.model('nm', 'nmos', level=1, kp=100e-6, vto=0.5, LAMBDA=0.1)`, VGS 1.5 V, VDS 5 V | `.model nm nmos (LAMBDA=0.1 ...)` written unchanged; drain current 0.50 mA → 0.75 mA, exactly the (1 + λ·VDS) factor |
| Unknown parameter `BOGUSPARAM=1` | ngspice warns "unrecognized parameter - ignored" and runs |

**AF-MULUNIT: added 2026-12-03 (ruleset v2).** A binary `*` whose right operand
is a bare unit shortcut becomes `@`: `2.53*u_uF` → `2.53@u_uF`, and with AF-UNIT
`10*mH` → `10@u_mH`, `5.0 * volt` → `5.0 @ u_V`. Verified in PySpice 1.5:
`<number> * u_X`, `<float variable> * u_X`, `(<expression>) * u_X` and even
`<UnitValue> * u_X` all raise `TypeError` (the shortcut class defines no
multiplication), while `@` works for ints, floats, numpy floats and parenthesised
expressions. So the rewrite can only turn a guaranteed crash into working code.
Skipped: `*args` unpacking, a unit that is called (`3*u_kOhm(2)`, valid),
subscripted, raised to a power or followed by an attribute, and names the code
defines itself (`mH = 1e-3; 10*mH` is arithmetic). The reversed form `u_V * 5`
is reported by LINT-MUL-UNIT instead.

**AF-SINUMBER: added 2026-12-03 (ruleset v2).** An SI suffix glued to a number is
a SyntaxError in Python (`10k`), but Python 3.10/3.11 `tokenize` still splits it
into a number and a name, so the rule can see it. Three forms, all with the SPICE
meaning of the prefix:

| Written | Rewritten | Form |
| --- | --- | --- |
| `10k@u_Ω`, `1k@u_ohm` | `10@u_kΩ`, `1@u_kOhm` | prefix folded into the following unit (misspelled unit resolved first) |
| `10pF`, `4.7uF` | `10@u_pF`, `4.7@u_uF` | glued unit gets `@` and the `u_` name |
| `w=2.53u`, `5meg`, `3m` | `w=2.53e-6`, `5e6`, `3e-3` | bare prefix becomes an exponent |

Upper-case `M` (milli in SPICE, mega in everyday use), numbers that already have an
exponent (`1e3k`), hex and complex literals, and a space between number and suffix
(`10 k`) are left alone. On Python 3.12+ the tokenizer rejects the code, auto-fix
returns it unchanged, and the linter reports the syntax error.

Unit table additions in v2: `u_Farad`/`u_farad` → `u_F`, `u_OHM` → `u_Ohm`,
`u_kOHM` → `u_kOhm` (all seen in qwen3.5-9B output, none exported by PySpice).

**Not auto-fixed:** duplicate elements and unknown APIs. The intended code is
unclear (which duplicate is the real one? what did `connect` mean?), so these are
lint findings only.

### Lint (AST level, after auto-fix)

All rules are error level and stay silent when a fact cannot be resolved
statically ([`lint.py`](../harness_fixes/lint.py)).

| Rule | Reports | How it avoids false positives |
| --- | --- | --- |
| LINT-SYNTAX | Code that still does not parse, with a hint when the line uses a Python keyword as a parameter | — |
| LINT-DUP-ELEMENT | An element defined twice. The SPICE name is PREFIX + name, introspected from PySpice: each element class registers its class name, `ALIAS`, and `LONG_ALIAS` as Circuit methods, and `Element.name` is `PREFIX + str(name)`. So `circuit.R('1')` is `R1` and `circuit.MOSFET('M1')` is `MM1` | Only top-level statements; names tracked per circuit variable; stops at the first `detach()` (testbench code detaches and re-adds sources); computed names are skipped |
| LINT-UNKNOWN-API | `circuit.<method>(...)` where `<method>` is not in `dir(Circuit)`. Since v3 the message adds a next step for common inventions: node constructors (`connect`, `new_node`, `NODE`, `create_net`, ... → nodes are name strings), removal (`remove`, `delete` → define each element once), and case slips (`RESISTOR` → `Resistor`). These were 202 findings in the v2 replay of Runs 034–038 | Only on variables assigned from `Circuit(...)` |
| LINT-UNDEFINED-UNIT | A unit-like name still undefined after auto-fix, with a suggestion | Skipped when an unknown star import is present; user-defined names are ignored |
| LINT-MUL-UNIT | A bare unit shortcut on either side of `*` (`u_V * 5`, or a form auto-fix skipped) | Only names PySpice exports; skipped when the code defines the name |
| LINT-SUBCIRCUIT | An X element whose subcircuit name is never registered with `circuit.subcircuit(...)` | Upstream supplies the opamp as `opamp.py` (`class Opamp`, `NAME = 'Opamp'`); the runner copies it next to the code and the prompt says `from opamp import *` then `circuit.subcircuit(Opamp())`. The rule resolves registered names from classes in the code and from `opamp.py` (only when imported), compares case-insensitively like ngspice, and stays silent if any `subcircuit(...)` argument or an `include`/`lib` cannot be resolved |

**LINT-AFTER-SIMULATOR: dropped.** Tested in PySpice 1.5: a resistor added after
`simulator = circuit.simulator()` is still simulated (a divider read 2.5 V), so
the late element does not break PySpice. The real failure seen in task 28 comes
from the harness: upstream `extract_code` discards every line after the
`circuit.simulator()` line before execution. A lint on the executed code can
never see those lines, so this rule would never fire. Detecting the discarded
lines needs the raw reply; see follow-ups.

Gate feedback looks like this (upstream wraps it in its execution-error template):

```
The code was checked before simulation and was not simulated, because of these problems:
- [LINT-DUP-ELEMENT] line 49: element Xop is defined again (first defined at line 22); define each element exactly once
Fix these lines and rewrite the complete code.
```

## Finer failure classes

`PYTHON_ERROR` is split into five classes, each with its own instruction in the
structured context modes
([`state.py`](../context_engineering/state.py), `CLASS_INSTRUCTION`). Lint tags
in gated feedback are used first; otherwise the final exception of the traceback.

| Class | From lint | From traceback |
| --- | --- | --- |
| `UNIT_NAME` | LINT-UNDEFINED-UNIT | `NameError: name 'X' is not defined` with a unit-like X |
| `DUPLICATE_ELEMENT` | LINT-DUP-ELEMENT | `NameError: Element name X is already defined` |
| `UNKNOWN_API` | LINT-UNKNOWN-API | `AttributeError: <name>` (PySpice's style) |
| `PYTHON_KEYWORD_PARAM` | LINT-SYNTAX with the keyword hint | `SyntaxError` on a line with `is=`/`lambda=` |
| `CHECKER_CONTRACT` | — | `NameError` on a checker-internal name (`v_name`, Schmitt checker); "Could not find Vin1 source" (adder checker) |

LINT-SUBCIRCUIT maps to `SIMULATION_FAILURE` (an unknown subcircuit fails in
ngspice). On all 71 feedback messages saved in local runs, only these classes
changed: 13 to `UNIT_NAME`, 10 to `DUPLICATE_ELEMENT`, 1 to `UNKNOWN_API`, 3 to
`CHECKER_CONTRACT`. The other 44 kept their class and byte-identical evidence.

## What is recorded

- `manifest.json` → `harness_fixes`: modes, ruleset version (`harness-fixes-v3`; v1 before 2026-12-03),
  SHA-256 of `autofix.py`, `lint.py`, `units.py`, `runtime.py`, `patch.py`, and
  the patched runtime hash. Present only when a flag is on.
- `harness/task_N/trial_M/gen_K.json` per generation: `raw_code` (upstream
  extraction), `executed_code`, `rewrites` (rule, line, col, before, after),
  `lint_findings`, `lint_gated`.
- Result rows, only when a flag is on: `autofix_applied` (any rewrite in the
  attempt) and `passed_with_raw_code` (`true`: the passing candidate ran exactly
  as written; `false`: it was rewritten, i.e. pass after auto-fix; `null`: no pass).
- [`compare_runs.py`](../baselines/analogcoder_pro/compare_runs.py) prints a
  second table with passes after auto-fix, rewrites per rule, and lint findings
  per rule.

**Decision: after a rewrite, the executed code is the candidate in later repair
prompts.** In `structured_state`, `structured_ledger`, and `llm_summary`, the
candidate block shows the executed code. In every mode, when the previous
generation was rewritten, a short note is appended to the repair request
listing each rewrite ("line 12: `pF` -> `u_pF` (AF-UNIT)"), so the model knows
the reported result refers to the fixed code. `full_history` and
`latest_feedback` still resend the model's original reply text. Both code
versions are kept in the records.

## Validation

- **False-positive control:** the fixer and linter were run on all 63
  known-good files (24 original sample designs plus `p_lib.py`, 10 subcircuit
  library files, 28 AnalogCoder-Pro sample designs), each as a whole file and
  as the code upstream extraction would execute: **0 rewrites, 0 error-level
  findings** (`FalsePositiveControlTests`).
- **Unit tests** for each rule, including strings and comments containing `pf`,
  a user-defined `volt`, valid units, ambiguous names, and SyntaxError input for
  AF-KWPARAM.
- **End-to-end** with the real worker, the unchanged checker, ngspice, and a fake
  transport: flags off is byte-identical to flags absent; a `u_kohm` slip fails
  raw and passes with auto-fix; gate mode skips simulation and returns the
  findings as the next request's feedback.
- **Extraction replica** matches upstream `extract_code` on test inputs (the
  test executes the upstream function's source).

### Offline replay on saved runs (no model calls)

Each response is evaluated on its own, as one generation through the unchanged
checker. This is a per-response counterfactual, not a re-run: with auto-fix on,
a live run would have stopped at the first pass or taken a different path.

| Run | Generation responses | With code | Auto-fix rewrote | Fail → pass after auto-fix | Pass → fail | Lint findings after fix |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Run 002 (28 tasks) | 62 | 42 | 2 | **2** (task 14, generations 0 and 2: `pF`, `pf` → `u_pF`) | 0 | 26 in 14 responses: DUP-ELEMENT 13, UNDEFINED-UNIT 7, UNKNOWN-API 3, SUBCIRCUIT 2, SYNTAX 1 |
| Run 011 (task 23, 4k cap) | 3 | 0 | 0 | 0 | 0 | none (all replies cut off) |
| Run 012 (task 23, 16k cap) | 3 | 3 | 1 (`is` → `IS`) | 0: the next error appears (`NameError: Number of args mismatch`) | 0 | none |

### Ruleset v2 replay (2026-12-03)

The same per-response replay with ruleset v2 (AF-MULUNIT, AF-SINUMBER, new table
entries), compared response by response with a v1 replay of the same saved responses.
A response v2 changes but v1 does not has its v1 outcome equal to its raw outcome.

| Saved runs | Responses | Changed by v1 / v2 | v1 fail → v2 pass | v1 pass → v2 fail |
| --- | ---: | ---: | ---: | ---: |
| Run 002 (local, 28 tasks) | 62 | 2 / 6 | 1 (3 vs raw, against 2 for v1) | 0 |
| Runs 034–038 (qwen3.5-9B API, 700 attempts) | 1,579 | 50 / 246 | **43** | **0** |

v2 rewrites over Runs 034–038: AF-MULUNIT 482, AF-UNIT 226, AF-SINUMBER 215, AF-KWPARAM 9.
All 43 gains involve AF-MULUNIT (15 also needed AF-UNIT). AF-SINUMBER made 215 rewrites
that turn syntax errors into code that runs, but none of those responses then passed: the
circuit failed a later check, which at least gives the model a real circuit error to repair.

First answers are the only responses whose request is the same in a live run, so their
flips are certain live effects: **26 of the 700 first answers pass with v2 and failed
with v1**. In 6 of those attempts the real run failed (a new pass, about +0.9 pp pass@1);
in 20 it passed only after one or two repairs (the repair calls would be saved). Later
generations would follow a different path in a live run, so their flips are not counted
as live effects.

In Run 002, none of the 14 responses that actually passed has a lint finding,
and every flagged response failed in the real run. Task 14's first response,
executed with auto-fix, passes the checker; in the real run task 14 failed all
three generations.

Commands (raw runs exist only on the machine that produced them):

```sh
.venv/bin/python baselines/analogcoder_pro/replay_autofix.py \
  runs/analogcoder_pro/baseline-qwen35-9b-28tasks --json replay-run002.json
.venv/bin/python baselines/analogcoder_pro/replay_autofix.py \
  runs/analogcoder_pro/cap4k-task23-qwen35-9b-20261117-1607 --json replay-run011.json
.venv/bin/python baselines/analogcoder_pro/replay_autofix.py \
  runs/analogcoder_pro/cap16k-task23-qwen35-9b-20261117-1607 --json replay-run012.json
```

`--evaluate all` runs every response through the checker (slow);
`--evaluate none` reports rewrites and lint findings only.

## Limitations

- AF-SINUMBER depends on the Python 3.10/3.11 tokenizer (the project's
  interpreter); newer tokenizers reject glued suffixes before the rule can see them.
- The rules depend on PySpice introspection. Under an interpreter without
  PySpice (for example Homebrew `python3`), 28 tests are skipped; run the suite
  with `.venv/bin/python`.
- The replay is per response; it cannot show how a live trajectory would change.
- Gate feedback is wrapped in upstream's execution-error template, which still
  says "identify any structural errors in this circuit's topology"; the pinned
  template is not changed.

## Follow-ups (out of scope)

- Report lines discarded after `simulator = circuit.simulator()`, using the raw
  reply rather than the executed code (task 28). Measured on 2026-12-03: 0 of the
  1,257 code-bearing responses in Runs 034–038 define an element after that line, so
  this was not pursued.
- A netlist topology check (DC path to ground, voltage-source loops) for
  "singular matrix" failures.
- Recovering hidden ngspice errors when a checker prints only "analysis failed."
- Prompt changes that state checker contracts.
- Output-side controls (repetition detection, code before explanation).
