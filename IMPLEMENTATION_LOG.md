# Implementation notes

This log records implementation changes separately from model experiments.
The [experiment log](EXPERIMENT_LOG.md) retains model settings and circuit results.
The [usage accounting plan](docs/TOKEN_USAGE_IMPLEMENTATION_PLAN.md) defines the
feature milestones; the [usage guide](docs/USAGE_ACCOUNTING.md) gives commands.

## 2026-10-15: Token, cache, component, and cost accounting

Status: Implemented and validated offline, with the limitations below. No new
model inference was performed and no changes were committed or pushed.

The user requested a coding agent. A coding agent and two bounded integration
agents wrote the initial shared modules, Pro wrappers, legacy adapter, and
integration tests. Their sessions hit a usage limit before completion. The
primary agent completed the review fixes, offline CLI, regression coverage,
backfill, documentation, and implementation notes. This handoff did not change
the planned feature scope.

### Plan milestone 1: Shared records and offline backfill

Changed:

- Added `usage_accounting/schema.py`, `providers.py`, `recorder.py`, `aggregate.py`,
  and `cli.py`. Records have schema versions, stable call IDs, provenance, stage,
  raw-record references, nullable counts, timings, and lifecycle status.
- Added atomic per-worker JSON persistence and rebuildable CSV/JSON views.
  Started records become completed/error records; confirmed worker exit can mark
  unfinished records interrupted without fabricating usage.
- Added Ollama normalization, explicit OpenAI/DeepSeek cache schemas, validation,
  missing-versus-zero handling, and coverage-aware aggregation. Unsupported
  compatible cache semantics stay unknown.
- Added a pinned-native-Pro backfiller with deterministic historical IDs, request
  shape inference, duplicate/conflict detection, and recovery from raw responses
  saved before accounting finalization. Existing live phase labels take priority.

Why:

Per-call provider evidence is the only reliable accounting source across repairs,
vision calls, failures, and interruptions. Cumulative upstream token text files
omit vision and would double count if summed. Atomic, disjoint worker files avoid
shared append races and let reports be regenerated without inference. Nullable
measurements prevent timeouts or unsupported metrics from appearing free.

Validation:

- Portable metadata fixtures reproduce all 66 saved calls across the pilot/full
  run without depending on ignored local artifacts in CI.
- Backfill is idempotent and keeps stable IDs after moving/renaming a run.
- All 785 original upstream/historical artifact hashes matched after real backfill;
  all 77 pinned upstream source/asset hashes also matched.

### Plan milestone 2: Live Pro instrumentation

Changed:

- Added checksum-guarded `baselines/analogcoder_pro/instrumentation.py`. Five
  known call expressions in the copied runner receive context wrappers for
  optimization, initial generation, waveform analysis, repair, and retrieval.
- Integrated recording into `run_local.py` before transport dispatch and before
  answer extraction. Empty answers and output truncation retain provider usage.
- New manifests record schema, runtime patch/source hashes, price configuration,
  and optional tokenizer identity. New result rows include completeness and
  attempt intervals; worker shutdown finalizes pending lifecycle status.
- Updated report/status readers to expose the shared metrics and preserve
  compatibility with historical runs lacking telemetry.

Why:

Explicit call-site context survives transport retries and future workflow changes.
Call order alone cannot distinguish an initial retry from a repair. Instrumenting
only a checked runtime copy preserves the released source and makes the adaptation
auditable. Transport kwargs, prompts, seeds, and checker behavior stay unchanged.

Validation:

- AST integration tests exercise all five wrappers, phase/generation labels,
  original argument values, context cleanup, and rejection of an unknown checksum.
- Fake-transport tests verify native request options/seeds and persisted usage on
  empty answers, missing counters, and transport errors. No live inference needed.

### Plan milestone 3: Prompt-component attribution

Changed:

- Added `components.py` with nonoverlapping character spans for system text,
  recognized template instructions/examples/task/background, assistant history,
  prior feedback, current diagnostics, waveform text, and images.
- Added an optional local `tokenizer.json` adapter bound to an explicit model
  digest and asset checksum. New-run and offline flags can export per-string
  token estimates, attribution quality, and signed reconciliation differences.
- Added component detail/category exports and immutable attribution snapshots.

Why:

Prompt components are useful for diagnosing history growth, but the server reports
only whole-request counts. Characters, image base64, or an unrelated tokenizer
cannot supply exact model tokens. The default therefore preserves useful spans
and says unknown; optional tokenizer counts remain estimates even with matching
asset identity. Provider totals are never replaced by component sums.

Boundary/deviation:

