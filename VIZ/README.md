# VIZ: figures for the final presentation

Every figure is computed from saved run artifacts under `runs/analogcoder_pro/`.
Nothing here calls a model. `runs/` is local (ignored by Git), so the figures can
only be rebuilt on a machine that has the runs.

```sh
.venv/bin/python VIZ/make_figures.py            # all figures
.venv/bin/python VIZ/make_figures.py fig3 fig5  # selected figures
```

`VIZ_THEME=academic .venv/bin/python VIZ/make_figures.py` writes the same figures in a
plain style (Times, grays plus navy and dark red, one marker per mode, no in-figure source
line) to `VIZ/figures_academic/`; `slides/build_final.py` uses those.

Outputs: `VIZ/figures/*.png` (220 dpi) and the plotted numbers in `VIZ/data/*.csv`,
so every value on a slide can be checked without rerunning.

| Figure | Shows | Source runs (EXPERIMENT_LOG.md) |
| --- | --- | --- |
| `fig1_baseline_growth` | Input tokens per request by generation, full history | Run 002 |
| `fig2_failure_taxonomy` | 67 failure messages by cause | Runs 002, 004, 006–010 (hand classification, constants in the script) |
| `fig3_repair_input` | Mean input tokens per generation, five modes | Runs 034–038 (API) and L021–L026 (local) |
| `fig4_tokens_cost` | Input, output, USD per mode | Runs 034–038 |
| `fig5_pass_rates` | pass@1, pass@5 with task-bootstrap 95% CI | Runs 034–038 |
| `fig6_paired_forest` | Paired per-task pass@1 difference vs full history | Runs 034–038, 029–033 |
| `fig7_tradeoff` | Total tokens vs pass@1, three experiments | Runs 034–038, L021–L026, 029–033 |
| `fig8_autofix` | Total tokens and passes, auto-fix × lint | Runs 013–018 |
| `fig9_models` | Pass rate (first answer / after repair) and tokens per attempt, five models × five modes | Runs 034–038, 019–028, 2026-11-23 Qwen3.6-35B-A3B and Llama-3.3-70B sweep (finished runs only) |
| `fig10_expect` | Input saved by structured state vs repair share; cut per repair vs answer length | Same as fig9, full history and structured state |
| `fig11_mechanism` | DeepSeek mechanism ablation: pass@1 for eight repair contexts; first repair pooled by request format (`make_ablation_figure.py`) | Runs 039–046, 029, 032 |
| `fig12_budget_curves` | pass@1 at equal per-attempt token budgets, four models (`make_budget_figure.py`, data from `experiments/analyze_repair_dynamics.py`) | Runs 029–030, 034–035, 039–040, 047–052, 055–056 |
| `fig0_pipeline` | Diagram of the loop and our additions (`make_pipeline_figure.py`, no data) | none |

Definitions used in the code (`common.py`):

- **Pass**: the run's `results.json` status is `passed`, i.e. the upstream
  AnalogCoder-Pro checker accepted the circuit. "First answer" means the success
  file is from generation 0.
- **pass@k**: the unbiased estimator from AnalogCoder, `1 - C(n-c, k) / C(n, k)`
  per task, averaged over tasks; n = trials per task.
- **Confidence intervals**: 10,000 bootstrap resamples of tasks (seed 0). Paired
  differences resample per-task differences.
- **Tokens**: `usage/calls/**/call_*.json` (`input_tokens`, `output_tokens`), all
  phases, including `context_summary` and `waveform_analysis`. Fig 3 excludes
  waveform-analysis calls and adds a summary call to the repair it serves.
- **Cost**: the `usage.cost` OpenRouter returned for each call in `api_calls/`.

The numbers match the tables in `EXPERIMENT_LOG.md` and
`runs/analogcoder_pro/summarize_trials.py`. Bootstrap interval endpoints can differ
in the last digit from the log because of the random seed.

Colors: full history (baseline) is neutral gray; the four alternatives use
categorical slots checked with the dataviz palette validator (color-vision-deficiency
and normal-vision separation pass; low-contrast slots are always direct-labeled).

The slide deck that uses these figures is built by `slides/build_deck.py`.

## Circuit figures

Schematics and simulated responses of a few model-generated circuits (one passing, three
failure layers). `simulate_circuits.py` rebuilds each circuit with the element values of a saved
generation (source file named in the script), simulates it with the project's PySpice and
ngspice, and writes `data/circuit_*.csv`. `make_circuit_figures.py` draws the schematics with
schemdraw, which is not in the pinned environment, so it runs in a throwaway one:

```sh
.venv/bin/python VIZ/simulate_circuits.py
VIZ_THEME=academic UV_CACHE_DIR=.cache/uv uv run --no-project --python 3.12 \
  --with schemdraw==0.19 --with matplotlib==3.9.2 --with numpy python VIZ/make_circuit_figures.py
```

| Figure | Shows | Source (Runs 035/036, qwen3.5-9B API) |
| --- | --- | --- |
| `circ1_regular_lowpass` | Passing RC low-pass and its AC response | task 10, trial 0, gen 1 |
| `circ2_bias_error_follower` | Source follower with drain on Vout (fail) vs drain on Vdd (pass), DC transfer | task 3, trial 2, gens 0 and 2 |
| `circ3_function_error_bandpass` | "Band-pass" that is a high-pass (fail) vs LC-tank band-pass (pass), AC response | task 12, trials 4 and 0 |
| `circ4_errors_before_waveform` | Shorted 0 V source from GND to ground; undefined PySpice units caught by the lint gate | task 10 trial 1 gen 0; task 12 trial 0 gen 0 |

Each re-simulation reproduces the value recorded by the original run (follower 1.0432 V; failed
band-pass peak 10.21 dB at 32.4 kHz).
