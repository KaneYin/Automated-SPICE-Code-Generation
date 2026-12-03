"""Multi-trial summary of saved run directories (reads artifacts only).

Usage: python3 summarize_trials.py <runs-root> '<glob>' [--tasks 9-28]

Directories matching the glob are grouped by context mode (the word after
"api-" or "mh16k-"); task shards of one mode are merged. Reports per mode:
pass@1 (mean per-task pass rate) and pass@k (k = trials per task; share of tasks
with at least one pass) with task-bootstrap 95% CIs, first-answer vs after-repair
passes, repair success, runner errors (transport failures in brackets; the rest
are upstream checker crashes), calls, tokens, cost, replies cut off at the output
cap, transient retries, and attempt time with retry waits subtracted. Then a
per-task pass-count table and the paired difference vs full_history.
A directory named "...-rerun-t<N>-..." replaces trial N of the same tasks and
mode (rerun with --trials 1 and --seed <seed + 100*N>, which gives the same
seeds); replacements are listed at the end.
"""
import glob, json, random, re, statistics, sys
from pathlib import Path

ORDER = ['full_history', 'structured_state', 'structured_ledger', 'structured_plan', 'state_raw_feedback', 'latest_feedback', 'latest_feedback_flat', 'structured_turn', 'structured_turn_code', 'llm_summary']
root, pattern = Path(sys.argv[1]), sys.argv[2]
only = None
if '--tasks' in sys.argv:
    lo, hi = map(int, sys.argv[sys.argv.index('--tasks') + 1].split('-'))
    only = set(range(lo, hi + 1))


def mode_of(name):
    return re.match(r'(?:api|mh16k)-([a-z_]+)-', name).group(1)


def attempts_of(d, offset):
    """One record per attempt of directory d, keyed by (task, trial + offset)."""
    out = {}
    for x in json.loads((d / 'results.json').read_text())['results']:
        t = x['task_id']
        if only and t not in only:
            continue
        g = re.search(r'_(\d+)_success\.py$', x.get('success_file') or '')
        a = dict(passed=x['status'] == 'passed', first=x['status'] == 'passed' and bool(g and g.group(1) == '0'),
                 err=x['status'] not in ('passed', 'failed'), transport=False, calls=0, inp=0, cached=0, out=0,
                 cost=0.0, caps=0, rep_caps=0, retries=0, waited=0.0, start=None, end=None)
        if a['err']:
            log = d / f"task_{t}_trial_{x['trial']}.log"
            text = log.read_text(errors='replace') if log.exists() else ''
            a['transport'] = 'RuntimeError: OpenRouter' in text or 'in send_once' in text
        for i, p in enumerate(sorted(glob.glob(str(d / f"api_calls/task_{t}/trial_{x['trial']}/call_*.json")))):
            j = json.loads(Path(p).read_text())
            r = j.get('response') or {}
            a['calls'] += 1
            a['start'] = min(a['start'] or j['started_at'], j['started_at'])
            a['end'] = max(a['end'] or 0, j['started_at'] + (j.get('wall_seconds') or 0))
            if 'usage' in r:  # OpenRouter
                u = r['usage']
                a['inp'] += u.get('prompt_tokens') or 0
                a['out'] += u.get('completion_tokens') or 0
                a['cached'] += (u.get('prompt_tokens_details') or {}).get('cached_tokens') or 0
                a['cost'] += u.get('cost') or 0
                cap = (r.get('choices') or [{}])[0].get('finish_reason') == 'length'
            else:  # Ollama
                a['inp'] += r.get('prompt_eval_count') or 0
                a['out'] += r.get('eval_count') or 0
                cap = r.get('done_reason') == 'length'
            a['caps'] += cap
            a['rep_caps'] += cap and i > 0
            a['retries'] += len(j.get('transport_retries') or [])
            a['waited'] += sum(w['wait_seconds'] for w in j.get('transport_retries') or [])
        a['wall'] = x['wall_seconds'] - a['waited']
        out[(t, x['trial'] + offset)] = a
    return out


# "-rerun-t<N>-" directories replace the attempts of trial N (their trial 0)
# in the same mode; they are applied after the main runs.
dirs = [d for d in sorted(root.glob(pattern)) if (d / 'results.json').exists()]
dirs.sort(key=lambda d: '-rerun-t' in d.name)
attempts, replaced, span = {}, [], {}
for d in dirs:
    mode = mode_of(d.name)
    rerun = re.search(r'-rerun-t(\d+)-', d.name)
    batch = attempts_of(d, int(rerun.group(1)) if rerun else 0)
    if rerun:
        replaced += [(mode, key, attempts[mode][key]) for key in batch if key in attempts.get(mode, {})]
    else:
        for a in batch.values():
            if a['start']:
                lo, hi = span.get(mode, (a['start'], a['end']))
                span[mode] = (min(lo, a['start']), max(hi, a['end']))
    attempts.setdefault(mode, {}).update(batch)

