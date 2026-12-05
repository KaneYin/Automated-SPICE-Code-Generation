# Findings: harness-side lookup for repair feedback

*Final, 2026-12-05 (Stage 4 added the same day). Status: concluded.*

## Current understanding

1. **Embeddings are not needed here.** Every failure we can say something specific about is keyed by an exact string: a traceback source line, an exception argument (`ac_value`), or a method name from a lint finding. Grep over the checker source plus exact/difflib/acronym lookup over an introspected PySpice index covers all of them (Stage 1).
2. **The retrieval target that matters is the testbench, not the API docs.** 150/498 PYTHON_API-layer failures were raised by checker code the harness appends; grep locates all 150. API cards apply to only 29 model-code failures, and in replay they do nothing (H1: −1.3 pp, CI [−6.9, +4.4]); DeepSeek already clears 94% of API errors once lint or the traceback names the symbol.
3. **The checker-contract card works, in replay and in full runs.**
   - Stage 2 replay (DeepSeek, 40 items × 4 samples): cleared 16.9% → 70.6% (+53.7 pp [+42.5, +65.0]); passed 6.2% → 55.6%.
   - Stage 3 full runs (DeepSeek, tasks 10-13 × 10): structured_state 25% → structured_lookup 60% (+35.0 pp [+15.0, +52.5]), level with full history (60%), with 18% fewer input tokens per attempt than full history. Over 14 hard tasks: 35.6% → 51.1% vs full history 55.6% (gap −4.4 pp [−15.6, +6.7]).
4. **The snippet matters beyond the location.** Saying only "the failing line is in the testbench" clears the error as often (H2b on cleared: +3.1 pp, CI includes 0) but passes far less (29.4% vs 55.6%; +26.3 pp [+13.1, +39.4]). Without the snippet the model renames something to contain "vin" and leaves a floating `vin` node; the snippet shows the input *source* must carry the name.
5. **This accounts for DeepSeek's structured-state drop on the filter tasks**, the open question in the paper (Section 5.8): adding the grepped checker lines removes the deficit there. The structured state trimmed the checker frame and its PYTHON_API instruction ("keep the topology, fix the statement") pointed at a statement the model never wrote, but we have not shown that hiding the frame was the cause: `state_raw_feedback` (verbatim traceback) did not help in Section 5.8. What is shown is that supplying the contract fixes it.
6. **Benchmark validity.** The filter checkers' fallback is invalid PySpice and always crashes. Re-evaluating 102 saved fallback-hit answers with a valid fallback: 68 pass (DeepSeek 65/91). First answers rarely reach it (479 DeepSeek first answers: 74 to 85 passes), so the bug mainly penalizes repairs.
7. **Replication.** Out of sample (40 held-out items) the card's effect is +68.8 pp cleared [+60.0, +76.9] for DeepSeek. On qwen3.5-9B (OpenRouter, same weights) it is +22.5 pp cleared [+7.5, +36.2], +17.5 pp passed [+2.5, +32.5].
8. **Card v2** (says the checker line is itself invalid) removes the copying (21/100 to 0/100) but does not raise passes (+5.0 pp [−4.0, +15.0]); stopped copies mostly fail the same condition again.
9. **The gain depends on exposure (Stage 4, pre-registered, Runs 065-076).** In full runs on the filter tasks the card changed nothing for qwen3.5-9B (80% vs 80%, CI [−15, +15]), Llama-3.3-70B (35% vs 40%, [−20, +7.5]) or GPT-6 Luna (95% vs 95%). Llama and Luna never reach the broken fallback (0 contract-hit trials), so the card never appears. qwen reaches it in 5-7 of 40 filter trials and its structured state already matches full history there. On qwen's Mixer and Subtractor tasks (19, 27) it hits a contract in ~75% of trials; the card passed 8/20 vs 6/20 (+10 pp, [−20, +40]) and recovery after a hit was 5/15 vs 2/15. The large full-run gain is specific to DeepSeek on the filter tasks. The replay on Llama and Luna (Part B) was not run: block B cost $0.145 against a $0.06 estimate and the balance stop applied.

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
- Estimate cost from the same task set: qwen writes ~11k output tokens per attempt on the Mixer and Subtractor tasks, so block B cost 2.4× its estimate (which used filter-task usage).
- Do not edit a bash sweep script while it runs (bash reads it as it executes); write a second script.

## Open questions (for future work)

- The remaining 8-point gap on the other ten hard tasks (44% vs 52%, inside its interval).
- Whether hiding the checker frame was the cause, or only the missing contract: `state_raw_feedback` (verbatim traceback) did not help in Section 5.8, so showing the contract seems to be what matters.
- qwen's smaller effect and higher copy rate: a v2 test on qwen would be the next cheap replay.
- Part B of Stage 4 (does the card help Llama and Luna once they are in a contract state?) is locked but not run.
- Exploratory: Llama-3.3-70B's structured state trails full history on task 11 (1/10 vs 8/10) with no contract failures; it builds a low-pass for the high-pass task and, told to keep what passed, retunes values instead of swapping R and C. Needs its own pre-registration.
- Fix the filter checker upstream and re-measure absolute pass rates.
