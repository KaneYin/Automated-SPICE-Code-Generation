# Stage 2 pre-registration: single-step repair replay with a harness lookup card

Locked 2026-12-04, before any Stage 2 replay result (smoke tests excluded, see below).
Code: `replay.py` (items, arms, outcome), `analyze.py` (analysis). Items: `../data/stage2_items.jsonl` (committed with this file).

## Question

Does a lookup card that the harness builds by grep and exact symbol match (no embeddings, no model call) make the next repair attempt clear the failure more often than the current structured repair state?

## Background (Stage 1, exploratory)

Of 498 PYTHON_API-layer failing generations in 35 saved API runs, 150 were raised by a line of the upstream checker that the harness appends to the model's code, not by the model's code. 102 of those are the filter checkers' fallback `circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)`, which always raises because `ac_value` is not a PySpice 1.5 argument; it runs when no element name contains "vin". `state.py` labels these PYTHON_ERROR, keeps only the innermost frame (`Netlist.py`) and says "Python usage error, keep the topology unchanged". Under the baseline, 51 of 77 observed next attempts failed the same way again.

## Items (fixed rule, `replay.py select`)

From `failures.jsonl` (all full_history/latest_feedback API runs with auto-fix on and lint gate), keep PYTHON_API-layer rows with code for which `lookup()` returns a card (task type passed as `prefer`). Split by card kind: CONTRACT (raised in checker code) and API (PySpice misuse in the model's code or a lint UNKNOWN-API finding). Keep the earliest such generation per (run, task, trial) and set, drop exact duplicate code within a set, and if more than 40 remain draw 40 with `random.Random(0).sample`. Result: 40 CONTRACT items (107 candidates; 31 written by DeepSeek-V4-Flash, 9 by qwen3.5-9B), 40 API items (144 candidates; DeepSeek 19, qwen3.5-9B 13, Llama-3.3-70B 5, Qwen3.6-35B 3).

Each item is replayed as attempt 2 of 3: task prompt, the failing answer, its feedback. The repair request is rebuilt by `build_context(arm, ...)`.

## Arms

| Arm | Content |
|---|---|
| `structured_state` (control) | current structured repair state |
| `structured_locate` (CONTRACT only) | control, relabelled CHECKER_CONTRACT (its instruction) + one sentence: the failing line `<line>` is not in your code, it belongs to the appended checker `problem_check/X.py` |
| `structured_lookup` | control, relabelled for CONTRACT items as above, + the card: grepped checker lines leading to the failing line (CONTRACT) or the introspected PySpice entry and closest valid names (API) |

Same seed for all arms within (item, sample): `42 + 1000*item_id + sample`.

## Models and sampling

- **Primary:** DeepSeek-V4-Flash via OpenRouter pinned to `deepinfra/fp8`, temperature 0.5, reasoning off, max_tokens 32768, 4 samples per item and arm. All 80 items (cross-model items are repaired by DeepSeek too; the unit is a failing state). 560 requests. Budget stop at $0.60.
- **Secondary:** qwen3.5:9b on local Ollama (Modelfile sampler defaults: top_p 0.95, top_k 20, presence_penalty 1.5), 2 samples, CONTRACT set first, then API, as wall-clock allows. Reported separately; not used for the decision.

## Outcomes (`replay.outcome`)

The reply is executed by the unchanged upstream checker with auto-fix on and lint gate, as in the live runs, and the next feedback is captured.

- **cleared (primary):** the reply passed, or its failure is (a) not at the same lookup target (same checker line, or same API symbol) and (b) not in the PYTHON_API or OUTPUT_FORMAT layers, after relabelling any testbench-raised error as CHECKER_CONTRACT.
- **passed (secondary):** the checker accepted the circuit.
- Descriptive: next failure class, same_target, resubmitted_same_code, prompt/completion tokens.

Runner errors (transport) are excluded and reported.

## Analysis (`analyze.py`)

Per item: mean outcome over samples. Effect: mean over items of the paired difference. 95% item-bootstrap CI (10,000 resamples, seed 0); task-cluster bootstrap as sensitivity.

| Hypothesis | Set | Contrast | Supported if |
|---|---|---|---|
| H2 | CONTRACT | lookup − state, cleared | CI lower bound > 0 |
| H2b | CONTRACT | lookup − locate, cleared | CI lower bound > 0 |
| H1 | API | lookup − state, cleared | CI lower bound > 0 |

All three are reported whatever the outcome; `passed` and locate − state are secondary/exploratory.

## Predictions (written before running)

- H2: control clears rarely (about 30%); lookup clears at least 20 points more.
- H2b: uncertain. The CHECKER_CONTRACT instruction already mentions "a voltage source named Vin", which is the filter fix, so locate may capture most of the gain on the filter items; the snippet should matter more for Mixer/Subtractor items.
- H1: small or no effect (0 to +10 points); lint already gives hints for several API targets.

## Known limitations

- Single-step replay from a saved state, not a full run; the effect on pass@1 of whole attempts is not measured here.
- The CONTRACT card shows checker code. It reveals the testbench interface (names, fallbacks) the prompt underspecifies; it is reported as such, not as a model capability.
- 40 items per set with 4 samples; items from the same trial family and task are correlated (task-cluster CI reported).

## Smoke test

Before the main run, 2 items × all arms × 1 sample under tag `smoke` check transport and evaluation. Smoke results are not analysed.

## Addendum 2026-12-05 (before any qwen API reply; local qwen has 7 replies so far)

The local qwen3.5:9b replay runs at ~4 minutes per request (240 requests ≈ 16 hours). As an additional secondary replication we run the **same weights via OpenRouter** (`qwen/qwen3.5-9b`, `deepinfra/bf16`, Ollama-matching sampler: top_p 0.95, top_k 20, presence_penalty 1.5; temperature 0.5; reasoning off; max_tokens 16384), CONTRACT set, all three arms, 2 samples (240 requests), tag `qwenapi`, budget stop $0.25. Same outcomes and `analyze.py`. Decision rules are unchanged (DeepSeek is primary); for qwen we report H2 and H2b with CIs and call H2 "replicated" if its CI lower bound is above 0. The local run continues and is reported as is.
