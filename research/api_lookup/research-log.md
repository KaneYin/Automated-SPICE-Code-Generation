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

## 2026-12-05 Results and second outer loop

- Stage 2 DeepSeek (`29f9931`): H2 supported (+53.7 pp cleared), H2b not supported on cleared but snippet beats location on passed (+26.3 pp), H1 not supported (ceiling).
- Exploratory benchmark check: 68/102 saved fallback-hit answers pass with a valid fallback line (DeepSeek 65/91).
- Stage 3 (`86167f7`): H3 supported, tasks 10-13: lookup 60%, state 25%, full history 60%.
- Reflection: the effect is retrieval of hidden testbench code; API docs add nothing once the symbol is named. Two loose ends before concluding: the copying side effect (35/160 replies copied `ac_value=1`) and a second model. H2c locked (`81815c4`) on 40 held-out items; qwen API replication added by addendum (`bb68e1f`) because local Ollama is ~4 min per request.
- Report: `to_human/report.html` (`64ee1b1`).

## 2026-12-05 Conclude

- H2c (`5060e2f`): v2 removes copying (21/100 -> 0/100) but passes +5.0 pp [-4.0, +15.0], not supported. H2 replicates out of sample (+68.8 pp cleared).
- qwen3.5-9B via OpenRouter (`329a92e`): H2 replicates, +22.5 pp cleared, +17.5 pp passed. Local Ollama stopped at 45 replies, reported as is.
- Exploratory (`1675c31`): first answers rarely reach the broken fallback (74 -> 85 of 479), so the bug mainly penalizes repairs; wording corrected in the log and paper.
- Paper draft v0.4: Section 5.10 plus abstract, contributions, discussion, limitations, future work, conclusion.
- Spend on this study: Stage 2 $0.146 + Stage 3 $0.124 + H2c $0.077 + qwen $0.126 + smoke ~$0.002, about $0.48.
- Decision: conclude. One strongly supported, replicated finding with a mechanism (hidden testbench contract), clean negative results (API cards, location only on passing, v2), and a benchmark-validity note.

## 2026-12-05 Stage 4: other models (user request)

- Saved runs first: Llama and Luna never reached the broken filter fallback (0/40 each); qwen 12/40, DeepSeek 48/80. Predicted no realized gain for Llama and Luna.
- Protocol `4d9e31e` (Part A full runs on filters for qwen, Llama, Luna; Part B replay for Llama and Luna). Addendum `3a8a3e4` at the user's request: qwen on tasks 19 and 27, where it hits Mixer/Subtractor contracts often.
- Results: H4 not supported for any model (qwen +0, Llama -5, Luna +0 pp on filters; qwen block B +10 pp, CI [-20, +40]). Part B not run: block B cost $0.145 vs $0.06 estimate, balance $0.161 at the stop check.
- Exploratory: Llama task 11 deficit (reversed RC, kept by the state), not checker related.
- Stage 4 spend $0.422; study total about $0.90.
