"""Pre-registered analyses of saved runs (experiments/PREREG_repair_dynamics.md). Reads artifacts only.

    .venv/bin/python experiments/analyze_repair_dynamics.py [--csv-dir VIZ/data]

1. Pass rate at equal per-attempt token budgets (an attempt stops before the call that would
   push its cumulative input + output tokens above B).
2. Repair-success difference (structured_state - full_history) against a -5 pp
   non-inferiority margin; first-answer pass rate as a control.
3. Repeated failures on consecutive failed generations: same failure signature, resubmitted
   code, return to an earlier design.
Bootstrap: 10,000 draws, seed 0, tasks resampled within each stratum (model, run pair),
paired by task. Runner errors are dropped.
"""
from __future__ import annotations

import ast
import csv
import json
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from context_engineering.state import Attempt, _statements, classify, extract_code  # noqa: E402

RUNS = REPO / 'runs' / 'analogcoder_pro'
MODES = ('full_history', 'structured_state')
DS = 'dsv4flash-deepinfra'
# (model label, stratum, glob tag after the mode, maximum generations)
GROUPS = [
    ('qwen3.5-9B', 'r034', 'all-x5-s*-af-gate-qwen35-9b-deepinfra-20261119-0148', 3),
    ('Llama-3.3-70B', 'r051', 'all-x5-s*-af-gate-llama33-70b-20261203-x5', 3),
    ('GPT-6 Luna', 'r047', 'all-x5-af-gate-gpt6luna-20261203-x5', 3),
    ('DeepSeek-V4-Flash', 'r029', f'fail14-x5-af-gate-{DS}-20261118-1103', 3),
    ('DeepSeek-V4-Flash', 'r039', f'fail14-x5-af-gate-{DS}-20261203-ablate', 3),
    ('DeepSeek-V4-Flash g5', 'r049', f'fail14-x5-g5-af-gate-{DS}-20261203-g5', 5),
    ('DeepSeek-V4-Flash g5', 'r055', f'fail14-x5-g5-af-gate-{DS}-20261203-g5b', 5),
]
MAIN = ['qwen3.5-9B', 'Llama-3.3-70B', 'GPT-6 Luna', 'DeepSeek-V4-Flash']
DRAWS, MARGIN = 10_000, -5.0


def messages_of(run, task, trial):
    hits = list(run.glob(f'work/*/p{task}/{trial}/p{task}_{trial}_messages.txt'))
    if not hits:
        return None
    try:
        return ast.literal_eval(hits[0].read_text())
    except (ValueError, SyntaxError):
        return None


def load(run, model, stratum, mode, maxgen, issues):
    out = []
    for x in json.loads((run / 'results.json').read_text())['results']:
        if x['status'] not in ('passed', 'failed'):
            continue
        task, trial = x['task_id'], x['trial']
        g = re.search(r'_(\d+)_success\.py$', x.get('success_file') or '')
        pass_gen = int(g.group(1)) if x['status'] == 'passed' and g else None
        cum, total = [], 0
        for p in sorted(run.glob(f'api_calls/task_{task}/trial_{trial}/call_*.json')):
            j = json.loads(p.read_text())
            u = (j.get('response') or {}).get('usage') or {}
            total += (u.get('prompt_tokens') or 0) + (u.get('completion_tokens') or 0)
            # Vision calls (plot reading, Run 034 only) cost tokens but are not generations.
            if not any(not isinstance(m.get('content'), str) for m in j['request']['messages']):
                cum.append(total)
            elif cum:
                cum[-1] = total
        used = pass_gen + 1 if pass_gen is not None else maxgen
        if len(cum) != used:
            issues.append(f'{run.name} task {task} trial {trial}: {len(cum)} calls, {used} generations')
        msgs = messages_of(run, task, trial)
        codes, feedback = [], []
        if msgs:
            tail = msgs[next(i for i, m in enumerate(msgs) if m['role'] == 'assistant'):]
            codes = [tuple(_statements(extract_code(m['content']))) for m in tail if m['role'] == 'assistant']
            feedback = [m['content'] for m in tail if m['role'] == 'user']
        out.append(dict(model=model, stratum=stratum, mode=mode, task=task, trial=trial, pass_gen=pass_gen,
                        cum=cum, codes=codes, feedback=feedback, maxgen=maxgen))
    return out


def collect():
    data, issues = [], []
    for model, stratum, tag, maxgen in GROUPS:
        for mode in MODES:
            runs = sorted(d for d in RUNS.glob(f'api-{mode}-{tag}') if (d / 'results.json').exists())
            if not runs:
                sys.exit(f'missing runs for api-{mode}-{tag}')
            for run in runs:
                data += load(run, model, stratum, mode, maxgen, issues)
    return data, issues