Fine spans are derived from recognized existing template section markers rather
than changing upstream template rendering. Unrecognized templates stay explicitly
unseparated. Exact evaluated-prompt offsets, image/hidden-reasoning attribution,
component cache hits, and component billing remain unavailable. This implements
the plan's honest fallback rather than asserting unsupported exact counts.

### Plan milestone 4: Pricing, exports, and experiment log

Changed:

- Added `pricing.py`, validated price assumptions, decimal arithmetic, per-call
  and per-stage/task API cost subtotals/completeness, cohort cost per acceptance,
  and separate electricity/machine estimates. The example bundles no cloud rates.
- Price and usage changes create immutable hash-keyed estimates. Latest files are
  convenience views; previous cost assumptions/results remain inspectable.
- Added explicit generated-block upserts in `EXPERIMENT_LOG.md`. Handwritten prose
  is preserved. Existing reports/raw results are not rewritten by backfill.
- Added overlapping attempt-interval merging for compute estimates. The recorded
  historical Pro launcher is sequential, so its attempt wall sum is applicable.

Why:

Local API charges, electricity assumptions, and provider invoices are different
quantities. Failed attempts consume resources too. Cache-write categories must
not be billed twice, and unknown prices must not become zero. Separating canonical
usage from derived pricing permits repricing without modifying measurement data.

Boundary/deviation:

API costs are derived exports, not mutable fields embedded in canonical call
records. This keeps provider measurements stable across pricing revisions.
Hypothetical model-to-model cloud billing and legacy compute/acceptance cost are
not implemented. There is no implied equivalence between local and cloud tokens.

### Plan milestone 5: Original AnalogCoder adapter

Changed:

- Added `legacy.py` and opt-in `--usage-dir`/`--usage-pricing` integration in all
  five `gpt_run.py` transport call sites. Each invocation gets a unique run child.
- Native Ollama, OpenAI, and DeepSeek responses are retained without mutation.
  Initial/repair/retrieval stages carry task/trial/generation identity.
- Existing quota arithmetic and retry behavior remain unchanged. SDK-internal
  HTTP retry coverage is explicitly unknown; it is not fabricated from API calls.

Why:

One accounting core prevents the Pro and original runners from drifting. Opt-in
legacy telemetry preserves historical command behavior. Changing quota policy
would affect acceptance budgets and is a separate behavioral change.

Boundary:

