# AnalogCoder-Pro benchmark launcher

This baseline runs the official AnalogCoder-Pro generation/repair workflow with
the locally installed `qwen3.5:9b` model. This is the Pro benchmark, not the
original AnalogCoder 24-task benchmark stored at the repository root.

See the repository-wide [experiment log](../../EXPERIMENT_LOG.md) for each run's
status, exact model identity, pass counts, configuration, and evidence links.

The [usage guide](../../docs/USAGE_ACCOUNTING.md) explains token, component,
cache-reuse, and cost telemetry. See the
[implementation plan](../../docs/TOKEN_USAGE_IMPLEMENTATION_PLAN.md) and
[implementation notes](../../IMPLEMENTATION_LOG.md) for design rationale,
validation, and limitations. New runs record usage automatically; historical
runs can be backfilled without inference.

## First full run: October 14, 2026

The 28-task run completed with 14 upstream-checker acceptances (50%): 9 on the
first generation and 5 after repair. There were 14 exhausted attempts and zero
harness errors. Total attempt wall time was 136.9 minutes, with 63 local model
calls including one waveform-vision call.

The output cap matters: 20 responses reached 4,096 tokens across 11 tasks.
Ten of those tasks ultimately failed. This is a first local baseline under the
recorded budget, rather than an estimate of the paper's reported performance.

The generated local artifacts are in
[`runs/analogcoder_pro/baseline-qwen35-9b-28tasks`](../../runs/analogcoder_pro/baseline-qwen35-9b-28tasks/REPORT.md).
They include the full report, per-task CSV, native API requests/responses,
generated circuits, simulation files, and `verification.json`. The audit verifies
all 28 attempts, 63 responses, token totals, the launcher hash, and all 77 pinned
upstream source/assets in the actual run workspace. These generated artifacts
are excluded from Git.