def by_task(rows):
    """{(stratum, task): [attempt, ...]}"""
    out = defaultdict(list)
    for r in rows:
        out[(r['stratum'], r['task'])].append(r)
    return out


def bootstrap(rows, stat, draws=DRAWS):
    """stat(list of task groups for both modes) -> float. Returns point, (lo, hi)."""
    groups = defaultdict(list)
    for key, attempts in by_task(rows).items():
        groups[key[0]].append(key)
    cells = by_task(rows)
    point = stat([cells[k] for keys in groups.values() for k in keys])
    rng = random.Random(0)
    vals = []
    for _ in range(draws):
        sample = []
        for keys in groups.values():
            sample += [cells[rng.choice(keys)] for _ in keys]
        vals.append(stat(sample))
    vals.sort()
    return point, (vals[int(0.025 * draws)], vals[int(0.975 * draws) - 1])


def mean_pass(cells, mode, ok):
    """Mean over tasks of the per-task pass share for one mode."""
    rates = []
    for attempts in cells:
        a = [r for r in attempts if r['mode'] == mode]
        if a:
            rates.append(sum(ok(r) for r in a) / len(a))
    return 100 * statistics.fmean(rates) if rates else float('nan')


def within_budget(budget):
    return lambda r: r['pass_gen'] is not None and r['cum'][r['pass_gen']] <= budget


def repair_rate(cells, mode):
    failed = [r for attempts in cells for r in attempts if r['mode'] == mode and r['pass_gen'] != 0]
    return 100 * sum(r['pass_gen'] is not None for r in failed) / len(failed) if failed else float('nan')


def fmt(point, ci):
    return f'{point:+.1f} ({ci[0]:+.1f}, {ci[1]:+.1f})'


def reference_budget(data, model):
    full = [r['cum'][-1] for r in data if r['model'] == model and r['mode'] == 'full_history'
            and r['pass_gen'] is None and len(r['cum']) == r['maxgen']]
    return statistics.median(full)


