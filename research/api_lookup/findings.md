# Findings: harness-side lookup for repair feedback

*Updated 2026-12-05. Read this first each session.*

## Current understanding

1. **Embeddings are not needed here.** Every failure we can say something specific about is keyed by an exact string: a traceback source line, an exception argument (`ac_value`), or a method name from a lint finding. Grep over the checker source plus exact/difflib/acronym lookup over an introspected PySpice index covers all of them (Stage 1).
2. **The retrieval target that matters is the testbench, not the API docs.** 150/498 PYTHON_API-layer failures were raised by checker code the harness appends; grep locates all 150. API cards apply to only 29 model-code failures, and in replay they do nothing (H1: −1.3 pp, CI [−6.9, +4.4]); DeepSeek already clears 94% of API errors once lint or the traceback names the symbol.
3. **The checker-contract card works, in replay and in full runs.**
   - Stage 2 replay (DeepSeek, 40 items × 4 samples): cleared 16.9% → 70.6% (+53.7 pp [+42.5, +65.0]); passed 6.2% → 55.6%.
   - Stage 3 full runs (DeepSeek, tasks 10-13 × 10): structured_state 25% → structured_lookup 60% (+35.0 pp [+15.0, +52.5]), level with full history (60%), with 18% fewer input tokens per attempt than full history. Over 14 hard tasks: 35.6% → 51.1% vs full history 55.6% (gap −4.4 pp [−15.6, +6.7]).
4. **The snippet matters beyond the location.** Saying only "the failing line is in the testbench" clears the error as often (H2b on cleared: +3.1 pp, CI includes 0) but passes far less (29.4% vs 55.6%; +26.3 pp [+13.1, +39.4]). Without the snippet the model renames something to contain "vin" and leaves a floating `vin` node; the snippet shows the input *source* must carry the name.
5. **This explains most of DeepSeek's structured-state drop** on the filter tasks, the open question in the paper (Section 5.8). The structured state's traceback trimming hid the checker line, and its PYTHON_API instruction ("keep the topology, fix the statement") pointed at a statement the model never wrote. Full history kept the frame.
6. **Benchmark validity.** The filter checkers' fallback is invalid PySpice and always crashes. Re-evaluating 102 saved fallback-hit answers with a valid fallback: 68 pass (DeepSeek 65/91). DeepSeek's filter-task pass rates are understated in every mode.

## Patterns and insights

- "RAG" for an evaluation harness reduces to grep: the harness already holds the reference text (checker source, installed PySpice). No index, no staleness, no model call, a few hundred characters per repair.
- Retrieval helps where the model cannot see the cause (hidden testbench code), and does nothing where the cause is already named (API symbol in a lint message). Gate on "cause not visible", not on "error class".
- Side effect: 35/160 v1 lookup replies copied the checker's invalid `ac_value=1` into their own code.

## Lessons and constraints

- Classify by where the exception was raised (innermost frame inside the generated `p*_*_*.py`), not only by the exception type.
- Short invented names (`AC`, `G`, `IC`) match junk under edit distance; use case-insensitive equality or snake_case acronyms.
- Identical checker lines exist in several checkers; attribute to the task's own checker.
- Do not edit `context_engineering/*` while a full run is in flight: each trial's worker re-imports it.
- Count requests from the design (items × arms × samples) before writing a protocol (Stage 2 protocol said 560; it was 800).
- DeepSeek replay costs ~$0.0002 per request; full 3-arm H3 cost $0.12.

## Open questions

- H2c: does telling the model that the checker line itself is invalid PySpice stop the copying and raise passes? (held-out items)
- Does the effect hold for a second model? qwen3.5:9b local replay running (slow, ~3 min per request).
- Does fixing the classification alone (relabel to CHECKER_CONTRACT, keep the frame) recover most of it? Partly answered by `structured_locate` (clears, does not pass).
