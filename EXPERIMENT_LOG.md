# Experiment Log

This file records each AnalogCoder-Pro experiment and its observed results.
Dates use America/Chicago. Counts are taken from each run's saved `manifest.json`,
`results.json`, and native Ollama request/response files.

Raw-artifact links in this file are **local-only**: `runs/` is ignored by Git.
The summaries and generated usage tables below are committed for GitHub readers;
opening a raw report, manifest, API record, or simulator log requires the local
experiment directory.

## Run summary

| Run | Date | Status | Model | Passes / attempts | Failed attempts | Runner errors | Attempt wall time |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| [Pilot](#run-001-pilot-qwen35-9b) | 2026-10-14 | Completed | `qwen3.5:9b` | 3/3 (100.0%) | 0 | 0 | 3.52 min |
| [Full baseline](#run-002-baseline-qwen35-9b-28tasks) | 2026-10-14 | Completed | `qwen3.5:9b` | 14/28 (50.0%) | 14 | 0 | 136.85 min |
| [Instrumented review pilot](#run-003-review-pilot-20261016) | 2026-10-16 | Completed | `qwen3.5:9b` | 3/3 (100.0%) | 0 | 0 | 2.90 min |
| [Five-mode sweep, stopped](#run-004-ctx-full_history-qwen35-9b-20261115) | 2026-11-15 | Interrupted | `qwen3.5:9b` | 7/8 finished (28 planned) | 1 | 0 | 23.58 min |
| [Context-mode smoke tests](#run-005-context-mode-smoke-tests-20261115) | 2026-11-15 | Completed | `qwen3.5:9b` | 2/4 (forced-repair runs 0/2 by design) | 2 | 0 | 9.68 min |
| [Context: full history](#run-006-ctx3-full_history-qwen35-9b-20261115-1714) | 2026-11-15 | Completed | `qwen3.5:9b` | 1/3 | 2 | 0 | 15.90 min |
| [Context: latest feedback](#run-007-ctx3-latest_feedback-qwen35-9b-20261115-1714) | 2026-11-15 | Completed | `qwen3.5:9b` | 1/3 | 2 | 0 | 16.51 min |
| [Context: LLM summary](#run-008-ctx3-llm_summary-qwen35-9b-20261115-1714) | 2026-11-15 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 17.32 min |
| [Context: structured state](#run-009-ctx3-structured_state-qwen35-9b-20261115-1714) | 2026-11-15 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 15.94 min |
| [Context: structured state + ledger](#run-010-ctx3-structured_ledger-qwen35-9b-20261115-1714) | 2026-11-15 | Completed | `qwen3.5:9b` | 1/3 | 2 | 0 | 15.41 min |
| [Output cap 4,096 (control), task 23](#run-011-cap4k-task23-qwen35-9b-20261117-1607) | 2026-11-17 | Completed | `qwen3.5:9b` | 0/1 | 1 | 0 | 11.03 min |
| [Output cap 16,384, task 23](#run-012-cap16k-task23-qwen35-9b-20261117-1607) | 2026-11-17 | Completed | `qwen3.5:9b` | 0/1 | 1 | 0 | 17.59 min |
| [Auto-fix off, lint off](#run-013-hf-afoff-lintoff-qwen35-9b-20261117-2003) | 2026-11-17 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 13.17 min |
| [Auto-fix off, lint report](#run-014-hf-afoff-lintreport-qwen35-9b-20261117-2003) | 2026-11-17 | Completed | `qwen3.5:9b` | 1/3 | 2 | 0 | 13.41 min |
| [Auto-fix off, lint gate](#run-015-hf-afoff-lintgate-qwen35-9b-20261117-2003) | 2026-11-17 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 10.37 min |
| [Auto-fix on, lint off](#run-016-hf-afon-lintoff-qwen35-9b-20261117-2003) | 2026-11-17 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 9.97 min |
| [Auto-fix on, lint report](#run-017-hf-afon-lintreport-qwen35-9b-20261117-2003) | 2026-11-17 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 9.13 min |
| [Auto-fix on, lint gate](#run-018-hf-afon-lintgate-qwen35-9b-20261117-2003) | 2026-11-17 | Completed | `qwen3.5:9b` | 2/3 | 1 | 0 | 8.98 min |
| [Medium/Hard, full history, 4k cap](#run-l019-mh-full_history-af-gate-qwen35-9b-20261117-2313) | 2026-11-17 | Completed | `qwen3.5:9b` | 6/20 | 14 | 0 | 124.54 min |
| [Medium/Hard, structured state, 4k cap (stopped)](#run-l020-mh-structured_state-af-gate-qwen35-9b-20261117-2313-cap4k-interrupted) | 2026-11-18 | Interrupted | `qwen3.5:9b` | 5/11 finished (20 planned) | 6 | 0 | 56.57 min |
| [Medium/Hard 16k, full history (15 tasks)](#run-l021-mh16k-full_history-capped-rerun-af-gate-qwen35-9b-20261118-0223) | 2026-11-18 | Completed | `qwen3.5:9b` | 6/15 | 9 | 0 | 216.32 min |
| [Medium/Hard 16k, full history (5 tasks)](#run-l022-mh16k-full_history-remaining-af-gate-qwen35-9b-20261118-0223) | 2026-11-18 | Completed | `qwen3.5:9b` | 3/5 | 2 | 0 | 17.44 min |
| [Medium/Hard 16k, structured state](#run-l023-mh16k-structured_state-all-af-gate-qwen35-9b-20261118-0223) | 2026-11-18 | Completed | `qwen3.5:9b` | 9/20 | 11 | 0 | 181.65 min |
| [Medium/Hard 16k, structured ledger](#run-l024-mh16k-structured_ledger-all-af-gate-qwen35-9b-20261118-0223) | 2026-11-18 | Completed | `qwen3.5:9b` | 9/20 | 11 | 0 | 171.04 min |
| [Medium/Hard 16k, latest feedback](#run-l025-mh16k-latest_feedback-all-af-gate-qwen35-9b-20261118-0223) | 2026-11-18 | Completed | `qwen3.5:9b` | 9/20 | 11 | 0 | 216.41 min |
| [Medium/Hard 16k, LLM summary](#run-l026-mh16k-llm_summary-all-af-gate-qwen35-9b-20261118-0223) | 2026-11-18 | Completed | `qwen3.5:9b` | 8/20 | 12 | 0 | 162.57 min |
| [API deepseek-v4-flash: full_history](#run-019-api-full_history-all-af-gate-dsv4flash-20261118-0257) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 18/28 (64.3%) | 10 | 0 | 8.69 min |
| [API deepseek-v4-flash: structured_state](#run-020-api-structured_state-all-af-gate-dsv4flash-20261118-0257) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 18/28 (64.3%) | 10 | 0 | 8.33 min |
| [API deepseek-v4-flash: structured_ledger](#run-021-api-structured_ledger-all-af-gate-dsv4flash-20261118-0257) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 17/28 (60.7%) | 11 | 0 | 8.89 min |
| [API deepseek-v4-flash: latest_feedback](#run-022-api-latest_feedback-all-af-gate-dsv4flash-20261118-0257) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 21/28 (75.0%) | 7 | 0 | 9.36 min |
| [API deepseek-v4-flash: llm_summary](#run-023-api-llm_summary-all-af-gate-dsv4flash-20261118-0257) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 16/28 (57.1%) | 12 | 0 | 9.86 min |
| [API gpt-6-luna: full_history](#run-024-api-full_history-all-af-gate-gpt6luna-20261118-0307) | 2026-11-18 | Completed | `openai/gpt-6-luna` | 23/28 (82.1%) | 5 | 0 | 6.14 min |
| [API gpt-6-luna: structured_state](#run-025-api-structured_state-all-af-gate-gpt6luna-20261118-0307) | 2026-11-18 | Completed | `openai/gpt-6-luna` | 21/28 (75.0%) | 6 | 1 | 19.00 min |
| [API gpt-6-luna: structured_ledger](#run-026-api-structured_ledger-all-af-gate-gpt6luna-20261118-0307) | 2026-11-18 | Completed | `openai/gpt-6-luna` | 21/28 (75.0%) | 6 | 1 | 6.06 min |
| [API gpt-6-luna: latest_feedback](#run-027-api-latest_feedback-all-af-gate-gpt6luna-20261118-0307) | 2026-11-18 | Completed | `openai/gpt-6-luna` | 23/28 (82.1%) | 5 | 0 | 5.34 min |
| [API gpt-6-luna: llm_summary](#run-028-api-llm_summary-all-af-gate-gpt6luna-20261118-0307) | 2026-11-18 | Completed | `openai/gpt-6-luna` | 21/28 (75.0%) | 6 | 1 | 7.08 min |
| [API deepseek-v4-flash (DeepInfra), 5 trials: full_history](#run-029-api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 32/70 (45.7%) | 38 | 0 | 25.39 min |
| [API deepseek-v4-flash (DeepInfra), 5 trials: structured_state](#run-030-api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 22/70 (31.4%) | 48 | 0 | 22.49 min |
| [API deepseek-v4-flash (DeepInfra), 5 trials: structured_ledger](#run-031-api-structured_ledger-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 25/70 (35.7%) | 45 | 0 | 27.85 min |
| [API deepseek-v4-flash (DeepInfra), 5 trials: latest_feedback](#run-032-api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 31/70 (44.3%) | 39 | 0 | 31.53 min |
| [API deepseek-v4-flash (DeepInfra), 5 trials: llm_summary](#run-033-api-llm_summary-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103) | 2026-11-18 | Completed | `deepseek/deepseek-v4-flash` | 31/70 (44.3%) | 39 | 0 | 27.50 min |
| [API qwen3.5-9b (DeepInfra bf16), 28 tasks × 5 trials: full_history](#run-034-api-full_history-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148) | 2026-11-19 | Completed | `qwen/qwen3.5-9b` | 64/140 (45.7%) | 75 | 1 | 202.12 min |
| [API qwen3.5-9b (DeepInfra bf16), 28 tasks × 5 trials: structured_state](#run-035-api-structured_state-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148) | 2026-11-19 | Completed | `qwen/qwen3.5-9b` | 69/140 (49.3%) | 69 | 2 | 224.13 min |
| [API qwen3.5-9b (DeepInfra bf16), 28 tasks × 5 trials: structured_ledger](#run-036-api-structured_ledger-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148) | 2026-11-19 | Completed | `qwen/qwen3.5-9b` | 72/140 (51.4%) | 67 | 1 | 216.93 min |
| [API qwen3.5-9b (DeepInfra bf16), 28 tasks × 5 trials: latest_feedback](#run-037-api-latest_feedback-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148) | 2026-11-19 | Completed | `qwen/qwen3.5-9b` | 67/140 (47.9%) | 72 | 1 | 191.36 min |
| [API qwen3.5-9b (DeepInfra bf16), 28 tasks × 5 trials: llm_summary](#run-038-api-llm_summary-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148) | 2026-11-19 | Completed | `qwen/qwen3.5-9b` | 66/140 (47.1%) | 73 | 1 | 225.65 min |
| [Plan ablation, DeepSeek (DeepInfra fp8), 14 tasks × 5: full_history](#run-039-api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 36/70 (51.4%) | 34 | 0 | 26.4 min |
| [Plan ablation, DeepSeek: structured_state](#run-040-api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 24/70 (34.3%) | 46 | 0 | 22.2 min |
| [Plan ablation, DeepSeek: structured_plan](#run-041-api-structured_plan-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 25/70 (35.7%) | 45 | 0 | 24.6 min |
| [Mechanism ablation, DeepSeek: latest_feedback](#run-042-api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate2) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 29/70 (41.4%) | 41 | 0 | 28.3 min |
| [Mechanism ablation, DeepSeek: state_raw_feedback](#run-043-api-state_raw_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate2) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 27/70 (38.6%) | 43 | 0 | 25.6 min |
| [Mechanism ablation, DeepSeek: latest_feedback_flat](#run-044-api-latest_feedback_flat-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate2) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 26/70 (37.1%) | 44 | 0 | 29.1 min |
| [Turn test (pre-registered), DeepSeek: structured_turn](#run-045-api-structured_turn-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-turn) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 29/70 (41.4%) | 41 | 0 | 20.7 min |
| [Turn test (pre-registered), DeepSeek: structured_turn_code](#run-046-api-structured_turn_code-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-turn) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 22/70 (31.4%) | 48 | 0 | 21.0 min |
| [GPT-6 Luna, 28 tasks × 5: full_history](#run-047-api-full_history-all-x5-af-gate-gpt6luna-20261203-x5) | 2026-12-03 | Completed | `openai/gpt-6-luna` | 104/140 (74.3%) | 36 | 0 | 24.0 min |
| [GPT-6 Luna, 28 tasks × 5: structured_state](#run-048-api-structured_state-all-x5-af-gate-gpt6luna-20261203-x5) | 2026-12-03 | Completed | `openai/gpt-6-luna` | 105/140 (75.0%) | 34 | 1 | 24.6 min |
| [DeepSeek, 5 generations: full_history](#run-049-api-full_history-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 35/70 (50.0%) | 35 | 0 | 37.2 min |
| [DeepSeek, 5 generations: structured_state](#run-050-api-structured_state-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 29/70 (41.4%) | 41 | 0 | 28.7 min |
| [Llama-3.3-70B (DeepInfra turbo), 28 tasks × 5: full_history](#run-051-api-full_history-all-x5-af-gate-llama33-70b-20261203-x5) | 2026-12-03 | Completed | `meta-llama/llama-3.3-70b-instruct` | 66/140 (47.1%) | 74 | 0 | 225.6 min |
| [Llama-3.3-70B, 28 tasks × 5: structured_state](#run-052-api-structured_state-all-x5-af-gate-llama33-70b-20261203-x5) | 2026-12-03 | Completed | `meta-llama/llama-3.3-70b-instruct` | 68/140 (48.6%) | 72 | 0 | 202.2 min |
| [qwen3.5-9b (DeepInfra bf16 priority), 28 tasks × 5: full_history](#run-053-api-full_history-all-x5-af-gate-qwen35-9b-deepinfra-20261203-prio) | 2026-12-03 | Completed | `qwen/qwen3.5-9b` | 65/140 (46.4%) | 74 | 1 | 1121.4 min |
| [qwen3.5-9b (DeepInfra bf16 priority), 28 tasks × 5: structured_plan](#run-054-api-structured_plan-all-x5-af-gate-qwen35-9b-deepinfra-20261203-prio) | 2026-12-03 | Completed | `qwen/qwen3.5-9b` | 71/140 (50.7%) | 69 | 0 | 1117.2 min |
| [DeepSeek, 5 generations (replication): full_history](#run-055-api-full_history-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5b) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 46/70 (65.7%) | 24 | 0 | 33.2 min |
| [DeepSeek, 5 generations (replication): structured_state](#run-056-api-structured_state-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5b) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 34/70 (48.6%) | 36 | 0 | 28.0 min |
| [DeepSeek, other 14 tasks: full_history](#run-057-api-full_history-easy14-x5-af-gate-dsv4flash-deepinfra-20261203-easy) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 62/70 (88.6%) | 8 | 0 | 13.2 min |
| [DeepSeek, other 14 tasks: structured_state](#run-058-api-structured_state-easy14-x5-af-gate-dsv4flash-deepinfra-20261203-easy) | 2026-12-03 | Completed | `deepseek/deepseek-v4-flash` | 67/70 (95.7%) | 3 | 0 | 11.4 min |
| [H3: full_history, filters x10](#run-059-api-full_history-h3a-x10-af-gate-dsv4flash-deepinfra-20261205-0002) | 2026-12-05 | Completed | `deepseek/deepseek-v4-flash` | 24/40 (60.0%) | 15 | 1 | 0.4 min |
| [H3: structured_state, filters x10](#run-060-api-structured_state-h3a-x10-af-gate-dsv4flash-deepinfra-20261205-0002) | 2026-12-05 | Completed | `deepseek/deepseek-v4-flash` | 10/40 (25.0%) | 30 | 0 | 0.3 min |
| [H3: structured_lookup, filters x10](#run-061-api-structured_lookup-h3a-x10-af-gate-dsv4flash-deepinfra-20261205-0002) | 2026-12-05 | Completed | `deepseek/deepseek-v4-flash` | 24/40 (60.0%) | 16 | 0 | 0.3 min |
| [H3: full_history, other hard x5](#run-062-api-full_history-h3b-x5-af-gate-dsv4flash-deepinfra-20261205-0002) | 2026-12-05 | Completed | `deepseek/deepseek-v4-flash` | 26/50 (52.0%) | 24 | 0 | 0.4 min |
| [H3: structured_state, other hard x5](#run-063-api-structured_state-h3b-x5-af-gate-dsv4flash-deepinfra-20261205-0002) | 2026-12-05 | Completed | `deepseek/deepseek-v4-flash` | 22/50 (44.0%) | 28 | 0 | 0.4 min |
| [H3: structured_lookup, other hard x5](#run-064-api-structured_lookup-h3b-x5-af-gate-dsv4flash-deepinfra-20261205-0002) | 2026-12-05 | Completed | `deepseek/deepseek-v4-flash` | 22/50 (44.0%) | 28 | 0 | 0.4 min |
| [H4 qwen: full_history, filters x10](#run-065-api-full_history-h4a-x10-af-gate-qwen35-9b-deepinfra-20261205-h4) | 2026-12-05 | Completed | `qwen/qwen3.5-9b` | 30/40 (75.0%) | 10 | 0 | 10.8 min |
| [H4 qwen: structured_state, filters x10](#run-066-api-structured_state-h4a-x10-af-gate-qwen35-9b-deepinfra-20261205-h4) | 2026-12-05 | Completed | `qwen/qwen3.5-9b` | 32/40 (80.0%) | 8 | 0 | 15.7 min |
| [H4 qwen: structured_lookup, filters x10](#run-067-api-structured_lookup-h4a-x10-af-gate-qwen35-9b-deepinfra-20261205-h4) | 2026-12-05 | Completed | `qwen/qwen3.5-9b` | 32/40 (80.0%) | 8 | 0 | 19.6 min |
| [H4 Llama: full_history, filters x10](#run-068-api-full_history-h4a-x10-af-gate-llama33-70b-20261205-h4) | 2026-12-05 | Completed | `meta-llama/llama-3.3-70b-instruct` | 23/40 (57.5%) | 17 | 0 | 2.1 min |
| [H4 Llama: structured_state, filters x10](#run-069-api-structured_state-h4a-x10-af-gate-llama33-70b-20261205-h4) | 2026-12-05 | Completed | `meta-llama/llama-3.3-70b-instruct` | 16/40 (40.0%) | 24 | 0 | 1.7 min |
| [H4 Llama: structured_lookup, filters x10](#run-070-api-structured_lookup-h4a-x10-af-gate-llama33-70b-20261205-h4) | 2026-12-05 | Completed | `meta-llama/llama-3.3-70b-instruct` | 14/40 (35.0%) | 26 | 0 | 1.9 min |
| [H4 Luna: full_history, filters x10](#run-071-api-full_history-h4a-x10-af-gate-gpt6luna-20261205-h4) | 2026-12-05 | Completed | `openai/gpt-6-luna` | 36/40 (90.0%) | 0 | 4 | 1.4 min |
| [H4 Luna: structured_state, filters x10](#run-072-api-structured_state-h4a-x10-af-gate-gpt6luna-20261205-h4) | 2026-12-05 | Completed | `openai/gpt-6-luna` | 38/40 (95.0%) | 0 | 2 | 1.2 min |
| [H4 Luna: structured_lookup, filters x10](#run-073-api-structured_lookup-h4a-x10-af-gate-gpt6luna-20261205-h4) | 2026-12-05 | Completed | `openai/gpt-6-luna` | 38/40 (95.0%) | 0 | 2 | 0.3 min |
| [H4 qwen: full_history, Mixer+Subtractor x10](#run-074-api-full_history-h4b-x10-af-gate-qwen35-9b-deepinfra-20261205-h4) | 2026-12-05 | Completed | `qwen/qwen3.5-9b` | 5/20 (25.0%) | 15 | 0 | 18.7 min |
| [H4 qwen: structured_state, Mixer+Subtractor x10](#run-075-api-structured_state-h4b-x10-af-gate-qwen35-9b-deepinfra-20261205-h4) | 2026-12-05 | Completed | `qwen/qwen3.5-9b` | 6/20 (30.0%) | 14 | 0 | 21.5 min |
| [H4 qwen: structured_lookup, Mixer+Subtractor x10](#run-076-api-structured_lookup-h4b-x10-af-gate-qwen35-9b-deepinfra-20261205-h4) | 2026-12-05 | Completed | `qwen/qwen3.5-9b` | 8/20 (40.0%) | 11 | 1 | 61.7 min |

`Completed` means all planned attempts finished, regardless of how many circuits
passed. A failed attempt exhausted its generation/repair budget. Runner errors
and timeouts are recorded separately. Passes mean acceptance by the unchanged
upstream checkers; they are not independent certification of circuit correctness.

The pilot repeats tasks included in the full baseline. Keep their scores as
separate experiment results rather than combining them into one benchmark score.
The two manifests also record different model digests despite using the same
`qwen3.5:9b` tag. The reason for that difference is not recorded; use the digest
below when identifying a model snapshot.

## Shared configuration

| Setting | Value |
| --- | --- |
| Framework | AnalogCoder-Pro public generation/repair workflow |
| Upstream revision | `05542af46020e5c37d5a7e3ca79da9f24626e1c9` |
| Serving | Local Ollama, `http://127.0.0.1:11434` |
| Model size / quantization | 9.7B parameters / Q4_K_M |
| Trials per task | 1 |
| Generation budget per attempt | Initial generation + at most 2 repairs |
| Temperature | 0.5 |
| Base seed | 42 |
| Context limit | 16,384 tokens |
| Output limit per request | 4,096 tokens |
| Separate thinking mode | Disabled |
| Waveform-vision feedback | Enabled; called when requested by the upstream repair workflow |
| Python / PySpice / ngspice | Python 3.10.20 / PySpice 1.5 / ngspice 47 |

An attempt can contain multiple model calls. Waveform analysis is an additional
call and is included in the API-call and token totals below. Runtime is the sum
of recorded per-attempt wall times.

## Run 001: pilot-qwen35-9b

- Date: 2026-10-14.
- Status: **Completed**.
- Purpose: Verify local model generation, simulation, and checker execution on a
  small task set before the full baseline.
- Model: `qwen3.5:9b`, 9.7B, Q4_K_M.
- Recorded model digest:
  `6488c96fa5faab64bb65cbd30d4289e20e6130ef535a93ef9a49f42eda893ea7`.
- Tasks: 1 (common-source amplifier), 6 (NMOS inverter), and 10 (low-pass filter).
- Finished attempts: **3/3**.
- Passes: **3/3 (100.0%)**; first generation: **3**; after repair: **0**.
- Failed attempts: **0**. Runner errors/timeouts: **0**.
- API calls: **3**, including **0** waveform-vision calls.
- Tokens: **4,073 prompt + 3,258 output = 7,331 total**.
- Responses stopped at the output limit: **0**.
- Total attempt wall time: **211.253 seconds (3.52 minutes)**.
- Outcome: The three selected tasks passed. This pilot does not estimate the
  full benchmark's success rate.
- Evidence: [report](runs/analogcoder_pro/pilot-qwen35-9b/REPORT.md),
  [manifest](runs/analogcoder_pro/pilot-qwen35-9b/manifest.json),
  [results JSON](runs/analogcoder_pro/pilot-qwen35-9b/results.json),
  [results CSV](runs/analogcoder_pro/pilot-qwen35-9b/results.csv),
  [API records](runs/analogcoder_pro/pilot-qwen35-9b/api_calls/).

<!-- usage-accounting:pilot-qwen35-9b:start -->
### Usage accounting

Calls: 3. Token totals: complete.
Input: 4,073; cached: 847; uncached: 3,226; output: 3,258.
Prompt/KV cache token reuse rate: 20.80%; eligible calls: 3/3.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 4,073 | 847 | 3,258 | 3 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| system_instructions | unknown | 0/3 |
| task_specification | unknown | 0/3 |
| template_instructions | unknown | 0/9 |
<!-- usage-accounting:pilot-qwen35-9b:end -->

## Run 002: baseline-qwen35-9b-28tasks

- Date: 2026-10-14.
- Status: **Completed**.
- Purpose: Establish a first local-model baseline on all 28 selected generation
  tasks under one fixed configuration.
- Model: `qwen3.5:9b`, 9.7B, Q4_K_M.
- Recorded model digest:
  `c97eb11d70b1acdc88af01eef566c1fe4f7fbe93eb1afc06871132f293ff425a`.
- Tasks: 1-28, one attempt per task.
- Finished attempts: **28/28**.
- Passes: **14/28 (50.0%)**; first generation: **9**; after repair: **5**.
- Failed attempts: **14**. Runner errors/timeouts: **0**.
- API calls: **63**, including **1** waveform-vision call.
- Tokens: **231,860 prompt + 161,216 output = 393,076 total**.
- Responses stopped at the output limit: **20**, across **11 tasks**.
- Total attempt wall time: **8,211.132 seconds (136.85 minutes)**.
- Passed task IDs: **1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 15, 16, 19, 26**.
- Failed task IDs: **7, 9, 13, 14, 17, 18, 20, 21, 22, 23, 24, 25, 27, 28**.
- Evidence: [full report and per-task status](runs/analogcoder_pro/baseline-qwen35-9b-28tasks/REPORT.md),
  [manifest](runs/analogcoder_pro/baseline-qwen35-9b-28tasks/manifest.json),
  [results JSON](runs/analogcoder_pro/baseline-qwen35-9b-28tasks/results.json),
  [results CSV](runs/analogcoder_pro/baseline-qwen35-9b-28tasks/results.csv),
  [verification audit](runs/analogcoder_pro/baseline-qwen35-9b-28tasks/verification.json),
  [API records](runs/analogcoder_pro/baseline-qwen35-9b-28tasks/api_calls/).

### Observations

- Ten of the 14 failed tasks experienced at least one truncated response.
  Tasks 13 and 23 hit the output limit on all three generations. Some responses
  ended before complete circuit code was returned, leading to empty-code
  execution errors. These outcomes cannot establish that the model is unable
  to design those circuits.
- Other observed errors included undefined PySpice units (`volt`, `pf`),
  duplicate element names, and unsupported API use (`connect`).
- The comparator checker expects a voltage source named `Vin`. The Schmitt
  checker assumes an existing input voltage source with a `vin` name prefix.
  These contracts affected evaluation and are documented in the saved logs.
- Task 12 passed after waveform analysis and repair, exercising the local
  model's image-input path.
- The audit verified all 28 attempt records, 63 responses, token totals,
  the launcher hash, and 77 unchanged upstream source/assets in the run workspace.
- This is a single-attempt local baseline with a 4,096-token output cap.
  Comparison with paper-reported Pass@1/Pass@5 requires matching the evaluation
  protocol. A higher-output-budget experiment should have a new run ID and
  preserve this run's results.

<!-- usage-accounting:baseline-qwen35-9b-28tasks:start -->
### Usage accounting

Calls: 63. Token totals: complete.
Input: 231,860; cached: 112,874; uncached: 118,986; output: 161,216.
Prompt/KV cache token reuse rate: 48.68%; eligible calls: 63/63.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 35,148 | 19,945 | 72,668 | 28 | 0 USD (complete) |
| repair_generation | 34 | 195,960 | 92,929 | 88,220 | 34 | 0 USD (complete) |
| waveform_analysis | 1 | 752 | 0 | 328 | 1 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/62 |
| image | unknown | 0/1 |
| latest_diagnostics | unknown | 0/34 |
| prior_assistant_responses | unknown | 0/49 |
| prior_feedback | unknown | 0/15 |
| system_instructions | unknown | 0/63 |
| task_specification | unknown | 0/62 |
| template_instructions | unknown | 0/186 |
| waveform_text | unknown | 0/1 |
<!-- usage-accounting:baseline-qwen35-9b-28tasks:end -->

## Run 003: review-pilot-20261016

- Date: 2026-10-16.
- Status: **Completed**.
- Purpose: Review the live instrumented Pro launcher on the three pilot tasks.
  This is a separate smoke-test experiment, not an additional full-suite score.
- Model: `qwen3.5:9b`, 9.7B, Q4_K_M.
- Recorded model digest:
  `c97eb11d70b1acdc88af01eef566c1fe4f7fbe93eb1afc06871132f293ff425a`.
- Tasks: 1 (common-source amplifier), 6 (NMOS inverter), 10 (low-pass filter).
- Configuration: Same temperature, seed, context/output limits, generation budget,
  and thinking/vision settings as the shared configuration above.
- Instrumentation: `pro-stages-v1`, all five call sites patched in the runtime
  copy; original and runtime SHA-256 hashes are recorded in the manifest.
- Finished attempts: **3/3**.
- Passes: **3/3 (100.0%)**, all on the first generation.
- Failed attempts: **0**. Runner errors/timeouts: **0**.
- API calls: **3**, including **0** waveform-vision calls.
- Tokens: **4,073 prompt + 3,258 output = 7,331 total**.
- Cached input: **1,696**. Uncached input: **2,377**. Cache reuse: **41.64%**.
- Total attempt wall time: **174.268 seconds (2.90 minutes)**.
- Outcome: Explicitly labeled initial-generation calls and all three attempts
  completed successfully. Different cache state affects reuse; this result does
  not establish a model-quality improvement over the earlier pilot.
- Evidence (local only): [manifest](runs/analogcoder_pro/review-pilot-20261016/manifest.json),
  [results](runs/analogcoder_pro/review-pilot-20261016/results.json),
  [usage summary](runs/analogcoder_pro/review-pilot-20261016/usage/summary.json),
  [API records](runs/analogcoder_pro/review-pilot-20261016/api_calls/).

<!-- usage-accounting:review-pilot-20261016:start -->
### Usage accounting

Calls: 3. Token totals: complete.
Input: 4,073; cached: 1,696; uncached: 2,377; output: 3,258.
Prompt/KV cache token reuse rate: 41.64%; eligible calls: 3/3.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 4,073 | 1,696 | 3,258 | 3 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| system_instructions | unknown | 0/3 |
| task_specification | unknown | 0/3 |
| template_instructions | unknown | 0/9 |
<!-- usage-accounting:review-pilot-20261016:end -->

## Run 004: ctx-full_history-qwen35-9b-20261115

- Date: 2026-11-15.
- Status: **Interrupted** at the user's request, so that Ollama could be stopped.
- Purpose: First of a planned five-run sweep comparing repair-context modes on
  all 28 tasks (`--context-mode full_history`). The other four modes never started.
  The sweep was replaced by the three-task comparison in Runs 006–010.
- Model: `qwen3.5:9b`, digest `c97eb11d70b1acdc88af01eef566c1fe4f7fbe93eb1afc06871132f293ff425a`,
  Ollama 0.40.16.
- Configuration: same as the shared configuration above (vision enabled).
- Finished attempts: **8/28** (tasks 1–8). Passes: **7/8**; task 2 failed after
  three generations (no code, then a function-check failure). Task 2 passed on
  the first generation in Run 002, so single runs of the same task vary.
- Task 9 was running when the launcher was interrupted; its one unfinished call is
  recorded as `interrupted` with unknown usage.
- Finished-attempt tokens: **23,974 prompt + 27,309 output**, 10 API calls.
- Attempt wall time for the 8 finished tasks: **23.58 minutes**.
- This partial run is not a benchmark score and is not compared with Run 002.
- Evidence (local only): `runs/analogcoder_pro/ctx-full_history-qwen35-9b-20261115/`.

<!-- usage-accounting:ctx-full_history-qwen35-9b-20261115:start -->
### Usage accounting

Calls: 11. Token totals: partial observed subtotal.
Input: 23,974 (observed subtotal; 10/11 calls); cached: 15,172 (observed subtotal; 10/11 calls); uncached: 8,802 (observed subtotal; 10/11 calls); output: 27,309 (observed subtotal; 10/11 calls).
Prompt/KV cache token reuse rate: 63.29%; eligible calls: 10/11.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 9 | 10,938 | 8,323 | 21,216 | 8 | 0 USD (complete) |
| repair_generation | 2 | 13,036 | 6,849 | 6,093 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/11 |
| latest_diagnostics | unknown | 0/2 |
| prior_assistant_responses | unknown | 0/3 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/11 |
| task_specification | unknown | 0/11 |
| template_instructions | unknown | 0/33 |
<!-- usage-accounting:ctx-full_history-qwen35-9b-20261115:end -->

## Run 005: context-mode-smoke-tests-20261115

- Date: 2026-11-15.
- Status: **Completed**.
- Purpose: Check the new `structured_ledger` and `llm_summary` code paths with a
  live model before longer runs. Four one-task runs on task 7 (CMOS inverter).
- With the standard 4,096-token output cap, both modes passed task 7 on the first
  generation (1 call, 1,363 input + 3,584 output tokens each), so no repair
  request was sent. Task 7 failed all three generations in Run 002.
- To force repairs, both modes were rerun with a **512-token output cap**, which
  cuts every reply off before its code. Both failed after three generations, as
  intended:
  - `structured_ledger`: 3 calls. Repair requests were 1,462 and 1,471 input
    tokens and carried the derived state; the second set the repeated-failure flag.
  - `llm_summary`: 5 calls (3 generations + 2 summaries). Summary calls used 624
    and 1,166 input tokens and were recorded in the `context_summary` stage; no
    fallback occurred.
- These runs validate plumbing only. The 512-token runs are not comparable with
  any other experiment.
- Evidence (local only): `runs/analogcoder_pro/smoke-*-20261115-*`.

## Context-mode comparison: Runs 006–010

Five runs that differ only in `--context-mode`. Everything else matches the
shared configuration above: `qwen3.5:9b` (same digest as Run 002), temperature
0.5, seed 42, 16,384-token context, 4,096-token output cap, three generations
per attempt, vision enabled, one trial.

Tasks 14 (two-stage Miller amplifier), 18 (single-stage differential opamp),
and 24 (opamp integrator) were chosen because all three needed the full repair
budget in Run 002, with different failure types. A task that passes on the first
generation sends the same requests in every mode.

All five runs produced byte-identical first answers on all three tasks (3,691
input and 8,627 output tokens in each run). Differences therefore come from the
repair step. After the first repair the replies diverge, so later calls are not
paired across modes.

| Mode | Passed | Passing generation (14 / 18 / 24) | Calls | Input | Cached | Output | Total | Mean repair input |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `full_history` | 1/3 | 1 / – / – | 8 | 31,695 | 13,289 | 18,824 | 50,519 | 5,601 |
| `latest_feedback` | 1/3 | 2 / – / – | 9 | 28,399 | 18,855 | 20,270 | 48,669 | 4,118 |
| `llm_summary` | 2/3 | 2 / 1 / – | 13 | 27,513 | 6,361 | 20,748 | 48,261 | 2,366 |
| `structured_state` | 2/3 | 2 / 2 / – | 9 | 16,170 | 6,792 | 19,780 | 35,950 | 2,080 |
| `structured_ledger` | 1/3 | 1 / – / – | 8 | 14,289 | 9,649 | 19,195 | 33,484 | 2,120 |

Generation 0 is the initial answer; "–" means the task failed. `llm_summary`
calls include five summary calls (11,992 input + 1,052 output tokens). Its mean
repair input excludes them; adding them gives about 4,760 input tokens per repair.

Change relative to `full_history`:

| Mode | Repair-stage input | All input | Total tokens |
| --- | ---: | ---: | ---: |
| `latest_feedback` | −11.8% | −10.4% | −3.7% |
| `llm_summary` (summary calls included) | −14.9% | −13.2% | −4.5% |
| `structured_state` | −55.4% | −49.0% | −28.8% |
| `structured_ledger` | −62.2% | −54.9% | −33.7% |

Observations:

- **Structured modes keep repair requests small and flat.** In `full_history`, the
  second repair on tasks 18 and 24 reached 7,557 and 7,398 input tokens. Structured
  repair requests stayed between 1,450 and 2,695.
- **Dropping truncated replies matters most.** Task 18's first reply hit the
  4,096-token cap without code in every mode. The first repair request was 5,495
  input tokens in `full_history` and `latest_feedback`, which resend that reply,
  but 1,450–1,632 in the structured and summary modes, which do not.
- **The summary calls cancel the summary mode's savings.** Its repair calls were
  the second smallest (11,830 input), but the summary calls added 11,992 input
  tokens, mostly from reading earlier replies that were cut off at the cap.
- **Output is unchanged.** Output stayed between 18,824 and 20,748 tokens and is
  now 53–59% of the total in the structured modes. Context strategies reduce only
  input; truncated, looping replies are a separate problem.
- **Pass counts are inconclusive.** Every mode passed task 14 and failed task 24.
  Task 18 passed only in `llm_summary` and `structured_state`. With three tasks
  and one trial, this does not show that any mode changes success.
- **The ledger's extra features were not exercised.** No request rolled back and
  none carried a repeated-failure warning, so Run 010 effectively measured the
  structured state plus a short attempt list. Its task 14 passed one generation
  earlier than in Run 009 after the replies diverged, which is chance at n=1.
- Prompt-cache reuse (23–68%) depends on the server's cache state carried over
  from the previous run and is not compared between modes.

Reproduce the table from saved artifacts, without model calls:

```sh
P=runs/analogcoder_pro; S=qwen35-9b-20261115-1714
.venv/bin/python baselines/analogcoder_pro/compare_runs.py \
  $P/ctx3-full_history-$S $P/ctx3-latest_feedback-$S $P/ctx3-llm_summary-$S \
  $P/ctx3-structured_state-$S $P/ctx3-structured_ledger-$S
```

Local comparison export: `runs/analogcoder_pro/ctx3-comparison-20261115-1714.json`.

## Run 006: ctx3-full_history-qwen35-9b-20261115-1714

- Date: 2026-11-15. Status: **Completed**. Part of the
  [context-mode comparison](#context-mode-comparison-runs-006010).
- Mode: `--context-mode full_history`. Upstream behavior: every earlier answer and feedback message is resent.
- Tasks 14, 18, 24; one trial; settings as in the comparison above.
- Task 14 passed at generation 1 (one repair after a Python error). Task 18 failed: no code (truncated), then a node-naming error. Task 24 failed: Python error, then no code (truncated).
- Runner errors/timeouts: **0**.
- Evidence (local only): `runs/analogcoder_pro/ctx3-full_history-qwen35-9b-20261115-1714/`.

<!-- usage-accounting:ctx3-full_history-qwen35-9b-20261115-1714:start -->
### Usage accounting

Calls: 8. Token totals: complete.
Input: 31,695; cached: 13,289; uncached: 18,406; output: 18,824.
Prompt/KV cache token reuse rate: 41.93%; eligible calls: 8/8.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,691 | 846 | 8,627 | 3 | 0 USD (complete) |
| repair_generation | 5 | 28,004 | 12,443 | 10,197 | 5 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/8 |
| latest_diagnostics | unknown | 0/5 |
| prior_assistant_responses | unknown | 0/7 |
| prior_feedback | unknown | 0/2 |
| system_instructions | unknown | 0/8 |
| task_specification | unknown | 0/8 |
| template_instructions | unknown | 0/24 |
<!-- usage-accounting:ctx3-full_history-qwen35-9b-20261115-1714:end -->

## Run 007: ctx3-latest_feedback-qwen35-9b-20261115-1714

- Date: 2026-11-15. Status: **Completed**. Part of the
  [context-mode comparison](#context-mode-comparison-runs-006010).
- Mode: `--context-mode latest_feedback`. Only the latest answer and feedback follow the task prompt.
- Tasks 14, 18, 24; one trial; settings as in the comparison above.
- Task 14 passed at generation 2 (two Python errors first). Task 18 failed: no code, then a node-naming error. Task 24 failed: Python error, then a simulation failure.
- Runner errors/timeouts: **0**.
- Evidence (local only): `runs/analogcoder_pro/ctx3-latest_feedback-qwen35-9b-20261115-1714/`.

<!-- usage-accounting:ctx3-latest_feedback-qwen35-9b-20261115-1714:start -->
### Usage accounting

Calls: 9. Token totals: complete.
Input: 28,399; cached: 18,855; uncached: 9,544; output: 20,270.
Prompt/KV cache token reuse rate: 66.39%; eligible calls: 9/9.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,691 | 3,155 | 8,627 | 3 | 0 USD (complete) |
| repair_generation | 6 | 24,708 | 15,700 | 11,643 | 6 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/9 |
| latest_diagnostics | unknown | 0/6 |
| prior_assistant_responses | unknown | 0/6 |
| system_instructions | unknown | 0/9 |
| task_specification | unknown | 0/9 |
| template_instructions | unknown | 0/27 |
<!-- usage-accounting:ctx3-latest_feedback-qwen35-9b-20261115-1714:end -->

## Run 008: ctx3-llm_summary-qwen35-9b-20261115-1714

- Date: 2026-11-15. Status: **Completed**. Part of the
  [context-mode comparison](#context-mode-comparison-runs-006010).
- Mode: `--context-mode llm_summary`. A model-written summary of earlier attempts plus the latest code and feedback. Five extra summary calls.
- Tasks 14, 18, 24; one trial; settings as in the comparison above.
- Task 14 passed at generation 2. Task 18 passed at generation 1 after one repair following a truncated reply. Task 24 failed: Python error, then a simulation failure. No summary fell back.
- Runner errors/timeouts: **0**.
- Evidence (local only): `runs/analogcoder_pro/ctx3-llm_summary-qwen35-9b-20261115-1714/`.

<!-- usage-accounting:ctx3-llm_summary-qwen35-9b-20261115-1714:start -->
### Usage accounting

Calls: 13. Token totals: complete.
Input: 27,513; cached: 6,361; uncached: 21,152; output: 20,748.
Prompt/KV cache token reuse rate: 23.12%; eligible calls: 13/13.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| context_summary | 5 | 11,992 | 205 | 1,052 | 5 | 0 USD (complete) |
| initial_generation | 3 | 3,691 | 3,155 | 8,627 | 3 | 0 USD (complete) |
| repair_generation | 5 | 11,830 | 3,001 | 11,069 | 5 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| latest_diagnostics | unknown | 0/5 |
| system_instructions | unknown | 0/13 |
| task_specification | unknown | 0/3 |
| template_and_task_unseparated | unknown | 0/5 |
| template_instructions | unknown | 0/9 |
<!-- usage-accounting:ctx3-llm_summary-qwen35-9b-20261115-1714:end -->

## Run 009: ctx3-structured_state-qwen35-9b-20261115-1714

- Date: 2026-11-15. Status: **Completed**. Part of the
  [context-mode comparison](#context-mode-comparison-runs-006010).
- Mode: `--context-mode structured_state`. A structured state block (code, verified facts, failure class, trimmed evidence, instruction) replaces the history.
- Tasks 14, 18, 24; one trial; settings as in the comparison above.
- Task 14 passed at generation 2. Task 18 passed at generation 2 (no code, then a Python error). Task 24 failed: Python error, then a simulation failure.
- Runner errors/timeouts: **0**.
- Evidence (local only): `runs/analogcoder_pro/ctx3-structured_state-qwen35-9b-20261115-1714/`.

<!-- usage-accounting:ctx3-structured_state-qwen35-9b-20261115-1714:start -->
### Usage accounting

Calls: 9. Token totals: complete.
Input: 16,170; cached: 6,792; uncached: 9,378; output: 19,780.
Prompt/KV cache token reuse rate: 42.00%; eligible calls: 9/9.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,691 | 1,966 | 8,627 | 3 | 0 USD (complete) |
| repair_generation | 6 | 12,479 | 4,826 | 11,153 | 6 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| latest_diagnostics | unknown | 0/6 |
| system_instructions | unknown | 0/9 |
| task_specification | unknown | 0/3 |
| template_instructions | unknown | 0/9 |
<!-- usage-accounting:ctx3-structured_state-qwen35-9b-20261115-1714:end -->

## Run 010: ctx3-structured_ledger-qwen35-9b-20261115-1714

- Date: 2026-11-15. Status: **Completed**. Part of the
  [context-mode comparison](#context-mode-comparison-runs-006010).
- Mode: `--context-mode structured_ledger`. The structured state plus an attempt ledger, rollback, and repeated-failure warning.
- Tasks 14, 18, 24; one trial; settings as in the comparison above.
- Task 14 passed at generation 1. Task 18 failed: no code, then a Python error. Task 24 failed: Python error, then a simulation failure. No rollback or repeated-failure warning occurred.
- Runner errors/timeouts: **0**.
- Evidence (local only): `runs/analogcoder_pro/ctx3-structured_ledger-qwen35-9b-20261115-1714/`.

<!-- usage-accounting:ctx3-structured_ledger-qwen35-9b-20261115-1714:start -->
### Usage accounting

Calls: 8. Token totals: complete.
Input: 14,289; cached: 9,649; uncached: 4,640; output: 19,195.
Prompt/KV cache token reuse rate: 67.53%; eligible calls: 8/8.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,691 | 3,429 | 8,627 | 3 | 0 USD (complete) |
| repair_generation | 5 | 10,598 | 6,220 | 10,568 | 5 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| latest_diagnostics | unknown | 0/5 |
| system_instructions | unknown | 0/8 |
| task_specification | unknown | 0/3 |
| template_instructions | unknown | 0/9 |
<!-- usage-accounting:ctx3-structured_ledger-qwen35-9b-20261115-1714:end -->

## Output-cap test: Runs 011–012

Question: did the 4,096-token output cap cause failures on complex tasks?

Task 23 (Wien-bridge oscillator, a complex task) was chosen because in Run 002
all three replies opened a code block and were cut off at the cap before closing
it, while their text was not repetitive. Task 13 was not used: its cut-off
replies were repetition loops (35–58% unique lines), which a larger cap would
not fix.

Both runs use `full_history`, temperature 0.5, seed 42, vision enabled, three
generations, `qwen3.5:9b` (digest `c97eb11d70b1…`), Ollama 0.40.16. Run 011
repeats Run 002's settings in the same session as Run 012, so the comparison is
not affected by the October-to-November server change. Run 012 changes the cap
and the settings that must move with it:

| Setting | Run 011 (control) | Run 012 | Reason |
| --- | ---: | ---: | --- |
| `--max-tokens` | 4,096 | 16,384 | The change under test |
| `--context` | 16,384 | 65,536 | Full history can resend two long replies (about 53k tokens). The server shifts context silently when it overflows. |
| `--request-timeout` | 600 s | 1,800 s | A 16k-token reply takes about 14 minutes at ~20 tokens/s |
| `--attempt-timeout` | 1,800 s | 5,400 s | Three long replies plus simulation |

With 65,536 tokens of context the model used 7.8 GB, entirely on the GPU. No
call filled the context window.

| | Run 011 (4,096) | Run 012 (16,384) |
| --- | --- | --- |
| Result | Failed | Failed |
| Calls | 3 | 4 (includes one waveform-analysis call) |
| Generation 0 | Cut off at 4,096 tokens inside a code block → no code | **Finished** at 12,205 tokens with code → simulation failed (singular matrix at node `vm`, "timestep too small") |
| Generation 1 | Cut off at 4,096 → no code | 1,516 tokens → simulated and oscillated, but amplitude ~0 V (function check) |
| Generation 2 | Cut off at 4,096 → no code | 1,652 tokens → `SyntaxError`: `is=1e-14` in a diode model (`is` is a Python keyword) |
| Replies hitting the cap | 3 of 3 | 0 of 3 |
| Tokens (input + output) | 15,255 + 12,288 = 27,543 | 33,969 + 15,737 = 49,706 (+80%) |
| Attempt wall time | 662 s | 1,056 s |

Observations:

- **The cap was the cause of the "no code" failures on this task.** With the
  same seed, Run 011's first reply (12,749 characters) is an exact prefix of Run
  012's first reply (38,595 characters). The model was writing the same answer
  and was only stopped earlier. Given room, it finished and produced code on
  every generation.
- **Removing the cap did not make the task pass.** Each attempt failed at a later
  stage than before: a simulator convergence failure, then a working oscillator
  with near-zero amplitude, then a Python keyword slip. The last is the same kind
  of technical error noted in the failure analysis (unit names, duplicates).
- **The long first reply is mostly reasoning.** The first code block starts 15%
  into the 38,595-character reply, and only 84% of its lines are unique. Most of
  the 12,205 output tokens are planning text, not code.
- **Cost rose by 80% in tokens and 59% in time** for this attempt, without a pass.
- One task and one trial. This shows the cap blocked task 23 from producing
  code; it does not show how often a larger cap turns failures into passes.

Evidence (local only): `runs/analogcoder_pro/cap4k-task23-qwen35-9b-20261117-1607/`,
`runs/analogcoder_pro/cap16k-task23-qwen35-9b-20261117-1607/`.

## Run 011: cap4k-task23-qwen35-9b-20261117-1607

- Date: 2026-11-17. Status: **Completed**. Control for the
  [output-cap test](#output-cap-test-runs-011012).
- Settings as Run 002, task 23 only. Failed: all three replies hit the
  4,096-token cap inside an unclosed code block. Runner errors: **0**.

<!-- usage-accounting:cap4k-task23-qwen35-9b-20261117-1607:start -->
### Usage accounting

Calls: 3. Token totals: complete.
Input: 15,255; cached: 6,041; uncached: 9,214; output: 12,288.
Prompt/KV cache token reuse rate: 39.60%; eligible calls: 3/3.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 1 | 964 | 0 | 4,096 | 1 | 0 USD (complete) |
| repair_generation | 2 | 14,291 | 6,041 | 8,192 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| latest_diagnostics | unknown | 0/2 |
| prior_assistant_responses | unknown | 0/3 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/3 |
| task_specification | unknown | 0/3 |
| template_instructions | unknown | 0/9 |
<!-- usage-accounting:cap4k-task23-qwen35-9b-20261117-1607:end -->

## Run 012: cap16k-task23-qwen35-9b-20261117-1607

- Date: 2026-11-17. Status: **Completed**. Part of the
  [output-cap test](#output-cap-test-runs-011012).
- `--max-tokens 16384 --context 65536 --request-timeout 1800 --attempt-timeout 5400`;
  otherwise as Run 011. Failed after reaching simulation on every generation.
  Runner errors: **0**.

<!-- usage-accounting:cap16k-task23-qwen35-9b-20261117-1607:start -->
### Usage accounting

Calls: 4. Token totals: complete.
Input: 33,969; cached: 14,328; uncached: 19,641; output: 15,737.
Prompt/KV cache token reuse rate: 42.18%; eligible calls: 4/4.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 1 | 964 | 0 | 12,205 | 1 | 0 USD (complete) |
| repair_generation | 2 | 28,785 | 14,328 | 3,168 | 2 | 0 USD (complete) |
| waveform_analysis | 1 | 4,220 | 0 | 364 | 1 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/3 |
| image | unknown | 0/1 |
| latest_diagnostics | unknown | 0/2 |
| prior_assistant_responses | unknown | 0/3 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/4 |
| task_specification | unknown | 0/3 |
| template_instructions | unknown | 0/9 |
| waveform_text | unknown | 0/1 |
<!-- usage-accounting:cap16k-task23-qwen35-9b-20261117-1607:end -->

## Auto-fix and lint comparison: Runs 013–018

Question: does the zero-token auto-fix and lint layer ([docs/AUTOFIX.md](docs/AUTOFIX.md))
improve results on the live model?

Six runs, one per combination of `--autofix {off,on}` and `--lint {off,report,gate}`.
Everything else matches Run 002: `qwen3.5:9b` (digest `c97eb11d70b1…`), Ollama
0.40.16, `full_history`, temperature 0.5, seed 42, 16,384-token context, 4,096-token
output cap, three generations, vision enabled, one trial. Run 013 (both off) is the
baseline. Tasks, one per difficulty level:

- **7** (Easy, logical inverter): failed in Run 002 on `5.0 * volt`.
- **14** (Medium, two-stage Miller amplifier): failed on an undefined `pF` in every
  earlier run.
- **24** (Hard, opamp integrator, a complex task): failed on a duplicate `Xop`, an
  unregistered opamp subcircuit, and a simulator error with no reason given.

All six runs produced byte-identical first answers on all three tasks.

| Run | Auto-fix | Lint | Passed | Task 7 | Task 14 | Task 24 | Calls | Input | Output | Total tokens | Wall time |
| --- | --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 013 | off | off | 2/3 | gen 0 | gen 2 | failed | 7 | 21,861 | 15,021 | 36,882 | 790 s |
| 014 | off | report | 1/3 | gen 0 | failed | failed | 7 | 21,971 | 16,159 | 38,130 | 804 s |
| 015 | off | gate | 2/3 | gen 0 | gen 1 | failed | 6 | 14,956 | 12,440 | 27,396 | 622 s |
| 016 | on | off | 2/3 | gen 0 | **gen 0, after auto-fix** | failed | 5 | 11,704 | 11,764 | 23,468 | 598 s |
| 017 | on | report | 2/3 | gen 0 | **gen 0, after auto-fix** | failed | 5 | 11,835 | 11,223 | 23,058 | 548 s |
| 018 | on | gate | 2/3 | gen 0 | **gen 0, after auto-fix** | failed | 5 | 10,734 | 11,027 | 21,761 | 539 s |

"gen N" is the generation that passed (0 = first answer). Wall time is the sum of
attempt times.

| Run | Rewrites | Lint findings (generation: rule) | Generations gated |
| --- | --- | --- | --- |
| 013 | — | — (lint off) | — |
| 014 | — | task 14: 0 UNDEFINED-UNIT, 2 UNDEFINED-UNIT; task 24: 0 DUP-ELEMENT, 1 SUBCIRCUIT, 2 SYNTAX | 0 |
| 015 | — | task 14: 0 UNDEFINED-UNIT; task 24: 0 DUP-ELEMENT | 2 (task 14 gen 0, task 24 gen 0) |
| 016 | task 14 gen 0: `pF` → `u_pF` | — (lint off) | — |
| 017 | task 14 gen 0: `pF` → `u_pF` | task 24: 0 DUP-ELEMENT | 0 |
| 018 | task 14 gen 0: `pF` → `u_pF` | task 24: 0 DUP-ELEMENT | 1 (task 24 gen 0) |

Observations:

- **Auto-fix gives a controlled gain on task 14.** Every run received the same first
  answer. That answer fails only on `pF`. With auto-fix on, the harness rewrote it to
  `u_pF` and the task passed at generation 0 in all three runs (1 call, 4,084
  tokens). With auto-fix off, the same answer needed one or two repairs (9,719 and
  17,956 tokens) or failed. These passes are recorded as "pass after auto-fix"
  (`passed_with_raw_code: false`).
- **Tokens and time fell with auto-fix**, by 36–41% in total tokens (21,761–23,468 vs
  36,882) and 24–32% in wall time, all from task 14 stopping at the first answer.
- **The lint gate alone was suggestive.** In Run 015, task 14's first answer was not
  simulated; the model got "[LINT-UNDEFINED-UNIT] line 34: `pF` is not defined; use
  the PySpice unit u_pF" and passed at generation 1, against generation 2 in the
  baseline. With one trial this cannot be separated from sampling variation (next
  point).
- **Run 014 is a noise control, and it shows real noise.** `lint=report` only records
  findings, yet task 14 failed in Run 014 and passed in Run 013. The second requests
  differ in exactly one line: the absolute path of the run directory inside the
  traceback (`hf-afoff-lintoff-…` vs `hf-afoff-lintreport-…`). A different prompt
  gives a different sample, so results after the first repair can change with the
  output folder's name alone. Only the generation-0 comparison is fully controlled.
- **Task 7 was unaffected.** Its first answer passed in every run, so neither layer
  had anything to do. Run 002's `volt` slip did not recur in this session.
- **Task 24 failed everywhere.** Lint caught the duplicate `Xop` in the first answer
  (and, in Run 014, an unregistered subcircuit and a syntax error later), and the gate
  skipped two simulations. The remaining failures were simulator and behaviour
  errors, which this layer does not address.
- One trial on three tasks. The auto-fix effect on task 14 is deterministic for this
  first answer; the gate and pass-count differences need repeated trials.

Follow-ups suggested by this experiment: make conditions differ only in the tested
setting by giving every run the same workspace path (or stripping run paths from
`full_history` feedback), and repeat with 3–5 trials.

Reproduce the tables from saved artifacts:

```sh
P=runs/analogcoder_pro; S=qwen35-9b-20261117-2003
.venv/bin/python baselines/analogcoder_pro/compare_runs.py \
  $P/hf-afoff-lintoff-$S $P/hf-afoff-lintreport-$S $P/hf-afoff-lintgate-$S \
  $P/hf-afon-lintoff-$S $P/hf-afon-lintreport-$S $P/hf-afon-lintgate-$S
```

Local comparison export: `runs/analogcoder_pro/hf-comparison-20261117-2003.json`.

## Run 013: hf-afoff-lintoff-qwen35-9b-20261117-2003

- Date: 2026-11-17. Status: **Completed**. Part of the
  [auto-fix and lint comparison](#auto-fix-and-lint-comparison-runs-013018).
- `--autofix off --lint off`; tasks 7, 14, 24; settings as in the comparison above.
- Passes: **2/3**. Runner errors: **0**. Baseline. Task 7 passed at generation 0; task 14 passed at generation 2 (undefined `pF`, then a `TypeError` from `@` applied to a string); task 24 failed (duplicate element, then a simulation failure).
- Evidence (local only): `runs/analogcoder_pro/hf-afoff-lintoff-qwen35-9b-20261117-2003/`.

<!-- usage-accounting:hf-afoff-lintoff-qwen35-9b-20261117-2003:start -->
### Usage accounting

Calls: 7. Token totals: complete.
Input: 21,861; cached: 10,712; uncached: 11,149; output: 15,021.
Prompt/KV cache token reuse rate: 49.00%; eligible calls: 7/7.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,680 | 851 | 8,115 | 3 | 0 USD (complete) |
| repair_generation | 4 | 18,181 | 9,861 | 6,906 | 4 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/7 |
| latest_diagnostics | unknown | 0/4 |
| prior_assistant_responses | unknown | 0/6 |
| prior_feedback | unknown | 0/2 |
| system_instructions | unknown | 0/7 |
| task_specification | unknown | 0/7 |
| template_instructions | unknown | 0/21 |
<!-- usage-accounting:hf-afoff-lintoff-qwen35-9b-20261117-2003:end -->

## Run 014: hf-afoff-lintreport-qwen35-9b-20261117-2003

- Date: 2026-11-17. Status: **Completed**. Part of the
  [auto-fix and lint comparison](#auto-fix-and-lint-comparison-runs-013018).
- `--autofix off --lint report`; tasks 7, 14, 24; settings as in the comparison above.
- Passes: **1/3**. Runner errors: **0**. Findings recorded, flow unchanged. Task 14 failed after three generations; the only request difference from Run 013 is the run path in a traceback. Task 24 failed.
- Evidence (local only): `runs/analogcoder_pro/hf-afoff-lintreport-qwen35-9b-20261117-2003/`.

<!-- usage-accounting:hf-afoff-lintreport-qwen35-9b-20261117-2003:start -->
### Usage accounting

Calls: 7. Token totals: complete.
Input: 21,971; cached: 17,756; uncached: 4,215; output: 16,159.
Prompt/KV cache token reuse rate: 80.82%; eligible calls: 7/7.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,680 | 3,668 | 8,115 | 3 | 0 USD (complete) |
| repair_generation | 4 | 18,291 | 14,088 | 8,044 | 4 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/7 |
| latest_diagnostics | unknown | 0/4 |
| prior_assistant_responses | unknown | 0/6 |
| prior_feedback | unknown | 0/2 |
| system_instructions | unknown | 0/7 |
| task_specification | unknown | 0/7 |
| template_instructions | unknown | 0/21 |
<!-- usage-accounting:hf-afoff-lintreport-qwen35-9b-20261117-2003:end -->

## Run 015: hf-afoff-lintgate-qwen35-9b-20261117-2003

- Date: 2026-11-17. Status: **Completed**. Part of the
  [auto-fix and lint comparison](#auto-fix-and-lint-comparison-runs-013018).
- `--autofix off --lint gate`; tasks 7, 14, 24; settings as in the comparison above.
- Passes: **2/3**. Runner errors: **0**. Gate skipped simulation for task 14 generation 0 and task 24 generation 0. Task 14 passed at generation 1; task 24 failed.
- Evidence (local only): `runs/analogcoder_pro/hf-afoff-lintgate-qwen35-9b-20261117-2003/`.

<!-- usage-accounting:hf-afoff-lintgate-qwen35-9b-20261117-2003:start -->
### Usage accounting

Calls: 6. Token totals: complete.
Input: 14,956; cached: 11,281; uncached: 3,675; output: 12,440.
Prompt/KV cache token reuse rate: 75.43%; eligible calls: 6/6.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,680 | 3,668 | 8,115 | 3 | 0 USD (complete) |
| repair_generation | 3 | 11,276 | 7,613 | 4,325 | 3 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/6 |
| latest_diagnostics | unknown | 0/3 |
| prior_assistant_responses | unknown | 0/4 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/6 |
| task_specification | unknown | 0/6 |
| template_instructions | unknown | 0/18 |
<!-- usage-accounting:hf-afoff-lintgate-qwen35-9b-20261117-2003:end -->

## Run 016: hf-afon-lintoff-qwen35-9b-20261117-2003

- Date: 2026-11-17. Status: **Completed**. Part of the
  [auto-fix and lint comparison](#auto-fix-and-lint-comparison-runs-013018).
- `--autofix on --lint off`; tasks 7, 14, 24; settings as in the comparison above.
- Passes: **2/3**. Runner errors: **0**. Task 14 passed at generation 0 after auto-fix (`pF` → `u_pF`). Task 24 failed.
- Evidence (local only): `runs/analogcoder_pro/hf-afon-lintoff-qwen35-9b-20261117-2003/`.

<!-- usage-accounting:hf-afon-lintoff-qwen35-9b-20261117-2003:start -->
### Usage accounting

Calls: 5. Token totals: complete.
Input: 11,704; cached: 9,326; uncached: 2,378; output: 11,764.
Prompt/KV cache token reuse rate: 79.68%; eligible calls: 5/5.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,680 | 3,668 | 8,115 | 3 | 0 USD (complete) |
| repair_generation | 2 | 8,024 | 5,658 | 3,649 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/5 |
| latest_diagnostics | unknown | 0/2 |
| prior_assistant_responses | unknown | 0/3 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/5 |
| task_specification | unknown | 0/5 |
| template_instructions | unknown | 0/15 |
<!-- usage-accounting:hf-afon-lintoff-qwen35-9b-20261117-2003:end -->

## Run 017: hf-afon-lintreport-qwen35-9b-20261117-2003

- Date: 2026-11-17. Status: **Completed**. Part of the
  [auto-fix and lint comparison](#auto-fix-and-lint-comparison-runs-013018).
- `--autofix on --lint report`; tasks 7, 14, 24; settings as in the comparison above.
- Passes: **2/3**. Runner errors: **0**. Task 14 passed at generation 0 after auto-fix. Task 24 failed; its first answer had a duplicate-element finding, simulated anyway.
- Evidence (local only): `runs/analogcoder_pro/hf-afon-lintreport-qwen35-9b-20261117-2003/`.

<!-- usage-accounting:hf-afon-lintreport-qwen35-9b-20261117-2003:start -->
### Usage accounting

Calls: 5. Token totals: complete.
Input: 11,835; cached: 9,712; uncached: 2,123; output: 11,223.
Prompt/KV cache token reuse rate: 82.06%; eligible calls: 5/5.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,680 | 3,668 | 8,115 | 3 | 0 USD (complete) |
| repair_generation | 2 | 8,155 | 6,044 | 3,108 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/5 |
| latest_diagnostics | unknown | 0/2 |
| prior_assistant_responses | unknown | 0/3 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/5 |
| task_specification | unknown | 0/5 |
| template_instructions | unknown | 0/15 |
<!-- usage-accounting:hf-afon-lintreport-qwen35-9b-20261117-2003:end -->

## Run 018: hf-afon-lintgate-qwen35-9b-20261117-2003

- Date: 2026-11-17. Status: **Completed**. Part of the
  [auto-fix and lint comparison](#auto-fix-and-lint-comparison-runs-013018).
- `--autofix on --lint gate`; tasks 7, 14, 24; settings as in the comparison above.
- Passes: **2/3**. Runner errors: **0**. Task 14 passed at generation 0 after auto-fix. Gate skipped simulation for task 24 generation 0; task 24 failed.
- Evidence (local only): `runs/analogcoder_pro/hf-afon-lintgate-qwen35-9b-20261117-2003/`.

<!-- usage-accounting:hf-afon-lintgate-qwen35-9b-20261117-2003:start -->
### Usage accounting

Calls: 5. Token totals: complete.
Input: 10,734; cached: 9,326; uncached: 1,408; output: 11,027.
Prompt/KV cache token reuse rate: 86.88%; eligible calls: 5/5.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 3 | 3,680 | 3,668 | 8,115 | 3 | 0 USD (complete) |
| repair_generation | 2 | 7,054 | 5,658 | 2,912 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/5 |
| latest_diagnostics | unknown | 0/2 |
| prior_assistant_responses | unknown | 0/3 |
| prior_feedback | unknown | 0/1 |
| system_instructions | unknown | 0/5 |
| task_specification | unknown | 0/5 |
| template_instructions | unknown | 0/15 |
<!-- usage-accounting:hf-afon-lintgate-qwen35-9b-20261117-2003:end -->

## Cheap API model comparison: Runs 019–028

Question: how do two low-priced API models do on the full 28-task suite, and does
the repair-context mode change the result?

Two models were chosen from the OpenRouter catalog on 2026-11-18 for price, not
flagship status: `deepseek/deepseek-v4-flash` (catalog slug
`deepseek-v4-flash-20260423`; $0.09 input / $0.18 output per million tokens) and
`openai/gpt-6-luna` (slug `gpt-6-luna-20260922`; $0.10 / $0.50). Each ran all five
context modes once. Pass@1: one trial per task.

Shared settings: tasks 1–28, `--trials 1 --max-generations 3` (first answer plus up
to two repairs), temperature 0.5, seed 42, `--autofix on --lint gate`, thinking off,
vision off (DeepSeek V4 Flash has no image input, so both models ran text-only).
Output cap: half of each model's advertised maximum completion length, 196,608
tokens for DeepSeek and 64,000 for GPT-6 Luna, so no reply was cut short by a
4,096-style cap. Upstream revision `05542af`; launcher at commit `277a933` plus
uncommitted working-tree changes. Script: `runs/analogcoder_pro/sweep_api_cheap.sh`.

| Model | Mode | Pass@1 | First answer | After repair | Runner errors | Calls | Input | Cached input | Output | Cost (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| deepseek-v4-flash | full_history | 18/28 (64.3%) | 17 | 1 | 0 | 49 | 87,438 | 48,128 | 41,945 | 0.0131 |
| deepseek-v4-flash | structured_state | 18/28 (64.3%) | 17 | 1 | 0 | 49 | 68,472 | 31,744 | 38,711 | 0.0122 |
| deepseek-v4-flash | structured_ledger | 17/28 (60.7%) | 13 | 4 | 0 | 57 | 86,976 | 47,616 | 42,831 | 0.0145 |
| deepseek-v4-flash | latest_feedback | 21/28 (75.0%) | 15 | 6 | 0 | 50 | 81,716 | 48,128 | 48,350 | 0.0138 |
| deepseek-v4-flash | llm_summary | 16/28 (57.1%) | 16 | 0 | 0 | 76 | 100,601 | 57,600 | 50,445 | 0.0163 |
| gpt-6-luna | full_history | 23/28 (82.1%) | 20 | 3 | 0 | 41 | 62,509 | 37,224 | 29,567 | 0.0181 |
| gpt-6-luna | structured_state | 21/28 (75.0%) | 19 | 2 | 1 | 42 | 55,268 | 26,272 | 152,732 | 0.0801 |
| gpt-6-luna | structured_ledger | 21/28 (75.0%) | 18 | 3 | 1 | 44 | 59,138 | 26,272 | 30,237 | 0.0193 |
| gpt-6-luna | latest_feedback | 23/28 (82.1%) | 20 | 3 | 0 | 43 | 61,021 | 36,766 | 26,337 | 0.0164 |
| gpt-6-luna | llm_summary | 21/28 (75.0%) | 19 | 2 | 1 | 60 | 73,575 | 27,576 | 34,649 | 0.0230 |

Cost is the sum of the `usage.cost` values OpenRouter returned per call. Calls
that failed with an HTTP error returned no cost.
The ten runs cost $0.227 in total. Calls include `llm_summary`'s extra summary
calls (24 for DeepSeek, 16 for GPT-6 Luna).

Failed or errored tasks:

| Model | Every mode | Some modes |
| --- | --- | --- |
| deepseek-v4-flash | 2, 13, 24, 25, 28 | 10, 11, 12, 16, 17, 18, 22, 23, 27 |
| gpt-6-luna | 17, 24, 25, 28 | 2, 8, 19, 22, 23, 27 |

Observations:

- **GPT-6 Luna passed more circuits in every mode**: 21–23 of 28, against 16–21
  for DeepSeek V4 Flash. It also used fewer input tokens (55–74K against 68–101K),
  because it needed fewer repairs. Per run it cost slightly more, $0.016–0.023
  against $0.012–0.016, except for the structured-state run (next point).
- **The first answer did most of the work.** First-answer passes were 18–20 for
  GPT-6 Luna and 13–17 for DeepSeek, with 0–6 more after repair.
- **No context mode is shown to be better.** Within one model, the first request of
  every task is the same in every mode (same prompt, same seed), yet first-answer
  passes varied by 4 tasks for DeepSeek (13–17) and 2 for GPT-6 Luna (18–20). This is
  sampling noise: OpenRouter does not guarantee the seed, and DeepSeek requests were
  served by five or six different providers (DeepInfra, Venice, Wafer, Relace,
  GMICloud, Mancer). Differences between modes are the same size. DeepSeek's
  latest_feedback run did get the most repair passes (6), which is worth repeating
  with more trials.
- **Uncapped output can loop.** In GPT-6 Luna's structured-state run, the first
  answers to tasks 9 and 27 kept emitting `\` lines until the 64,000-token cap
  (108K characters, 6–7 minutes each). They cost $0.064 of that run's $0.080 and
  account for 128,000 of its 152,732 output tokens. Both still passed because the
  code block came before the loop. The same first requests ended normally in the
  other four modes.
- **GPT-6 Luna's runner errors are provider-side rejections, not circuit failures.**
  Three runs each lost one task to an HTTP 400 on the first request: tasks 22 and 25
  were rejected as "potentially violating our usage policy" (OpenAI's moderation),
  and task 19 got a 400 with no message recorded. Three of sixteen summary calls in
  `llm_summary` also got a 400 and fell back to latest-feedback context. Two such
  requests resent by hand (a first request and a summary request) succeeded. Under Pass@1 these count as non-successes.
- **Opamp integrator, differentiator, and Schmitt trigger (24, 25, 28) failed for
  both models in every mode.**
- **Auto-fix rarely fired**: one task in four of the ten runs. In three runs it
  produced the passing code (DeepSeek structured_ledger and llm_summary, GPT-6 Luna
  llm_summary).
- Not comparable with Run 002 (`qwen3.5:9b`, 14/28): that run had no auto-fix or lint,
  a 4,096-token cap, vision on, and full history only.

Execution notes:

- A first attempt ran all ten runs in parallel. DeepSeek's five runs finished
  cleanly. GPT-6 Luna's five hit OpenRouter's new-account rate limit (HTTP 429,
  `limit_source: openrouter_new_account`) on many first requests. Those five runs
  were stopped, kept as `api-*-gpt6luna-20261118-0257-429-interrupted`, and excluded.
  GPT-6 Luna then reran one mode at a time (`ONLY=gpt6luna SEQUENTIAL=1`), with no 429.
- DeepSeek's wall times were measured with ten runs sharing the machine, and a
  local Ollama sweep was also running throughout. Wall time here reflects the API,
  not local decoding.

Reproduce the token and auto-fix tables from saved artifacts (the first five rows are
DeepSeek, the last five GPT-6 Luna; cost comes from each call's saved `usage.cost`):

```sh
P=runs/analogcoder_pro
.venv/bin/python baselines/analogcoder_pro/compare_runs.py \
  $P/api-*-all-af-gate-dsv4flash-20261118-0257 $P/api-*-all-af-gate-gpt6luna-20261118-0307
```

## Run 019: api-full_history-all-af-gate-dsv4flash-20261118-0257

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `deepseek/deepseek-v4-flash` via OpenRouter; `--context-mode full_history`; tasks 1–28; settings as in the comparison above.
- Passes: **18/28 (64.3%)**; first generation: **17**; after repair: **1**.
- Failed attempts: **10** (2, 10, 12, 13, 17, 18, 23, 24, 25, 28). Runner errors: **0**.
- API calls: **49**. Tokens: **87,438 input + 41,945 output**. Attempt wall time: **521.6 s**.
- Evidence (local only): `runs/analogcoder_pro/api-full_history-all-af-gate-dsv4flash-20261118-0257/`.

<!-- usage-accounting:api-full_history-all-af-gate-dsv4flash-20261118-0257:start -->
### Usage accounting

Calls: 49. Token totals: complete.
Input: 87,438; cached: 48,128; uncached: 39,310; output: 41,945.
Prompt/KV cache token reuse rate: 55.04%; eligible calls: 49/49.
API cost known subtotal: 0.0131182251 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 33,381 | 18,688 | 23,503 | 28 | 0.0068109663 USD (complete) |
| repair_generation | 21 | 54,057 | 29,440 | 18,442 | 21 | 0.0063072588 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/49 |
| latest_diagnostics | unknown | 0/21 |
| prior_assistant_responses | unknown | 0/31 |
| prior_feedback | unknown | 0/10 |
| task_specification | unknown | 0/49 |
| template_instructions | unknown | 0/147 |
<!-- usage-accounting:api-full_history-all-af-gate-dsv4flash-20261118-0257:end -->

## Run 020: api-structured_state-all-af-gate-dsv4flash-20261118-0257

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `deepseek/deepseek-v4-flash` via OpenRouter; `--context-mode structured_state`; tasks 1–28; settings as in the comparison above.
- Passes: **18/28 (64.3%)**; first generation: **17**; after repair: **1**.
- Failed attempts: **10** (2, 11, 12, 13, 17, 22, 23, 24, 25, 28). Runner errors: **0**.
- API calls: **49**. Tokens: **68,472 input + 38,711 output**. Attempt wall time: **499.5 s**.
- Evidence (local only): `runs/analogcoder_pro/api-structured_state-all-af-gate-dsv4flash-20261118-0257/`.

<!-- usage-accounting:api-structured_state-all-af-gate-dsv4flash-20261118-0257:start -->
### Usage accounting

Calls: 49. Token totals: complete.
Input: 68,472; cached: 31,744; uncached: 36,728; output: 38,711.
Prompt/KV cache token reuse rate: 46.36%; eligible calls: 49/49.
API cost known subtotal: 0.0122117883 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 33,381 | 14,592 | 24,208 | 28 | 0.0068490449 USD (complete) |
| repair_generation | 21 | 35,091 | 17,152 | 14,503 | 21 | 0.0053627434 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/28 |
| latest_diagnostics | unknown | 0/21 |
| task_specification | unknown | 0/28 |
| template_instructions | unknown | 0/84 |
<!-- usage-accounting:api-structured_state-all-af-gate-dsv4flash-20261118-0257:end -->

## Run 021: api-structured_ledger-all-af-gate-dsv4flash-20261118-0257

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `deepseek/deepseek-v4-flash` via OpenRouter; `--context-mode structured_ledger`; tasks 1–28; settings as in the comparison above.
- Passes: **17/28 (60.7%)**; first generation: **13**; after repair: **4**.
- Failed attempts: **11** (2, 10, 11, 12, 13, 16, 22, 24, 25, 27, 28). Runner errors: **0**.
- API calls: **57**. Tokens: **86,976 input + 42,831 output**. Attempt wall time: **533.2 s**.
- Evidence (local only): `runs/analogcoder_pro/api-structured_ledger-all-af-gate-dsv4flash-20261118-0257/`.

<!-- usage-accounting:api-structured_ledger-all-af-gate-dsv4flash-20261118-0257:start -->
### Usage accounting

Calls: 57. Token totals: complete.
Input: 86,976; cached: 47,616; uncached: 39,360; output: 42,831.
Prompt/KV cache token reuse rate: 54.75%; eligible calls: 57/57.
API cost known subtotal: 0.0144849334 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 33,381 | 20,480 | 23,668 | 28 | 0.0067595500 USD (complete) |
| repair_generation | 29 | 53,595 | 27,136 | 19,163 | 29 | 0.0077253834 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/28 |
| latest_diagnostics | unknown | 0/29 |
| task_specification | unknown | 0/28 |
| template_instructions | unknown | 0/84 |
<!-- usage-accounting:api-structured_ledger-all-af-gate-dsv4flash-20261118-0257:end -->

## Run 022: api-latest_feedback-all-af-gate-dsv4flash-20261118-0257

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `deepseek/deepseek-v4-flash` via OpenRouter; `--context-mode latest_feedback`; tasks 1–28; settings as in the comparison above.
- Passes: **21/28 (75.0%)**; first generation: **15**; after repair: **6**.
- Failed attempts: **7** (2, 13, 22, 23, 24, 25, 28). Runner errors: **0**.
- API calls: **50**. Tokens: **81,716 input + 48,350 output**. Attempt wall time: **561.9 s**.
- Evidence (local only): `runs/analogcoder_pro/api-latest_feedback-all-af-gate-dsv4flash-20261118-0257/`.

<!-- usage-accounting:api-latest_feedback-all-af-gate-dsv4flash-20261118-0257:start -->
### Usage accounting

Calls: 50. Token totals: complete.
Input: 81,716; cached: 48,128; uncached: 33,588; output: 48,350.
Prompt/KV cache token reuse rate: 58.90%; eligible calls: 50/50.
API cost known subtotal: 0.0137901860 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 33,381 | 25,600 | 24,360 | 28 | 0.0065848454 USD (complete) |
| repair_generation | 22 | 48,335 | 22,528 | 23,990 | 22 | 0.0072053406 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/50 |
| latest_diagnostics | unknown | 0/22 |
| prior_assistant_responses | unknown | 0/22 |
| task_specification | unknown | 0/50 |
| template_instructions | unknown | 0/150 |
<!-- usage-accounting:api-latest_feedback-all-af-gate-dsv4flash-20261118-0257:end -->

## Run 023: api-llm_summary-all-af-gate-dsv4flash-20261118-0257

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `deepseek/deepseek-v4-flash` via OpenRouter; `--context-mode llm_summary`; tasks 1–28; settings as in the comparison above.
- Passes: **16/28 (57.1%)**; first generation: **16**; after repair: **0**.
- Failed attempts: **12** (2, 10, 11, 12, 13, 16, 17, 18, 22, 24, 25, 28). Runner errors: **0**.
- API calls: **76**. Tokens: **100,601 input + 50,445 output**. Attempt wall time: **591.8 s**.
- Evidence (local only): `runs/analogcoder_pro/api-llm_summary-all-af-gate-dsv4flash-20261118-0257/`.

<!-- usage-accounting:api-llm_summary-all-af-gate-dsv4flash-20261118-0257:start -->
### Usage accounting

Calls: 76. Token totals: complete.
Input: 100,601; cached: 57,600; uncached: 43,001; output: 50,445.
Prompt/KV cache token reuse rate: 57.26%; eligible calls: 76/76.
API cost known subtotal: 0.0163133141 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| context_summary | 24 | 20,621 | 3,328 | 4,179 | 24 | 0.0025689249 USD (complete) |
| initial_generation | 28 | 33,381 | 28,928 | 24,431 | 28 | 0.0062532404 USD (complete) |
| repair_generation | 24 | 46,599 | 25,344 | 21,835 | 24 | 0.0074911488 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/28 |
| latest_diagnostics | unknown | 0/24 |
| system_instructions | unknown | 0/24 |
| task_specification | unknown | 0/28 |
| template_and_task_unseparated | unknown | 0/24 |
| template_instructions | unknown | 0/84 |
<!-- usage-accounting:api-llm_summary-all-af-gate-dsv4flash-20261118-0257:end -->

## Run 024: api-full_history-all-af-gate-gpt6luna-20261118-0307

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `openai/gpt-6-luna` via OpenRouter; `--context-mode full_history`; tasks 1–28; settings as in the comparison above.
- Passes: **23/28 (82.1%)**; first generation: **20**; after repair: **3**.
- Failed attempts: **5** (8, 17, 24, 25, 28). Runner errors: **0**.
- API calls: **41**. Tokens: **62,509 input + 29,567 output**. Attempt wall time: **368.4 s**.
- Evidence (local only): `runs/analogcoder_pro/api-full_history-all-af-gate-gpt6luna-20261118-0307/`.

<!-- usage-accounting:api-full_history-all-af-gate-gpt6luna-20261118-0307:start -->
### Usage accounting

Calls: 41. Token totals: complete.
Input: 62,509; cached: 37,224; uncached: 7,394; output: 29,567.
Prompt/KV cache token reuse rate: 59.55%; eligible calls: 41/41.
API cost known subtotal: 0.018131515 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 33,627 | 23,638 | 22,279 | 28 | 0.012440630 USD (complete) |
| repair_generation | 13 | 28,882 | 13,586 | 7,288 | 13 | 0.005690885 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/41 |
| latest_diagnostics | unknown | 0/13 |
| prior_assistant_responses | unknown | 0/18 |
| prior_feedback | unknown | 0/5 |
| system_instructions | unknown | 0/41 |
| task_specification | unknown | 0/41 |
| template_instructions | unknown | 0/123 |
<!-- usage-accounting:api-full_history-all-af-gate-gpt6luna-20261118-0307:end -->

## Run 025: api-structured_state-all-af-gate-gpt6luna-20261118-0307

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `openai/gpt-6-luna` via OpenRouter; `--context-mode structured_state`; tasks 1–28; settings as in the comparison above.
- Passes: **21/28 (75.0%)**; first generation: **19**; after repair: **2**.
- Failed attempts: **6** (2, 8, 17, 24, 25, 28). Runner errors: **1** (22).
- API calls: **42**. Tokens: **55,268 input + 152,732 output**. Attempt wall time: **1140.0 s**.
- Runner error: task 22, OpenAI rejected the initial prompt as "potentially violating our usage policy" (HTTP 400). Tasks 9 and 27 each returned a 64,000-token reply that ended in repeated `\` lines (`finish_reason: length`, 384–447 s, $0.032 each); both still passed because the code block came before the loop.
- Evidence (local only): `runs/analogcoder_pro/api-structured_state-all-af-gate-gpt6luna-20261118-0307/`.

<!-- usage-accounting:api-structured_state-all-af-gate-gpt6luna-20261118-0307:start -->
### Usage accounting

Calls: 42. Token totals: partial observed subtotal.
Input: 55,268 (observed subtotal; 41/42 calls); cached: 26,272 (observed subtotal; 41/42 calls); uncached: 6,483 (observed subtotal; 41/42 calls); output: 152,732 (observed subtotal; 41/42 calls).
Prompt/KV cache token reuse rate: 47.54%; eligible calls: 41/42.
API cost known subtotal: 0.080091145 USD (partial; unknown remainder).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 32,713 | 26,272 | 144,839 | 27 | 0.07332632 USD (partial) |
| repair_generation | 14 | 22,555 | 0 | 7,893 | 14 | 0.006764825 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/28 |
| latest_diagnostics | unknown | 0/14 |
| system_instructions | unknown | 0/42 |
| task_specification | unknown | 0/28 |
| template_instructions | unknown | 0/84 |
<!-- usage-accounting:api-structured_state-all-af-gate-gpt6luna-20261118-0307:end -->

## Run 026: api-structured_ledger-all-af-gate-gpt6luna-20261118-0307

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `openai/gpt-6-luna` via OpenRouter; `--context-mode structured_ledger`; tasks 1–28; settings as in the comparison above.
- Passes: **21/28 (75.0%)**; first generation: **18**; after repair: **3**.
- Failed attempts: **6** (8, 17, 22, 23, 24, 28). Runner errors: **1** (25).
- API calls: **44**. Tokens: **59,138 input + 30,237 output**. Attempt wall time: **363.8 s**.
- Runner error: task 25, OpenAI usage-policy rejection of the initial prompt (HTTP 400).
- Evidence (local only): `runs/analogcoder_pro/api-structured_ledger-all-af-gate-gpt6luna-20261118-0307/`.

<!-- usage-accounting:api-structured_ledger-all-af-gate-gpt6luna-20261118-0307:start -->
### Usage accounting

Calls: 44. Token totals: partial observed subtotal.
Input: 59,138 (observed subtotal; 43/44 calls); cached: 26,272 (observed subtotal; 43/44 calls); uncached: 6,495 (observed subtotal; 43/44 calls); output: 30,237 (observed subtotal; 43/44 calls).
Prompt/KV cache token reuse rate: 44.42%; eligible calls: 43/44.
API cost known subtotal: 0.019327095 USD (partial; unknown remainder).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 32,719 | 26,272 | 19,100 | 27 | 0.01045742 USD (partial) |
| repair_generation | 16 | 26,419 | 0 | 11,137 | 16 | 0.008869675 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/28 |
| latest_diagnostics | unknown | 0/16 |
| system_instructions | unknown | 0/44 |
| task_specification | unknown | 0/28 |
| template_instructions | unknown | 0/84 |
<!-- usage-accounting:api-structured_ledger-all-af-gate-gpt6luna-20261118-0307:end -->

## Run 027: api-latest_feedback-all-af-gate-gpt6luna-20261118-0307

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `openai/gpt-6-luna` via OpenRouter; `--context-mode latest_feedback`; tasks 1–28; settings as in the comparison above.
- Passes: **23/28 (82.1%)**; first generation: **20**; after repair: **3**.
- Failed attempts: **5** (2, 17, 24, 25, 28). Runner errors: **0**.
- API calls: **43**. Tokens: **61,021 input + 26,337 output**. Attempt wall time: **320.6 s**.
- Evidence (local only): `runs/analogcoder_pro/api-latest_feedback-all-af-gate-gpt6luna-20261118-0307/`.

<!-- usage-accounting:api-latest_feedback-all-af-gate-gpt6luna-20261118-0307:start -->
### Usage accounting

Calls: 43. Token totals: complete.
Input: 61,021; cached: 36,766; uncached: 7,400; output: 26,337.
Prompt/KV cache token reuse rate: 60.25%; eligible calls: 43/43.
API cost known subtotal: 0.016383035 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 28 | 33,627 | 26,272 | 18,606 | 28 | 0.01030122 USD (complete) |
| repair_generation | 15 | 27,394 | 10,494 | 7,731 | 15 | 0.006081815 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/43 |
| latest_diagnostics | unknown | 0/15 |
| prior_assistant_responses | unknown | 0/15 |
| system_instructions | unknown | 0/43 |
| task_specification | unknown | 0/43 |
| template_instructions | unknown | 0/129 |
<!-- usage-accounting:api-latest_feedback-all-af-gate-gpt6luna-20261118-0307:end -->

## Run 028: api-llm_summary-all-af-gate-gpt6luna-20261118-0307

- Date: 2026-11-18. Status: **Completed**. Part of the [cheap API model comparison](#cheap-api-model-comparison-runs-019028).
- Model: `openai/gpt-6-luna` via OpenRouter; `--context-mode llm_summary`; tasks 1–28; settings as in the comparison above.
- Passes: **21/28 (75.0%)**; first generation: **19**; after repair: **2**.
- Failed attempts: **6** (8, 17, 24, 25, 27, 28). Runner errors: **1** (19).
- API calls: **60**. Tokens: **73,575 input + 34,649 output**. Attempt wall time: **424.7 s**.
- Runner error: task 19, HTTP 400 from OpenAI on the initial request. 3 of 16 summary calls (tasks 8, 17, 24) also returned HTTP 400; those repairs fell back to latest-feedback context as designed.
- Evidence (local only): `runs/analogcoder_pro/api-llm_summary-all-af-gate-gpt6luna-20261118-0307/`.

<!-- usage-accounting:api-llm_summary-all-af-gate-gpt6luna-20261118-0307:start -->
### Usage accounting

Calls: 60. Token totals: partial observed subtotal.
Input: 73,575 (observed subtotal; 56/60 calls); cached: 27,576 (observed subtotal; 56/60 calls); uncached: 12,336 (observed subtotal; 56/60 calls); output: 34,649 (observed subtotal; 56/60 calls).
Prompt/KV cache token reuse rate: 37.48%; eligible calls: 56/60.
API cost known subtotal: 0.023041735 USD (partial; unknown remainder).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| context_summary | 16 | 12,859 | 0 | 2,451 | 13 | 0.002709475 USD (partial) |
| initial_generation | 28 | 32,287 | 24,935 | 19,891 | 27 | 0.01093005 USD (partial) |
| repair_generation | 16 | 28,429 | 2,641 | 12,307 | 16 | 0.009402210 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/31 |
| latest_diagnostics | unknown | 0/16 |
| prior_assistant_responses | unknown | 0/3 |
| system_instructions | unknown | 0/60 |
| task_specification | unknown | 0/31 |
| template_and_task_unseparated | unknown | 0/16 |
| template_instructions | unknown | 0/93 |
<!-- usage-accounting:api-llm_summary-all-af-gate-gpt6luna-20261118-0307:end -->

## Five-trial rerun of failed tasks: Runs 029–033

Question: in Runs 019–028, could single-trial noise explain why no context mode beat
full history? Rerun the hard tasks five times with a fixed provider and compare means.

Model `deepseek/deepseek-v4-flash`, now pinned with `--provider deepinfra/fp8`
(OpenRouter `provider: {"only": ["deepinfra/fp8"], "allow_fallbacks": false}`). Runs
019–023 had been spread over six providers with fp4, mxfp4 and fp8 weights.
OpenRouter offers no first-party DeepSeek endpoint for this model. Tasks are the 14
that failed or errored in at least one mode of Runs 019–023: 2, 10, 11, 12, 13, 16, 17,
18, 22, 23, 24, 25, 27, 28. Five trials per task (`--trials 5`), so 70 attempts per mode.
All other settings as in Runs 019–023: three generations, temperature 0.5, seed 42,
auto-fix on, lint gate, thinking and vision off, output cap 196,608. Two runs at a time.
Script: `runs/analogcoder_pro/sweep_api_retry_failed.sh`.

These tasks were chosen *because* they failed once, so their pass rates here are
lower than a full-suite rate would be and should only be compared across modes, not
merged with Runs 019–023. The 14 tasks that passed in every mode were not rerun.

| Mode | Passed / attempts | Mean pass rate | 95% CI (task bootstrap) | First answer / after repair | Repair success | Runner errors | Calls | Input | Output | Cost (USD) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 32/70 | 45.7% | 28.6–62.9% | 18 / 14 | 14/52 (27%) | 0 | 167 | 329,879 | 153,874 | 0.0421 |
| structured_state | 22/70 | 31.4% | 14.3–50.0% | 13 / 9 | 9/57 (16%) | 0 | 178 | 258,061 | 129,981 | 0.0338 |
| structured_ledger | 25/70 | 35.7% | 17.1–55.7% | 17 / 8 | 8/53 (15%) | 0 | 169 | 248,214 | 117,705 | 0.0308 |
| latest_feedback | 31/70 | 44.3% | 25.7–62.9% | 16 / 15 | 15/54 (28%) | 0 | 166 | 287,275 | 154,509 | 0.0411 |
| llm_summary | 31/70 | 44.3% | 25.7–61.4% | 19 / 12 | 12/51 (24%) | 0 | 260 | 330,972 | 160,122 | 0.0451 |

| Task | full_history | structured_state | structured_ledger | latest_feedback | llm_summary |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3/5 | 0/5 | 0/5 | 0/5 | 2/5 |
| 10 | 3/5 | 1/5 | 1/5 | 3/5 | 0/5 |
| 11 | 2/5 | 2/5 | 1/5 | 4/5 | 1/5 |
| 12 | 4/5 | 1/5 | 3/5 | 3/5 | 3/5 |
| 13 | 1/5 | 0/5 | 1/5 | 1/5 | 2/5 |
| 16 | 4/5 | 4/5 | 5/5 | 5/5 | 4/5 |
| 17 | 1/5 | 1/5 | 2/5 | 3/5 | 3/5 |
| 18 | 5/5 | 5/5 | 5/5 | 4/5 | 5/5 |
| 22 | 2/5 | 1/5 | 2/5 | 1/5 | 4/5 |
| 23 | 4/5 | 2/5 | 0/5 | 2/5 | 3/5 |
| 24 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| 25 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| 27 | 3/5 | 5/5 | 5/5 | 5/5 | 4/5 |
| 28 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |

Paired difference vs full_history (mean over tasks of per-task pass-rate difference):
  structured_state: -14.3 pp, 95% CI -28.6 to -1.4 pp; tasks better 1, worse 6, tied 7
  structured_ledger: -10.0 pp, 95% CI -27.1 to +5.7 pp; tasks better 3, worse 5, tied 6
  latest_feedback: -1.4 pp, 95% CI -17.1 to +12.9 pp; tasks better 4, worse 5, tied 5
  llm_summary: -1.4 pp, 95% CI -15.7 to +11.4 pp; tasks better 4, worse 5, tied 5

"Repair success" is repair passes divided by attempts whose first answer did not
pass. The 95% intervals resample the 14 tasks (10,000 bootstrap draws), so they
reflect task-to-task variation, the main source of spread here.

Observations:

- **The modes fall into two groups.** Full history, latest feedback, and LLM summary
  pass 44–46% of attempts and repair 24–28% of failed first answers. Structured state
  and structured ledger pass 31–36% and repair 15–16%. Only structured state's gap to
  full history (−14.3 points) has an interval that excludes zero, and only just
  (−28.6 to −1.4). The other three intervals all include zero.
- **The first answer is still random, even with one provider.** All 70 first requests
  were byte-identical between modes, but none of the 70 answers matched, although
  DeepInfra lists `seed` as supported. First-answer passes still ranged from 13 to 19
  of 70 across modes. Repair success is the comparison the mode actually controls.
- **Why latest feedback ≈ full history here.** With three generations, the last
  repair in full history carries two earlier replies; latest feedback carries one. At
  this budget the two requests are nearly the same, so similar results are expected.
- **A likely reason the structured modes repair less.** Full history keeps the
  model's whole previous answer (design plan and code) as its own assistant turn,
  followed by the upstream instruction to find the topology error and rewrite the code
  with each change explained. The structured modes send one user message: the original
  prompt, the previous code only, a classified failure with truncated evidence, and a
  short "fix the connections" instruction. The design plan and the
  explain-each-change step are gone. This is a hypothesis drawn from the request
  contents, not something these runs isolate.
- **Tasks 24, 25 and 28 passed in none of their 25 attempts per task**, in addition to
  failing in every mode of Runs 019–023. With this setup they look out of reach for
  this model, not unlucky. Tasks 16 and 18 passed in 22–24 of 25 attempts, so their
  failures in Runs 019–023 were bad luck.
- **Cost**: $0.19 for all 350 attempts (940 calls). No runner errors and no 429s.
- The launcher gained `--provider` for these runs (behavior unchanged without it).
  A local `qwen3.5:9b` sweep running at the time loaded the edited file in later
  workers, so its manifest's launcher hash may not match the file it ran.

Reproduce the tables (local script; reads only saved artifacts):

```sh
python3 runs/analogcoder_pro/summarize_trials.py runs/analogcoder_pro \
  'api-*-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103'
```

## Run 029: api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103

- Date: 2026-11-18. Status: **Completed**. Part of the [five-trial rerun of failed tasks](#five-trial-rerun-of-failed-tasks-runs-029033).
- Model: `deepseek/deepseek-v4-flash` pinned to OpenRouter provider `deepinfra/fp8` (no fallback); `--context-mode full_history`; 14 tasks × 5 trials; settings as in the section above.
- Passes: **32/70 (45.7%)**; first answer: **18**; after repair: **14**.
- Failed attempts: **38**. Runner errors: **0**.
- API calls: **167**. Tokens: **329,879 input + 153,874 output**. Attempt wall time: **1523.7 s**.
- Evidence (local only): `runs/analogcoder_pro/api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103/`.

<!-- usage-accounting:api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:start -->
### Usage accounting

Calls: 167. Token totals: complete.
Input: 329,879; cached: 212,992; uncached: 116,887; output: 153,874.
Prompt/KV cache token reuse rate: 64.57%; eligible calls: 167/167.
API cost known subtotal: 0.042051006 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 70 | 79,230 | 71,680 | 56,389 | 70 | 0.012119760 USD (complete) |
| repair_generation | 97 | 250,649 | 141,312 | 97,485 | 97 | 0.029931246 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/167 |
| latest_diagnostics | unknown | 0/97 |
| prior_assistant_responses | unknown | 0/142 |
| prior_feedback | unknown | 0/45 |
| task_specification | unknown | 0/167 |
| template_instructions | unknown | 0/501 |
<!-- usage-accounting:api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:end -->

## Run 030: api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103

- Date: 2026-11-18. Status: **Completed**. Part of the [five-trial rerun of failed tasks](#five-trial-rerun-of-failed-tasks-runs-029033).
- Model: `deepseek/deepseek-v4-flash` pinned to OpenRouter provider `deepinfra/fp8` (no fallback); `--context-mode structured_state`; 14 tasks × 5 trials; settings as in the section above.
- Passes: **22/70 (31.4%)**; first answer: **13**; after repair: **9**.
- Failed attempts: **48**. Runner errors: **0**.
- API calls: **178**. Tokens: **258,061 input + 129,981 output**. Attempt wall time: **1349.3 s**.
- Evidence (local only): `runs/analogcoder_pro/api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103/`.

<!-- usage-accounting:api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:start -->
### Usage accounting

Calls: 178. Token totals: complete.
Input: 258,061; cached: 178,432; uncached: 79,629; output: 129,981.
Prompt/KV cache token reuse rate: 69.14%; eligible calls: 178/178.
API cost known subtotal: 0.033774966 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 70 | 79,230 | 65,792 | 59,967 | 70 | 0.013187736 USD (complete) |
| repair_generation | 108 | 178,831 | 112,640 | 70,014 | 108 | 0.020587230 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/70 |
| latest_diagnostics | unknown | 0/108 |
| task_specification | unknown | 0/70 |
| template_instructions | unknown | 0/210 |
<!-- usage-accounting:api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:end -->

## Run 031: api-structured_ledger-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103

- Date: 2026-11-18. Status: **Completed**. Part of the [five-trial rerun of failed tasks](#five-trial-rerun-of-failed-tasks-runs-029033).
- Model: `deepseek/deepseek-v4-flash` pinned to OpenRouter provider `deepinfra/fp8` (no fallback); `--context-mode structured_ledger`; 14 tasks × 5 trials; settings as in the section above.
- Passes: **25/70 (35.7%)**; first answer: **17**; after repair: **8**.
- Failed attempts: **45**. Runner errors: **0**.
- API calls: **169**. Tokens: **248,214 input + 117,705 output**. Attempt wall time: **1671.2 s**.
- Evidence (local only): `runs/analogcoder_pro/api-structured_ledger-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103/`.

<!-- usage-accounting:api-structured_ledger-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:start -->
### Usage accounting

Calls: 169. Token totals: complete.
Input: 248,214; cached: 176,896; uncached: 71,318; output: 117,705.
Prompt/KV cache token reuse rate: 71.27%; eligible calls: 169/169.
API cost known subtotal: 0.030789648 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 70 | 79,230 | 74,240 | 58,744 | 70 | 0.012359340 USD (complete) |
| repair_generation | 99 | 168,984 | 102,656 | 58,961 | 99 | 0.018430308 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/70 |
| latest_diagnostics | unknown | 0/99 |
| task_specification | unknown | 0/70 |
| template_instructions | unknown | 0/210 |
<!-- usage-accounting:api-structured_ledger-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:end -->

## Run 032: api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103

- Date: 2026-11-18. Status: **Completed**. Part of the [five-trial rerun of failed tasks](#five-trial-rerun-of-failed-tasks-runs-029033).
- Model: `deepseek/deepseek-v4-flash` pinned to OpenRouter provider `deepinfra/fp8` (no fallback); `--context-mode latest_feedback`; 14 tasks × 5 trials; settings as in the section above.
- Passes: **31/70 (44.3%)**; first answer: **16**; after repair: **15**.
- Failed attempts: **39**. Runner errors: **0**.
- API calls: **166**. Tokens: **287,275 input + 154,509 output**. Attempt wall time: **1891.7 s**.
- Evidence (local only): `runs/analogcoder_pro/api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103/`.

<!-- usage-accounting:api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:start -->
### Usage accounting

Calls: 166. Token totals: complete.
Input: 287,275; cached: 174,080; uncached: 113,195; output: 154,509.
Prompt/KV cache token reuse rate: 60.60%; eligible calls: 166/166.
API cost known subtotal: 0.041132610 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 70 | 79,230 | 74,240 | 59,219 | 70 | 0.012444840 USD (complete) |
| repair_generation | 96 | 208,045 | 99,840 | 95,290 | 96 | 0.028687770 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/166 |
| latest_diagnostics | unknown | 0/96 |
| prior_assistant_responses | unknown | 0/96 |
| task_specification | unknown | 0/166 |
| template_instructions | unknown | 0/498 |
<!-- usage-accounting:api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:end -->

## Run 033: api-llm_summary-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103

- Date: 2026-11-18. Status: **Completed**. Part of the [five-trial rerun of failed tasks](#five-trial-rerun-of-failed-tasks-runs-029033).
- Model: `deepseek/deepseek-v4-flash` pinned to OpenRouter provider `deepinfra/fp8` (no fallback); `--context-mode llm_summary`; 14 tasks × 5 trials; settings as in the section above.
- Passes: **31/70 (44.3%)**; first answer: **19**; after repair: **12**.
- Failed attempts: **39**. Runner errors: **0**.
- API calls: **260**. Tokens: **330,972 input + 160,122 output**. Attempt wall time: **1649.9 s**.
- Evidence (local only): `runs/analogcoder_pro/api-llm_summary-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103/`.

<!-- usage-accounting:api-llm_summary-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:start -->
### Usage accounting

Calls: 260. Token totals: complete.
Input: 330,972; cached: 187,904; uncached: 143,068; output: 160,122.
Prompt/KV cache token reuse rate: 56.77%; eligible calls: 260/260.
API cost known subtotal: 0.045080352 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| context_summary | 95 | 75,432 | 14,592 | 14,876 | 95 | 0.008415936 USD (complete) |
| initial_generation | 70 | 79,230 | 74,240 | 57,538 | 70 | 0.012142260 USD (complete) |
| repair_generation | 95 | 176,310 | 99,072 | 87,708 | 95 | 0.024522156 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/70 |
| latest_diagnostics | unknown | 0/95 |
| system_instructions | unknown | 0/95 |
| task_specification | unknown | 0/70 |
| template_and_task_unseparated | unknown | 0/95 |
| template_instructions | unknown | 0/210 |
<!-- usage-accounting:api-llm_summary-fail14-x5-af-gate-dsv4flash-deepinfra-20261118-1103:end -->

## Medium/Hard context-mode comparison: Runs L019–L026

Run numbers L019–L026 mark the local Medium/Hard runs. They were first logged as 019–026, which collided with the API runs 019–028 recorded the same day; the L prefix was added on 2026-12-03.

Question: on all Medium and Hard tasks, how do the five repair-context modes
compare in pass@1 and tokens, with auto-fix and the lint gate on?

Scope: the 20 Medium and Hard tasks (14–18 Medium; 9–13 and 19–28 Hard), one trial
each, so every pass rate below is pass@1 from a single sample per task.
Settings shared by every run: `qwen3.5:9b` (digest `c97eb11d70b1…`), Ollama 0.40.16,
temperature 0.5, seed 42, three generations, vision enabled, `--autofix on
--lint gate`. To keep run paths out of the comparison, every run used the same
workspace directory (`runs/analogcoder_pro/hf-modes-workspace`) and was renamed
when it finished; each manifest's `run_id` therefore reads `hf-modes-workspace`,
and the directory name identifies the run.

### First attempt with the 4,096-token cap (Runs L019–L020)

Run L019 (`full_history`, 4,096-token cap, 16,384-token context) passed **6/20**
(tasks 10, 11, 12, 14, 15, 19) with 221,389 input + 144,715 output = 366,104 tokens
over 54 calls. **20 of its 52 code-generation replies hit the 4,096-token cap**,
in 13 of the 20 tasks, including 12 of the 14 failed tasks; those replies are
81,920 output tokens, 57% of the run's output. The sweep was therefore stopped and
restarted with a larger cap. Run L020 (`structured_state` at 4k) was interrupted
after 11 tasks (5 passed) and is not used in the comparison.

### Comparison with a 16,384-token cap (Runs L021–L026)

All six runs use `--max-tokens 16384 --context 65536 --request-timeout 1800
--attempt-timeout 5400`. The `full_history` baseline is Runs L021 + L022: Run L021
reran the 13 tasks that hit the 4k cap plus control tasks 10 and 15; Run L022 ran
the other five (11, 12, 14, 24, 25). The five could not be reused from Run L019:
control task 15 received an identical request but a different reply at the larger
context (it passed both times).

| Mode | Pass@1 | First try / after repair | Calls | Input | Cached input | Output | Total | Input vs FH | Output vs FH | Total vs FH | Replies at 16k cap | Wall time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `full_history` (FH) | **9/20** | 3 / 6 | 53 | 334,651 | 138,076 | 253,622 | 588,273 | — | — | — | 6 | 233.8 min |
| `structured_state` | **9/20** | 3 / 6 | 54 | 113,942 | 30,546 | 226,999 | 340,941 | −66.0% | −10.5% | **−42.0%** | 2 | 181.7 min |
| `structured_ledger` | **9/20** | 3 / 6 | 52 | 116,024 | 32,453 | 212,681 | 328,705 | −65.3% | −16.1% | **−44.1%** | 2 | 171.0 min |
| `latest_feedback` | **9/20** | 3 / 6 | 52 | 212,669 | 43,056 | 242,350 | 455,019 | −36.5% | −4.4% | **−22.7%** | 5 | 216.4 min |
| `llm_summary` | **8/20** | 3 / 5 | 79 | 184,779 | 23,480 | 194,420 | 379,199 | −44.8% | −23.3% | **−35.5%** | 1 | 162.6 min |

Totals include every call: initial generation, repairs, waveform analysis, and for
`llm_summary` its 29 summary calls (73,796 input + 6,923 output tokens). Wall time is
the sum of attempt times.

Repair-stage input (where the modes differ): `full_history` 301,248;
`structured_state` 79,787 (−73.5%); `structured_ledger` 86,841 (−71.2%);
`latest_feedback` 179,266 (−40.5%); `llm_summary` 86,021 plus 73,796 in summary
calls = 159,817 (−46.9%).

Per task ("gen N" = passed at generation N, 0 = first answer):

| Task | Level | FH | Structured state | Structured ledger | Latest feedback | LLM summary |
| ---: | --- | --- | --- | --- | --- | --- |
| 9 | Hard | gen 2 | fail | fail | fail | fail |
| 10 | Hard | gen 0 | gen 0 | gen 0 | gen 0 | gen 0 |
| 11 | Hard | gen 1 | gen 1 | gen 1 | gen 1 | gen 1 |
| 12 | Hard | gen 1 | fail | gen 1 | gen 1 | fail |
| 13 | Hard | fail | **gen 2** | **gen 2** | fail | fail |
| 14 | Medium | gen 0 | gen 0 | gen 0 | gen 0 | gen 0 |
| 15 | Medium | gen 0 | gen 0 | gen 0 | gen 0 | gen 0 |
| 16 | Medium | gen 1 | gen 1 | gen 1 | gen 1 | gen 1 |
| 17 | Medium | fail | fail | fail | fail | fail |
| 18 | Medium | fail | gen 1 | fail | gen 1 | gen 1 |
| 19 | Hard | fail | fail | fail | fail | fail |
| 20 | Hard | gen 1 | gen 1 | gen 1 | gen 1 | gen 1 |
| 21 | Hard | fail | fail | gen 2 | fail | fail |
| 22–26, 28 | Hard | fail | fail | fail | fail | fail |
| 27 | Hard | gen 2 | gen 2 | fail | gen 2 | gen 1 |

Auto-fix and lint (all runs had both on):

| Mode | Passes after auto-fix | AF-UNIT rewrites | Generations gated by lint | Ledger rollbacks / repeat warnings |
| --- | ---: | ---: | ---: | --- |
| `full_history` | 3 | 6 | 9 | — |
| `structured_state` | 3 | 10 | 8 | — |
| `structured_ledger` | 1 | 4 | 9 | 2 / 3 |
| `latest_feedback` | 2 | 6 | 9 | — |
| `llm_summary` | 1 | 11 | 13 | — |

Observations:

- **Pass@1 is the same within noise**: 9/20 for four modes, 8/20 for `llm_summary`.
  With one sample per task, these do not separate the modes.
- **The structured modes cut tokens the most**: total −42% (`structured_state`) and
  −44% (`structured_ledger`), from about −66% input and −73%/−71% repair input,
  at the same pass@1. `latest_feedback` saves −23%, because it still resends the
  latest reply, which can be up to 16k tokens. `llm_summary` saves −36% but makes
  79 calls instead of 53.
- **Output tokens dominate the structured modes**: 213k–227k of their 329k–341k
  total. Output fell only 4–23% across modes; the larger cap moved the cost to the
  output side.
- **Task 13 passed only in the structured modes.** Its first answer was identical in
  all five runs; `full_history`, `latest_feedback`, and `llm_summary` failed, while
  both structured modes passed at generation 2. In earlier runs task 13 never passed.
- **First answers were not fully deterministic at this context size.** Every mode
  sent byte-identical first requests, but only 13–14 of 20 first answers matched the
  baseline's. Tasks 9, 15, 17, 18, and 21 differed in all four modes. Pass
  differences on those tasks (for example task 9 passing only under `full_history`,
  or task 18 failing only there) mix sampling variation with the repair context.
  Tasks 12, 13, and 27 had identical first answers everywhere, so their differences
  come from the repair step: task 13 favours the structured modes, while task 12
  failed under `structured_state` and `llm_summary` and task 27 under
  `structured_ledger`.
- **The ledger's rollback and repeated-failure warning fired live for the first time**
  (2 rollbacks, 3 warnings in Run L024).
- **The larger cap helped the baseline**: 6/20 at 4k (Run L019) against 9/20 at 16k
  (Runs L021–L022), and replies at the cap fell from 20 to 6, but total tokens rose
  from 366,104 to 588,273 (+61%). Tasks 13 and 26 still ran to 16k under
  `full_history`, so some replies are loops rather than long answers.
- **Not solved by any mode**: tasks 17, 19, 22–26, and 28.

Reproduce the per-mode tables (the baseline spans two directories):

```sh
P=runs/analogcoder_pro; S=20261118-0223
.venv/bin/python baselines/analogcoder_pro/compare_runs.py \
  $P/mh16k-full_history-capped-rerun-af-gate-qwen35-9b-$S $P/mh16k-full_history-remaining-af-gate-qwen35-9b-$S \
  $P/mh16k-structured_state-all-af-gate-qwen35-9b-$S $P/mh16k-structured_ledger-all-af-gate-qwen35-9b-$S \
  $P/mh16k-latest_feedback-all-af-gate-qwen35-9b-$S $P/mh16k-llm_summary-all-af-gate-qwen35-9b-$S
```

Local merged export: `runs/analogcoder_pro/mh16k-comparison-20261118-0223.json`.
Sweep scripts (local): `runs/analogcoder_pro/sweep_mh16k.sh`, `sweep_mh16k_tail.sh`.

## Run L019: mh-full_history-af-gate-qwen35-9b-20261117-2313

- Date: 2026-11-17. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `full_history`, 4,096-token cap, 16,384-token context. 6/20 passed; 20 of 52 code-generation replies hit the cap. Superseded by the 16k comparison.
- Attempt wall time: 124.54 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh-full_history-af-gate-qwen35-9b-20261117-2313/`.

<!-- usage-accounting:mh-full_history-af-gate-qwen35-9b-20261117-2313:start -->
### Usage accounting

Calls: 54. Token totals: complete.
Input: 221,389; cached: 101,632; uncached: 119,757; output: 144,715.
Prompt/KV cache token reuse rate: 45.91%; eligible calls: 54/54.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 20 | 24,210 | 12,164 | 57,787 | 20 | 0 USD (complete) |
| repair_generation | 32 | 192,206 | 89,468 | 86,306 | 32 | 0 USD (complete) |
| waveform_analysis | 2 | 4,973 | 0 | 622 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/52 |
| image | unknown | 0/2 |
| latest_diagnostics | unknown | 0/32 |
| prior_assistant_responses | unknown | 0/47 |
| prior_feedback | unknown | 0/15 |
| system_instructions | unknown | 0/54 |
| task_specification | unknown | 0/52 |
| template_instructions | unknown | 0/156 |
| waveform_text | unknown | 0/2 |
<!-- usage-accounting:mh-full_history-af-gate-qwen35-9b-20261117-2313:end -->

## Run L020: mh-structured_state-af-gate-qwen35-9b-20261117-2313-cap4k-interrupted

- Date: 2026-11-18. Status: **Interrupted**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `structured_state` at the 4k cap. Stopped after 11 tasks when the sweep was restarted with a larger cap; 5 of 11 passed. Not part of the comparison.
- Attempt wall time: 56.57 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh-structured_state-af-gate-qwen35-9b-20261117-2313-cap4k-interrupted/`.

<!-- usage-accounting:mh-structured_state-af-gate-qwen35-9b-20261117-2313-cap4k-interrupted:start -->
### Usage accounting

Calls: 31. Token totals: partial observed subtotal.
Input: 44,245 (observed subtotal; 30/31 calls); cached: 23,321 (observed subtotal; 30/31 calls); uncached: 20,924 (observed subtotal; 30/31 calls); output: 79,034 (observed subtotal; 30/31 calls).
Prompt/KV cache token reuse rate: 52.71%; eligible calls: 30/31.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 12 | 16,060 | 9,518 | 36,595 | 12 | 0 USD (complete) |
| repair_generation | 17 | 26,681 | 13,803 | 41,739 | 16 | 0 USD (complete) |
| waveform_analysis | 2 | 1,504 | 0 | 700 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/12 |
| image | unknown | 0/2 |
| latest_diagnostics | unknown | 0/17 |
| system_instructions | unknown | 0/31 |
| task_specification | unknown | 0/12 |
| template_instructions | unknown | 0/36 |
| waveform_text | unknown | 0/2 |
<!-- usage-accounting:mh-structured_state-af-gate-qwen35-9b-20261117-2313-cap4k-interrupted:end -->

## Run L021: mh16k-full_history-capped-rerun-af-gate-qwen35-9b-20261118-0223

- Date: 2026-11-18. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `full_history` at 16k for the 13 tasks that hit the 4k cap plus controls 10 and 15. 6/15 passed (9, 10, 15, 16, 20, 27). Control 10 reproduced Run L019 exactly; control 15 received the same request but a different reply.
- Attempt wall time: 216.32 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh16k-full_history-capped-rerun-af-gate-qwen35-9b-20261118-0223/`.

<!-- usage-accounting:mh16k-full_history-capped-rerun-af-gate-qwen35-9b-20261118-0223:start -->
### Usage accounting

Calls: 41. Token totals: complete.
Input: 301,509; cached: 122,531; uncached: 178,978; output: 233,274.
Prompt/KV cache token reuse rate: 40.64%; eligible calls: 41/41.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 15 | 18,225 | 8,767 | 103,899 | 15 | 0 USD (complete) |
| repair_generation | 24 | 274,843 | 113,764 | 128,752 | 24 | 0 USD (complete) |
| waveform_analysis | 2 | 8,441 | 0 | 623 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/39 |
| image | unknown | 0/2 |
| latest_diagnostics | unknown | 0/24 |
| prior_assistant_responses | unknown | 0/35 |
| prior_feedback | unknown | 0/11 |
| system_instructions | unknown | 0/41 |
| task_specification | unknown | 0/39 |
| template_instructions | unknown | 0/117 |
| waveform_text | unknown | 0/2 |
<!-- usage-accounting:mh16k-full_history-capped-rerun-af-gate-qwen35-9b-20261118-0223:end -->

## Run L022: mh16k-full_history-remaining-af-gate-qwen35-9b-20261118-0223

- Date: 2026-11-18. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `full_history` at 16k for tasks 11, 12, 14, 24, 25. 3/5 passed (11, 12, 14). Together with Run L021 this forms the 16k baseline.
- Attempt wall time: 17.44 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh16k-full_history-remaining-af-gate-qwen35-9b-20261118-0223/`.

<!-- usage-accounting:mh16k-full_history-remaining-af-gate-qwen35-9b-20261118-0223:start -->
### Usage accounting

Calls: 12. Token totals: complete.
Input: 33,142; cached: 15,545; uncached: 17,597; output: 20,348.
Prompt/KV cache token reuse rate: 46.90%; eligible calls: 12/12.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 5 | 5,985 | 2,131 | 12,190 | 5 | 0 USD (complete) |
| repair_generation | 6 | 26,405 | 13,414 | 7,795 | 6 | 0 USD (complete) |
| waveform_analysis | 1 | 752 | 0 | 363 | 1 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/11 |
| image | unknown | 0/1 |
| latest_diagnostics | unknown | 0/6 |
| prior_assistant_responses | unknown | 0/8 |
| prior_feedback | unknown | 0/2 |
| system_instructions | unknown | 0/12 |
| task_specification | unknown | 0/11 |
| template_instructions | unknown | 0/33 |
| waveform_text | unknown | 0/1 |
<!-- usage-accounting:mh16k-full_history-remaining-af-gate-qwen35-9b-20261118-0223:end -->

## Run L023: mh16k-structured_state-all-af-gate-qwen35-9b-20261118-0223

- Date: 2026-11-18. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `structured_state` at 16k. 9/20 passed (10, 11, 13, 14, 15, 16, 18, 20, 27).
- Attempt wall time: 181.65 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh16k-structured_state-all-af-gate-qwen35-9b-20261118-0223/`.

<!-- usage-accounting:mh16k-structured_state-all-af-gate-qwen35-9b-20261118-0223:start -->
### Usage accounting

Calls: 54. Token totals: complete.
Input: 113,942; cached: 30,546; uncached: 83,396; output: 226,999.
Prompt/KV cache token reuse rate: 26.81%; eligible calls: 54/54.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 20 | 24,210 | 11,675 | 121,054 | 20 | 0 USD (complete) |
| repair_generation | 30 | 79,787 | 18,871 | 104,664 | 30 | 0 USD (complete) |
| waveform_analysis | 4 | 9,945 | 0 | 1,281 | 4 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/20 |
| image | unknown | 0/4 |
| latest_diagnostics | unknown | 0/30 |
| system_instructions | unknown | 0/54 |
| task_specification | unknown | 0/20 |
| template_instructions | unknown | 0/60 |
| waveform_text | unknown | 0/4 |
<!-- usage-accounting:mh16k-structured_state-all-af-gate-qwen35-9b-20261118-0223:end -->

## Run L024: mh16k-structured_ledger-all-af-gate-qwen35-9b-20261118-0223

- Date: 2026-11-18. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `structured_ledger` at 16k. 9/20 passed (10, 11, 12, 13, 14, 15, 16, 20, 21). 2 rollbacks and 3 repeated-failure warnings.
- Attempt wall time: 171.04 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh16k-structured_ledger-all-af-gate-qwen35-9b-20261118-0223/`.

<!-- usage-accounting:mh16k-structured_ledger-all-af-gate-qwen35-9b-20261118-0223:start -->
### Usage accounting

Calls: 52. Token totals: complete.
Input: 116,024; cached: 32,453; uncached: 83,571; output: 212,681.
Prompt/KV cache token reuse rate: 27.97%; eligible calls: 52/52.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 20 | 24,210 | 12,767 | 120,301 | 20 | 0 USD (complete) |
| repair_generation | 30 | 86,841 | 19,686 | 91,680 | 30 | 0 USD (complete) |
| waveform_analysis | 2 | 4,973 | 0 | 700 | 2 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/20 |
| image | unknown | 0/2 |
| latest_diagnostics | unknown | 0/30 |
| system_instructions | unknown | 0/52 |
| task_specification | unknown | 0/20 |
| template_instructions | unknown | 0/60 |
| waveform_text | unknown | 0/2 |
<!-- usage-accounting:mh16k-structured_ledger-all-af-gate-qwen35-9b-20261118-0223:end -->

## Run L025: mh16k-latest_feedback-all-af-gate-qwen35-9b-20261118-0223

- Date: 2026-11-18. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `latest_feedback` at 16k. 9/20 passed (10, 11, 12, 14, 15, 16, 18, 20, 27).
- Attempt wall time: 216.41 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh16k-latest_feedback-all-af-gate-qwen35-9b-20261118-0223/`.

<!-- usage-accounting:mh16k-latest_feedback-all-af-gate-qwen35-9b-20261118-0223:start -->
### Usage accounting

Calls: 52. Token totals: complete.
Input: 212,669; cached: 43,056; uncached: 169,613; output: 242,350.
Prompt/KV cache token reuse rate: 20.25%; eligible calls: 52/52.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| initial_generation | 20 | 24,210 | 11,699 | 121,833 | 20 | 0 USD (complete) |
| repair_generation | 29 | 179,266 | 31,357 | 119,531 | 29 | 0 USD (complete) |
| waveform_analysis | 3 | 9,193 | 0 | 986 | 3 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/49 |
| image | unknown | 0/3 |
| latest_diagnostics | unknown | 0/29 |
| prior_assistant_responses | unknown | 0/29 |
| system_instructions | unknown | 0/52 |
| task_specification | unknown | 0/49 |
| template_instructions | unknown | 0/147 |
| waveform_text | unknown | 0/3 |
<!-- usage-accounting:mh16k-latest_feedback-all-af-gate-qwen35-9b-20261118-0223:end -->

## Run L026: mh16k-llm_summary-all-af-gate-qwen35-9b-20261118-0223

- Date: 2026-11-18. Status: **Completed**. Part of the
  [Medium/Hard context-mode comparison](#mediumhard-context-mode-comparison-runs-019026).
- `llm_summary` at 16k. 8/20 passed (10, 11, 14, 15, 16, 18, 20, 27); 29 summary calls, no fallbacks.
- Attempt wall time: 162.57 minutes. Runner errors: **0**. `--autofix on --lint gate`.
- Evidence (local only): `runs/analogcoder_pro/mh16k-llm_summary-all-af-gate-qwen35-9b-20261118-0223/`.

<!-- usage-accounting:mh16k-llm_summary-all-af-gate-qwen35-9b-20261118-0223:start -->
### Usage accounting

Calls: 79. Token totals: complete.
Input: 184,779; cached: 23,480; uncached: 161,299; output: 194,420.
Prompt/KV cache token reuse rate: 12.71%; eligible calls: 79/79.
API cost known subtotal: 0 USD (complete).
Electricity estimate: unknown; machine estimate: unknown.
Component tokens are unavailable or explicitly estimated per string; character spans are not token counts. Chat framing and image-token attribution remain unallocated.

Stage token values below are observed subtotals; cache coverage is shown separately.

| Stage | Calls | Input | Cached input | Output | Cache eligible calls | API cost subtotal |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| context_summary | 29 | 73,796 | 1,759 | 6,923 | 29 | 0 USD (complete) |
| initial_generation | 20 | 24,210 | 10,017 | 120,301 | 20 | 0 USD (complete) |
| repair_generation | 29 | 86,021 | 11,704 | 66,833 | 29 | 0 USD (complete) |
| waveform_analysis | 1 | 752 | 0 | 363 | 1 | 0 USD (complete) |

| Prompt component | Estimated tokens (observed subtotal) | Measured spans |
| --- | ---: | ---: |
| examples | unknown | 0/20 |
| image | unknown | 0/1 |
| latest_diagnostics | unknown | 0/29 |
| system_instructions | unknown | 0/79 |
| task_specification | unknown | 0/20 |
| template_and_task_unseparated | unknown | 0/29 |
| template_instructions | unknown | 0/60 |
| waveform_text | unknown | 0/1 |
<!-- usage-accounting:mh16k-llm_summary-all-af-gate-qwen35-9b-20261118-0223:end -->

## qwen3.5-9b via API, five trials: Runs 034–038

Question: does the local `qwen3.5:9b` result (Runs L021–L026 of the Medium/Hard
comparison) hold up with five trials per task, and can the same model served by an
API reproduce it faster?

Model `qwen/qwen3.5-9b`, the same model as the local Ollama tag, pinned with
`--provider deepinfra/bf16` (bf16 weights; the local copy is Q4_K_M). Sampling
matches the local runs: temperature 0.5 plus the Ollama Modelfile defaults the local
requests inherit, sent explicitly with the new `--top-p 0.95 --top-k 20
--presence-penalty 1.5` flags. Other settings as in the local runs: three
generations, 16,384-token output cap, auto-fix on, lint gate, vision on, thinking off,
seed 42. All 28 tasks, five trials each (`--trials 5`), five modes: 700 attempts.
Each mode ran as four task shards in parallel (20 processes); seeds depend only on
task and trial, so sharding changes no request. Script:
`runs/analogcoder_pro/sweep_api_qwen9b.sh`.

Run notes:

- The first launch (01:40) used 20 streams and hit HTTP 429
  (`upstream_provider_shared_pool`, DeepInfra), which the launcher records as a runner
  error. It was stopped after about ten minutes and is excluded
  (`runs/analogcoder_pro/interrupted-qwen9b-api-20261119-0140-429/`). The launcher
  gained `--transient-retries N` (default 0, behavior unchanged): an unserved request
  is resent with backoff and the waits are stored per call. The sweep was restarted
  at 01:48 with `--transient-retries 8`.
- During the sweep the retry rule was widened twice: at 02:02 to cover a non-JSON
  HTTP 200 body, and at 02:36 to cover TLS and connection failures. Each attempt
  starts a fresh worker that loads the launcher, so later attempts used the wider
  rule while the manifests keep the hash of the 01:48 file. Requests and sampling
  were unchanged. Launcher SHA-256 at the end of the sweep: `1e9e4a5d92c7…`.
- Two attempts failed on transport before those changes (latest feedback, trial 3 of
  tasks 14 and 21). They were rerun with `--trials 1 --seed 342`, which produces the
  same seeds (14342, 21342) as the original trial 3; both reruns failed normally and
  replace the transport errors in the tables.
- The six remaining runner errors are upstream checker crashes on model output
  (mostly `IndexError` in `run.py` line 426, `check_function`), counted as
  non-successes as usual.
- Retries actually used: 3 in total, all short. Cost $1.07 for the 700 attempts
  ($1.11 including the interrupted launch, smoke test and reruns). The sweep took 71
  minutes of wall-clock time (01:48–02:59).

All 28 tasks. pass@1 is the mean per-task pass rate; pass@5 is the share of tasks
passed at least once in five trials. Intervals resample the 28 tasks.

| Mode | Passed / attempts | pass@1 | 95% CI | pass@5 | 95% CI | First answer / after repair | Repair success | Runner errors |
| --- | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |
| full_history | 64/140 | 45.7% | 31.4–60.7% | 67.9% | 50.0–85.7% | 41 / 23 | 23/98 (23%) | 1 |
| structured_state | 69/140 | 49.3% | 36.4–62.9% | 78.6% | 64.3–92.9% | 41 / 28 | 28/97 (29%) | 2 |
| structured_ledger | 72/140 | 51.4% | 38.6–64.3% | 82.1% | 67.9–96.4% | 47 / 25 | 25/92 (27%) | 1 |
| latest_feedback | 67/140 | 47.9% | 33.6–62.1% | 71.4% | 53.6–85.7% | 47 / 20 | 20/92 (22%) | 1 |
| llm_summary | 66/140 | 47.1% | 32.1–62.1% | 71.4% | 53.6–85.7% | 40 / 26 | 26/99 (26%) | 1 |

| Mode | Calls | Input tokens | Output tokens | Replies cut off at cap | Cost (USD) | Attempt time: total / mean / median |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 338 | 1,272,313 | 784,793 | 0 | 0.2450 | 3.36 h / 1.4 / 1.2 min |
| structured_state | 326 | 597,992 | 878,560 | 0 | 0.1916 | 3.73 h / 1.6 / 1.2 min |
| structured_ledger | 323 | 591,784 | 858,670 | 0 | 0.1880 | 3.62 h / 1.5 / 1.2 min |
| latest_feedback | 319 | 867,525 | 731,595 | 0 | 0.1965 | 3.19 h / 1.4 / 1.2 min |
| llm_summary | 518 | 1,112,769 | 897,331 | 1 | 0.2459 | 3.76 h / 1.6 / 1.3 min |

Tasks 9–28, the Medium/Hard set of the local comparison:

| Mode | pass@1 | 95% CI | pass@5 | First answer / after repair | Repair success | Repair success vs full history (95% CI) | Input tokens | Output tokens |
| --- | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| full_history | 28.0% | 14.0–44.0% | 55.0% | 18 / 10 | 10/81 (12%) | — | 1,105,856 | 654,219 |
| structured_state | 33.0% | 21.0–45.0% | 70.0% | 10 / 23 | 23/88 (26%) | +13.8 pp (+3.8 to +23.1) | 509,863 | 762,786 |
| structured_ledger | 36.0% | 23.0–49.0% | 75.0% | 19 / 17 | 17/80 (21%) | +8.9 pp (+0.3 to +16.7) | 494,476 | 726,240 |
| latest_feedback | 33.0% | 18.0–48.0% | 60.0% | 21 / 12 | 12/78 (15%) | +3.0 pp (−6.1 to +11.9) | 724,680 | 606,676 |
| llm_summary | 31.0% | 16.0–47.0% | 60.0% | 13 / 18 | 18/86 (21%) | +8.6 pp (−1.7 to +20.0) | 968,482 | 765,909 |

Observations:

- **pass@1 does not separate the modes.** On all 28 tasks the five modes span
  45.7–51.4%, and every paired difference to full history has an interval that
  includes zero (structured ledger: +5.7 points, −0.7 to +12.1). pass@5 spreads more
  (67.9% for full history, 82.1% for structured ledger) but rests on 28 yes/no values
  per mode.
- **The first answer sets the noise floor.** First requests are identical in every
  mode, yet first-answer passes range from 40 to 47 of 140 (10 to 21 of 100 on tasks
  9–28). Differences of that size are chance.
- **On the Medium/Hard tasks the structured modes repair more often.** Of attempts
  whose first answer failed, full history repaired 12%, structured state 26% and
  structured ledger 21%. Both intervals exclude zero (task bootstrap), though only just
  for the ledger, and with four modes and two task sets compared some caution is due.
  On tasks 1–8 every mode passes 85–90% and repair rates are not comparable.
- **Input tokens fall by half with the structured modes** (1.27M → 0.60M on all
  tasks), as locally. Output rises 9–12% because more repairs run; cost still
  falls 22–23%. Unlike the local runs, time does not fall: on DeepInfra, input is
  processed quickly and output dominates, so structured modes take slightly longer.
- **The local runaway outputs did not reproduce.** None of the 700 first answers
  reached the 16k cap (median 2,122 tokens, maximum 12,598) and only one repair did (llm summary, task 23).
  Locally, task 13's first answer filled the cap in every mode and tasks 9, 17–19 and
  21 ran to 7–16k tokens; here their medians are 1.5–7k. The local "full history
  copies its own runaway reply" effect therefore has no material to act on.
  Two differences could explain the longer local replies, and these runs cannot
  separate them: Q4_K_M versus bf16 weights, and the serving stack (Ollama's llama.cpp
  sampler applies `presence_penalty` to a recent token window, while server engines
  usually apply it to all generated tokens).
- **API pass rates on tasks 9–28 are lower than the local single trials** (28–36%
  pass@1 versus 40–45% locally, Runs L021–L026). The local figures are one trial per
  task (intervals about ±20 points), so this is suggestive only.
- Tasks 17, 24, 25 and 28 never passed in 25 attempts per task; tasks 1, 3–8, 10 and
  15 passed in 22–25 of 25.

Reproduce the tables (reads saved artifacts only; add `--tasks 9-28` for the subset):

```sh
python3 runs/analogcoder_pro/summarize_trials.py runs/analogcoder_pro \
  'api-*-[ar]*-af-gate-qwen35-9b-deepinfra-20261119-0[12]*'
```

Per-run usage-accounting blocks are omitted because each mode spans four shard
directories plus a rerun; the tables above are computed from the same saved calls.

## Run 034: api-full_history-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148

- Date: 2026-11-19. Status: **Completed**. Part of the [qwen3.5-9b API comparison](#qwen35-9b-via-api-five-trials-runs-034038).
- Model: `qwen/qwen3.5-9b` pinned to `deepinfra/bf16` (no fallback); `--context-mode full_history`; 28 tasks × 5 trials; settings as in the section above.
- Passes: **64/140 (45.7%)**; first answer: **41**; after repair: **23**.
- Failed attempts: **75**. Runner errors: **1** (upstream checker crashes; transport errors were rerun).
- API calls: **338**. Tokens: **1,272,313 input + 784,793 output**. Cost: **$0.2450**. Attempt wall time: **12127.1 s**.
- Evidence (local only), four task shards: `api-full_history-all-x5-s0-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-full_history-all-x5-s1-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-full_history-all-x5-s2-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-full_history-all-x5-s3-af-gate-qwen35-9b-deepinfra-20261119-0148/`.

## Run 035: api-structured_state-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148

- Date: 2026-11-19. Status: **Completed**. Part of the [qwen3.5-9b API comparison](#qwen35-9b-via-api-five-trials-runs-034038).
- Model: `qwen/qwen3.5-9b` pinned to `deepinfra/bf16` (no fallback); `--context-mode structured_state`; 28 tasks × 5 trials; settings as in the section above.
- Passes: **69/140 (49.3%)**; first answer: **41**; after repair: **28**.
- Failed attempts: **69**. Runner errors: **2** (upstream checker crashes; transport errors were rerun).
- API calls: **326**. Tokens: **597,992 input + 878,560 output**. Cost: **$0.1916**. Attempt wall time: **13447.6 s**.
- Evidence (local only), four task shards: `api-structured_state-all-x5-s0-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-structured_state-all-x5-s1-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-structured_state-all-x5-s2-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-structured_state-all-x5-s3-af-gate-qwen35-9b-deepinfra-20261119-0148/`.

## Run 036: api-structured_ledger-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148

- Date: 2026-11-19. Status: **Completed**. Part of the [qwen3.5-9b API comparison](#qwen35-9b-via-api-five-trials-runs-034038).
- Model: `qwen/qwen3.5-9b` pinned to `deepinfra/bf16` (no fallback); `--context-mode structured_ledger`; 28 tasks × 5 trials; settings as in the section above.
- Passes: **72/140 (51.4%)**; first answer: **47**; after repair: **25**.
- Failed attempts: **67**. Runner errors: **1** (upstream checker crashes; transport errors were rerun).
- API calls: **323**. Tokens: **591,784 input + 858,670 output**. Cost: **$0.1880**. Attempt wall time: **13015.6 s**.
- Evidence (local only), four task shards: `api-structured_ledger-all-x5-s0-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-structured_ledger-all-x5-s1-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-structured_ledger-all-x5-s2-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-structured_ledger-all-x5-s3-af-gate-qwen35-9b-deepinfra-20261119-0148/`.

## Run 037: api-latest_feedback-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148

- Date: 2026-11-19. Status: **Completed**. Part of the [qwen3.5-9b API comparison](#qwen35-9b-via-api-five-trials-runs-034038).
- Model: `qwen/qwen3.5-9b` pinned to `deepinfra/bf16` (no fallback); `--context-mode latest_feedback`; 28 tasks × 5 trials; settings as in the section above.
- Passes: **67/140 (47.9%)**; first answer: **47**; after repair: **20**.
- Failed attempts: **72**. Runner errors: **1** (upstream checker crashes; transport errors were rerun).
- API calls: **319**. Tokens: **867,525 input + 731,595 output**. Cost: **$0.1965**. Attempt wall time: **11481.8 s**.
- Evidence (local only), four task shards: `api-latest_feedback-all-x5-s0-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-latest_feedback-all-x5-s1-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-latest_feedback-all-x5-s2-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-latest_feedback-all-x5-s3-af-gate-qwen35-9b-deepinfra-20261119-0148/`. Rerun of trial 3 for tasks 14 and 21 after transport errors: `api-latest_feedback-rerun-t3-af-gate-qwen35-9b-deepinfra-20261119-0259/`.

## Run 038: api-llm_summary-all-x5-af-gate-qwen35-9b-deepinfra-20261119-0148

- Date: 2026-11-19. Status: **Completed**. Part of the [qwen3.5-9b API comparison](#qwen35-9b-via-api-five-trials-runs-034038).
- Model: `qwen/qwen3.5-9b` pinned to `deepinfra/bf16` (no fallback); `--context-mode llm_summary`; 28 tasks × 5 trials; settings as in the section above.
- Passes: **66/140 (47.1%)**; first answer: **40**; after repair: **26**.
- Failed attempts: **73**. Runner errors: **1** (upstream checker crashes; transport errors were rerun).
- API calls: **518**. Tokens: **1,112,769 input + 897,331 output**. Cost: **$0.2459**. Attempt wall time: **13538.9 s**.
- Evidence (local only), four task shards: `api-llm_summary-all-x5-s0-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-llm_summary-all-x5-s1-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-llm_summary-all-x5-s2-af-gate-qwen35-9b-deepinfra-20261119-0148/`; `api-llm_summary-all-x5-s3-af-gate-qwen35-9b-deepinfra-20261119-0148/`.

## Plan-restoring ablation: Runs 039–041

Question: Runs 029–033 found that `structured_state` repairs DeepSeek-V4-Flash's hard
tasks less often than `full_history`. The structured state drops two things full history
sends: the model's own design plan from its previous answer, and the upstream instruction
to mark and explain each change. Does restoring both recover the repairs?

New mode `structured_plan` ([CONTEXT_STRATEGIES.md](docs/CONTEXT_STRATEGIES.md)): the
structured state plus the candidate's reply with code removed (capped at 3,000
characters) and the upstream explain-each-change instruction. `full_history` and
`structured_state` were rerun the same day as controls. Settings exactly as Runs 029–033:
`deepseek/deepseek-v4-flash` pinned to `deepinfra/fp8`, the same 14 tasks × 5 trials,
three generations, temperature 0.5, seed 42, auto-fix on, lint gate, thinking and vision
off, 196,608-token cap; plus `--transient-retries 8` (no retries were needed). Code at
commit `632dff5`. Script: `runs/analogcoder_pro/sweep_plan_ablation.sh` (`WHICH=ds`).

| Mode | Passed / attempts | pass@1 | 95% CI | First answer / after repair | Repair success | Input | Output | Cost (USD) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| full_history | 36/70 | 51.4% | 31.4–71.4% | 18 / 18 | 18/52 (35%) | 311,233 | 149,217 | 0.0404 |
| structured_state | 24/70 | 34.3% | 17.1–54.3% | 17 / 7 | 7/53 (13%) | 245,402 | 123,334 | 0.0321 |
| structured_plan | 25/70 | 35.7% | 18.6–52.9% | 16 / 9 | 9/54 (17%) | 299,667 | 142,011 | 0.0394 |

Paired difference in pass@1 vs `full_history` (task bootstrap, 10,000 draws):
`structured_state` −17.1 pp (−30.0 to −5.7; better on 1 task, worse on 7, tied on 6);
`structured_plan` −15.7 pp (−31.4 to −1.4; better 1, worse 6, tied 7).
`structured_plan` vs `structured_state`: pass@1 +1.4 pp (−8.6 to +12.9), repair success
+3.5 pp (−5.1 to +13.3).

| Task | full_history | structured_state | structured_plan |
| ---: | ---: | ---: | ---: |
| 2 | 0/5 | 1/5 | 2/5 |
| 10 | 4/5 | 2/5 | 1/5 |
| 11 | 2/5 | 1/5 | 2/5 |
| 12 | 3/5 | 3/5 | 2/5 |
| 13 | 3/5 | 0/5 | 0/5 |
| 16 | 5/5 | 5/5 | 5/5 |
| 17 | 4/5 | 2/5 | 1/5 |
| 18 | 5/5 | 5/5 | 5/5 |
| 22 | 3/5 | 0/5 | 3/5 |
| 23 | 2/5 | 1/5 | 1/5 |
| 24, 25, 28 | 0/5 each | 0/5 each | 0/5 each |
| 27 | 5/5 | 4/5 | 3/5 |

Observations:

- **The DeepSeek drop replicates and is now clear.** Two weeks after Runs 029–033, the
  same comparison gives −17.1 pp with an interval that excludes zero (it was −14.3 pp,
  borderline). Repair success: 35% with full history against 13% with the structured state.
- **Restoring the plan and the explain step does not recover it.** `structured_plan`
  repairs 17% of failed first answers, within noise of `structured_state`. The hypothesis
  from Runs 029–033 is not supported; something else that full history keeps matters
  for this model. [Runs 042–044](#mechanism-ablation-runs-042044) test two candidates (verbatim feedback, turn structure).
- **First answers are again equal within noise** (16–18 of 70), so the gap is in repair.
- **Plan text costs tokens**: `structured_plan` used 22% more input than
  `structured_state`, close to `full_history`, without the pass rate.
- **Contamination check.** While these runs were in progress, `harness_fixes/autofix.py`
  and `lint.py` in the main tree briefly held uncommitted new rules (about 05:31–05:37);
  workers load the harness per attempt. No attempt in any of the three runs recorded an
  `AF-MULUNIT` or `LINT-MUL-UNIT` entry (DeepSeek made no unit slips at all: zero
  AF-UNIT rewrites), so behaviour was identical to the committed code. Later sweeps run
  from a `git worktree` pinned to a commit.
- The launcher wrapper was stopped by mistake while these runs were active, so the
  workspaces were renamed to their final names by hand after they finished; the runs
  themselves were not interrupted.

A parallel qwen3.5-9b sweep (`full_history` and `structured_plan`, 28 tasks × 5) on
`deepinfra/bf16` hit HTTP 429 `engine_overloaded` on every request and was stopped after
a few minutes (kept in `runs/analogcoder_pro/interrupted-qwen9b-ablation-20261203-429/`).
It was restarted on `deepinfra/bf16/priority`, the same bf16 weights on DeepInfra's
priority tier.

Reproduce:

```sh
python3 runs/analogcoder_pro/summarize_trials.py runs/analogcoder_pro \
  'api-*-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate'
```

## Run 039: api-full_history-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate

- Date: 2026-12-03. Status: **Completed**. Part of the [plan-restoring ablation](#plan-restoring-ablation-runs-039041).
- Passes: **36/70 (51.4%)**; first answer 18, after repair 18. Runner errors: 0. Calls 161; 311,233 input + 149,217 output tokens; $0.0404.

## Run 040: api-structured_state-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate

- Date: 2026-12-03. Status: **Completed**. Part of the [plan-restoring ablation](#plan-restoring-ablation-runs-039041).
- Passes: **24/70 (34.3%)**; first answer 17, after repair 7. Runner errors: 0. Calls 171; 245,402 input + 123,334 output tokens; $0.0321.

## Run 041: api-structured_plan-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate

- Date: 2026-12-03. Status: **Completed**. Part of the [plan-restoring ablation](#plan-restoring-ablation-runs-039041).
- Passes: **25/70 (35.7%)**; first answer 16, after repair 9. Runner errors: 0. Calls 174; 299,667 input + 142,011 output tokens; $0.0394.

## Mechanism ablation: Runs 042–044

Question: Runs 039–041 showed that restoring the design plan does not recover DeepSeek's
repairs under the structured state. Is it the verbatim checker feedback, or the turn
structure (the previous answer sent as the model's own assistant turn)?

Two new modes, each changing one thing ([CONTEXT_STRATEGIES.md](docs/CONTEXT_STRATEGIES.md)):
`state_raw_feedback` is `structured_state` with the checker's feedback sent verbatim in
place of trimmed evidence and the layer instruction; `latest_feedback_flat` sends
`latest_feedback`'s content (previous answer and verbatim feedback) as one fresh user
message. `latest_feedback` was rerun as a same-day control. Settings as Runs 039–041;
code at commit `91ed33d`, run from a git worktree pinned to it. Script:
`sweep_plan_ablation.sh` (`WHICH=ds2`). Cost $0.12 for the three runs.

All six DeepSeek modes run on 2026-12-03 (Runs 039–044), 14 tasks × 5 trials:

| Mode | pass@1 | pass@1 vs full history (95% CI) | Repair success | First answer / gen 1 / gen 2 |
| --- | ---: | --- | ---: | --- |
| full_history | 51.4% | ref. | 18/52 (35%) | 18 / 13 / 5 |
| latest_feedback | 41.4% | −10.0 pp (−22.9 to +2.9) | 11/52 (21%) | 18 / 6 / 5 |
| latest_feedback_flat | 37.1% | −14.3 pp (−28.6 to −1.4) | 10/54 (19%) | 16 / 6 / 4 |
| state_raw_feedback | 38.6% | −12.9 pp (−27.1 to 0.0) | 10/53 (19%) | 17 / 6 / 4 |
| structured_plan | 35.7% | −15.7 pp (−31.4 to −1.4) | 9/54 (17%) | 16 / 4 / 5 |
| structured_state | 34.3% | −17.1 pp (−30.0 to −5.7) | 7/53 (13%) | 17 / 5 / 2 |

| Task | latest_feedback | state_raw_feedback | latest_feedback_flat |
| ---: | ---: | ---: | ---: |
| 2 | 2/5 | 0/5 | 1/5 |
| 10 | 1/5 | 1/5 | 1/5 |
| 11 | 3/5 | 1/5 | 3/5 |
| 12 | 3/5 | 2/5 | 3/5 |
| 13 | 2/5 | 0/5 | 0/5 |
| 16 | 5/5 | 5/5 | 5/5 |
| 17 | 2/5 | 5/5 | 1/5 |
| 18 | 5/5 | 5/5 | 5/5 |
| 22 | 1/5 | 3/5 | 2/5 |
| 23 | 1/5 | 3/5 | 1/5 |
| 24, 25, 28 | 0/5 each | 0/5 each | 0/5 each |
| 27 | 4/5 | 2/5 | 4/5 |

Observations:

- **Full history's lead today is mostly at the first repair, where it cannot come from
  history.** At generation 1, `full_history` and `latest_feedback` send the same request
  type: the task, the first answer as an assistant turn, and the verbatim feedback. Today
  they repaired 13/52 and 6/52 at generation 1; on 2026-11-18 (Runs 029, 032) the order was
  reversed, 7/52 and 12/54. Identical request types differ by about 10 points between
  days, so single-run differences of this size are noise.
- **Pooling identical request types gives a consistent format effect.** First-repair
  success (generation-1 passes / attempts whose first answer failed), task bootstrap:
  answer as the model's own turn (full history and latest feedback, both days, four runs)
  38/210 = 18.1%; the same content in one user message (`latest_feedback_flat`) 6/54 =
  11.1%, −7.0 pp (−15.7 to −0.1); the structured-state family (`structured_state` both
  days, `state_raw_feedback`, `structured_plan`) 21/217 = 9.7%, −8.4 pp (−16.1 to −2.1).
  `latest_feedback_flat` differs from `latest_feedback` only in turn structure, so for
  this model the previous answer as its own turn seems to matter more than which text
  the feedback contains. The grouping was chosen after seeing the data and the flat
  interval only just excludes zero, so this is suggestive.
- **No content change recovers the repairs.** Verbatim feedback (19%) and the restored
  plan (17%) sit with the structured state (13%) and the flat transcript (19%), not
  with full history (35%).
- **Second repairs** are rare for every mode (2–5 per 40–50 attempts); no conclusion.
- First answers again equal within noise (16–18 of 70).
- Figure: `VIZ/figures_academic/fig11_mechanism.png` (`VIZ/make_ablation_figure.py`).

## Run 042: api-latest_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate2

- Date: 2026-12-03. Status: **Completed**. Part of the [mechanism ablation](#mechanism-ablation-runs-042044).
- Passes: **29/70 (41.4%)**; first answer 18, after repair 11. Runner errors: 0. Calls 168; 287,492 input + 155,481 output tokens; $0.0414.

## Run 043: api-state_raw_feedback-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate2

- Date: 2026-12-03. Status: **Completed**. Part of the [mechanism ablation](#mechanism-ablation-runs-042044).
- Passes: **27/70 (38.6%)**; first answer 17, after repair 10. Runner errors: 0. Calls 170; 253,065 input + 137,687 output tokens; $0.0348.

## Run 044: api-latest_feedback_flat-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-ablate2

- Date: 2026-12-03. Status: **Completed**. Part of the [mechanism ablation](#mechanism-ablation-runs-042044).
- Passes: **26/70 (37.1%)**; first answer 16, after repair 10. Runner errors: 0. Calls 172; 299,354 input + 158,356 output tokens; $0.0426.

## Turn-structure test (pre-registered): Runs 045–046

Written and committed on 2026-12-03 before either run started.

Question: Runs 042–044 suggested, from a grouping chosen after seeing the data, that
DeepSeek-V4-Flash repairs more often when its previous answer is sent as its own
assistant turn. This test checks that lead with two new modes and predictions fixed in
advance. `structured_turn`: the previous answer as an assistant turn, then the structured
state (without repeating the code) as the user turn. `structured_turn_code`: the same with
only the previous code as the assistant turn. Same model, provider, 14 tasks × 5 trials
and settings as Runs 039–044. Code at commit `1de3b5f` (includes auto-fix ruleset v2 and
the widened UNIT_NAME instruction; DeepSeek produced no unit rewrites in Runs 039–044, so
neither is expected to matter, and the rewrite counts will be reported).

Primary measure: first-repair success (generation-1 passes / attempts whose first answer
failed), compared with the structured-state family pooled in Runs 042–044 (21/217 = 9.7%)
and the answer-as-turn group (38/210 = 18.1%).

Predictions, if turn structure is the cause:

1. `structured_turn` first-repair success ≥ 15%.
2. `structured_turn_code` first-repair success ≥ 15% if the role alone matters; near 10%
   if the model needs its own reasoning text in that turn.
3. Both use fewer input tokens than `latest_feedback` (Run 042: 287,492).

If `structured_turn` stays near 10%, the turn-structure lead is not supported.

### Result (added after the runs)

| Mode | Passed / attempts | pass@1 | vs full history, Run 039 (95% CI) | First answer / gen 1 / gen 2 | First-repair success | Repair success | Input | Output | Cost (USD) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| structured_turn | 29/70 | 41.4% | −10.0 pp (−25.7 to +4.3) | 19 / 4 / 6 | 4/51 (7.8%) | 10/51 (20%) | 273,754 | 120,850 | 0.0337 |
| structured_turn_code | 22/70 | 31.4% | −20.0 pp (−32.9 to −7.1) | 12 / 6 / 4 | 6/58 (10.3%) | 10/58 (17%) | 260,902 | 112,364 | 0.0300 |

Against the predictions:

1. `structured_turn` first-repair success 7.8%, below 15%. **Not met.**
2. `structured_turn_code` 10.3%, near 10%.
3. Input below `latest_feedback`'s 287,492 in both runs. Met (−5% and −9%).

**The turn-structure lead is not supported.** Sending the previous answer (or its code)
as the model's own turn before the state did not restore first repairs (pooled 10/109 =
9.2%, the same as the structured-state family's 9.7%). The post hoc pooled difference in
Runs 042–044 was most likely noise. Across the eight DeepSeek contexts tried on
2026-12-03, every context that sends only the latest attempt repaired 13–21% of failed
first answers, against 35% for `full_history`; the tested factors (design plan, verbatim
feedback, turn structure) do not explain the remaining gap, and it may itself be partly
noise (at the first repair, full history and latest feedback send the same request type
and still differed by 7 attempts). No auto-fix rewrites occurred in either run, so ruleset
v2 had no effect. Code ran from a worktree at `1de3b5f`; cost $0.064.

`structured_turn_code`'s first answers passed 12 of 70, below the 16–19 of every other
run that day although first requests are identical; this is the first-answer noise floor,
and it accounts for most of that mode's low pass@1.

## Run 045: api-structured_turn-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-turn

- Date: 2026-12-03. Status: **Completed**. Part of the [pre-registered turn-structure test](#turn-structure-test-pre-registered-runs-045046).
- Passes: **29/70 (41.4%)**; first answer 19, after repair 10. Runner errors: 0. 273,754 input + 120,850 output tokens; $0.0337.

## Run 046: api-structured_turn_code-fail14-x5-af-gate-dsv4flash-deepinfra-20261203-turn

- Date: 2026-12-03. Status: **Completed**. Part of the [pre-registered turn-structure test](#turn-structure-test-pre-registered-runs-045046).
- Passes: **22/70 (31.4%)**; first answer 12, after repair 10. Runner errors: 0. 260,902 input + 112,364 output tokens; $0.0300.


## GPT-6 Luna, five trials: Runs 047–048

Question: does the qwen3.5-9b result (token saving, no pass-rate change) hold for a strong
model with five trials per task? Runs 024–028 had one trial.

`openai/gpt-6-luna` (not pinned; OpenRouter routes it to OpenAI), all 28 tasks × 5 trials,
`full_history` and `structured_state`. Settings as Runs 024–028 except the output cap,
16,384 tokens instead of 64,000 (two replies had looped to 64k in Run 025); three
generations, temperature 0.5, seed 42, auto-fix on (ruleset v1), lint gate, thinking and
vision off, `--transient-retries 8`. Code: worktree at `91ed33d`. Script:
`runs/analogcoder_pro/sweep_x5_models.sh` (`WHICH=luna`); the first launch of this model
failed before any request because of an empty-array expansion under bash 3.2 and was fixed.

Four `structured_state` attempts were rejected by OpenAI moderation (HTTP 400 "flagged as
potentially violating our usage policy") on harmless prompts: two first requests (tasks 24
and 28, trial 0; the identical requests passed in `full_history`) and two repair requests
(task 22 trial 2, task 25 trial 3). They were rerun with `--trials 1 --seed 42+100·N`
(directories `...-rerun-t0/t2/t3-...`); task 28 trial 0 was flagged again and stays a
runner error.

| Mode | Passed / attempts | pass@1 | 95% CI | pass@5 | First answer / after repair | Repair success | Runner errors |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| full_history | 104/140 | 74.3% | 60.0–87.9% | 82.1% | 95 / 9 | 9/45 (20%) | 0 |
| structured_state | 105/140 | 75.0% | 60.0–88.6% | 82.1% | 93 / 12 | 12/46 (26%) | 1 |

| Mode | Calls | Input | Cached input | Output | Cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: |
| full_history | 222 | 354,519 | 213,589 | 140,677 | 0.0892 |
| structured_state | 225 | 306,029 | 127,388 | 144,568 | 0.0950 |

Paired pass@1 difference: +0.7 pp (95% CI −4.3 to +5.7); better on 4 tasks, worse on 3,
tied on 21.

Observations:

- **No pass-rate effect for a strong model**, as for qwen3.5-9b: the first answer passes
  93–95 of 140 attempts and leaves little for any repair context to change.
- **Input falls 14%, but cost rises 7%.** OpenAI caches the growing prefix of the full
  conversation: 60% of `full_history`'s input was served from cache against 42% for the
  structured state, whose single fresh user message has a shorter reusable prefix. With
  cache-read discounts, the tokens full history resends are cheap. For providers with
  prompt caching, token savings do not translate one to one into cost savings.
- Moderation false positives remain a nuisance for this model (4 of 140 structured-state
  attempts, 0 of 140 full-history attempts); too few to attribute to the prompt format.

Reproduce:

```sh
python3 runs/analogcoder_pro/summarize_trials.py runs/analogcoder_pro \
  'api-*-[ar]*-af-gate-gpt6luna-20261203-x5'
```

## Run 047: api-full_history-all-x5-af-gate-gpt6luna-20261203-x5

- Date: 2026-12-03. Status: **Completed**. Part of [GPT-6 Luna, five trials](#gpt-6-luna-five-trials-runs-047048).
- Passes: **104/140 (74.3%)**; first answer 95, after repair 9. Runner errors: 0. 354,519 input + 140,677 output tokens; $0.0892.

## Run 048: api-structured_state-all-x5-af-gate-gpt6luna-20261203-x5

- Date: 2026-12-03. Status: **Completed**. Part of [GPT-6 Luna, five trials](#gpt-6-luna-five-trials-runs-047048).
- Passes: **105/140 (75.0%)** after substituting three reruns; first answer 93, after repair 12. Runner errors: 1 (moderation). 306,029 input + 144,568 output tokens including reruns; $0.0950.

## Five-generation budget, DeepSeek: Runs 049–050

Question: AnalogCoder capped attempts at three partly because tokens keep rising. Under
the structured state the repair request stays flat, so the saving should grow with the
budget (projection in the paper, Section 5.5). Does a five-generation budget pay off, and
does the saving grow as projected?

Same setup as Runs 039–040 (same day, 14 hard tasks × 5, `deepinfra/fp8`, ruleset v1;
worktree at `91ed33d`) with `--max-generations 5`. Script: `sweep_plan_ablation.sh`
(`WHICH=ds5`). The upstream runner names its work directory `..._retry_5` above three
generations; the launcher's result lookup handles it.

| Mode | Budget | Passes | Passes by generation 0 / 1 / 2 / 3 / 4 | Input | Output | Cost (USD) |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| full_history | 3 (Run 039) | 36/70 | 18 / 13 / 5 / – / – | 311,233 | 149,217 | 0.0404 |
| full_history | 5 | 35/70 | 13 / 7 / 6 / 7 / 2 | 749,269 | 251,990 | 0.0760 |
| structured_state | 3 (Run 040) | 24/70 | 17 / 5 / 2 / – / – | 245,402 | 123,334 | 0.0321 |
| structured_state | 5 | 29/70 | 16 / 7 / 2 / 1 / 3 | 388,885 | 175,918 | 0.0470 |

At five generations, `structured_state` vs `full_history`: pass@1 −8.6 pp (95% CI −27.1 to
+7.1; better on 3 tasks, worse on 3, tied on 8).

Observations:

- **The saving grows with the budget, as projected.** `structured_state` used 21% less
  input than `full_history` at three generations and 48% less at five. Going from three
  to five generations raised `full_history` input by 141% and `structured_state` input by
  58%.
- **Superseded by the replication (Runs 055–056):** the next two points did not hold up.
  Pooled over both runs, both modes gain from five generations and the gap stays at
  about −13 pp.
- **Two more repairs bought full history nothing here.** 35 passes against 36, at 88% more
  cost; its first answers happened to pass less often in this run (13 against 18), so the
  extra 9 late repairs only made up for that. The structured state gained 5 passes (4 at
  generations 3–4) for 46% more cost, narrowing its gap to full history from −17.1 pp to
  −8.6 pp (no longer significant).
- **Per pass**: `full_history` $0.0011 at three generations and $0.0022 at five;
  `structured_state` $0.0013 at three and $0.0016 at five; at matched budgets full history still passes more on these
  tasks for this model. The budget result is one run per arm; first answers vary by
  several passes between runs.

Reproduce:

```sh
python3 runs/analogcoder_pro/summarize_trials.py runs/analogcoder_pro \
  'api-*-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5'
```

## Run 049: api-full_history-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5

- Date: 2026-12-03. Status: **Completed**. Part of the [five-generation budget test](#five-generation-budget-deepseek-runs-049050).
- Passes: **35/70 (50.0%)**; first answer 13, after repair 22. 749,269 input + 251,990 output tokens; $0.0760.

## Run 050: api-structured_state-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5

- Date: 2026-12-03. Status: **Completed**. Part of the [five-generation budget test](#five-generation-budget-deepseek-runs-049050).
- Passes: **29/70 (41.4%)**; first answer 16, after repair 13. 388,885 input + 175,918 output tokens; $0.0470.

## Llama-3.3-70B, five trials: Runs 051–052

Question: the same as Runs 047–048, for a mid-strength open model.

`meta-llama/llama-3.3-70b-instruct` pinned to `deepinfra/turbo`, all 28 tasks × 5 trials,
`full_history` and `structured_state`, four task shards per mode. Settings as the
2026-11-23 one-trial run (16,384-token cap, three generations, temperature 0.5, seed 42,
auto-fix on with ruleset v1, lint gate, thinking and vision off) with
`--transient-retries 8`. Code: worktree at `91ed33d`. Script:
`experiments/sweep_x5_models.sh` (`WHICH=llama` part of the first launch). DeepInfra
answered HTTP 429 (`upstream_provider_shared_pool`) intermittently; the launcher made 17
transient retries (13 and 4 per mode, 5 minutes of waits) and every request was served.

| Mode | Passed / attempts | pass@1 | 95% CI | pass@5 | First answer / after repair | Repair success | Input | Output | Cost (USD) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 66/140 | 47.1% | 32.1–62.9% | 71.4% | 45 / 21 | 21/95 (22%) | 661,769 | 256,119 | 0.1481 |
| structured_state | 68/140 | 48.6% | 33.6–63.6% | 67.9% | 49 / 19 | 19/91 (21%) | 456,707 | 231,442 | 0.1197 |

Paired pass@1 difference +1.4 pp (95% CI −7.9 to +10.7); better on 4 tasks, worse on 3,
tied on 21. Tasks 9–28: 32.0% against 35.0%, repair success 17% in both.

Observations:

- **No pass-rate effect**, as for qwen3.5-9b and GPT-6 Luna. Repair success is the same
  in both modes (21–22%), unlike qwen's Medium/Hard gain and DeepSeek's loss.
- **Input −31%, cost −19%.** DeepInfra reported no cached tokens for this model, so cost
  follows tokens, unlike GPT-6 Luna (Runs 047–048). Output fell 10%.
- With five trials, three of the four models tested on all 28 tasks (qwen3.5-9b, GPT-6
  Luna, Llama-3.3-70B) show no detectable pass-rate change with the structured state;
  DeepSeek-V4-Flash, tested on its 14 hardest tasks, is the exception.

Reproduce:

```sh
python3 experiments/summarize_trials.py runs/analogcoder_pro \
  'api-*-all-x5-s?-af-gate-llama33-70b-20261203-x5'
```

## Run 051: api-full_history-all-x5-af-gate-llama33-70b-20261203-x5

- Date: 2026-12-03. Status: **Completed**. Part of [Llama-3.3-70B, five trials](#llama-33-70b-five-trials-runs-051052). Four task shards (`...-all-x5-s0..s3-...`).
- Passes: **66/140 (47.1%)**; first answer 45, after repair 21. Runner errors: 0. 661,769 input + 256,119 output tokens; $0.1481.

## Run 052: api-structured_state-all-x5-af-gate-llama33-70b-20261203-x5

- Date: 2026-12-03. Status: **Completed**. Part of [Llama-3.3-70B, five trials](#llama-33-70b-five-trials-runs-051052). Four task shards.
- Passes: **68/140 (48.6%)**; first answer 49, after repair 19. Runner errors: 0. 456,707 input + 231,442 output tokens; $0.1197.

## Plan-restoring mode on qwen3.5-9b: Runs 053–054

Question: does `structured_plan` (Runs 039–041) behave differently on the model where the
structured state helped? A same-day `full_history` control also checks whether Run 034
replicates two weeks later.

`qwen/qwen3.5-9b` on `deepinfra/bf16/priority` (the standard `deepinfra/bf16` tier returned
HTTP 429 `engine_overloaded` on every request that morning; the priority tier serves the
same bf16 weights at 1.5× the price and was much slower: mean attempt 8.0 minutes against
1.4 in Runs 034–038). All 28 tasks × 5 trials, four task shards per mode. Settings as Runs
034–038 (top-p 0.95, top-k 20, presence penalty 1.5, temperature 0.5, 16,384-token cap,
vision on, thinking off, auto-fix on with ruleset v1, lint gate, three generations,
`--transient-retries 8`). Code: worktree at `554b2a8`. Script:
`experiments/sweep_plan_ablation.sh` (`WHICH=qwen QWEN_PROVIDER=deepinfra/bf16/priority`).

| Mode | Passed / attempts | pass@1 | 95% CI | pass@5 | First answer / after repair | Repair success | Input | Output | Cost (USD) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 65/140 | 46.4% | 32.1–61.4% | 67.9% | 42 / 23 | 23/97 (24%) | 1,284,223 | 821,125 | 0.3774 |
| structured_plan | 71/140 | 50.7% | 37.1–64.3% | 82.1% | 45 / 26 | 26/95 (27%) | 726,184 | 799,665 | 0.2889 |

Paired pass@1 difference +4.3 pp (95% CI −5.0 to +13.6); better on 10 tasks, worse on 5,
tied on 13. Tasks 9–28: 30.0% against 35.0%; repair success 14% (11/80) against 21% (17/82).

Observations:

- **The baseline replicates.** `full_history` gave 46.4% pass@1 and 1,284,223 input tokens,
  against 45.7% and 1,272,313 in Run 034 two weeks earlier on the standard tier.
- **Restoring the plan neither helps nor hurts qwen.** pass@1 and Medium/Hard repair
  success move the same way as with the structured state in Runs 034–038 (21–26% repair
  on tasks 9–28 against 12% for full history).
- **The plan costs tokens without a benefit**: input −43% against −53% for
  `structured_state` (Run 035); cost −23%. On neither model did restoring the plan add
  anything, so the plain structured state remains the better default.
- One `full_history` attempt ended in an upstream checker crash (runner error).
- **Script incident.** `sweep_plan_ablation.sh` was edited in place (a Python rewrite of
  the same file) while this sweep was running from it. After its final `wait`, bash
  resumed reading the changed file at an old byte offset, ran a fragment and stopped at
  the workspace-exists guard with exit 1. All eight shards had already finished and been
  renamed; nothing else ran. Running scripts must not be edited in place (copy, or use
  `sed -i`, which writes a new file).

Reproduce:

```sh
python3 experiments/summarize_trials.py runs/analogcoder_pro \
  'api-*-all-x5-s?-af-gate-qwen35-9b-deepinfra-20261203-prio'
```

## Run 053: api-full_history-all-x5-af-gate-qwen35-9b-deepinfra-20261203-prio

- Date: 2026-12-03. Status: **Completed**. Part of [plan-restoring mode on qwen3.5-9b](#plan-restoring-mode-on-qwen35-9b-runs-053054). Four task shards.
- Passes: **65/140 (46.4%)**; first answer 42, after repair 23. Runner errors: 1 (checker crash). 1,284,223 input + 821,125 output tokens; $0.3774.

## Run 054: api-structured_plan-all-x5-af-gate-qwen35-9b-deepinfra-20261203-prio

- Date: 2026-12-03. Status: **Completed**. Part of [plan-restoring mode on qwen3.5-9b](#plan-restoring-mode-on-qwen35-9b-runs-053054). Four task shards.
- Passes: **71/140 (50.7%)**; first answer 45, after repair 26. Runner errors: 0. 726,184 input + 799,665 output tokens; $0.2889.

## Five-generation budget replication: Runs 055–056

Question: Runs 049–050 were one run per arm, and first answers vary by several passes
between runs. Do their results replicate?

Identical setup and code (worktree at `91ed33d`), script `experiments/sweep_plan_ablation.sh`
(`WHICH=ds5`), stamp `20261203-g5b`.

| Mode | Run | Passes | By generation 0 / 1 / 2 / 3 / 4 | Input | Output | Cost (USD) |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| full_history | 049 | 35/70 | 13 / 7 / 6 / 7 / 2 | 749,269 | 251,990 | 0.0760 |
| full_history | 055 | 46/70 | 19 / 6 / 14 / 6 / 1 | 599,834 | 208,990 | 0.0621 |
| structured_state | 050 | 29/70 | 16 / 7 / 2 / 1 / 3 | 388,885 | 175,918 | 0.0470 |
| structured_state | 056 | 34/70 | 17 / 10 / 3 / 2 / 2 | 362,281 | 163,027 | 0.0442 |

Run 056 vs 055: pass@1 −17.1 pp (95% CI −37.1 to −1.4; better on 2 tasks, worse on 5, tied
on 7).

Pooled over both runs, five generations: `full_history` 81/140 (57.9%), `structured_state`
63/140 (45.0%). Three generations, pooled over Runs 029–030 and 039–040: 68/140 (48.6%) and
46/140 (32.9%).

Observations:

- **The token result replicates.** `structured_state` used 40% less input than
  `full_history` here and 44% less pooled, against 21% at three generations.
- **The pass-rate result of Runs 049–050 does not.** Full history's first answers passed
  13 of 70 in Run 049 and 19 here; with that noise removed by pooling, both modes gain
  about 9–12 points from two more generations, and the structured state stays about 13
  points behind full history on these tasks for this model, as at three generations.
- Comparisons across days carry provider-side variance; the within-day gaps are −8.6 and
  −17.1 pp.

Reproduce:

```sh
python3 experiments/summarize_trials.py runs/analogcoder_pro \
  'api-*-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5b'
```

## Run 055: api-full_history-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5b

- Date: 2026-12-03. Status: **Completed**. Part of the [five-generation replication](#five-generation-budget-replication-runs-055056).
- Passes: **46/70 (65.7%)**; first answer 19, after repair 27. 599,834 input + 208,990 output tokens; $0.0621.

## Run 056: api-structured_state-fail14-x5-g5-af-gate-dsv4flash-deepinfra-20261203-g5b

- Date: 2026-12-03. Status: **Completed**. Part of the [five-generation replication](#five-generation-budget-replication-runs-055056).
- Passes: **34/70 (48.6%)**; first answer 17, after repair 17. 362,281 input + 163,027 output tokens; $0.0442.

## DeepSeek on the other 14 tasks: Runs 057–058

Question: every DeepSeek multi-trial run so far used the 14 tasks that failed at least once
in its first sweep, so Table 4 had no 28-task DeepSeek row. What does the comparison look
like on all 28 tasks? Pre-registered as P4 in `experiments/PREREG_repair_dynamics.md`.

Same settings as Runs 039–040 (`deepinfra/fp8`, three generations, temperature 0.5, seed 42,
196,608-token cap, auto-fix on, lint gate), tasks 1 3 4 5 6 7 8 9 14 15 19 20 21 26 × 5
trials. Worktree at `c629c8b`, script `experiments/sweep_plan_ablation.sh` (`WHICH=dseasy`),
stamp `20261203-easy`. Cost $0.041 for both runs.

| Mode | Run | Passes | First answer / after repair | Repair success | Input (cached) | Output | Cost (USD) |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| full_history | 057 | 62/70 (88.6%) | 58 / 4 | 4/12 | 154,981 (110,592) | 90,503 | 0.0223 |
| structured_state | 058 | 67/70 (95.7%) | 58 / 9 | 9/12 | 121,001 (95,744) | 80,282 | 0.0184 |

Run 058 vs 057: +7.1 pp (95% CI +1.4 to +14.3; better on 4 tasks, worse on none).

All 28 tasks (`python3 experiments/deepseek_all28.py`; `summarize_trials.py` cannot merge
directories with disjoint task sets that lack shard suffixes):

| Combination | full_history | structured_state | Difference (95% CI) | Repair success | Input | Cost |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| Same day, Runs 039–040 + 057–058 | 70.0% | 65.0% | −5.0 (−13.6, +2.9) | 22/64 vs 16/65 | −21% | −19% |
| First run, Runs 029–030 + 057–058 | 67.1% | 63.6% | −3.6 (−12.1, +5.0) | 18/64 vs 18/69 | | |

Observations:

- **P4 half holds.** Both modes passed 58 of 70 first answers on these tasks, as predicted.
  The 28-task gap (−5.0 pp) is smaller than the predicted half of the 14-task gap (−8.6 pp)
  because the structured state did *better* on the easy tasks, and its interval now includes
  zero.
- On the easy tasks the structured state repaired 9 of 12 failed first answers against 4 of
  12. Twelve failures per arm is a small sample; this is not evidence that the state helps
  DeepSeek, but it shows the drop is specific to the hard tasks.
- DeepInfra reported cached input tokens for DeepSeek on 2026-12-03 (71% of full-history
  input in Run 057), so costs here include cache discounts, unlike the qwen and Llama runs.

## Run 057: api-full_history-easy14-x5-af-gate-dsv4flash-deepinfra-20261203-easy

- Date: 2026-12-03. Status: **Completed**. Part of [DeepSeek on the other 14 tasks](#deepseek-on-the-other-14-tasks-runs-057058).
- Passes: **62/70 (88.6%)**; first answer 58, after repair 4. Runner errors: 0. Calls 91; 154,981 input + 90,503 output tokens; $0.0223.

## Run 058: api-structured_state-easy14-x5-af-gate-dsv4flash-deepinfra-20261203-easy

- Date: 2026-12-03. Status: **Completed**. Part of [DeepSeek on the other 14 tasks](#deepseek-on-the-other-14-tasks-runs-057058).
- Passes: **67/70 (95.7%)**; first answer 58, after repair 9. Runner errors: 0. Calls 86; 121,001 input + 80,282 output tokens; $0.0184.

## Repair-dynamics analysis (pre-registered, no model calls): A1–A3

Question: three re-analyses of saved runs, fixed in advance in
`experiments/PREREG_repair_dynamics.md` (commit `c629c8b`, before any of them were computed).
(1) At an equal token budget per attempt, which mode passes more? (2) Is the structured
state's repair success non-inferior to full history within 5 pp? (3) Does the structured
state make models repeat the same failure?

Data: Runs 034/035 (qwen), 051/052 (Llama), 047/048 (GPT-6 Luna), 029/030 and 039/040
(DeepSeek, three generations), 049/050 and 055/056 (DeepSeek, five generations). 1,393
attempts after dropping runner errors (so pass rates differ slightly from Table 4, which
counts runner errors as failures). Bootstrap 10,000 draws, seed 0, tasks resampled within
each run pair, paired by task.

Implementation notes: Run 034 made vision (plot-reading) calls; their tokens are charged to
the generation they follow and they are not counted as generations. Failure signatures use
`Attempt.signature` from `context_engineering/state.py` on the raw upstream feedback in each
attempt's `p<task>_<trial>_messages.txt`, which all modes record.

### A1: pass rate at equal per-attempt token budgets

Policy: an attempt stops before the call that would push its cumulative input + output
tokens above B. B* = median tokens of a `full_history` attempt that used every generation:
18,306 (qwen), 8,687 (Llama), 6,956 (GPT-6 Luna), 8,672 (DeepSeek).

| | full_history | structured_state | Difference (95% CI) |
| --- | ---: | ---: | --- |
| DeepSeek, 5 generations, at B* = 8,672 (primary) | 37.9% | 39.3% | +1.4 (−5.0, +7.9) |
| DeepSeek, 5 generations, no budget | 57.9% | 45.0% | |

Pass rate at B* from the curves (Figure `fig12_budget_curves.png`, data
`VIZ/data/budget_curves.csv`): qwen 41.4 / 48.0, Llama 43.6 / 48.6, GPT-6 Luna 73.6 / 73.0,
DeepSeek three generations 42.1 / 32.9.

- **P1 is wrong for DeepSeek at B*.** The prediction was a negative point estimate; it is
  +1.4 pp. At the budget of one full-length full-history attempt, the two modes are level.
  The gap opens only above about 10k tokens: the structured state's curve flattens at 45%
  from about 14k tokens on, while full history keeps rising to 58% at about 25k. This needs
  the five-generation cap: on the three-generation runs the structured state cannot spend its
  savings on more attempts and trails at every budget above 2k tokens (32.9% vs 42.1% at B*).
- At low budgets the comparison is dominated by first answers and the first repair, which
  are noisy: on the three-generation DeepSeek runs full history leads by 4–10 pp at
  3–8k tokens, on the five-generation runs the structured state leads by up to 7 pp.
- **P1 mostly holds for qwen and Llama:** the structured state is at or above full history at
  every budget above 4.7k (qwen) and 2.4k (Llama) tokens, by up to +8.8 and +6.4 pp. Below
  that, where only first answers and some first repairs fit, it trails by up to 2.9 and 3.6 pp,
  which is within first-answer noise. **GPT-6 Luna** is level (−2.9 to +2.1 pp): its first
  answers pass so often that budgets barely matter.

### A2: repair success, non-inferiority margin −5 pp

| | full_history | structured_state | Difference (95% CI) | First-answer control |
| --- | ---: | ---: | --- | --- |
| qwen3.5-9B | 23.5% | 28.9% | +5.4 (−6.1, +15.7) | +0.2 (−10.7, +10.2) |
| Llama-3.3-70B | 22.1% | 20.9% | −1.2 (−13.7, +11.1) | +2.9 (−2.9, +8.6) |
| GPT-6 Luna | 20.0% | 27.9% | +7.9 (−5.6, +23.4) | −1.4 (−8.6, +5.0) |
| DeepSeek-V4-Flash | 30.8% | 14.5% | −16.2 (−27.7, −5.0) | −4.3 (−12.1, +1.4) |
| **All four, equal weight (primary)** | | | **−1.0 (−7.2, +5.4)** | −0.7 (−4.6, +3.0) |
| Three, DeepSeek excluded (exploratory) | | | +4.0 (−3.2, +11.6) | +0.5 (−4.0, +4.9) |

- **P2 holds:** across all four models, non-inferiority is not shown (lower bound −7.2 pp).
- Without DeepSeek the lower bound is −3.2 pp, inside the margin. That subset excludes the
  model already known to drop, so it is selected on the outcome; it says the structured
  state is not worse by more than 5 pp *for models like these three*, not in general.
- The first-answer controls are near zero, as they should be (identical first requests).

### A3: repeated failures on consecutive failed generations

| Model | Mode | Pairs | Same signature | Resubmitted code | Revisited older code |
| --- | --- | ---: | ---: | ---: | ---: |
| qwen3.5-9B | full_history | 84 | 26.2% | 3.8% | 1.2% |
| qwen3.5-9B | structured_state | 78 | 48.7% | 4.6% | 2.6% |
| Llama-3.3-70B | full_history | 84 | 41.7% | 0.0% | 0.0% |
| Llama-3.3-70B | structured_state | 74 | 55.4% | 13.3% | 10.8% |
| GPT-6 Luna | full_history | 37 | 70.3% | 19.5% | 13.5% |
| GPT-6 Luna | structured_state | 34 | 55.9% | 14.3% | 5.9% |
| DeepSeek, 3 gen. | full_history | 84 | 51.2% | 9.0% | 2.4% |
| DeepSeek, 3 gen. | structured_state | 99 | 59.6% | 17.2% | 8.1% |
| DeepSeek, 5 gen. | full_history | 232 | 52.6% | 11.2% | 10.8% |
| DeepSeek, 5 gen. | structured_state | 257 | 65.0% | 33.0% | 26.1% |

- **P3's first half holds:** DeepSeek repeats the same failure more under the structured
  state (+8.4 pp at three generations, +12.4 at five).
- **Its second half does not:** qwen (+22.5 pp) and Llama (+13.7 pp) repeat more too, and
  they lose no repair success. As written in the pre-registration, repeated failure is
  therefore not a DeepSeek-specific explanation, and the hypothesis that the drop comes from
  the model forgetting what it tried is weakened.
- Post hoc, labelled as such: with five generations the structured state resubmitted
  identical code in a third of DeepSeek's repairs, and its pass curve stops rising at the
  same point (A1). An exploratory check on Run 032 (`latest_feedback`, which also shows only
  the latest attempt) found 17.7% resubmissions with repair success equal to full history
  (27.8%), so resubmission alone does not explain the drop either. A zero-token detector for
  identical resubmissions is a candidate improvement for every model; it would need its own
  pre-registered test.

Reproduce:

```sh
.venv/bin/python experiments/analyze_repair_dynamics.py --csv-dir VIZ/data
VIZ_THEME=academic .venv/bin/python VIZ/make_budget_figure.py
```

## Harness lookup: Stage 1 coverage and Stage 2 replay (branch `research/api-doc-lookup`)

Question: can the harness itself retrieve the reference text a failing repair needs, by grep and
exact symbol match (no embeddings, no model call), and does showing it help the next repair?
Code: `context_engineering/api_lookup.py`, modes `structured_lookup` / `structured_locate`.
Workspace and full notes: `research/api_lookup/`.

**Stage 1 (offline, no model calls).** 498 PYTHON_API-layer failing generations from 35 saved API
runs (full_history and latest_feedback, auto-fix on, lint gate). 150 were raised by a line of the
upstream checker that the harness appends to the model's code (grep locates 150/150): 102 are the
filter checkers' fallback `circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)`, which
always raises in PySpice 1.5 because `ac_value` is not an argument; it runs whenever no element
name contains "vin" (`problem_check/{LowPass,HighPass,BandPass,BandStop}.py` line 9). Only 29
failures in model code have an API card; the rest are generic Python slips, unit names and
duplicates that auto-fix and lint already handle. `state.py` labelled the checker-raised errors
PYTHON_ERROR and kept only the innermost (`Netlist.py`) frame.

**Stage 2 replay L1, DeepSeek-V4-Flash** (pre-registered in `research/api_lookup/stage2/PROTOCOL.md`,
commit `2acfe02`). 40 CONTRACT items (checker-raised) and 40 API items, each a saved failing state
replayed as attempt 2 of 3; DeepSeek-V4-Flash on `deepinfra/fp8`, temperature 0.5, 4 samples per
item and arm, same seed across arms; replies judged by the unchanged checker (auto-fix on, lint
gate). 800 replies (the protocol's "560 requests" was an arithmetic slip; the design is
40×3×4 + 40×2×4), 0 runner errors, $0.146. Effects are paired item means with 95% item-bootstrap CIs.

| Set | Outcome | structured_state | structured_locate | structured_lookup | lookup − state | lookup − locate |
| --- | --- | ---: | ---: | ---: | --- | --- |
| CONTRACT | cleared (primary) | 16.9% | 67.5% | 70.6% | **+53.7 pp [+42.5, +65.0]** (H2 supported) | +3.1 pp [−10.0, +15.6] (H2b not supported) |
| CONTRACT | passed | 6.2% | 29.4% | 55.6% | +49.4 pp [+36.9, +61.3] | +26.3 pp [+13.1, +39.4] |
| API | cleared (primary) | 93.8% | n/a | 92.5% | −1.3 pp [−6.9, +4.4] (H1 not supported) | n/a |
| API | passed | 22.5% | n/a | 21.2% | −1.3 pp [−8.7, +5.6] | n/a |

Task-cluster bootstrap intervals agree in sign for every contrast above (`research/api_lookup/data/stage2_analysis_ds.csv`).
Under the control, 133 of 160 CONTRACT replies hit the same checker line again and 29 resubmitted
the failing code unchanged. With only the location sentence (`structured_locate`) the model
usually renames something to contain "vin" and the next failure moves on (30 replies end with a
floating `vin` node), so the error clears but the circuit rarely passes; the grepped snippet
(`if "vin" in element.name.lower(): element.dc_value = "dc 2.5 ac 1"`) shows that the input
*source* must carry the name, and passes nearly double. Side effect: 35 of 160 lookup replies
copied the checker's invalid `ac_value=1` into their own code. API items sit at a ceiling: once the
lint or traceback names the symbol, DeepSeek clears 94% without a card.

**Stage 2 replay, second model: qwen3.5-9B** (secondary, `PROTOCOL.md` addendum, commit `bb68e1f`).
Same 40 CONTRACT items and three arms. Via OpenRouter (`qwen/qwen3.5-9b`, `deepinfra/bf16`, Ollama sampler
defaults, temperature 0.5, max_tokens 16384), 2 samples: 240 replies, 0 runner errors, $0.126.

| Contrast (qwen3.5-9B, API) | cleared | passed |
| --- | --- | --- |
| rates: state / locate / lookup | 30.0% / 37.5% / 52.5% | 16.2% / 12.5% / 33.8% |
| lookup − state (H2) | **+22.5 pp [+7.5, +36.2]** (replicated) | +17.5 pp [+2.5, +32.5] |
| lookup − locate (H2b) | +15.0 pp [+1.3, +28.7] (task-cluster CI includes 0) | +21.2 pp [+10.0, +33.8] |

The effect replicates at about 40% of DeepSeek's size. qwen copies the checker's invalid line more
often (lookup 17/80, locate 10/80 replies), which is the side effect card v2 removes for DeepSeek.
The local Ollama run of the same model (Q4_K_M, max_tokens 8192) was stopped at 45 replies (15 items,
1 sample; ~4 minutes per request): lookup − state cleared −13.3 pp [−46.7, +20.0], passed −20.0 pp
[−46.7, +6.7]. Too small to read; reported as is (`data/stage2_results_qwen.jsonl`).

**Stage 2c replay L2, DeepSeek-V4-Flash: card v2 on held-out items** (pre-registered in
`research/api_lookup/stage2/PROTOCOL_H2c.md`, commit `81815c4`). 40 CONTRACT items never replayed
before (25 filter-checker, 8 Subtractor, 7 Mixer); arms structured_state, structured_lookup (v1),
structured_lookup_v2 (v1 plus: the marked checker line is itself invalid PySpice, do not copy it).
4 samples, 480 replies, 0 runner errors, $0.077.

| Contrast | Items | Outcome | Effect [95% CI] | Verdict |
| --- | --- | --- | --- | --- |
| v2 − v1 (H2c, primary) | 25 filter items | passed | +5.0 pp [−4.0, +15.0] | not supported |
| v2 − v1 | all 40 | passed | +0.6 pp [−6.2, +7.5] | |
| v1 − state (H2 out of sample) | all 40 | cleared | **+68.8 pp [+60.0, +76.9]** | replicated |
| v1 − state | all 40 | passed | +53.7 pp [+42.5, +64.4] | |

Pass rates on all 40 held-out items: structured_state 5.6%, v1 59.4%, v2 60.0%. Copying of the
checker's `ac_value=1` into the reply's own code on the filter items: v1 21/100, v2 0/100 (predicted
under 8%). The stopped copies mostly turned into the same checker failure again (same target:
v1 4, v2 19), not into passes, so the net gain is within noise.

**Exploratory: what the crashing fallback costs the benchmark** (no model calls,
`research/api_lookup/stage1/checker_fix_replay.py`). The 102 saved failing answers on tasks 10-13
whose feedback is the fallback's `Unknown argument ac_value=1` were re-evaluated with a copy of the
four filter checkers whose fallback line is valid PySpice (`circuit.V('in', 'Vin', circuit.gnd,
'dc 0 ac 1')`), nothing else changed. With the pinned checkers 0/102 pass; with the fixed fallback
**68/102 pass** (DeepSeek-V4-Flash 65/91, qwen3.5-9B 3/11). So most DeepSeek "failures" on the
filter tasks that reach this line are correct filters rejected by a checker bug. First answers rarely
reach it: re-scoring all 479 saved DeepSeek first answers on tasks 10-13 (25 runs; exact, since the first
request is identical across modes) gives 74 passes with the pinned checker and 85 with the valid fallback
(task 13: 13 to 23; tasks 10-12 change by at most 1), and none the other way
(`research/api_lookup/stage1/first_answer_rescore.py`). The fallback is mostly reached during repairs. The pinned upstream is unchanged; this is a
benchmark-validity note.

## Stage 3 (H3): does the lookup close DeepSeek's gap on the filter tasks? Runs 059–064

Pre-registered in `research/api_lookup/stage3/PROTOCOL.md` (commit `bef5848`, before any Stage 2
or Stage 3 result). DeepSeek-V4-Flash with the settings of Runs 039–040 (`deepinfra/fp8`, three
generations, temperature 0.5, seed 42, 196,608-token cap, auto-fix on, lint gate). Three arms run
concurrently on 2026-12-05. Block A: tasks 10-13 × 10 trials (primary); block B: tasks 2 16 17 18 22
23 24 25 27 28 × 5. Script: `experiments/sweep_lookup_h3.sh`; analysis
`research/api_lookup/stage3/analyze.py` (attempts resampled within task, 10,000 resamples, seed 0).

| Arm | Block A passes | Block B passes | A+B | Input tokens / attempt (A, B) | Cost (A+B) |
| --- | ---: | ---: | ---: | --- | ---: |
| full_history | 24/40 (60.0%) | 26/50 (52.0%) | 50/90 (55.6%) | 4,466, 4,347 | $0.0503 (1 call unpriced) |
| structured_state | 10/40 (25.0%) | 22/50 (44.0%) | 32/90 (35.6%) | 3,907, 3,215 | $0.0371 |
| structured_lookup | 24/40 (60.0%) | 22/50 (44.0%) | 46/90 (51.1%) | 3,657, 3,327 | $0.0370 |

- **H3 (primary): structured_lookup − structured_state on block A = +35.0 pp [+15.0, +52.5]. Supported.**
- H3-s1: structured_lookup − full_history on block A = +0.0 pp [−20.0, +20.0] (level).
- H3-s2: structured_lookup − structured_state on A+B = +15.6 pp [+4.4, +25.6].
- Exploratory: full_history − structured_state on A = +35.0 pp [+15.0, +55.0]; structured_lookup − full_history on A+B = −4.4 pp [−15.6, +6.7].
- Trials that hit a checker-contract failure (filter `ac_value`, Subtractor `vin1_name`, Mixer `Vrfp`) and still passed: full_history 6/20, structured_state 0/22, structured_lookup 10/18.
- Per task in block A (full_history / state / lookup): task 10 5/4/5, task 11 8/1/8, task 12 7/3/7, task 13 4/2/4.
- Block B: lookup equals state (22/50 each), as predicted; contract errors are rare there.
- The one runner error is an OpenRouter 504 (provider timeout) in full_history task 13 trial 7, counted as a non-pass per the protocol (24/39 excluding it).
- Predictions held: state 25% (predicted 25-45%), full history 60% (50-65%), lookup +35 pp over state (≥ +20) and level with full history.

Reading: on the four filter tasks the whole structured-state deficit for DeepSeek is accounted for by the hidden
checker contract. With the grepped checker snippet in the state, the structured state matches full history there
while sending 18% fewer input tokens per attempt. Over the 14 hard tasks a 4.4-point gap to full history remains,
inside its interval.

## Run 059: api-full_history-h3A-x10-af-gate-dsv4flash-deepinfra-20261205-0002

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 3 (H3)](#stage-3-h3-does-the-lookup-close-deepseeks-gap-on-the-filter-tasks-runs-059064).
- Passes: **24/40 (60.0%)**; first answer 9, after repair 15. Runner errors: 1 (OpenRouter 504). Calls 91; 178,642 input + 57,874 output tokens; $0.0173 for 90 priced calls.

## Run 060: api-structured_state-h3A-x10-af-gate-dsv4flash-deepinfra-20261205-0002

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 3 (H3)](#stage-3-h3-does-the-lookup-close-deepseeks-gap-on-the-filter-tasks-runs-059064).
- Passes: **10/40 (25.0%)**; first answer 7, after repair 3. Runner errors: 0. Calls 104; 156,278 input + 49,201 output tokens; $0.0134.

## Run 061: api-structured_lookup-h3A-x10-af-gate-dsv4flash-deepinfra-20261205-0002

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 3 (H3)](#stage-3-h3-does-the-lookup-close-deepseeks-gap-on-the-filter-tasks-runs-059064).
- Passes: **24/40 (60.0%)**; first answer 10, after repair 14. Runner errors: 0. Calls 95; 146,261 input + 45,378 output tokens; $0.0127.

## Run 062: api-full_history-h3B-x5-af-gate-dsv4flash-deepinfra-20261205-0002

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 3 (H3)](#stage-3-h3-does-the-lookup-close-deepseeks-gap-on-the-filter-tasks-runs-059064).
- Passes: **26/50 (52.0%)**; first answer 14, after repair 12. Runner errors: 0. Calls 113; 217,343 input + 127,220 output tokens; $0.0330.

## Run 063: api-structured_state-h3B-x5-af-gate-dsv4flash-deepinfra-20261205-0002

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 3 (H3)](#stage-3-h3-does-the-lookup-close-deepseeks-gap-on-the-filter-tasks-runs-059064).
- Passes: **22/50 (44.0%)**; first answer 15, after repair 7. Runner errors: 0. Calls 115; 160,772 input + 95,168 output tokens; $0.0237.

## Run 064: api-structured_lookup-h3B-x5-af-gate-dsv4flash-deepinfra-20261205-0002

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 3 (H3)](#stage-3-h3-does-the-lookup-close-deepseeks-gap-on-the-filter-tasks-runs-059064).
- Passes: **22/50 (44.0%)**; first answer 14, after repair 8. Runner errors: 0. Calls 118; 166,357 input + 96,257 output tokens; $0.0243.

## Stage 4: lookup card on other models, Runs 065–076

Requested by the user after Stage 3. Pre-registered in `research/api_lookup/stage4/PROTOCOL.md` (commit `4d9e31e`;
block-B addendum `3a8a3e4`, both before any Stage 4 result). Each model with the settings of its five-trial runs
(16,384-token cap, three generations, temperature 0.5, seed 42, auto-fix on, lint gate): qwen3.5-9B on
`deepinfra/bf16` with the Ollama sampler, Llama-3.3-70B on `deepinfra/turbo`, GPT-6 Luna on default routing (arms
one at a time). Block A: tasks 10-13 × 10 for all three models. Block B (qwen only): tasks 19 and 27 × 10. Scripts
`experiments/sweep_lookup_h4.sh`, `experiments/sweep_lookup_h4b.sh`; analysis `stage3/analyze.py --prefix h4`.

| Model, block | full_history | structured_state | structured_lookup | lookup − state [95% CI] | Contract-hit trials (fh / state / lookup), passed after |
| --- | ---: | ---: | ---: | --- | --- |
| DeepSeek, A (Stage 3, for reference) | 24/40 | 10/40 | 24/40 | +35.0 pp [+15.0, +52.5] | 20→6, 22→0, 18→10 |
| qwen3.5-9B, A | 30/40 | 32/40 | 32/40 | +0.0 pp [−15.0, +15.0] | 6→2, 7→2, 5→2 |
| qwen3.5-9B, B (tasks 19, 27) | 5/20 | 6/20 | 8/20 | +10.0 pp [−20.0, +40.0] | 16→2, 15→2, 15→5 |
| Llama-3.3-70B, A | 23/40 | 16/40 | 14/40 | −5.0 pp [−20.0, +7.5] | 0, 0, 0 |
| GPT-6 Luna, A | 36/40 | 38/40 | 38/40 | +0.0 pp [−7.5, +7.5] | 0, 0, 0 |

- **H4-qwen, H4-llama, H4-luna, H4-qwen-B: none supported.** Llama and Luna as predicted (no exposure). qwen block A
  below its prediction (+5 to +15 pp); block B point estimate inside the predicted +5 to +20 pp, CI includes 0.
- qwen A+B: lookup − state +3.3 pp [−10.0, +16.7]; lookup − full_history +8.3 pp [−5.0, +21.7].
- Per task, qwen block B (fh / state / lookup): task 19 0/3/2, task 27 5/3/6.
- Runner errors: Luna 4/2/2 (OpenRouter HTTP 400 from OpenAI, body not logged); qwen lookup block B 1 (read timeout).
  All counted as non-passes.
- **Part B (Llama and Luna replay) was not run.** Block B cost $0.145 against the $0.06 estimate (qwen writes about
  11k output tokens per attempt on these tasks); the balance after Part A and block B was $0.161 and Part B
  (about $0.14) would have crossed the $0.10 stop in the protocol.
- Exploratory, not pre-registered: Llama's structured state trails full history on block A by 17.5 pp
  [+2.5, +32.5], almost all on task 11 (8/10 vs 1/10) with no contract failures. Llama builds a low-pass (series R,
  shunt C) for the high-pass task; with the structured state it keeps the topology and retunes values, with full
  history it swaps R and C. Needs its own test.
- Stage 4 cost: $0.422 (Part A $0.277, block B $0.145).

Reading: the card's realized gain is bounded by how often a model triggers the hidden checker contract. Llama and
Luna never reach the broken filter fallback, so the card never appears. qwen reaches it in a minority of filter
trials and its structured state already matches full history there. On qwen's Mixer and Subtractor tasks, where it
hits the contract in three quarters of trials, recovery after a hit is 5/15 with the card vs 2/15 without, but 20
attempts per arm cannot separate that from noise. The large gain is specific to DeepSeek on the filter tasks.

## Run 065: api-full_history-h4A-x10-af-gate-qwen35-9b-deepinfra-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **30/40 (75.0%)**; first answer 20, after repair 10. Runner errors: 0. Calls 74; 206,873 input + 127,520 output tokens; $0.0398.

## Run 066: api-structured_state-h4A-x10-af-gate-qwen35-9b-deepinfra-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **32/40 (80.0%)**; first answer 12, after repair 20. Runner errors: 0. Calls 82; 141,948 input + 142,090 output tokens; $0.0355.

## Run 067: api-structured_lookup-h4A-x10-af-gate-qwen35-9b-deepinfra-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **32/40 (80.0%)**; first answer 13, after repair 19. Runner errors: 0. Calls 83; 143,892 input + 173,972 output tokens; $0.0405.

## Run 068: api-full_history-h4A-x10-af-gate-llama33-70b-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **23/40 (57.5%)**; first answer 13, after repair 10. Runner errors: 0. Calls 89; 166,405 input + 48,381 output tokens; $0.0321.

## Run 069: api-structured_state-h4A-x10-af-gate-llama33-70b-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **16/40 (40.0%)**; first answer 11, after repair 5. Runner errors: 0. Calls 97; 147,047 input + 38,022 output tokens; $0.0269.

## Run 070: api-structured_lookup-h4A-x10-af-gate-llama33-70b-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **14/40 (35.0%)**; first answer 10, after repair 4. Runner errors: 0. Calls 98; 148,484 input + 37,564 output tokens; $0.0269.

## Run 071: api-full_history-h4A-x10-af-gate-gpt6luna-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **36/40 (90.0%)**; first answer 34, after repair 2. Runner errors: 4 (OpenRouter HTTP 400 from OpenAI; the body was not logged, so the earlier moderation false positive is likely but not confirmed; counted as non-passes). Calls 43; 68,943 input + 84,952 output tokens; $0.0457 (4 calls unpriced).

## Run 072: api-structured_state-h4A-x10-af-gate-gpt6luna-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **38/40 (95.0%)**; first answer 37, after repair 1. Runner errors: 2 (OpenRouter HTTP 400 from OpenAI; the body was not logged, so the earlier moderation false positive is likely but not confirmed; counted as non-passes). Calls 41; 51,033 input + 35,852 output tokens; $0.0186 (2 calls unpriced).

## Run 073: api-structured_lookup-h4A-x10-af-gate-gpt6luna-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **38/40 (95.0%)**; first answer 38, after repair 0. Runner errors: 2 (OpenRouter HTTP 400 from OpenAI; the body was not logged, so the earlier moderation false positive is likely but not confirmed; counted as non-passes). Calls 40; 49,362 input + 20,222 output tokens; $0.0106 (2 calls unpriced).

## Run 074: api-full_history-h4B-x10-af-gate-qwen35-9b-deepinfra-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **5/20 (25.0%)**; first answer 2, after repair 3. Runner errors: 0. Calls 54; 301,789 input + 180,931 output tokens; $0.0573.

## Run 075: api-structured_state-h4B-x10-af-gate-qwen35-9b-deepinfra-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **6/20 (30.0%)**; first answer 3, after repair 3. Runner errors: 0. Calls 52; 101,523 input + 222,319 output tokens; $0.0435.

## Run 076: api-structured_lookup-h4B-x10-af-gate-qwen35-9b-deepinfra-20261205-h4

- Date: 2026-12-05. Status: **Completed**. Part of [Stage 4](#stage-4-lookup-card-on-other-models-runs-065076).
- Passes: **8/20 (40.0%)**; first answer 2, after repair 6. Runner errors: 1 (read timeout, task 27 trial 9; counted as a non-pass). Calls 50; 105,478 input + 226,532 output tokens; $0.0445 (1 call unpriced).

## Preparatory environment validation

Status: **Passed**. Model: **None; no LLM requests**.

| Check | Observed result |
| --- | --- |
| Voltage-divider operating point | 2.500000 V, matching the expected value |
| Known NMOS inverter | Accepted by the upstream inverter checker, exit 0 |
| Noninverting wire negative control | Rejected by the upstream inverter checker, exit 2 |

Evidence: [control results](runs/analogcoder_pro/environment-check/controls.json)
and [simulator log](runs/analogcoder_pro/environment-check/simulator_check.log).
These controls are not additional model-generated benchmark passes.

## Recording the next run

Append a new entry and summary-table row for each experiment. Use a unique run
ID and artifact directory. Record the exact model digest as well as its tag,
and update status and observed counts as the run progresses. Useful statuses
are `Planned`, `Running`, `Completed`, `Interrupted`, and `Error`; circuit
failures remain counts within the run rather than changing a completed run's
execution status.

```markdown
## Run NNN: <unique-run-id>

- Date:
- Status:
- Purpose / change from the previous run:
- Model tag, exact digest, parameter count, and quantization:
- Framework revision:
- Task IDs and trials per task:
- Temperature, seed, context/output limits, generation budget, thinking/vision:
- Finished attempts / planned attempts:
- Passes / finished attempts and percentage:
- First-generation passes / passes after repair:
- Failed attempts / runner errors / timeouts:
- API calls / vision calls / prompt and output tokens:
- Truncated responses:
- Total attempt wall time:
- Observations and limitations:
- Links to manifest, results, report, and raw logs:
```

Raw artifacts under `runs/` are local and excluded from Git. This Markdown log
retains the experiment summaries for version control. See the
[baseline instructions](baselines/analogcoder_pro/README.md) for execution commands.