def analysis1(data, csv_dir):
    print('\n## Analysis 1: pass rate at equal per-attempt token budgets (input + output tokens)')
    budgets = {m: reference_budget(data, m) for m in MAIN}
    for m in MAIN:
        print(f'  B* {m}: {budgets[m]:,.0f} tokens (median full_history attempt that used every generation)')
    rows = [r for r in data if r['model'] == 'DeepSeek-V4-Flash g5']
    b = budgets['DeepSeek-V4-Flash']
    ok = within_budget(b)
    print(f'\n  1a (primary) DeepSeek five-generation runs 049/050 + 055/056 at B* = {b:,.0f}:')
    for mode in MODES:
        p, ci = bootstrap(rows, lambda c, mode=mode: mean_pass(c, mode, ok))
        gens = [sum(1 for t in r['cum'] if t <= b) for r in rows if r['mode'] == mode]
        print(f'    {mode:17s} pass {p:5.1f}% ({ci[0]:.1f}, {ci[1]:.1f}); generations affordable '
              f'(mean over attempts, capped by stopping) {statistics.fmean(gens):.2f}')
    p, ci = bootstrap(rows, lambda c: mean_pass(c, 'structured_state', ok) - mean_pass(c, 'full_history', ok))
    print(f'    difference structured - full: {fmt(p, ci)} pp')
    for mode in MODES:
        p = mean_pass(list(by_task(rows).values()), mode, lambda r: r['pass_gen'] is not None)
        print(f'    unlimited (5 generations) {mode:17s} {p:5.1f}%')
    # 1b curves
    out = []
    for m in MAIN + ['DeepSeek-V4-Flash g5']:
        rows = [r for r in data if r['model'] == m]
        cells = list(by_task(rows).values())
        top = max(r['cum'][-1] for r in rows if r['cum'])
        grid = sorted({int(top * i / 240) for i in range(1, 241)} | {int(budgets.get(m, budgets['DeepSeek-V4-Flash']))})
        print(f'\n  1b {m}: budget -> pass full / structured (pp difference)')
        for i, bud in enumerate(grid):
            f = mean_pass(cells, 'full_history', within_budget(bud))
            s = mean_pass(cells, 'structured_state', within_budget(bud))
            out.append(dict(model=m, budget=bud, full_history=round(f, 2), structured_state=round(s, 2)))
            if i % 24 == 23 or bud == int(budgets.get(m, budgets['DeepSeek-V4-Flash'])):
                print(f'    {bud:>9,} {f:5.1f} / {s:5.1f} ({s - f:+.1f})')
    if csv_dir:
        with open(csv_dir / 'budget_curves.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0]))
            w.writeheader()
            w.writerows(out)
        with open(csv_dir / 'budget_reference.csv', 'w', newline='') as fh:
            fh.write('model,b_star\n' + ''.join(f'{m},{b:.0f}\n' for m, b in budgets.items()))
    return budgets


def analysis2(data):
    print('\n## Analysis 2: repair success, structured_state - full_history (margin -5 pp)')
    rows = [r for r in data if r['model'] in MAIN]

    def per_model(stat):
        def f(cells):
            vals = []
            for m in MAIN:
                c = [x for x in cells if x[0]['model'] == m]
                if c:
                    vals.append(stat(c))
            return statistics.fmean(vals)
        return f

    rep = lambda c: repair_rate(c, 'structured_state') - repair_rate(c, 'full_history')  # noqa: E731
    first = lambda c: (mean_pass(c, 'structured_state', lambda r: r['pass_gen'] == 0)  # noqa: E731
                       - mean_pass(c, 'full_history', lambda r: r['pass_gen'] == 0))
    for m in MAIN:
        sub = [r for r in rows if r['model'] == m]
        cells = list(by_task(sub).values())
        p, ci = bootstrap(sub, rep)
        q, qci = bootstrap(sub, first)
        print(f'  2b {m:18s} repair {repair_rate(cells, "full_history"):5.1f} -> '
              f'{repair_rate(cells, "structured_state"):5.1f}: {fmt(p, ci)}; first-answer control {fmt(q, qci)}')
    for label, models in (('2a all four (primary)', MAIN), ('2c three, DeepSeek excluded (exploratory)', MAIN[:3])):
        sub = [r for r in rows if r['model'] in models]
        p, ci = bootstrap(sub, per_model(rep))
        q, qci = bootstrap(sub, per_model(first))
        verdict = 'NON-INFERIOR' if ci[0] > MARGIN else 'not shown non-inferior'
        print(f'  {label}: {fmt(p, ci)} pp -> {verdict}; first-answer control {fmt(q, qci)}')


def analysis3(data):
    print('\n## Analysis 3: consecutive failed generations')
    print(f'  {"model":21s} {"mode":17s} {"pairs":>5s} {"same sig":>9s} {"resubmit":>9s} {"revisit":>8s}')
    out = {}
    for m in MAIN + ['DeepSeek-V4-Flash g5']:
        for mode in MODES:
            same = resub = revisit = pairs = later = 0
            for r in data:
                if r['model'] != m or r['mode'] != mode or not r['codes']:
                    continue
                sigs = []
                for fb in r['feedback']:
                    cls, evidence, _, _ = classify(fb)
                    sigs.append(Attempt(0, '', fb, '', cls, evidence).signature)
                for g in range(len(sigs) - 1):  # g and g+1 both failed with recorded feedback
                    pairs += 1
                    same += sigs[g] == sigs[g + 1]
                for g in range(1, len(r['codes'])):
                    resub += r['codes'][g] == r['codes'][g - 1]
                    if g >= 2:
                        later += 1
                        revisit += r['codes'][g] in r['codes'][:g - 1]
            n_trans = sum(max(len(r['codes']) - 1, 0) for r in data if r['model'] == m and r['mode'] == mode)
            out[(m, mode)] = (pairs, same, resub, n_trans, revisit, later)
            print(f'  {m:21s} {mode:17s} {pairs:5d} {100 * same / max(pairs, 1):8.1f}% '
                  f'{100 * resub / max(n_trans, 1):8.1f}% {100 * revisit / max(later, 1):7.1f}%')
    print('  same sig: share of failed-then-failed generation pairs with the same failure signature;')
    print('  resubmit: share of repairs whose code equals the previous code; revisit: share of repairs from')
    print('  generation 2 on whose code equals a design from two or more generations back.')
    return out


def main():
    csv_dir = Path(sys.argv[sys.argv.index('--csv-dir') + 1]) if '--csv-dir' in sys.argv else None
    data, issues = collect()
    print(f'{len(data)} attempts loaded (runner errors dropped)')
    if issues:
        print(f'{len(issues)} attempts where calls != generations, e.g. {issues[:3]}')
    missing = sum(1 for r in data if not r['codes'])
    print(f'{missing} attempts without a messages file')
    analysis1(data, csv_dir)
    analysis2(data)
    analysis3(data)


if __name__ == '__main__':
    main()