The upstream files in `upstream/` are unchanged at revision
`05542af46020e5c37d5a7e3ca79da9f24626e1c9` of
[laiyao1/AnalogCoderPro](https://github.com/laiyao1/AnalogCoderPro).
`UPSTREAM.json` records their SHA-256 hashes; the launcher verifies them before
each experiment. The official remote HEAD was checked on October 14, 2026.
Five committed upstream `.pyc` cache files are omitted; their paths are listed in
`UPSTREAM.json`. All Python source, prompts, checkers, and supplied assets remain
unchanged.

## Environment

Validated setup: Apple Silicon macOS, Python 3.10, PySpice 1.5, NumPy 1.26,
Homebrew ngspice/libngspice 47, and the installed Ollama `qwen3.5:9b` model
(9.7B parameters, Q4_K_M quantization). The complete Python package versions
are pinned in `requirements.lock` and copied into every experiment directory.

From the repository root:

```sh
brew install ngspice
uv venv --python 3.10 .venv
UV_CACHE_DIR=.cache/uv uv pip install --python .venv/bin/python -r baselines/analogcoder_pro/requirements.lock
ollama list
```

The default Ollama backend requires a running Ollama server with the selected
model installed. If needed, start Ollama with its desktop app or `ollama serve`.
Both backends run a local voltage-divider simulation before inference.

Check the simulator and the unchanged upstream inverter checker without any LLM
requests. This verifies that a known NMOS inverter is accepted and a noninverting
wire is rejected:

```sh
.venv/bin/python baselines/analogcoder_pro/check_environment.py
```

## Run

### OpenRouter free-model smoke test

Create a key on the [OpenRouter API keys page](https://openrouter.ai/keys).
In zsh, enter the key at a hidden prompt, then run one generation of task 6:

```zsh
read -rs "OPENROUTER_API_KEY?OpenRouter API key: "
export OPENROUTER_API_KEY
.venv/bin/python baselines/analogcoder_pro/run_local.py \
  --backend openrouter --model openrouter/free --no-vision \
  --tasks 6 --trials 1 --max-generations 1 \
  --autofix on --lint gate
```

The [free router](https://openrouter.ai/docs/guides/routing/routers/free-router)
may choose a different model for each request. For a controlled comparison,
replace `openrouter/free` with a specific model ID ending in `:free` from the
[model catalog](https://openrouter.ai/models). Use the same model ID, task list,
and harness flags for both `--context-mode full_history` and
`--context-mode structured_state`. Allow up to three generations to exercise
repair; a model that passes on its first answer won't enter the repair path.
For waveform feedback, select a specific model with image input and omit
`--no-vision` in every arm.

OpenRouter may route each request to a different provider, and providers can
serve different quantizations of the same model. Pass `--provider <endpoint>`
(for example `--provider deepinfra/fp8`) to send every request to one provider
endpoint with fallbacks disabled; the endpoint is recorded in the manifest. A
model's endpoints are listed at
`https://openrouter.ai/api/v1/models/<model-id>/endpoints`.

Unset sampling parameters fall back to the provider's defaults, while Ollama
applies the model's Modelfile defaults (`ollama show <model> --parameters`;
for `qwen3.5:9b`: top_p 0.95, top_k 20, presence_penalty 1.5). To match a local
run, pass them with `--top-p`, `--top-k` and `--presence-penalty`. With many
parallel runs a provider can answer HTTP 429 or drop a connection;
`--transient-retries N` (up to 8) resends such unserved requests with backoff
and records each wait in the call record. The default, 0, records them as runner
errors. `runs/analogcoder_pro/sweep_api_qwen9b.sh` uses all of these.

The remote backend uses the model's context window. It sends the output cap and,
when advertised by the selected model, the seed and reasoning setting. The
provider can vary across requests. Inspect the saved request and response in
`api_calls/` for the actual parameters, resolved model and provider. Inspect
`results.json`, `usage/` and `harness/` for the checker outcome, usage and
auto-fix/lint records. OpenRouter's HTTP 429 is recorded as a runner error.

### Local Ollama

Three-task pilot: common-source amplifier, NMOS inverter, and low-pass filter:

```sh
.venv/bin/python baselines/analogcoder_pro/run_local.py --tasks 1 6 10 --trials 1
```

One attempt on each of the 28 generation tasks:

```sh
.venv/bin/python baselines/analogcoder_pro/run_local.py --tasks all --trials 1
```

Repeated attempts for a larger baseline:

```sh
.venv/bin/python baselines/analogcoder_pro/run_local.py --tasks all --trials 30
```

Thirty trials on 28 tasks means 840 independent attempts, each with up to three
generation calls and optional waveform-diagnosis calls. Measure the pilot runtime
before choosing this budget. The task sets, model, device models, public-code
limitations, and checker behavior must be stated when comparing with a paper.

Each attempt permits initial generation plus at most two repairs
(`--max-generations 3`). Defaults are temperature 0.5, 16,384-token context,
4,096 output tokens per call, and seed 42. Request seeds are
`seed + task_id * 1000 + trial * 100 + call_index`, with a zero-based call index.
Seeds are recorded for repeatability; GPU execution is not guaranteed to be
bitwise deterministic. Qwen's separate thinking mode is off by default; the
upstream prompt still asks for a design plan before the Python circuit.

Waveform feedback is enabled by default because this installed model supports
vision. It is called only when the upstream repair workflow requests it.
`--no-vision` selects the text-only ablation. `--thinking` enables Qwen's separate
thinking mode; allow a larger output budget if using it.

## Outputs and interpretation

Every invocation creates a new directory in `runs/analogcoder_pro/`. `--out`
can name another new directory; an existing directory is rejected to protect
previous runs. Outputs include:

- `manifest.json`: upstream commit, model digest, Ollama version, settings,
  platform, and shared-library path.
- `model_info.json`, `installed_packages.txt`, `simulator_check.log`.
- `results.json` and `results.csv`: per-attempt status, model calls, vision calls,
  prompt/output tokens, and wall time; updated after each attempt.
- `api_calls/`: complete native Ollama requests and responses, including seeds,
  timing, output-limit termination, and separate thinking text when enabled.
- `task_<id>_trial_<n>.log`: upstream console output and Python failures.
- `work/<model>/p<id>/<trial>/`: generated Python, SPICE netlists when emitted by
  upstream, operating points, DC sweeps, figures, prompts, and repair feedback.

The top-level token totals include both generation and waveform-vision calls.
The upstream per-task token text files do not include vision-token usage.

`passed` means the upstream runner created a success artifact and exited
normally. It is upstream-checker acceptance, not independent circuit
certification. `failed` means its generation/repair budget was exhausted.
`error` and `timeout` expose runner failures and count as non-successes in the
reported attempt acceptance rate. A three-task pilot does not estimate full-suite
Pass@1 or reproduce the paper's results.

Create a readable report from any saved run (including a run still in progress):

```sh
.venv/bin/python baselines/analogcoder_pro/report.py runs/analogcoder_pro/pilot-qwen35-9b
```

The report is written to `REPORT.md` inside that run directory.

Inspect progress and the pending generation or waveform request:

```sh
.venv/bin/python baselines/analogcoder_pro/status.py runs/analogcoder_pro/baseline-qwen35-9b-28tasks
```

## Compatibility changes and public-code limits

The pinned source snapshot, prompts, transistor examples, and checkers remain
unchanged. The launcher makes four explicit runtime adaptations in new workspaces:

1. Replace the upstream OpenAI client transport with Ollama's local `/api/chat`.
   It preserves text/image messages and temperatures, and records the native
   token counts. Native transport gives explicit control of context, seed,
   output budget, and thinking without creating a modified Ollama model.
2. Copy the upstream `prompt_template_comptex.md` to the expected
   `prompt_template_complex.md` inside each run's workspace. Content is unchanged.
3. Limit simulator subprocesses to 60 seconds and impose an attempt timeout.
4. Add metadata-only usage contexts around five model call sites in the runtime
   copy. The manifest records the original and patched runner hashes. Provider
   kwargs and prompts remain unchanged.

Tasks 1-28 are supported by the released generation/checker files. Task 29 is
excluded because its VCO checker is missing. Sizing tasks 51-66 are excluded
because the released code lacks `mosfet_model/model.py` and
`optimize/circuit_optimizer_helper.py`. The default released entry point does
not wire up dynamic subcircuit retrieval. These limits prevent claiming a full
reproduction of all paper experiments.

PySpice 1.5 may print `Unsupported Ngspice version 47`; the voltage-divider
preflight and actual checker executions establish what works in this environment.
Keep the warning in the logs instead of treating it as proof of failure or
suppressing real simulator errors.