Legacy Ollama records have unknown cache counts. ollama-python's `ChatResponse`
(checked at 0.6.3) does not declare `prompt_eval_cached_count`, so the field is
dropped before the adapter sees the response. Found during a 2026-10-16 review run.
See the [usage guide](docs/USAGE_ACCOUNTING.md#original-analogcoder).

### Review fixes and final validation

Review added independent cache-subset checks, nonfinite timing rejection, partial
cache labels, grouped costs, immutable price history, live/backfill duplicate
protection, pending-response recovery, and remote/cloud billing uncertainty.
It also added portable fixtures, read/write race coverage, report/status tests
from an unrelated cwd, and generated-log preservation/idempotence checks.

The validation command is `python3 -m unittest discover -s tests -v`: 24 tests
passed. The optional real tokenizer-file backend was not exercised because no
matching local asset was configured; its estimation interface was tested with a
small fake tokenizer. No circuit success improvement is claimed by telemetry.

| Saved run | Calls | Input | Cached input | Uncached input | Output | Reuse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pilot | 3 | 4,073 | 847 | 3,226 | 3,258 | 20.80% |
| Full baseline | 63 | 231,860 | 112,874 | 118,986 | 161,216 | 48.68% |

Circuit results remain 3/3 and 14/28. Local API charges are 0 USD; electricity and
machine estimates remain unknown because no power or hourly-rate assumptions
were supplied. Historical phases are inferred; new instrumented phases are
explicit. A new end-to-end live model run remains outside this telemetry change.

## 2026-10-25: Local-model testing documentation and GitHub publication

Changed:

- Appended a local-model testing guide at the end of the root README. It covers
  setup, exact Ollama tags, a three-task pilot, the 28-task suite, a sequential
  model sweep, report/accounting commands, and explicit output directories.
- Documented where raw logs, console output, manifests, generated circuits,
  normalized usage, experiment summaries, and implementation notes belong.
- Added the existing October 16 instrumented review pilot to `EXPERIMENT_LOG.md`
  and labeled raw-artifact links as local-only. No new inference was requested.

Why:

Each invocation needs an independent run directory so changing models never
overwrites evidence. Equal text-only budgets provide a usable comparison when
some models have no vision. The documentation distinguishes that condition from
the earlier vision-enabled baseline and distinguishes experiment outcomes from
implementation changes. Capturing console output beside the run avoids creating
the `--out` directory before the launcher's own existence check.

Publication scope: framework code, pinned upstream files/provenance, dependency
lock, tests/portable fixtures, configuration example, documentation, and Markdown
summaries. Raw runs and local environments remain excluded from Git. The missing
review entry was reconstructed from its saved manifest, results, and usage summary;
its 3/3 outcome and 41.64% reuse remain separate from the full baseline.

Validation: command flags checked against the launcher, shell examples checked
for syntax, the offline unit suite and whitespace checks run before commit, and
the configured Git author verified as `KaneYin <yinkunq@gmail.com>`.
All 24 tests passed, and eight README command blocks passed Bash/Zsh syntax
checks. The staged project-owned changes passed the whitespace check. The pinned
upstream snapshot contains inherited whitespace warnings and is intentionally
preserved byte-for-byte; its 77 file hashes were verified before publication.

## 2026-11-15: Repair-context strategies

Status: Implemented and validated offline. No model inference was performed, so
no effect on pass rate or measured token usage is claimed.

Changed:

- Added the `context_engineering` package (standard library only). `state.py`
  derives failure class, layer, trimmed evidence, verified facts, attempt diffs,
  best candidate, and repeated-failure detection from the upstream conversation.
  `strategies.py` builds the outgoing request for `full_history`,
  `latest_feedback`, `llm_summary`, `structured_state`, and `structured_ledger`.
- Added `--context-mode` to `baselines/analogcoder_pro/run_local.py`. Only
  `repair_generation` requests are rewritten. The applied strategy and derived
  state are saved in each call file and the mode in the manifest.
- The summary strategy makes one recorded call per repair in a new
  `context_summary` usage stage, with its own seed and file name.

Why:

Rewriting at the transport boundary leaves the pinned upstream runner and its
checksum unchanged and keeps one source of truth, the upstream conversation.
Separate seeds for summary calls keep generation seeds identical across modes,
so the modes can be compared. The default mode sends byte-identical requests.

Validation:

- 16 new offline tests; the suite now has 40 tests, all passing.
- Replaying the 34 saved repair requests of the October 14 full run through each
  strategy classified every feedback message and produced these request sizes in
  characters, relative to full history: latest feedback 0.73, summary 0.37
  (placeholder 900-character summary, summary-call input not included),
  structured state 0.31, structured state with ledger 0.33. One request rolled
  back and seven carried a repeated-failure warning. These are sizes of the
  historical conversations, not a prediction for a new run.

See [repair-context strategies](docs/CONTEXT_STRATEGIES.md) for usage and limits.

## 2026-11-15: Context-mode comparison tool and first live runs

Changed:

- Added `baselines/analogcoder_pro/compare_runs.py`. It reads saved run
  directories and prints a per-mode table: passes and passing generation, calls,
  input/cached/output tokens by stage, mean repair input, truncated responses,
  tokens per pass, repeated failures (classified from upstream feedback text, so
  the measure is the same in every mode), strategy counters (applied, fallbacks,
  rollbacks, repeat warnings), and whether each run's first answers match the
  first run's. `--json` writes the full comparison. It makes no model calls.

Why:

The context modes change only repair requests, so a comparison needs stage-level
tokens and a check that the runs started from the same first answers. Reading
the canonical usage records keeps the numbers consistent with `EXPERIMENT_LOG.md`.

Validation:

- On Run 002 the tool reproduces the logged totals: 63 calls, 231,860 input,
  112,874 cached, 161,216 output, 14/28 passes (9 first-generation, 5 after
  repair), 20 truncated responses.
- First live use: Runs 004–010 in `EXPERIMENT_LOG.md`. The smoke tests in Run 005
  exercised the `structured_ledger` and `llm_summary` paths against the live model,
  including summary-call recording. Rollback and the repeated-failure warning
  have still only been exercised by offline tests.
- The tool itself has no unit test yet. The offline suite still passes (40 tests).

## 2026-11-17: Token and time budget checks in the Pro launcher

Changed:

- Added `check_budget` to `baselines/analogcoder_pro/run_local.py`. The launcher
  now refuses `--context` smaller than `--max-tokens` plus 4,096 tokens, and warns
  when, for the chosen context mode, the context cannot hold the earlier replies
  that will be resent, or when the request or attempt timeout is shorter than
  full-length replies may take (estimated at 15 tokens/s).
- Each call whose input plus output reaches the context size is flagged
  `context_window_full` in its call file, with a warning in the worker log.

Why:

Raising the output cap without the context window lets Ollama drop earlier text
silently (the server runs with context shift), and 16k-token replies exceed the
600 s request timeout. The previous default settings pass the check unchanged.

Validation: three new offline tests; the suite has 43 tests, all passing. Used
for Run 012 (`--max-tokens 16384 --context 65536 --request-timeout 1800
--attempt-timeout 5400`), where no call filled the context window.

## 2026-11-17: Zero-token auto-fix and lint layer

Status: Implemented and validated offline. No live model inference was run, so
no live pass-rate effect is claimed. Details: [auto-fix and lint](docs/AUTOFIX.md).

Changed:

- Added `harness_fixes/` (standard library; PySpice imported only to introspect
  unit names, element prefixes, and `Circuit` methods). `autofix.py` applies
  token-level rules AF-UNIT and AF-KWPARAM. `lint.py` reports LINT-SYNTAX,
  LINT-DUP-ELEMENT, LINT-UNKNOWN-API, LINT-UNDEFINED-UNIT, and LINT-SUBCIRCUIT.
  `units.py` holds the explicit unit table, validated against PySpice.
  `runtime.py` and `patch.py` hook `extract_code` and `run_code` in the runtime
  copy, behind a checksum guard. `extract.py` replicates upstream extraction.
- Added `--autofix {off,on}` and `--lint {off,report,gate}` to the Pro launcher.
  When on: the manifest records modes, ruleset version, and module hashes;
  `harness/task_N/trial_M/gen_K.json` records raw and executed code, rewrites,
  and findings; result rows gain `autofix_applied` and `passed_with_raw_code`;
  repair prompts show the executed code as the candidate (structured and summary
  modes) and list the rewrites in a note (all modes).
- Split `PYTHON_ERROR` in `context_engineering/state.py` into `UNIT_NAME`,
  `DUPLICATE_ELEMENT`, `UNKNOWN_API`, `PYTHON_KEYWORD_PARAM`, and
  `CHECKER_CONTRACT`, each with its own instruction. Lint tags take priority
  over traceback patterns. `build_context` accepts the executed code per attempt.
- Added `baselines/analogcoder_pro/replay_autofix.py` (offline replay through the
  unchanged checker with a fake transport) and a fixture under
  `tests/fixtures/replay/`. Extended `compare_runs.py` with auto-fix and lint
  metrics and fixed a crash when a run had no repairs (`'-'` formatted with `,`).

Why:

Most failures of the local model were mechanical slips. Fixing or reporting them
deterministically costs no model tokens, and precise messages replace confusing
tracebacks. Hooking the runtime copy keeps the pinned upstream unchanged. The
layer changes what is measured, so it is opt-in and recorded as its own
condition, with passes on rewritten code reported separately.

Validation:

- Empirical PySpice 1.5 / ngspice 47 checks: 277 unit names; `5*u_V` raises
  `TypeError` (so only `@` operands and `u_xxx(...)` calls are rewritten);
  upper-case `IS=` and `LAMBDA=` reach the `.model` line and change the
  simulated currents as expected (diode ×10⁴ for IS 1e-14→1e-10; MOSFET
  0.50→0.75 mA for LAMBDA 0.1); an element added after `simulator()` is still
  simulated, so LINT-AFTER-SIMULATOR was dropped.
- False-positive control on 63 known-good files, whole and as extracted: 0
  rewrites, 0 error-level findings.
- 37 new tests (`tests/test_harness_fixes.py`); 4 existing expectations updated
  where the `volt` example is now `UNIT_NAME`. With `.venv/bin/python`: 80 tests
  pass. With a `python3` lacking PySpice: 80 run, 28 skipped, the rest pass.
- Default off is byte-identical: the real worker with flags absent and flags
  `off` produces the same runtime `run.py`, request payloads, and generated files.
- Reclassifying the 71 saved feedback messages changed only the target classes
  (27 messages); the other 44 kept class and evidence byte for byte.
- All 77 pinned upstream file hashes still match.
- Offline replay (per response, not a re-run): Run 002 has 2 responses that fail
  raw and pass after auto-fix (task 14), 0 that go from pass to fail, and lint
  findings in 14 responses, none of which passed in the real run. Run 012's
  `is=` fix exposes a further error (`Number of args mismatch`).

Boundaries:

- Duplicates and unknown APIs are reported, never auto-fixed: intent is unclear.
- `5.0 * volt` is reported, not fixed. Ambiguous unit names are left alone.
- Lines after `simulator()` are discarded by upstream extraction before the lint
  sees them; detecting that needs the raw reply and is a follow-up.
- Gate feedback is wrapped in the unchanged upstream execution-error template.
- Out of scope, noted as follow-ups: netlist topology checks, hidden ngspice
  errors, prompt contract changes, output-side controls.

## 2026-12-03: Ablation contexts, auto-fix ruleset v2, figures and paper draft

Repair contexts added for ablations (`context_engineering/strategies.py`, version
`context-strategies-v4`), each changing one thing relative to an existing mode:

- `structured_plan`: structured state plus the candidate's reply with code removed
  (capped at 3,000 characters) and the upstream explain-each-change instruction.
- `state_raw_feedback`: structured state with the checker's feedback verbatim in place
  of trimmed evidence and the layer instruction.
- `latest_feedback_flat`: `latest_feedback`'s text in one user message.
- `structured_turn` / `structured_turn_code`: the previous answer (or only its code)
  as an assistant turn, then the state block without the code as the user turn. When
  the latest attempt has no code they fall back to the state alone.

Decisions:

- Each mode is a single-factor change, so a result can be attributed. Tests compare
  each mode's request with the mode it modifies (shared prefix, same turn roles).
- Sweeps that must not see later edits run from a `git worktree` pinned to a commit
  (`CODE=<dir>` in `runs/analogcoder_pro/sweep_plan_ablation.sh`); outputs still go to
  the main `runs/`. Reason: workers import the harness per attempt, and an edit in
  the main tree during a sweep would change later attempts.
- The turn-structure follow-up (Runs 045–046) was pre-registered in the experiment log
  and committed before it ran, because the lead came from a grouping chosen after
  seeing the data.

Auto-fix ruleset v2 (`harness_fixes`, `RULESET_VERSION = "harness-fixes-v2"`):

- AF-MULUNIT: `<expr> * u_X` → `<expr> @ u_X`. Checked in PySpice 1.5 that every
  multiplication with a bare unit shortcut raises `TypeError` (numbers, float
  variables, parenthesised expressions, even UnitValues), and that `@` works for ints,
  floats, numpy floats and expressions. So the rewrite can only turn a guaranteed crash
  into working code. This replaces the v1 decision to only report `5.0 * volt`.
- AF-SINUMBER: SPICE suffixes glued to numbers (`10k@u_Ω`, `10pF`, `w=2.53u`). Relies
  on Python 3.10/3.11 `tokenize` splitting `10k` into NUMBER and NAME; documented. `M`
  is excluded (milli or mega).
- LINT-MUL-UNIT for the forms auto-fix leaves alone; `TypeError ... UnitValueShorcut`
  tracebacks and the new lint tag map to `UNIT_NAME`.
- Table entries `u_Farad`, `u_farad`, `u_OHM`, `u_kOHM` (seen in qwen output).

Validation: 92 offline tests pass; 0 rewrites and 0 error findings on the 63 known-good
designs. Offline replay of the 1,579 saved responses of Runs 034–038 under v1 and v2:
43 fail → pass, 0 pass → fail; 26 of the gains are first answers (6 attempts that failed
live would pass). The v2 development happened in a scratch copy of the packages while
a sweep was using the main tree; the brief window in which the main tree held the
edits is documented in the experiment log (no attempt was affected).

Figures: `VIZ/simulate_circuits.py` re-simulates four generated circuits with the
project's PySpice and ngspice; `VIZ/make_circuit_figures.py` draws schematics with
schemdraw (run in a throwaway uv environment so the pinned `.venv` is unchanged);
`VIZ/make_pipeline_figure.py` draws Figure 1; `VIZ/make_ablation_figure.py` draws the
DeepSeek mechanism figure. Experiment-log housekeeping: the local Medium/Hard runs
are renamed L019–L026 to end a collision with API Runs 019–028.

Later on 2026-12-03:

- Never edit a shell script in place while a sweep is running from it. bash reads
  scripts incrementally; a Python rewrite of `sweep_plan_ablation.sh` (same inode) made
  the running qwen sweep resume at an old byte offset after its last `wait` and stop on
  the workspace guard (no runs were affected; Runs 053–054). `sed -i` writes a new file
  and is safe; the tracked copies in `experiments/` are the ones to edit.
- The sweep scripts are now tracked in `experiments/` and find the repository from their
  own location; the copies in `runs/analogcoder_pro/` are the ones that ran.
- Five-trial runs for GPT-6 Luna and Llama-3.3-70B, a five-generation DeepSeek run and
  the qwen plan ablation (Runs 047–054) all ran from worktrees pinned to ruleset-v1
  commits, so they compare directly with Runs 029–038.
