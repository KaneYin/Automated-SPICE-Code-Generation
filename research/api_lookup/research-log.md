# Research log: harness-side lookup for repair feedback

## 2026-12-04 Bootstrap

- Literature (saved in `literature/survey.md`): RTLFixer, DSrepair, Jain et al. ICSE'25 (gate retrieval), SMCFixer, RING, AnalogRetriever (2026), coding-agent grep vs embedding discussion. Decision with the user: no embeddings; retrieval = exact lookup / grep + difflib, run by the harness at zero model tokens.
- Built `context_engineering/build_api_index.py` -> `pyspice_api_index.json` (PySpice 1.5 introspected: 83 element shortcuts with pins and valid kwargs, Netlist and simulator method signatures).
- Built `stage1/extract_failures.py`: 1,743 failing generations from 35 full_history / latest_feedback API runs (auto-fix on, lint gate), each paired with feedback and the next attempt.

## 2026-12-04 Surprise: the largest "API error" is the checker's own bug

- `ValueError: Unknown argument ac_value=1` (108 repairs, almost all DeepSeek, tasks 10-13) is raised by the upstream filter checkers (`problem_check/{LowPass,HighPass,BandPass,BandStop}.py` line 9), which add `circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)` when no element name contains "vin". `ac_value` is not a valid PySpice 1.5 argument, so the fallback always crashes.
- Locating the innermost frame inside the generated file and grepping its source line: of 253 PYTHON_ERROR repairs, 144 are raised in checker code (102 filter `ac_value`, 20 Mixer `circuit.element(source).detach()` for `Vrfp`, 19 Subtractor `vin1_name`), 74 in model code, 35 lint-only.
- `state.py` labels these PYTHON_ERROR and keeps only the innermost frame (`Netlist.py`), so the structured state hides the checker line; its instruction says "Python usage error, keep topology unchanged".
- Direction: deepen. H2 (checker-contract lookup) becomes primary; H1 (API card) stays with smaller N.

## 2026-12-04/05 Stage 1 done, Stage 2 and 3 locked and launched

- Stage 1 (commit `b7e911a`): lookup coverage on 498 PYTHON_API-layer failures. Checker-raised 150/150 located by grep; model-code API cards 29/111; lint rows 127/237 (mostly `circuit.IC` -> `simulator.initial_condition` by snake_case acronym, `wire`, `connect`). Uncovered rows are generic Python slips, unit names and duplicates that auto-fix/lint already handle. H0 as worded (>=90% of traceback rows) is not met (68.6%), but every uncovered traceback row is outside what API docs could answer.
- New modes `structured_lookup` and `structured_locate` (`context_engineering/strategies.py`), 31 unit tests pass (100 in the full suite).
- Stage 2 protocol locked (`2acfe02`): 40 CONTRACT + 40 API items, DeepSeek primary (4 samples), qwen3.5:9b local secondary. Evaluation pipeline sanity-checked: replaying the original failing answers reproduces their failures; known passing code passes.
- Exploratory check of saved DeepSeek runs (tasks 10-13): after hitting the crashing filter fallback, full_history recovered 13/45 trials, structured_state 1/46. Locked as H3 (`bef5848`) before seeing Stage 2 results: full runs, tasks 10-13 x 10 plus the other ten hard tasks x 5, three arms.
- Launched: Stage 2 DeepSeek (tag ds), Stage 2 qwen local (tag qwen, CONTRACT set), Stage 3 sweep. Balance before Stage 3: $1.04.