runs = {}
for mode, batch in attempts.items():
    m = runs[mode] = dict(per={}, walls=[], start=span.get(mode, (0, 0))[0], end=span.get(mode, (0, 0))[1])
    for (t, trial), a in sorted(batch.items()):
        m['per'].setdefault(t, []).append(a['passed'])
        m['walls'].append(a['wall'])
        for key in ('first', 'err', 'transport', 'calls', 'inp', 'cached', 'out', 'cost', 'caps', 'rep_caps',
                    'retries'):
            m[key] = m.get(key, 0) + a[key]
        m['repair'] = m.get('repair', 0) + (a['passed'] and not a['first'])
        m['retry_wait'] = m.get('retry_wait', 0) + a['waited']
modes = [m for m in ORDER if m in runs]
tasks = sorted(set.intersection(*(set(runs[m]['per']) for m in modes)))
rng = random.Random(0)


def boot(values, reps=10000):
    means = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(reps))
    return means[int(.025 * reps)], means[int(.975 * reps)]


def pct(lo_hi):
    return f'{100 * lo_hi[0]:.1f}–{100 * lo_hi[1]:.1f}%'


k = min(len(runs[m]['per'][t]) for m in modes for t in tasks)
print(f'{len(tasks)} tasks, {k} trials per task (pass@{k} = share of tasks passed at least once)\n')
print(f'| Mode | Passed / attempts | pass@1 | 95% CI | pass@{k} | 95% CI | First answer / after repair '
      f'| Repair success | Runner errors (transport) |')
print('| --- | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |')
for m in modes:
    x = runs[m]
    n = sum(len(x['per'][t]) for t in tasks)
    passed = sum(sum(x['per'][t]) for t in tasks)
    p1 = [sum(x['per'][t]) / len(x['per'][t]) for t in tasks]
    pk = [float(any(x['per'][t])) for t in tasks]
    entered = n - x['first'] - x['err']
    print(f"| {m} | {passed}/{n} | {100 * sum(p1) / len(p1):.1f}% | {pct(boot(p1))} | {100 * sum(pk) / len(pk):.1f}% "
          f"| {pct(boot(pk))} | {x['first']} / {x['repair']} | {x['repair']}/{entered} ({100 * x['repair'] / max(entered, 1):.0f}%) "
          f"| {x['err']} ({x['transport']}) |")
print()
print('| Mode | Calls | Input tokens | Cached | Output tokens | Cut off at cap (repairs) | Cost (USD) '
      '| Attempt time excl. retry waits: total / mean / median | Retries (wait) | Wall clock |')
print('| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
for m in modes:
    x = runs[m]
    w = x['walls']
    print(f"| {m} | {x['calls']} | {x['inp']:,} | {x['cached']:,} | {x['out']:,} | {x['caps']} ({x['rep_caps']}) "
          f"| {x['cost']:.4f} | {sum(w) / 3600:.2f} h / {statistics.mean(w) / 60:.1f} / {statistics.median(w) / 60:.1f} min "
          f"| {x['retries']} ({x['retry_wait'] / 60:.0f} min) | {((x['end'] or 0) - (x['start'] or 0)) / 3600:.2f} h |")
print()
print('| Task | ' + ' | '.join(modes) + ' |')
print('| ---: | ' + ' | '.join('---:' for _ in modes) + ' |')
for t in tasks:
    print(f'| {t} | ' + ' | '.join(f"{sum(runs[m]['per'][t])}/{len(runs[m]['per'][t])}" for m in modes) + ' |')
if 'full_history' in runs and len(modes) > 1:
    print('\nPaired difference in pass@1 vs full_history (mean over tasks of the per-task difference):')
    base = runs['full_history']['per']
    for m in modes[1:]:
        diffs = [sum(runs[m]['per'][t]) / len(runs[m]['per'][t]) - sum(base[t]) / len(base[t]) for t in tasks]
        better, worse = sum(d > 0 for d in diffs), sum(d < 0 for d in diffs)
        lo, hi = boot(diffs)
        print(f"  {m}: {100 * sum(diffs) / len(diffs):+.1f} pp, 95% CI {100 * lo:+.1f} to {100 * hi:+.1f} pp; "
              f"tasks better {better}, worse {worse}, tied {len(diffs) - better - worse}")
if replaced:
    print('\nReplaced by reruns (original attempt -> rerun):')
    for mode, (t, trial), old in replaced:
        new = attempts[mode][(t, trial)]
        state = lambda a: 'passed' if a['passed'] else ('transport error' if a['transport'] else
                                                       ('runner error' if a['err'] else 'failed'))
        print(f'  {mode} task {t} trial {trial}: {state(old)} -> {state(new)}')
