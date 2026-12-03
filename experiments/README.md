# Experiment scripts

Tracked copies of the sweep scripts that produced the runs in `EXPERIMENT_LOG.md`, and the
multi-trial summarizer. The originals ran from `runs/analogcoder_pro/` (local, not tracked);
these copies find the repository root from their own location instead of an absolute path.
Each script's header lists its settings; the log names the script and commit for every run.

| Script | Runs |
| --- | --- |
| `sweep_mh16k.sh`, `sweep_mh16k_tail.sh` | L021–L026: local qwen3.5:9b, Medium/Hard, 16k output cap |
| `sweep_api_cheap.sh` | 019–028: DeepSeek-V4-Flash and GPT-6 Luna, 28 tasks × 1, five modes |
| `sweep_api_retry_failed.sh` | 029–033: DeepSeek-V4-Flash, 14 hard tasks × 5, pinned provider |
| `sweep_api_qwen9b.sh` | 034–038: qwen3.5-9b via API, 28 tasks × 5, five modes |
| `sweep_api_midrange_*.sh` | 2026-11-23: Qwen3.6-35B-A3B and Llama-3.3-70B, 28 tasks × 1 |
| `sweep_plan_ablation.sh` | 039–046, 049–050, 055–056 (DeepSeek ablations, five-generation budget), 053–054 (qwen plan ablation), 057–058 (DeepSeek on the other 14 tasks, `WHICH=dseasy`) |
| `sweep_x5_models.sh` | 047–048, 051–052: GPT-6 Luna and Llama-3.3-70B five-trial runs |

`CODE=<dir>` in the two newest scripts runs the launcher from a `git worktree` pinned to a
commit, so edits in the working tree cannot reach a running sweep:

```sh
git worktree add --detach /tmp/wt <commit>
CODE=/tmp/wt WHICH=ds experiments/sweep_plan_ablation.sh
```

Summaries read saved artifacts only, no model calls:

```sh
python3 experiments/summarize_trials.py runs/analogcoder_pro '<run-directory glob>'
.venv/bin/python experiments/analyze_repair_dynamics.py --csv-dir VIZ/data   # Analyses A1-A3
```

`PREREG_repair_dynamics.md` holds the predictions for Analyses A1-A3 and Runs 057-058,
committed before either was computed or run.

API keys are read from `OPENROUTER_API_KEY` or `~/.config/openrouter/api_key`; scripts never print them.
