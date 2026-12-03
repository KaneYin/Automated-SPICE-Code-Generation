# Pre-registration: budget-matched pass rate, repair non-inferiority, repeated failures

Written 2026-12-03, before running `experiments/analyze_repair_dynamics.py` on any data and
before Runs 057-058. Committed to git before the analysis so the predictions cannot move.

What I already knew when writing this: the per-model pass@1 and repair-success numbers in
Table 4 of the paper (Runs 029-030, 034-035, 039-040, 047-048, 051-052) and the
five-generation DeepSeek pass rates (Runs 049-050, 055-056). I have not computed any of the
quantities below.

## Data

| Model | full_history | structured_state | Tasks, trials, generations |
| --- | --- | --- | --- |
| qwen3.5-9B | Run 034 | Run 035 | 28 x 5, 3 gens |
| Llama-3.3-70B | Run 051 | Run 052 | 28 x 5, 3 gens |
| GPT-6 Luna | Run 047 | Run 048 | 28 x 5, 3 gens |
| DeepSeek-V4-Flash | Runs 029, 039 | Runs 030, 040 | 14 x 5 x 2 runs, 3 gens |
| DeepSeek-V4-Flash, 5 gens | Runs 049, 055 | Runs 050, 056 | 14 x 5 x 2 runs, 5 gens |

Runner errors (transport failures and upstream checker crashes) are dropped, as in the paper.
Bootstrap: 10,000 draws, seed 0, tasks resampled within each model (and within each run pair
for DeepSeek), paired by task.

## Analysis 1: pass rate at equal per-attempt token budgets

Policy: an attempt stops as soon as its next call would push its cumulative tokens (input +
output) above a budget B. It counts as a pass only if it passed at a generation whose
cumulative tokens are within B. Applied to both modes on the same runs, over a grid of B.

- Reference budget B* = median total tokens of full_history attempts that used all of their
  generations (the price of a full-history attempt that runs to the end), computed per model
  from the three-generation runs.
- **Primary (1a):** DeepSeek five-generation runs (049/050/055/056). Pass rate of
  structured_state vs full_history at B*, paired task bootstrap.
- **Secondary (1b):** the pass-rate-vs-budget curve for every model from its runs.

Caveat known in advance: in the five-generation runs the structured state tells the model
"ATTEMPT k of 5", so truncating by budget emulates a run that stops early without saying so.

**Prediction P1:** on DeepSeek at B*, structured_state still passes less than full_history:
the gap shrinks from about 13 pp but the point estimate stays negative. For the other three
models the structured_state curve lies on or above the full_history curve at every budget,
because its pass rate is similar and each attempt is cheaper.

## Analysis 2: is repair success non-inferior?

Repair success = repairs / first answers that failed, pooled. Difference = structured_state
minus full_history. Non-inferiority margin: **-5 percentage points** (the same effect size as
the power analysis in Section 5.1, chosen there before this analysis).

- **Primary (2a):** all four models pooled, each model weighted equally (mean of per-model
  differences), DeepSeek using both three-generation run pairs. Non-inferior if the lower end
  of the 95% bootstrap interval is above -5 pp.
- **Secondary (2b):** each model separately.
- **Exploratory (2c):** the three models other than DeepSeek pooled. This excludes the model
  that already showed a drop, so it is selected on the outcome and will be reported as such.

Control: first-answer pass rate (generation 0) should not differ between modes, because the
first request is identical. A difference there means noise, not the repair strategy.

**Prediction P2:** 2a fails non-inferiority (the DeepSeek drop pulls the lower bound below
-5 pp). 2c: I do not know; the per-model intervals are wide.

## Analysis 3: does the structured state make the model repeat itself?

On consecutive failed generations g and g+1 (both with feedback recorded), using the raw
upstream feedback in `work/*/p<task>/<trial>/p<task>_<trial>_messages.txt` and
`context_engineering.state.classify`:

- **same-signature rate:** generation g+1 fails with the same failure signature as g;
- **resubmission rate:** generation g+1's code is identical (comments and blank lines
  removed) to generation g's code;
- **revisit rate:** generation g's code is identical to some generation earlier than g-1
  (it went back to a design it had already tried and moved away from).

Computed for every model and mode in the data table, pooled over runs.

**Prediction P3:** on DeepSeek, the structured state has a higher same-signature rate than
full history by at least 5 pp. If that holds on DeepSeek and not on the other three models,
repeated failures become the leading candidate for the DeepSeek drop, to be tested next by a
pre-registered "already tried" list. If it does not hold, the hypothesis that the model
forgets what it tried is weakened.

## Runs 057-058: DeepSeek on the other 14 tasks

DeepSeek has only been run on the 14 tasks that failed at least once in its first run. Runs
057-058 add the remaining 14 tasks (5 trials, 3 generations, same settings as Runs 039-040:
`deepinfra/fp8`, temperature 0.5, seed 42, 196,608-token cap, auto-fix on, lint gate;
`WHICH=dseasy` in `experiments/sweep_plan_ablation.sh`) for
full_history and structured_state, so Table 4 can show DeepSeek on all 28 tasks (the 28-task
figure combines Runs 039-040 with 057-058).

**Prediction P4:** these tasks are easy for DeepSeek (they passed in its first run), so both
modes pass most of them on the first answer, and the 28-task pass@1 gap is about half the
14-task gap.
