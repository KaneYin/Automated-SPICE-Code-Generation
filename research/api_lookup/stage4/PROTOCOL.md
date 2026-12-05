# Stage 4 pre-registration: does the lookup card help other models?

Locked 2026-12-05, before any Stage 4 run or replay. Requested by the user after Stage 3 ("run the same test on the other models and see how big the gain is").

## What we already know before running (from saved runs; descriptive, not a finding)

The card only changes the repair request when a failure has a lookup target. The target that mattered for DeepSeek was the filter checkers' crashing `ac_value=1` fallback. How often each model's filter trials (tasks 10-13) hit it in the saved five-trial runs (grep for `ac_value` in the trial logs):

| Model | full_history | structured_state | pass on 10-13, full_history vs structured_state |
|---|---|---|---|
| DeepSeek-V4-Flash (Runs 059-060) | 20/40 | 28/40 | 24/40 vs 10/40 |
| qwen3.5-9B (Runs 034-038) | 5/20 | 7/20 | 9/20 vs 11/20 |
| Llama-3.3-70B (Runs 051-052) | 0/20 | 0/20 | 11/20 vs 7/20 |
| GPT-6 Luna (Runs 047-048) | 0/20 | 0/20 | 19/20 vs 20/20 |

In Stage 1 (all saved API runs) checker-raised failures were 112 for DeepSeek, 36 for qwen3.5-9B, 1 each for Llama and Luna. So the realized gain in full runs is bounded by exposure, and we expect it to be near zero for Llama and Luna. Part B asks the separate question of whether the card would help those models if they were in that state.

## Part A: full runs (realized gain)

- Models and settings: as in their five-trial runs. `qwen/qwen3.5-9b` on `deepinfra/bf16` with `--top-p 0.95 --top-k 20 --presence-penalty 1.5`; `meta-llama/llama-3.3-70b-instruct` on `deepinfra/turbo`; `openai/gpt-6-luna` (default routing, run one arm at a time because of the new-account 429 limit). All: three generations, temperature 0.5, seed 42, `--max-tokens 16384`, auto-fix on, lint gate, no vision, reasoning off, `--transient-retries 8`.
- Arms: `full_history`, `structured_state`, `structured_lookup`, run the same day.
- Tasks: 10 11 12 13 × 10 trials (40 attempts per arm and model).
- Script: `experiments/sweep_lookup_h4.sh`. Log as Runs 065-073. Analysis: `stage3/analyze.py --prefix h4 --tag <model tag> --stamp <stamp>` (same bootstrap as H3: attempts resampled within task, 10,000 resamples, seed 0).

| ID | Model | Contrast | Supported if |
|---|---|---|---|
| H4-qwen (primary) | qwen3.5-9B | lookup − state, pass | CI lower bound > 0 |
| H4-llama | Llama-3.3-70B | lookup − state, pass | CI lower bound > 0 |
| H4-luna | GPT-6 Luna | lookup − state, pass | CI lower bound > 0 |

Also reported for each model: lookup − full_history, trials with a checker-contract failure and passes after it, input tokens per attempt.

Predictions: qwen +5 to +15 pp, CI likely to include 0 at n=40 (about a third of trials hit the fallback, and the per-reply replay effect was +17.5 pp passed). Llama and Luna: no effect (CI includes 0), because the card almost never fires. Luna is at ceiling (20/20 in Run 048).

## Part B: single-step replay (would it help if they got there?)

- Items: the same 40 CONTRACT items as Stage 2 (`data/stage2_items.jsonl`), repaired by Llama-3.3-70B (`deepinfra/turbo`) and GPT-6 Luna.
- Arms: `structured_state`, `structured_lookup` (the location-only arm is dropped to save cost). 2 samples. Temperature 0.5, `--max-tokens 16384`. Tags `llama`, `luna`. Luna with `--workers 2`.
- Outcomes and analysis: unchanged from Stage 2 (`stage2/analyze.py`; item bootstrap, task-cluster as sensitivity).

| ID | Model | Contrast | Supported if |
|---|---|---|---|
| H2-llama | Llama-3.3-70B | lookup − state, cleared | CI lower bound > 0 |
| H2-luna | GPT-6 Luna | lookup − state, cleared | CI lower bound > 0 |

Passed is secondary. Prediction: supported for both; the card states a contract the prompt does not, which should help any model.

## Order and budget

Part A first (qwen and Llama concurrently, then Luna arms one at a time), then Part B. OpenRouter balance at lock: $0.58. Estimated cost: Part A about $0.25, Part B about $0.14. Stop launching new work if the balance would fall below $0.10; whatever is not run is reported as not run.

## Known limitations

- 40 attempts per arm: only large effects can be detected.
- Part B items were written by DeepSeek and qwen, not by the repairing model.
- Pass is judged by the unchanged upstream checker, including its broken fallback.

## Addendum 2026-12-05: block B for qwen (before any Stage 4 result was seen)

Added at the user's request while Part A was running, with no Part A result looked at. Stage 1 put 41 of 150 checker-raised failures on the Mixer (task 19, `Mixer.py:7`) and Subtractor (task 27, `Subtractor.py:37`) checkers, 25 of them from qwen3.5-9B. A rough grep of qwen's saved five-trial logs for those checkers finds 7/10 (full_history) and 4/10 (structured_state) trials on tasks 19 and 27. Llama (1/20) and Luna (0/20) are not run on these tasks.

- qwen3.5-9B, tasks 19 27 × 10 trials, the same three arms and settings as Part A. Script `experiments/sweep_lookup_h4b.sh`; run names `api-<arm>-h4B-x10-af-gate-qwen35-9b-deepinfra-<stamp>`.
- **H4-qwen-B:** structured_lookup − structured_state, pass, block B (20 attempts per arm); supported if the CI lower bound > 0. Also reported: blocks A+B together (H3-s2 line of `stage3/analyze.py`), lookup − full_history, and contract hits.
- Prediction: positive point estimate (+5 to +20 pp), CI likely to include 0 at 20 attempts per arm.
- Extra cost about $0.06; the $0.10 balance stop still applies.
