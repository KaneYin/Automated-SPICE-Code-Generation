# Stage 3 pre-registration (H3): does the lookup close DeepSeek's gap on the filter tasks in full runs?

Locked 2026-12-05, after Stage 2 was launched and **before any Stage 2 or Stage 3 result was seen**.

## Motivation (exploratory, from saved runs; not a finding)

In the saved DeepSeek-V4-Flash runs on tasks 10-13 (passive filters), 45 of 84 full_history trials and 46 of 84 structured_state trials hit the filter checker's crashing `ac_value=1` fallback at least once. Full history recovered 13 of its 45; structured_state recovered 1 of 46. Overall pass on these tasks: 51/84 vs 24/84. This was found by looking at the data, so it needs its own test.

## Design

- Model and settings: identical to Runs 039-040 (`deepseek/deepseek-v4-flash`, `--provider deepinfra/fp8`, three generations, temperature 0.5, seed 42, `--max-tokens 196608`, auto-fix on, lint gate, no vision, `--transient-retries 8`).
- Arms (run concurrently, same day): `full_history`, `structured_state`, `structured_lookup`.
- Tasks: block A = tasks 10 11 12 13 × 10 trials (primary); block B = tasks 2 16 17 18 22 23 24 25 27 28 × 5 trials (the rest of the 14 hard tasks; secondary).
- Script: `experiments/sweep_lookup_h3.sh`. Log as Runs 059-064 in `EXPERIMENT_LOG.md`.

## Outcomes and analysis

Attempt-level pass (upstream checker acceptance), runner errors reported separately and counted as non-passes, as in earlier runs.

| ID | Comparison | Set | Supported if |
|---|---|---|---|
| H3 (primary) | structured_lookup − structured_state | block A (40 attempts per arm) | 95% bootstrap CI of the pass-rate difference (attempts resampled within task, 10,000 resamples, seed 0) has lower bound > 0 |
| H3-s1 | structured_lookup − full_history | block A | reported with CI; we call it "level" if the CI includes 0 |
| H3-s2 | structured_lookup − structured_state | blocks A+B | reported with CI |
| H3-s3 | input tokens per attempt, structured_lookup vs structured_state | A+B | reported (expect < +10%) |

Also reported: how many trials hit a CONTRACT card, and recovery rate after the first hit, per arm.

## Predictions

- structured_state on block A: 25-45% (prior 29%); full_history: 50-65% (prior 61%).
- structured_lookup: at least 20 points above structured_state on block A, and within noise of full_history.
- Block B: no difference between lookup and state beyond noise (contract errors are rare there: only the Subtractor, task 27).

## Budget

Earlier comparable arms cost $0.02-0.06 each. Stop if the OpenRouter balance would fall below $0.10.
